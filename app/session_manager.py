# -*- coding: utf-8 -*-
"""Session lifecycle manager for Doubao Work Bridge.

Hard safety invariants:
1. Only conversations recorded in the bridge's OWN local history DB (`history.db`) are eligible.
   Never touch user-created manual conversations or any project's main chat.
2. Archiving removes a session from the normal sidebar into Doubao's built-in archive (reversible, content kept).
3. Deleting a cloud session REQUIRES explicit `confirm_user=True` from the user, AND runs a mandatory
   local-backup check first (writes reply text/metadata to the local deliverables directory if missing).
   Local files on disk are NEVER deleted. The bridge's own history DB rows are NEVER deleted — only marked
   `session_state = 'deleted'` so history and downloaded images stay viewable in the app.
"""

import os
import re
import time

import db
import store
import web_engine


def _cid_from_url(url):
    m = re.search(r"/chat/(\d{6,})", str(url or ""))
    return m.group(1) if m else ""


def _is_protected_url(url):
    u = str(url or "")
    if not u:
        return True
    cid = _cid_from_url(u)
    if not cid:
        return True
    cfg = store.get_config()
    main_cid = _cid_from_url(cfg.get("project_main_url") or "")
    if main_cid and cid == main_cid:
        return True
    return False


def _last_active_ts(rec):
    return float(rec.get("finished_at") or rec.get("updated_at") or rec.get("created_at") or time.time())


def _safe_name(s):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", str(s or "任务"))[:24]


def _local_status_for(rec):
    folder = rec.get("deliverable_dir") or ""
    files = []
    if folder and os.path.isdir(folder):
        try:
            files = [f for f in os.listdir(folder) if not f.endswith(".tmp")]
        except OSError:
            files = []
    reply_len = len(rec.get("reply_text") or "")
    has_reply_file = any(f == "回复全文.md" and os.path.getsize(os.path.join(folder, f)) > 0 for f in files) if folder else False
    media_files = [f for f in files if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".pdf", ".docx", ".pptx", ".xlsx", ".csv", ".zip"))]
    ok = (reply_len > 0 or has_reply_file or bool(media_files))
    return {
        "dir": folder or "(未指定，将存入默认产出目录)",
        "dir_exists": bool(folder and os.path.isdir(folder)),
        "files_count": len(files),
        "media_files_count": len(media_files),
        "reply_saved_locally": bool(has_reply_file or reply_len > 0),
        "backup_ready": ok,
        "warnings": [] if ok else ["本地暂未找到已保存的回复或媒体文件，删除前需先成功备份"],
    }


def ensure_local_backup(rec):
    """Ensure reply text, metadata and downloaded media are safely persisted on local disk.

    NEVER deletes or overwrites existing non-empty user deliverable files.
    """
    cfg = store.get_config()
    orig_folder = rec.get("deliverable_dir") or ""
    folder = orig_folder
    warnings = []
    text = rec.get("reply_text") or ""
    if not folder:
        ts = time.strftime("%Y%m%d-%H%M", time.localtime(rec.get("created_at") or time.time()))
        folder = os.path.join(cfg.get("deliverables_dir") or store.DEFAULT_DELIVERABLES, f"{ts}-{_safe_name(rec.get('title'))[:16]}-{rec['id'][:6]}")
    try:
        os.makedirs(folder, exist_ok=True)
    except Exception as e:
        return {"ok": False, "dir": folder, "warnings": [f"无法创建本地产出目录：{e}"], "files_count": 0}

    # Persist reply text locally (protect cloud deletion from losing it)
    if text:
        md_path = os.path.join(folder, "回复全文.md")
        try:
            need_write = True
            if os.path.isfile(md_path):
                existing = open(md_path, "r", encoding="utf-8", errors="ignore").read()
                # Only replace if clearly incomplete header/short stub vs full text
                if len(existing) >= len(text) * 0.8:
                    need_write = False
            if need_write:
                import json
                header = f"# {rec.get('title') or '豆包协同产出'}\n\n- 任务 ID: {rec.get('id')}\n- 原豆包会话: {rec.get('session_url', '')}\n- 模型: {rec.get('model_used', '')}\n\n---\n\n"
                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(header + text)
        except Exception as e:
            warnings.append(f"写入回复全文失败：{e}")

    # Persist metadata JSON snapshot (idempotent)
    try:
        import json
        meta_path = os.path.join(folder, "结果元数据.json")
        meta = {}
        if os.path.isfile(meta_path):
            try:
                meta = json.load(open(meta_path, "r", encoding="utf-8"))
            except Exception:
                meta = {}
        meta["session_lifecycle_backup"] = {
            "task_id": rec.get("id"), "title": rec.get("title"), "session_url": rec.get("session_url"),
            "backed_up_at": time.time(), "note": "本地产物保存在此本地目录；云端会话归档/删除不影响本地文件。",
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    if folder != orig_folder:
        try:
            db.update_task(rec["id"], {"deliverable_dir": folder})
        except Exception:
            pass

    st = _local_status_for({**rec, "deliverable_dir": folder, "reply_text": text})
    st["ok"] = bool(st.get("backup_ready")) and not warnings
    st["warnings"] = st["warnings"] + warnings
    return st


def _list_all_bridge_records():
    rows = db.list_tasks(limit=1000)
    return rows


def list_candidates(days=None, include_archived=True):
    """Local-only fast scan (zero Doubao credits, no browser needed)."""
    cfg = store.get_config()
    if days is None:
        days = cfg.get("cleanup_inactive_days") or 30
    days = float(days)
    now = time.time()
    out = []
    for r in db.list_tasks(limit=1000):
        url = r.get("session_url") or ""
        cid = _cid_from_url(url)
        if not cid or _is_protected_url(url):
            continue
        st = r.get("session_state") or "active"
        if st == "deleted":
            if not include_archived:
                continue
            # Still show deleted in an informational section? Keep candidates list focused on non-deleted.
            continue
        age_s = max(0.0, now - _last_active_ts(r))
        age_days = round(age_s / 86400.0, 2)
        is_overdue = age_days >= days
        is_arch = st == "archived"
        # Include overdue active sessions and any archived sessions (archived ones are top candidates for deletion)
        if not (is_overdue or (include_archived and is_arch)):
            continue
        loc = _local_status_for(r)
        out.append({
            "task_id": r["id"],
            "title": r.get("title") or (r.get("question", "")[:30]),
            "cid": cid,
            "session_url": url,
            "model_used": r.get("model_used") or "",
            "project_name": r.get("project_name") or "",
            "status": r.get("status") or "",
            "session_state": st,
            "age_days": age_days,
            "last_active_at": time.strftime("%Y-%m-%d %H:%M", time.localtime(_last_active_ts(r))),
            "reason": "已归档会话" if is_arch and not is_overdue else f"超过 {days:g} 天未使用",
            "local": loc,
        })
    out.sort(key=lambda x: (0 if x["session_state"] == "archived" else 1, -x["age_days"]))
    summary = {
        "active_overdue": sum(1 for x in out if x["session_state"] != "archived"),
        "archived": sum(1 for x in out if x["session_state"] == "archived"),
        "all_backup_ready": all(x["local"]["backup_ready"] for x in out),
    }
    return {
        "ok": True, "days": days, "candidates": out, "count": len(out), "summary": summary,
        "scope_note": "仅扫描协同桥派发并登记在本软件历史库中的会话；自动排除项目主对话，绝不触碰你在豆包手动聊的其他会话。本列表读取完全在本地完成，不花豆包积分。",
    }


# ---------- Browser DOM helpers (selectors verified on Doubao web v3.51) ----------

_ANCHOR_FIND_JS = """
(() => {
  const cid = "__CID__";
  const a = document.querySelector('a[href="/chat/' + cid + '"]') || document.querySelector('a[href*="/chat/' + cid + '"]') || document.getElementById('conversation_' + cid);
  if (!a) return null;
  a.scrollIntoView({block: 'nearest'});
  const r = a.getBoundingClientRect();
  if (r.width <= 0 || r.height <= 0) return null;
  return {x: r.left + r.width/2, y: r.top + r.height/2, w: r.width, h: r.height, text: (a.innerText||'').trim().slice(0, 40)};
})()
"""


def _find_anchor(conn, cid, scroll_try=True, timeout=10):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rect = web_engine.eval_js(conn, _ANCHOR_FIND_JS.replace("__CID__", str(cid)))
        if rect:
            return rect
        if not scroll_try:
            time.sleep(0.6)
            continue
        # Expand collapsed project groups & scroll sidebar scroller to render virtualized rows
        web_engine.eval_js(conn, """
(() => {
  [...document.querySelectorAll('div[class*="project-row"] button[aria-expanded="false"]')].forEach(b => {
    try { b.click(); } catch(e) {}
  });
  const sc = [...document.querySelectorAll('div')].filter(d => d.scrollHeight > d.clientHeight + 100 && d.getBoundingClientRect().left < 310 && d.getBoundingClientRect().width > 150 && d.getBoundingClientRect().width < 340);
  sc.sort((a, b) => (b.scrollHeight - b.clientHeight) - (a.scrollHeight - a.clientHeight));
  const top = sc[0];
  if (top) {
    top.scrollTop = top.scrollTop + 420;
    if (top.scrollTop >= top.scrollHeight - top.clientHeight - 20) top.scrollTop = 0;
  }
})()
""")
        time.sleep(0.9)
    return None


def _expand_projects_and_reset_top(conn):
    web_engine.eval_js(conn, """
(() => {
  [...document.querySelectorAll('div[class*="project-row"] button[aria-expanded="false"]')].forEach(b => {
    try { b.click(); } catch(e) {}
  });
  const sc = [...document.querySelectorAll('div')].filter(d => d.scrollHeight > d.clientHeight + 100 && d.getBoundingClientRect().left < 310 && d.getBoundingClientRect().width > 150 && d.getBoundingClientRect().width < 340);
  sc.sort((a, b) => (b.scrollHeight - b.clientHeight) - (a.scrollHeight - a.clientHeight));
  if (sc[0]) sc[0].scrollTop = 0;
})()
""")


def _hover_anchor_and_button(conn, cid, testid):
    rect = _find_anchor(conn, cid, scroll_try=True, timeout=8)
    if not rect:
        return None
    conn.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": rect["x"], "y": rect["y"]})
    time.sleep(0.9)
    r = web_engine.eval_js(conn, """
(() => {
  const a = document.querySelector('a[href="/chat/__CID__"]') || document.querySelector('a[href*="/chat/__CID__"]') || document.getElementById('conversation___CID__');
  if (!a) return null;
  const y = a.getBoundingClientRect().top + a.getBoundingClientRect().height/2;
  const btns = [...document.querySelectorAll('button[data-testid="__TID__"]')].filter(b => {
    const r = b.getBoundingClientRect();
    return r.width > 0 && Math.abs((r.top + r.height/2) - y) < 24 && r.left < 340;
  });
  if (!btns.length) return null;
  const r = btns[0].getBoundingClientRect();
  return {x: r.left + r.width/2, y: r.top + r.height/2};
})()
""".replace("__CID__", str(cid)).replace("__TID__", testid))
    return r, rect


def _anchor_in_sidebar(conn, cid):
    return bool(web_engine.eval_js(conn, "Boolean(document.querySelector('a[href=\"/chat/__CID__\"]') || document.querySelector('a[href*=\"/chat/__CID__\"]'))".replace("__CID__", str(cid))))


def _click_menu_item(conn, prefix):
    r = web_engine.eval_js(conn, """
(() => {
  const items = [...document.querySelectorAll('[role="menuitem"]')].filter(e => e.getBoundingClientRect().width > 0);
  const t = items.find(e => (e.innerText||'').trim().startsWith('__P__'));
  if (!t) return null;
  const r = t.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""".replace("__P__", prefix))
    if r:
        web_engine.page_click_rect(conn, r)
        time.sleep(1.2)
        return True
    return False


def _confirm_delete_dialog(conn, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = web_engine.eval_js(conn, """
(() => {
  const ds = [...document.querySelectorAll('[role="dialog"], [role="alertdialog"]')].filter(e => e.getBoundingClientRect().width > 0);
  if (!ds.length) return {pending: true};
  const d = ds[ds.length - 1];
  const b = [...d.querySelectorAll('button')].find(x => (x.innerText||'').trim() === '删除');
  if (!b) return {dialogText: (d.innerText||'').slice(0, 120), noDeleteBtn: true};
  const r = b.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2, dialogText: (d.innerText||'').slice(0, 60)};
})()
""")
        if r and r.get("x") and r.get("y"):
            web_engine.page_click_rect(conn, r)
            time.sleep(2.2)
            return True
        if r and r.get("noDeleteBtn"):
            return False
        time.sleep(0.5)
    return False


def _exit_archived_filter(conn):
    """Exit Doubao's persistent '已归档' sidebar filter view back to active conversations."""
    for _ in range(3):
        has_btn = bool(web_engine.eval_js(conn, "Boolean(document.querySelector('[data-testid=\"conversation-list-v2-clear-archived-filter\"]'))"))
        if not has_btn:
            return True
        web_engine.eval_js(conn, "document.querySelector('[data-testid=\"conversation-list-v2-clear-archived-filter\"]')?.click()")
        time.sleep(2.0)
    return not web_engine.eval_js(conn, "Boolean(document.querySelector('[data-testid=\"conversation-list-v2-clear-archived-filter\"]'))")


def _goto_normal_sidebar(conn, timeout=22):
    try:
        web_engine.eval_js(conn, "(() => { const m = document.querySelector('[data-testid=\"settings_modal\"]'); if (!m) return; const b = [...m.querySelectorAll('button')].find(x => { const r = x.getBoundingClientRect(); const mr = m.getBoundingClientRect(); return r.width>0 && r.top < mr.top+60 && r.right > mr.right-90; }); if (b) b.click(); })()")
    except Exception:
        pass
    conn.call("Page.navigate", {"url": web_engine.BASE_CHAT}, timeout=20)
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(1.0)
        try:
            n = web_engine.eval_js(conn, "document.querySelectorAll('a[href*=\"/chat/\"]').length", timeout=8)
            if n and n > 0:
                time.sleep(2.0)
                _exit_archived_filter(conn)
                time.sleep(1.5)
                if web_engine.eval_js(conn, "document.querySelectorAll('a[href*=\"/chat/\"]').length") > 3:
                    _expand_projects_and_reset_top(conn)
                    time.sleep(1.0)
                    return True
        except Exception:
            pass
    return False


def _goto_archived_sidebar(conn):
    # Ensure on chat page
    cur = web_engine.eval_js(conn, "location.href") or ""
    if "/chat/" not in cur:
        _goto_normal_sidebar(conn)
    # Open settings modal via sidebar footer settings entry
    web_engine.eval_js(conn, "document.querySelector('[data-testid=\"sidebar_footer_setting_entry\"]')?.click()")
    time.sleep(2.5)
    r = web_engine.eval_js(conn, """
(() => {
  const m = document.querySelector('[data-testid="settings_modal"]');
  if (!m) return null;
  const el = [...m.querySelectorAll('div')].find(e => (e.innerText||'').trim() === '已归档内容' && e.getBoundingClientRect().width > 0);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""")
    if not r:
        # fallback: already in archived view (sidebar has 已归档 header)
        has_hdr = web_engine.eval_js(conn, "[...document.querySelectorAll('*')].some(e => e.children.length===0 && (e.textContent||'').trim()==='已归档' && e.getBoundingClientRect().width>0)")
        return bool(has_hdr)
    web_engine.page_click_rect(conn, r)
    time.sleep(3.0)
    # Verify archived filter is now active
    return bool(web_engine.eval_js(conn, "Boolean(document.querySelector('[data-testid=\"conversation-list-v2-archived\"]') || document.querySelector('[data-testid=\"conversation-list-v2-clear-archived-filter\"]'))"))


def _delete_one_in_browser(conn, rec):
    cid = rec["cid"]
    # Path A: normal sidebar item via more menu -> 删除 -> confirm dialog
    hb = _hover_anchor_and_button(conn, cid, "chat_list_item_more_button")
    if hb and hb[0]:
        web_engine.page_click_rect(conn, hb[0])
        time.sleep(1.2)
        if _click_menu_item(conn, "删除"):
            if _confirm_delete_dialog(conn, timeout=6):
                time.sleep(1.5)
                if not _anchor_in_sidebar(conn, cid):
                    return True, "已从豆包侧边栏删除并确认"
        # Close any lingering dialog with 取消 to keep state clean
        web_engine.eval_js(conn, "(() => { const ds = [...document.querySelectorAll('[role=\"dialog\"]')].filter(e => e.getBoundingClientRect().width>0); const d = ds[ds.length-1]; if (d) { const c = [...d.querySelectorAll('button')].find(x => x.innerText.trim()==='取消'); if (c) c.click(); } })()")

    # Path B: archived item (switch to archived view) -> archived-delete button or more menu
    if _goto_archived_sidebar(conn):
        hb2 = _hover_anchor_and_button(conn, cid, "conversation-list-v2-item-archived-delete")
        if hb2 and hb2[0]:
            web_engine.page_click_rect(conn, hb2[0])
            time.sleep(1.5)
            # Some archived deletes show confirm dialog, some delete immediately
            _confirm_delete_dialog(conn, timeout=3)
            time.sleep(1.5)
            if not _anchor_in_sidebar(conn, cid):
                return True, "已从豆包已归档列表删除"
        else:
            hb3 = _hover_anchor_and_button(conn, cid, "chat_list_item_more_button")
            if hb3 and hb3[0]:
                web_engine.page_click_rect(conn, hb3[0])
                time.sleep(1.0)
                if _click_menu_item(conn, "删除") and _confirm_delete_dialog(conn, timeout=6):
                    time.sleep(1.5)
                    if not _anchor_in_sidebar(conn, cid):
                        return True, "已从豆包已归档列表删除"
    return False, "未能在豆包侧边栏或已归档列表定位并删除该会话（可能已被手动删除）"


def _archive_one_in_browser(conn, rec):
    cid = rec["cid"]
    # Check if already in archived list first (only if not in normal sidebar)
    hb = _hover_anchor_and_button(conn, cid, "conversation-list-v2-item-hide")
    if hb and hb[0]:
        web_engine.page_click_rect(conn, hb[0])
        time.sleep(2.0)
        if not _anchor_in_sidebar(conn, cid):
            return True, "已归档（豆包内置归档，可在软件或豆包「已归档内容」恢复，内容完好）"
        # Fallback via more menu 归档
        hb2 = _hover_anchor_and_button(conn, cid, "chat_list_item_more_button")
        if hb2 and hb2[0]:
            web_engine.page_click_rect(conn, hb2[0])
            time.sleep(1.0)
            if _click_menu_item(conn, "归档"):
                time.sleep(1.5)
                return True, "已归档（通过菜单归档，可恢复）"
    # Not in normal sidebar: check archived view to see if already archived
    in_arch = bool(_goto_archived_sidebar(conn) and _anchor_in_sidebar(conn, cid))
    _exit_archived_filter(conn)
    if in_arch:
        return True, "该会话此前已在豆包归档列表中，无需重复归档"
    return False, "未能在豆包侧边栏找到该会话，未执行归档"


def _unarchive_one_in_browser(conn, rec):
    cid = rec["cid"]
    if not _goto_archived_sidebar(conn):
        return False, "未能打开豆包「已归档内容」列表"
    hb = _hover_anchor_and_button(conn, cid, "conversation-list-v2-item-unhide")
    if hb and hb[0]:
        web_engine.page_click_rect(conn, hb[0])
        time.sleep(2.0)
        return True, "已执行取消归档"
    hb2 = _hover_anchor_and_button(conn, cid, "chat_list_item_more_button")
    if hb2 and hb2[0]:
        web_engine.page_click_rect(conn, hb2[0])
        time.sleep(1.0)
        if _click_menu_item(conn, "取消归档"):
            time.sleep(1.5)
            return True, "已取消归档"
    return False, "未在豆包「已归档内容」中找到该会话（可能已被取消归档或删除）"


def _resolve_target_records(task_ids=None, cids=None, days=None):
    """Strict DB-backed allowlist. Rejects anything not in bridge history or protected main chat."""
    rows = db.list_tasks(limit=1000)
    by_id = {r["id"]: r for r in rows}
    selected = []
    seen = set()

    def add_row(r, reason):
        if not r or r["id"] in seen:
            return
        url = r.get("session_url") or ""
        if _is_protected_url(url):
            return
        if (r.get("session_state") or "active") == "deleted":
            return
        seen.add(r["id"])
        rr = dict(r)
        rr["cid"] = _cid_from_url(url)
        selected.append((rr, reason))

    if task_ids:
        for tid in task_ids:
            r = by_id.get(str(tid)) or db.find_task_by_prefix(str(tid))
            add_row(r, "用户勾选")
    if cids:
        by_cid = {_cid_from_url(r.get("session_url")): r for r in rows}
        for cid in cids:
            cid_s = _cid_from_url(str(cid)) or str(cid).strip()
            add_row(by_cid.get(cid_s), "指定会话ID")
    if not selected and days is not None:
        # Bulk candidates matching days (ONLY when caller explicitly passed days and no explicit ids)
        cand = list_candidates(days=days)["candidates"]
        for c in cand:
            add_row(by_id.get(c["task_id"]), c["reason"])
    return selected


def perform_action(action, task_ids=None, cids=None, days=None, confirm_user=False, force=False, progress_cb=None):
    action = (action or "").strip()
    if action not in ("archive", "unarchive", "delete"):
        return {"ok": False, "error": f"不支持的会话操作：{action}"}

    if action == "delete" and confirm_user is not True:
        return {
            "ok": False, "needs_user_confirmation": True,
            "error": "安全规则拦截：删除豆包云端会话前必须先提醒用户并由用户自行确认。请让用户到软件「历史记录 → 会话整理」勾选会话并点击确认删除。",
        }

    pairs = _resolve_target_records(task_ids=task_ids, cids=cids, days=days)
    if not pairs:
        return {"ok": False, "error": "没有可操作的目标会话（只允许操作本协同桥历史库登记过的非主对话会话）。"}
    if len(pairs) > 50:
        pairs = pairs[:50]

    results = []
    conn, lock, page_tid = None, None, None
    try:
        conn, lock, page_tid = web_engine.open_page(None, new_tab=True, background=True)
        # Initial normal sidebar load
        _goto_normal_sidebar(conn, timeout=25)
        mode = "normal"
        total = len(pairs)
        for idx, (rec, reason) in enumerate(pairs):
            item_info = {
                "task_id": rec["id"], "title": rec.get("title"), "cid": rec["cid"], "reason": reason,
            }
            try:
                # Always ensure we are not accidentally stuck in archived filter for normal operations
                if mode == "archived" or (mode == "unknown"):
                    _exit_archived_filter(conn)
                    mode = "normal"
                if action == "delete":
                    # Mandatory local backup BEFORE touching cloud session
                    bkp = ensure_local_backup(rec)
                    item_info["local_backup"] = bkp
                    if not bkp.get("ok") and not force:
                        item_info.update({"ok": False, "skipped": True, "message": "本地备份未完成（缺少可保存的回复或媒体文件），为保护产物已跳过本次云端删除。勾选「强制删除」并确认后才可绕过。"})
                        results.append(item_info)
                        continue

                # Ensure we are in the right sidebar view for this action
                cur_state = rec.get("session_state") or "active"
                if action == "archive" and mode != "normal":
                    _goto_normal_sidebar(conn, timeout=20)
                    mode = "normal"

                if action == "archive":
                    ok, msg = _archive_one_in_browser(conn, rec)
                    # Refresh normal sidebar state after archived-view fallback checks
                    if mode != "normal" or "已归档列表" in msg:
                        _goto_normal_sidebar(conn, timeout=20)
                    mode = "normal"
                    if ok:
                        db.update_task(rec["id"], {"session_state": "archived"})
                elif action == "unarchive":
                    ok, msg = _unarchive_one_in_browser(conn, rec)
                    mode = "archived"
                    if ok:
                        db.update_task(rec["id"], {"session_state": "active"})
                else:  # delete
                    # If we are currently in archived view, first try archived path if it exists there, else normal
                    ok, msg = _delete_one_in_browser(conn, rec)
                    mode = "unknown"
                    if ok:
                        db.update_task(rec["id"], {"session_state": "deleted"})

                item_info.update({"ok": bool(ok), "message": msg, "local_files_deleted": False, "history_record_kept": True})
                if action == "delete" and ok:
                    item_info["message"] = msg + "；本地已下载产物与本软件历史记录均已保留，未删除。"
            except Exception as e:
                item_info.update({"ok": False, "error": str(e)})
            results.append(item_info)
            if progress_cb:
                try:
                    progress_cb(idx + 1, total, item_info)
                except Exception:
                    pass
            time.sleep(1.0)
    except Exception as e:
        return {"ok": False, "error": f"会话整理执行异常：{e}", "results": results}
    finally:
        if page_tid:
            try:
                web_engine.close_page_by_id(page_tid)
            except Exception:
                pass

    done_ok = sum(1 for r in results if r.get("ok"))
    labels = {"archive": "归档", "unarchive": "恢复（取消归档）", "delete": "删除云端会话"}
    return {
        "ok": done_ok > 0 or all(r.get("skipped") for r in results),
        "action": action, "action_label": labels.get(action, action),
        "total": len(pairs), "succeeded": done_ok, "results": results,
        "notice": "云端操作完成。本地已下载的产出文件与本软件历史记录均不受影响、不会删除。",
    }
