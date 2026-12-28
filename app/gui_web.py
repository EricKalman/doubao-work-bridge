# -*- coding: utf-8 -*-
"""Local web dashboard server + native app window launcher for Doubao Work Bridge.

- Serves an embedded modern HTML/CSS/JS UI at http://127.0.0.1:<port>/
- Opens it in Edge --app= mode (native-looking desktop window, no address bar/tabs).
- Background auto-monitor tracks running tasks dispatched by GUI, MCP, or CLI.
- Frontend heartbeat watchdog shuts down this EXE automatically after window closes.
"""

import ctypes
import ctypes.wintypes as wt
import json
import mimetypes
import os
import subprocess
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import db
import handlers
import model_notes
import store
import web_engine
from web_ui import HTML_PAGE

THEME_BG_HEX = {
    "forest": {"light": "#eef4ec", "dark": "#0a1610"},
    "sakura": {"light": "#fbf2f6", "dark": "#180b15"},
    "aurora": {"light": "#ebf6fa", "dark": "#061322"},
    "sunset": {"light": "#fbf5ec", "dark": "#19110b"},
    "ink": {"light": "#f5f1e7", "dark": "#121716"},
    "cosmos": {"light": "#eff1fa", "dark": "#090d1c"},
}


def _render_html_for_theme():
    """Return HTML_PAGE with initial meta theme-color & data-theme matching user's saved theme, so Edge native title bar is born matching."""
    cfg = store.get_config()
    key = cfg.get("ui_theme") or "forest"
    mode = cfg.get("ui_mode") or "light"
    bg_hex = THEME_BG_HEX.get(key, THEME_BG_HEX["forest"]).get(mode, "#eef4ec")
    html = HTML_PAGE
    html = html.replace('data-theme="light"', f'data-theme="{mode}"', 1)
    import re as _re
    html = _re.sub(r'<meta name="theme-color" content="[^"]*">', f'<meta name="theme-color" content="{bg_hex}">', html, count=1)
    # Also inject scene attribute early so background tokens apply on first paint
    html = html.replace(f'data-theme="{mode}"', f'data-theme="{mode}" data-scene="{key}"', 1)
    return html


PORT = 18345
LAST_PING = time.time()
_CLEANUP_JOBS = {}
_CLEANUP_LOCK = threading.Lock()


def _run_cleanup_job(job_id, action, b):
    import session_manager

    def _cb(done, total, info):
        with _CLEANUP_LOCK:
            j = _CLEANUP_JOBS.get(job_id)
            if j is not None:
                j.update({"done": done, "total": total, "current": info.get("title") or "", "partial": done})

    try:
        res = session_manager.perform_action(
            action,
            task_ids=b.get("task_ids"), cids=b.get("cids"), days=b.get("days"),
            confirm_user=b.get("confirm_user", False), force=b.get("force", False),
            progress_cb=_cb,
        )
        with _CLEANUP_LOCK:
            _CLEANUP_JOBS[job_id].update({"status": "done", "result": res})
    except Exception as e:
        with _CLEANUP_LOCK:
            _CLEANUP_JOBS[job_id].update({"status": "done", "result": {"ok": False, "error": str(e)}})
_NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


# ---- Win32 native dialogs ----
class OPENFILENAMEW(ctypes.Structure):
    _fields_ = [
        ("lStructSize", wt.DWORD), ("hwndOwner", wt.HWND), ("hInstance", wt.HINSTANCE),
        ("lpstrFilter", ctypes.c_void_p), ("lpstrCustomFilter", wt.LPWSTR), ("nMaxCustFilter", wt.DWORD),
        ("nFilterIndex", wt.DWORD), ("lpstrFile", wt.LPWSTR), ("nMaxFile", wt.DWORD),
        ("lpstrFileTitle", wt.LPWSTR), ("nMaxFileTitle", wt.DWORD), ("lpstrInitialDir", ctypes.c_wchar_p),
        ("lpstrTitle", ctypes.c_wchar_p), ("Flags", wt.DWORD), ("nFileOffset", wt.WORD), ("nFileExtension", wt.WORD),
        ("lpstrDefExt", ctypes.c_wchar_p), ("lCustData", ctypes.c_void_p), ("lpfnHook", ctypes.c_void_p),
        ("lpTemplateName", ctypes.c_wchar_p), ("pvReserved", ctypes.c_void_p), ("dwReserved", wt.DWORD), ("FlagsEx", wt.DWORD),
    ]


class BROWSEINFOW(ctypes.Structure):
    _fields_ = [
        ("hwndOwner", wt.HWND), ("pidlRoot", ctypes.c_void_p), ("pszDisplayName", wt.LPWSTR),
        ("lpszTitle", ctypes.c_wchar_p), ("ulFlags", wt.DWORD), ("lpfn", ctypes.c_void_p),
        ("lParam", ctypes.c_void_p), ("iImage", ctypes.c_int),
    ]


def pick_files_dialog():
    try:
        filt = "所有文件 (*.*)\x00*.*\x00PDF/Office/文本 (*.pdf;*.docx;*.xlsx;*.pptx;*.txt;*.md;*.csv;*.png;*.jpg)\x00*.pdf;*.docx;*.xlsx;*.pptx;*.txt;*.md;*.csv;*.png;*.jpg\x00\x00"
        fbuf = ctypes.create_unicode_buffer(filt, len(filt))
        fbuf_file = (wt.WCHAR * 16384)()
        ofn = OPENFILENAMEW()
        ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
        ofn.lpstrFilter = ctypes.addressof(fbuf)
        ofn.lpstrFile = ctypes.cast(fbuf_file, wt.LPWSTR)
        ofn.nMaxFile = 16384
        ofn.lpstrTitle = "选择要交给豆包协同的资料文件（可多选）"
        ofn.Flags = 0x00000200 | 0x00080000 | 0x00001000  # ALLOWMULTISELECT | EXPLORER | FILEMUSTEXIST
        ok = ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(ofn))
        if not ok:
            return []
        raw = ctypes.string_at(ctypes.addressof(fbuf_file), 16384 * 2).decode("utf-16-le", "ignore")
        parts = [p for p in raw.split("\x00") if p]
        if not parts:
            return []
        if len(parts) == 1:
            return [parts[0]]
        return [os.path.join(parts[0], n) for n in parts[1:]]
    except Exception:
        return []


def pick_dir_dialog(initial=""):
    try:
        disp = ctypes.create_unicode_buffer(260)
        bi = BROWSEINFOW()
        bi.lpszTitle = "选择豆包协同产出默认保存目录"
        bi.ulFlags = 0x0001 | 0x0040  # RETURNONLYFSDIRS | NEWDIALOGSTYLE
        bi.pszDisplayName = disp
        pidl = ctypes.windll.shell32.SHBrowseForFolderW(ctypes.byref(bi))
        if not pidl:
            return ""
        path_buf = ctypes.create_unicode_buffer(1024)
        ok = ctypes.windll.shell32.SHGetPathFromIDListW(pidl, path_buf)
        ctypes.windll.shell32.CoTaskMemFree(ctypes.c_void_p(pidl))
        return path_buf.value if ok else ""
    except Exception:
        return ""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(n) if n else b"{}"
            return json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            return {}

    def do_GET(self):
        u = urlparse(self.path)
        path = u.path
        q = parse_qs(u.query)
        try:
            if path in ("/", "/index.html"):
                data = _render_html_for_theme().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if path == "/media":
                self._serve_media()
                return
            if path == "/media-proxy":
                self._serve_media_proxy()
                return
            if path == "/api/bootstrap":
                cfg = store.get_config()
                models_res = web_engine.list_models(refresh=False)
                self._json({
                    "ok": True, "config": store.mask_config(cfg),
                    "models": models_res.get("models") or [],
                    "context_policy_note": model_notes.CONTEXT_POLICY_NOTE,
                    "media_capabilities": model_notes.MEDIA_CAPABILITIES,
                    "cached_skills": cfg.get("cached_skills") or [],
                    "cleanup_inactive_days": cfg.get("cleanup_inactive_days") or 30,
                    "credits_cached": db.latest_credit_snapshot(),
                    "today": db.task_stats_today(),
                    "version": store.APP_VERSION,
                })
                return
            if path == "/api/skills":
                self._json(handlers.list_skills(refresh=(q.get("refresh", ["0"])[0] == "1")))
                return
            if path == "/api/stale-sessions":
                import session_manager
                days_q = q.get("days", [None])[0]
                self._json(session_manager.list_candidates(days=(float(days_q) if days_q else None)))
                return
            if path == "/api/session-job":
                jid = q.get("id", [""])[0]
                with _CLEANUP_LOCK:
                    j = dict(_CLEANUP_JOBS.get(jid) or {})
                self._json(j or {"ok": False, "error": "job not found"})
                return
            if path == "/api/credits":
                self._json(handlers.get_credits())
                return
            if path == "/api/login-status":
                self._json(web_engine.check_login_state())
                return
            if path == "/api/projects":
                self._json(web_engine.list_projects())
                return
            if path == "/api/models":
                refresh = (q.get("refresh", ["0"])[0] == "1")
                self._json(handlers.list_models(refresh=refresh))
                return
            if path == "/api/cooldown":
                import guardrails
                self._json(guardrails.cooldown_status())
                return
            if path == "/api/value-board":
                self._json(handlers.value_board())
                return
            if path == "/api/model-ledger":
                self._json(handlers.model_track_record())
                return
            if path == "/api/query-task-templates":
                self._json(handlers.list_task_templates())
                return
            if path == "/api/handoff-cards":
                self._json(_build_handoff_cards())
                return
            if path == "/api/download":
                self._serve_download()
                return
            if path == "/api/task":
                self._json(handlers.history(task_id=(q.get("id") or [""])[0]))
                return
            self._json({"ok": False, "error": "not found"}, 404)
        except Exception as e:
            self._json({"ok": False, "error": str(e)}, 500)

    def _serve_download(self):
        qs = parse_qs(urlparse(self.path).query)
        raw_path = qs.get("path", [""])[0]
        if not raw_path:
            self.send_response(400); self.end_headers(); return
        cand = os.path.normpath(raw_path)
        roots = [
            os.path.normpath(store.get_config().get("deliverables_dir") or ""),
            os.path.normpath(store.get_data_dir()),
        ]
        allowed = any(cand.startswith(rt + os.sep) for rt in roots if rt and len(rt) > 3)
        if not allowed or not os.path.isfile(cand):
            self._json({"ok": False, "error": "文件不在允许下载的白名单目录内或不存在。"}, 403)
            return
        from urllib.parse import quote
        fn = os.path.basename(cand)
        ext = os.path.splitext(fn)[1].lower()
        ctype = "application/json; charset=utf-8" if ext == ".json" else ("text/csv; charset=utf-8" if ext == ".csv" else ("text/markdown; charset=utf-8" if ext == ".md" else "application/octet-stream"))
        data = open(cand, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(fn))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _serve_media(self):
        # Serve local media files only inside whitelisted directories (deliverables dir / app data dir)
        qs = parse_qs(urlparse(self.path).query)
        raw_path = qs.get("path", [""])[0]
        if not raw_path:
            self.send_response(400); self.end_headers(); return
        cand = os.path.normpath(raw_path)
        roots = [
            os.path.normpath(store.get_config().get("deliverables_dir") or os.path.join(os.path.expanduser("~"), "Documents", "豆包协同产出")),
            os.path.normpath(store.get_data_dir()),
            os.path.normpath(os.path.join(os.path.expanduser("~"), "Documents", "豆包协同产出")),
        ]
        # Also allow any deliverable_dir recorded in bridge history (covers custom per-task output_dir)
        try:
            for row in db.list_tasks(limit=2000):
                dd = row.get("deliverable_dir")
                if dd:
                    roots.append(os.path.normpath(dd))
        except Exception:
            pass
        allowed = any(cand.startswith(rt + os.sep) for rt in roots)
        if not allowed or not os.path.isfile(cand):
            self.send_response(403); self.end_headers(); return
        ctype = mimetypes.guess_type(cand)[0] or "application/octet-stream"
        if cand.lower().endswith((".mp4", ".m4v")):
            ctype = "video/mp4"
        elif cand.lower().endswith(".webm"):
            ctype = "video/webm"
        size = os.path.getsize(cand)
        range_hdr = self.headers.get("Range")
        start, end = 0, size - 1
        status = 200
        if range_hdr and range_hdr.startswith("bytes="):
            try:
                parts = range_hdr[6:].split("-")
                if parts[0]:
                    start = int(parts[0])
                if parts[1]:
                    end = min(size - 1, int(parts[1]))
                if start <= end and start < size:
                    status = 206
                else:
                    start, end, status = 0, size - 1, 200
            except ValueError:
                start, end, status = 0, size - 1, 200
        length = max(0, end - start + 1)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "public, max-age=3600")
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        try:
            with open(cand, "rb") as f:
                f.seek(start)
                remain = length
                while remain > 0:
                    chunk = f.read(min(262144, remain))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remain -= len(chunk)
        except Exception:
            pass

    def _serve_media_proxy(self):
        """Proxy remote Doubao/ByteDance CDN images so signed/expiring URLs render reliably in UI (cached locally)."""
        import hashlib
        raw_url = (parse_qs(urlparse(self.path).query).get("url", [""])[0] or "").strip()
        if not raw_url.startswith("https://"):
            self.send_response(400); self.end_headers(); return
        try:
            host = (urlparse(raw_url).hostname or "").lower()
        except Exception:
            self.send_response(400); self.end_headers(); return
        allowed_suffixes = (".doubao.com", ".byteimg.com", ".ibyteimg.com", ".volces.com", ".bytecdn.cn", ".bytedance.net", ".byteoversea.com", ".snssdk.com", ".isnssdk.com")
        if not any(host == s.lstrip(".") or host.endswith(s) for s in allowed_suffixes):
            self.send_response(403); self.end_headers(); return
        cache_dir = os.path.join(store.get_data_dir(), "media_cache")
        os.makedirs(cache_dir, exist_ok=True)
        h = hashlib.md5(raw_url.encode("utf-8")).hexdigest()
        found_local = None
        for fn in os.listdir(cache_dir):
            if fn.startswith(h + "."):
                found_local = os.path.join(cache_dir, fn)
                break
        if found_local and os.path.isfile(found_local) and os.path.getsize(found_local) > 0:
            ctype = mimetypes.guess_type(found_local)[0] or "image/jpeg"
            data = open(found_local, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(data)
            return
        try:
            req = urllib.request.Request(raw_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0", "Referer": "https://www.doubao.com/"})
            with _NO_PROXY.open(req, timeout=25) as resp:
                data = resp.read(30 * 1024 * 1024)
            ext = ".jpg"
            low = raw_url.split("?")[0].lower()
            for e in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4"):
                if low.endswith(e):
                    ext = e
                    break
            save_p = os.path.join(cache_dir, h + ext)
            with open(save_p, "wb") as f:
                f.write(data)
            ctype = mimetypes.guess_type(save_p)[0] or "image/jpeg"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            self.send_response(502); self.end_headers()

    def do_POST(self):
        path = urlparse(self.path).path
        b = self._body()
        global LAST_PING
        try:
            if path == "/api/ping":
                LAST_PING = time.time()
                self._json({"ok": True})
                return
            if path == "/api/today":
                self._json(db.task_stats_today())
                return
            if path == "/api/query-history":
                self._json(handlers.history(**b))
                return
            if path == "/api/dispatch":
                self._json(handlers.dispatch(**b))
                return
            if path == "/api/wait":
                self._json(handlers.wait(**b))
                return
            if path == "/api/refetch-task":
                self._json(handlers.get_task(b.get("task_id") or b.get("id") or "", force_refresh=True))
                return
            if path == "/api/configure":
                self._json(handlers.configure(**b))
                return
            if path == "/api/action":
                act = b.get("action")
                if act == "pick_files":
                    self._json({"ok": True, "files": pick_files_dialog()})
                    return
                if act == "pick_dir":
                    self._json({"ok": True, "dir": pick_dir_dialog(b.get("initial") or "")})
                    return
                if act == "open_file":
                    p = b.get("path") or ""
                    if os.path.isfile(p):
                        os.startfile(p)
                        self._json({"ok": True})
                    else:
                        self._json({"ok": False, "error": "文件不存在或尚未下载：" + p})
                    return
                if act == "export_settings":
                    self._json(handlers.export_settings_pack(b.get("out_path")))
                    return
                if act == "import_settings":
                    self._json(handlers.import_settings_pack(path=b.get("path"), pack=b.get("pack")))
                    return
                if act == "clear_cooldown":
                    self._json(handlers.clear_cooldown())
                    return
                if act == "resume_continue":
                    tid = b.get("task_id") or ""
                    ins = b.get("instruction")
                    threading.Thread(target=lambda: handlers.resume_continue(task_id=tid, instruction=ins, wait_seconds=180), daemon=True).start()
                    self._json({"ok": True, "started": True, "message": "已在后台对原会话发送续写指令并监控拼接，完成后自动更新到历史记录与实时动态。"})
                    return
                extra = {k: v for k, v in b.items() if k not in ("action", "url", "task_id", "mode")}
                self._json(handlers.control(act, url=b.get("url"), task_id=b.get("task_id"), mode=b.get("mode"), **extra))
                return
            if path == "/api/session-cleanup":
                act = (b.get("action") or "").strip()
                if act == "delete" and b.get("confirm_user") is not True:
                    self._json({"ok": False, "needs_user_confirmation": True, "error": "删除云端会话必须由用户在弹窗中明确确认后才能执行。"})
                    return
                jid = str(time.time_ns())
                with _CLEANUP_LOCK:
                    _CLEANUP_JOBS[jid] = {"status": "running", "done": 0, "total": len(b.get("task_ids") or b.get("cids") or []), "current": ""}
                threading.Thread(target=_run_cleanup_job, args=(jid, act, b), daemon=True).start()
                self._json({"ok": True, "job_id": jid})
                return
            if path == "/api/shutdown":
                self._json({"ok": True})
                threading.Timer(0.4, lambda: os._exit(0)).start()
                return
            self._json({"ok": False, "error": "not found"}, 404)
        except Exception as e:
            self._json({"ok": False, "error": str(e)}, 500)



def _build_handoff_cards(limit=3):
    import re as _re
    rows = db.list_tasks(limit=40, status_filter="已完成")
    cards = []
    for r in rows:
        rt = (r.get("reply_text") or "").strip()
        if len(rt) < 20 or r.get("session_state") == "deleted":
            if len(rt) < 20:
                continue
        # Clean brief from body (strip markdown symbols, collapse whitespace)
        plain = _re.sub(r"[#>*`\-\[\]]+", " ", rt)
        plain = _re.sub(r"\s+", " ", plain).strip()
        brief = plain[:180] + ("…" if len(plain) > 180 else "")
        dd = r.get("deliverable_dir") or ""
        md_p = os.path.join(dd, "回复全文.md") if dd else ""
        if not os.path.isfile(md_p):
            md_p = ""
        files = r.get("local_files") or []
        other_files = [f for f in files if os.path.isfile(f) and not f.endswith(("结果摘要.md", "结果元数据.json"))][:4]
        cost_str = "免费" if r.get("cost_points") == 0 else (f"{r.get('cost_points')} 积分" if r.get("cost_points") is not None else "未标注")
        lines = [
            "【豆包协同已完成 · 回执交接卡】",
            f"任务：{r.get('title') or '未命名任务'}",
            f"模型：{r.get('model_used') or r.get('model_requested') or '默认'} ｜ 消耗：{cost_str}",
            f"结果要点：{brief}",
        ]
        if md_p:
            lines.append(f"完整正文文件：{md_p}")
        if other_files:
            lines.append("本地产物文件：" + "；".join(other_files))
        if dd:
            lines.append(f"产出目录：{dd}")
        lines.append("（如需全文请用本地脚本读取上述文件路径，无需重新派发。）")
        cards.append({
            "task_id": r["id"], "title": r.get("title") or "未命名任务",
            "model": r.get("model_used") or r.get("model_requested") or "默认",
            "cost_text": cost_str, "brief": brief,
            "markdown_file": md_p, "deliverable_dir": dd,
            "handoff_text": "\n".join(lines),
            "created_at": r.get("created_at"),
        })
        if len(cards) >= limit:
            break
    return {"ok": True, "cards": cards}


def _auto_monitor_loop():
    time.sleep(15)
    while True:
        try:
            unfinished = db.list_unfinished_tasks(hours=24, limit=10)
            if unfinished:
                ids = [r["id"] for r in unfinished]
                handlers.wait(task_ids=ids, wait_seconds=25)
        except Exception:
            pass
        time.sleep(8)


def _heartbeat_watchdog():
    time.sleep(35)
    while True:
        time.sleep(10)
        if time.time() - LAST_PING > 65:
            os._exit(0)


def _open_app_window(url):
    edge = web_engine.find_browser()
    if not edge:
        os.startfile(url)
        return
    # Use dedicated GUI-only profile so the app window runs in its own clean Edge process:
    # 1) initial <meta name="theme-color"> is honored at window birth (native title bar fuses with theme bg)
    # 2) never merged into a stale 10-hour-old Edge app process; closing window exits cleanly
    gui_prof = os.path.join(store.get_data_dir(), "gui-app-profile")
    os.makedirs(gui_prof, exist_ok=True)
    subprocess.Popen([
        edge, f"--app={url}", "--window-size=1280,880",
        f"--user-data-dir={gui_prof}",
        "--no-first-run", "--no-default-browser-check", "--disable-session-crashed-bubble",
    ])


def main():
    # Reuse existing local dashboard server if already running
    try:
        r = _NO_PROXY.open(f"http://127.0.0.1:{PORT}/api/login-status", timeout=2)
        if r.status == 200:
            _open_app_window(f"http://127.0.0.1:{PORT}/")
            os._exit(0)
    except Exception:
        pass

    server = None
    port = PORT
    for p in range(PORT, PORT + 10):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            server.daemon_threads = True
            port = p
            break
        except OSError:
            continue
    if server is None:
        os._exit(1)

    threading.Thread(target=_auto_monitor_loop, daemon=True).start()
    threading.Thread(target=_heartbeat_watchdog, daemon=True).start()
    threading.Timer(0.6, lambda: _open_app_window(f"http://127.0.0.1:{port}/")).start()
    try:
        server.serve_forever()
    except Exception:
        pass
