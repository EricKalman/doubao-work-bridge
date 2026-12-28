# -*- coding: utf-8 -*-
"""Business layer shared by CLI (--cli), MCP stdio (--mcp), and the web dashboard GUI."""

import concurrent.futures
import os
import time

import db
import deploy
import store
import web_engine
import local_tools
import guardrails


def status(check_credits=True):
    ls = web_engine.check_login_state() if check_credits else {"logged_in": True}
    cfg = store.get_config()
    cr = web_engine.get_credits() if (check_credits and ls.get("logged_in")) else None
    stats = db.task_stats_today()
    running = db.list_tasks(limit=20, status_filter="进行中")
    return {
        "ok": True,
        "version": store.APP_VERSION,
        "logged_in": ls.get("logged_in"),
        "login_note": "已使用持久登录状态，无需扫码。" if ls.get("logged_in") else "持久会话未登录，调用 control(action='login') 扫码一次即可长期免登。",
        "project_name": cfg.get("project_name"),
        "project_main_url": cfg.get("project_main_url"),
        "deliverables_dir": cfg.get("deliverables_dir"),
        "default_model": cfg.get("default_model") or "保持主对话当前模型",
        "project_bound": bool(cfg.get("project_name")),
        "credits": cr,
        "today": stats,
        "running_tasks": [{"task_id": r["id"], "title": r["title"], "status": r["status"]} for r in running],
        "config": store.mask_config(cfg),
        "effective_channel": "web",
        "channel_note": "当前任务实际均走「豆包网页后台 CDP 自动化」通道执行（preferred_channel 为历史兼容字段）。",
        "channel_fallback_note": ("配置中 preferred_channel=" + str(cfg.get("preferred_channel")) + "，已统一按网页 CDP 通道执行。") if cfg.get("preferred_channel") != "web" else "",
        "data_dir": store.get_data_dir(),
    }


def get_credits():
    return web_engine.get_credits()


def configure(**patch):
    allowed = set(store.DEFAULT_CONFIG.keys())
    clean = {k: v for k, v in patch.items() if k in allowed and v is not None}
    saved = store.save_config(clean)
    # Keep installed SKILL.md in sync with bound project / deliverables directory.
    try:
        if "project_name" in clean or "deliverables_dir" in clean:
            skill_path = os.path.join(deploy.wb_config_dir(), "skills", deploy.SERVER_NAME, "SKILL.md")
            if os.path.isfile(skill_path):
                from skill_template import build_skill_md
                exe_p = deploy.install_target_path()
                used = exe_p if os.path.isfile(exe_p) else ""
                with open(skill_path, "w", encoding="utf-8") as f:
                    f.write(build_skill_md(saved, exe_path=used))
    except Exception:
        pass
    return {"ok": True, "message": "配置已保存。", "config": store.mask_config(saved)}


def list_models(refresh=True):
    return web_engine.list_models(refresh=refresh)


def resolve_project(project_name=None):
    url = web_engine.resolve_project_main(project_name)
    return {"ok": True, "project_name": project_name or store.get_config().get("project_name"), "main_url": url, "found": bool(url)}

def list_projects():
    return web_engine.list_projects()


def _check_missing_fields(spec):
    missing = []
    if not (spec.get("context") or "").strip():
        missing.append("context（建议填写相关背景/约束，避免豆包重复摸索或被主对话旧历史干扰）")
    if not (spec.get("output_requirement") or "").strip():
        missing.append("output_requirement（建议明确交付格式与验收标准）")
    files = spec.get("files") or []
    return missing, files


TASK_KIND_PRESETS = {
    "retrieval": ["DeepSeek V4.1 Flash", "MiMo V2.6 Flash", "Kimi K3.2 Flash"],
    "script": ["DeepSeek V4.1 Flash", "GLM 5.4", "Kimi K3.2 Flash"],
    "draft": ["豆包 2.2 Turbo", "Qwen 3.8 Flash", "Kimi K3.2 Flash"],
    "review": ["Kimi K3.2 Flash", "Qwen 4 Max", "GLM 5.3 Flash"],
    "math_hard": ["Qwen 4 Max", "DeepSeek V4.1 Flash", "Kimi K3.2 Flash"],
    "vision": ["Kimi K3.2 Flash", "GLM 5.3 Flash", "Qwen 4 Max"],
    "doc_read": ["Kimi K3.2 Flash", "GLM 5.3 Flash"],
    "deep_plan": ["Qwen 4 Max", "Kimi K3.1 Pro", "Kimi K3.2 Flash"],
    "general": ["Kimi K3.2 Flash", "GLM 5.3 Flash", "DeepSeek V4.1 Flash"],
}


def _resolve_auto_models_for_specs(specs):
    """Resolve task_kind or model='auto:<task_kind>' to an available non-deprecated Doubao model."""
    pending = []
    for s in specs:
        m_raw = str(s.get("model") or "").strip()
        tk = str(s.get("task_kind") or "").strip().lower()
        if not tk and m_raw.lower().startswith("auto:"):
            tk = m_raw.split(":", 1)[1].strip().lower() or "general"
        if not tk and m_raw.lower() == "auto:general":
            tk = "general"
        if tk:
            pending.append((s, tk))
    if not pending:
        return

    live_titles = []
    live_tag_map = {}
    from_cache_only = True
    try:
        lm = web_engine.list_models(refresh=False)
        models = lm.get("models") or []
        if not models:
            from_cache_only = False
            lm = web_engine.list_models(refresh=True)
            models = lm.get("models") or []
        for it in models:
            t = (it.get("title") or "").strip()
            if t:
                live_titles.append(t)
                live_tag_map[t.lower()] = str(it.get("tag") or "")
    except Exception:
        live_titles = []

    def _is_forbidden(title):
        low = title.lower()
        tag = live_tag_map.get(low, "")
        if "即将下线" in tag:
            return True
        # Never auto-pick legacy overpriced V4 Pro or uncontrollable '自动'
        if low == "deepseek v4 pro" or low == "自动":
            return True
        return False

    live_low_map = {t.lower(): t for t in live_titles}

    # Local track-record ledger (zero model cost, pure SQLite stats on real past tasks)
    ledger_map = {}
    try:
        ledger_map = db.model_track_record()
    except Exception:
        ledger_map = {}

    for s, tk in pending:
        preset = TASK_KIND_PRESETS.get(tk)
        known_kind = preset is not None
        if not preset:
            preset = TASK_KIND_PRESETS["general"]
        preset = list(preset)
        # Demote models with poor local track record (>=3 real samples and >=40% timeout/preamble/failure rate) to bottom
        demoted_notes = []
        good_order, bad_order = [], []
        for cand in preset:
            # Match ledger keys case-insensitively
            lk = next((k for k in ledger_map if k.lower() == cand.lower()), None)
            info = ledger_map.get(lk) if lk else None
            if info and info.get("samples", 0) >= 3 and info.get("bad_rate", 0) >= 0.4:
                bad_order.append(cand)
                demoted_notes.append(f"{cand} 近 {info['samples']} 次本机任务有 {info['bad_count']} 次超时/前导句/失败（{int(info['bad_rate']*100)}%），自动降权至候选末位")
            else:
                good_order.append(cand)
        demoted_items = []
        if bad_order:
            preset = good_order + bad_order
            demoted_items = bad_order
        picked = None
        chosen_from_live = False
        for cand in preset:
            actual = live_low_map.get(cand.lower())
            if actual and not _is_forbidden(actual):
                picked = actual
                chosen_from_live = True
                break
        if not picked:
            # Fallback: first non-forbidden preset even if live list was unavailable
            for cand in preset:
                if not _is_forbidden(cand):
                    picked = cand
                    break
        if not picked:
            picked = "Kimi K3.2 Flash"
        reason = f"按 task_kind='{tk}' 自动选型：在候选顺序 {preset} 中跳过即将下线/旧代高价款，命中当前可用模型「{picked}」。"
        if not known_kind:
            reason = f"task_kind='{tk}' 非内置枚举，已按通用首选策略自动选型为「{picked}」。"
        if not live_titles:
            reason += "（实时模型列表暂不可用，已按预设优先级预选，实际以豆包选中为准。）"
        elif not chosen_from_live:
            reason += "（首选候选在实时列表中未匹配，采用兜底可用项。）"
        s["model"] = picked
        s["task_kind"] = tk
        s["_auto_pick"] = {
            "auto_picked_model": picked,
            "task_kind": tk,
            "pick_reason": reason,
            "auto_candidates": preset,
            "track_record_demoted": demoted_items if "demoted_items" in locals() else [],
        }
        if "demoted_notes" in locals() and demoted_notes:
            s["_auto_pick"]["pick_reason"] = s["_auto_pick"]["pick_reason"] + " 战绩账本微调：" + "；".join(demoted_notes) + "。"


def dispatch(
    tasks=None, question=None, context="", output_requirement="", model=None, files=None,
    target=None, parallel=None, project_name=None, new_session=False,     task_type="chat", output_dir=None,
    wait=False, wait_seconds=150, dry_run=False, verbose=False, skill=None, plugin=None, auto_skill=True,
    task_kind=None,
):
    """Submit one or multiple tasks to Doubao.

    dry_run=True validates and returns composed task specs WITHOUT sending anything to Doubao
    (used for verifying automatic field filling and UI previews).
    """
    cfg = store.get_config()
    if not tasks:
        if not question:
            return {"ok": False, "error": "必须提供 question 或 tasks 列表。"}
        tasks = [{
            "question": question, "context": context, "output_requirement": output_requirement,
            "model": model, "files": files, "title": question[:40], "target": target,
            "new_session": new_session, "task_type": task_type, "output_dir": output_dir,
            "skill": skill or plugin, "task_kind": task_kind,
        }]
    else:
        norm = []
        for t in tasks:
            if isinstance(t, str):
                t = {"question": t}
            t = dict(t)
            for k, v in [("context", context), ("output_requirement", output_requirement), ("model", model),
                         ("output_dir", output_dir), ("task_type", task_type), ("skill", skill or plugin), ("task_kind", task_kind)]:
                if v and not t.get(k):
                    t[k] = v
            norm.append(t)
        tasks = norm

    _resolve_auto_models_for_specs(tasks)

    # Auto skill recommendation (P17/P10): explicit skill wins; otherwise map task_type / clear HTML intent
    import re as _re
    auto_skill_note = ""
    for t in tasks:
        if not (t.get("skill") or t.get("plugin")) and auto_skill:
            tt = (t.get("task_type") or "chat").lower()
            q_all = (str(t.get("question") or "") + " " + str(t.get("output_requirement") or ""))
            want_html_gen = (tt == "html") or bool(_re.search(r"(生成|制作|编写|写一个|做一个|开发|做一份).{0,12}(html|单页网页|网页页面)", q_all, _re.I))
            if want_html_gen:
                t["skill"] = "HTML"
                if tt == "chat":
                    t["task_type"] = "html"
                auto_skill_note = "已根据任务意图自动匹配并挂载豆包内置技能「HTML」（单页 HTML 开发），并自动回收本地 HTML 文件。"

    is_parallel_batch = (parallel is True) or (parallel is None and len(tasks) > 1)
    default_target = target or ("project" if is_parallel_batch else (cfg.get("default_target") or "main"))

    # Validate & compute missing fields
    enriched_specs = []
    any_missing = False
    any_missing_files = []
    for item in tasks:
        spec = dict(item)
        spec["project_name"] = spec.get("project_name") if spec.get("project_name") is not None else (project_name if project_name is not None else (cfg.get("project_name") or ""))
        spec["target"] = spec.get("target") or default_target
        spec["output_dir"] = spec.get("output_dir") or output_dir or cfg.get("deliverables_dir")
        spec["task_type"] = spec.get("task_type") or "chat"
        spec["new_session"] = bool(spec.get("new_session", new_session))
        missing, files_list = _check_missing_fields(spec)
        if missing:
            any_missing = True
        miss_files = [f for f in files_list if not os.path.isfile(str(f))]
        if miss_files:
            any_missing_files.extend(miss_files)
        spec["_missing_fields"] = missing
        enriched_specs.append(spec)

    if dry_run:
        return {
            "ok": True, "dry_run": True, "sent_to_doubao": False,
            "target_mode": (f"{cfg.get('project_name')} 主对话" if cfg.get("project_name") else "豆包主对话/新对话") if default_target == "main" else f"并行子会话（项目：{cfg.get('project_name') or '默认空间'}）",
            "prepared_tasks": [
                {
                    "question": s.get("question"), "context": s.get("context"), "output_requirement": s.get("output_requirement"),
                    "files": s.get("files") or [], "model": s.get("model") or "(保持当前模型)",
                    "target": s.get("target"), "task_type": s.get("task_type"), "output_dir": s.get("output_dir") or "(默认产出目录)",
                    "skill": s.get("skill") or s.get("plugin") or "",
                    "task_kind": s.get("task_kind") or "",
                    "auto_picked_model": (s.get("_auto_pick") or {}).get("auto_picked_model"),
                    "pick_reason": (s.get("_auto_pick") or {}).get("pick_reason"),
                    "auto_candidates": (s.get("_auto_pick") or {}).get("auto_candidates"),
                    "missing_fields": s["_missing_fields"],
                } for s in enriched_specs
            ],
            "missing_files_on_disk": any_missing_files,
            "note": "这是 dry_run 预览，未向豆包发送任何消息。missing_fields 为空表示四项核心要素齐全。",
        }

    if any_missing_files:
        return {"ok": False, "error": "部分附件路径在本地不存在，请核对绝对路径后重试。", "missing_files_on_disk": any_missing_files}

    # Conservative-mode pre-gate (hourly cap / active cooldown) — fast local refusal before touching browser
    _g_ok, _g_err = guardrails.check_dispatch_gate(len(tasks))
    if not _g_ok:
        return {**_g_err, "task_ids": [], "next_step": "未发送（受账号保护限制拦截）。请勿调用 wait 或立刻重发，按提示处理后再试。"}

    remaining_before = None
    remaining_display_before = ""
    try:
        cr = web_engine.get_credits()
        if cr.get("ok"):
            remaining_before = cr.get("remaining")
            remaining_display_before = cr.get("remaining_display")
    except Exception:
        pass

    def _submit(item):
        try:
            return web_engine.submit_one(item, remaining_before=remaining_before)
        except Exception as e:
            return {"ok": False, "error": str(e), "question": item.get("question")}

    max_w = min(4, len(enriched_specs))
    if cfg.get("conservative_mode"):
        max_w = min(max_w, max(1, int(cfg.get("cons_max_parallel") or 2)))
    submitted = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, max_w)) as ex:
        for r in ex.map(_submit, enriched_specs):
            submitted.append(r)

    task_ids = [r["id"] for r in submitted if r.get("ok")]
    needs_login = any(r.get("needs_login") for r in submitted)
    if needs_login and not task_ids:
        return {
            "ok": False, "needs_login": True,
            "error": "网页持久会话未登录。请调用 doubao_control(action='login') 或打开软件点击登录按钮扫码一次（保存后长期免登）。",
            "submitted": submitted,
        }

    all_missing_hints = sorted({m for s in enriched_specs for m in s["_missing_fields"]})
    if not task_ids:
        errs = [str(s.get("error") or s.get("status") or "提交未成功") for s in submitted]
        err_summary = "；".join(errs[:4]) if errs else "所有任务均未成功提交到豆包"
        # Fast, honest failure return — NO fake 'sent' next_step, NO wasted wait loop.
        return {
            "ok": False, "task_ids": [], "submitted": submitted,
            "error": "全部任务提交失败，未发送： " + err_summary,
            "field_fill_check": {"all_fields_complete": not all_missing_hints, "missing_fields": all_missing_hints},
            "next_step": "提交失败，未发送，请勿调用 wait；请检查 error 字段。",
        }

    resp = {
        "ok": True, "all_submitted_ok": len(task_ids) == len(submitted),
        "task_ids": task_ids,
        "remaining_before": remaining_before,
        "remaining_before_display": remaining_display_before,
        "target_mode": (f"{cfg.get('project_name')} 主对话" if cfg.get("project_name") else "豆包主对话/新对话") if default_target == "main" else f"并行子会话（项目：{cfg.get('project_name') or '默认空间'}）",
        "field_fill_check": {
            "all_fields_complete": not all_missing_hints,
            "missing_fields": all_missing_hints,
            "hint": "下次派发前建议补全缺失字段，尤其 context 背景与 output_requirement 输出要求。" if all_missing_hints else "四项任务要素已完整填写。",
        },
        "skill_auto_note": auto_skill_note,
        "failed_submissions": [{"title": r.get("title"), "error": r.get("error")} for r in submitted if not r.get("ok")],
        "submitted": [
            dict({
                "task_id": r.get("id"), "ok": r.get("ok"), "status": r.get("status"),
                "title": r.get("title"), "session_url": r.get("session_url"),
                "model_requested": r.get("model_requested"), "model_used": r.get("model_used"),
                "model_set_note": r.get("model_set_note"), "error": r.get("error"),
            }, **(enriched_specs[i].get("_auto_pick") or {}))
            for i, r in enumerate(submitted) if i < len(enriched_specs)
        ],
    }
    auto_picks_map = {}
    for i, r in enumerate(submitted):
        ap = (enriched_specs[i].get("_auto_pick") if i < len(enriched_specs) else None)
        if ap and r.get("id"):
            auto_picks_map[r["id"]] = ap
    if len(submitted) == 1 and auto_picks_map:
        resp.update(next(iter(auto_picks_map.values())))
    resp["task_kind"] = enriched_specs[0].get("task_kind") if enriched_specs else (task_kind or "")

    if wait and task_ids:
        # Internal loop in bridge process: wait until ALL tasks settle (up to total budget, default 150s)
        # so WorkBuddy main model completes a whole collaboration in ONE tool call instead of polling repeatedly.
        raw_budget = float(wait_seconds or 150)
        budget = min(raw_budget, 240.0)
        deadline = time.time() + budget
        if raw_budget > budget:
            resp["budget_capped_note"] = "单次内部等待预算已封顶为 240 秒以避免工具层超时；若尚未全部完成，请继续调用 wait 传入相同 task_ids 续等。"
        round_n = 0
        while True:
            if time.time() >= deadline and round_n > 0:
                break
            round_n += 1
            remain = max(2.0, min(45.0, deadline - time.time()))
            w = web_engine.monitor_tasks(task_ids=task_ids, wait_seconds=remain, verbose=verbose)
            if w.get("all_settled") or time.time() >= deadline:
                break
        resp["wait_result"] = w
        resp["all_settled"] = w.get("all_settled")
        resp["completed_all"] = w.get("all_settled")
        resp["result_semantics"] = "results 内每项 ok/completed=true 表示已完成并拉回；submitted_ok=true 表示已提交豆包受理；status=timeout_running 表示本轮窗口内仍在豆包生成（非失败，继续 wait 取回即可，勿重派）。"
        # Lift compact tasks to top-level for one-call convenience
        resp["results"] = w.get("tasks") or []
        for item in resp["results"]:
            ap = auto_picks_map.get(item.get("task_id"))
            if ap:
                item.update(ap)
        resp["remaining_credits_display"] = w.get("remaining_display") or ""
    else:
        resp["result_semantics"] = "任务已提交受理（submitted_ok=true），结果项 ok/completed=true 才代表已完成。timeout_running 表示仍在生成中而非失败。"
        resp["next_step"] = "任务已提交豆包后台并行执行（不会弹出浏览器窗口抢焦点）。请调用 wait 传入 task_ids 监控取回（CLI 调用时把 Bash timeout 设为 (wait_seconds + 90) * 1000 毫秒），未完成时继续调用 wait，切勿重复派发。"
    return resp


def _resolve_latest_task_ids():
    """Find most recent batch of tasks (grouped within 12 minutes of latest task) when caller forgot task_ids."""
    rows = db.list_tasks(limit=40)
    if not rows:
        return [], "数据库中暂无任何协同任务。"
    newest_ts = max(float(r.get("created_at") or 0) for r in rows)
    batch = [r for r in rows if newest_ts - float(r.get("created_at") or 0) <= 12 * 60]
    # Prioritize tasks that are not settled yet; if all settled, still return the batch so results can be retrieved
    unfinished = [r for r in batch if not r.get("settled") and r.get("status") != "completed"]
    chosen = unfinished if unfinished else batch
    chosen.sort(key=lambda r: float(r.get("created_at") or 0))
    return [r["id"] for r in chosen], f"已通过 wait_latest 自动定位最近一批任务（共 {len(chosen)} 个，其中未完成 {len(unfinished)} 个）。"


def wait(task_ids=None, wait_seconds=150, timeout_seconds=None, settle_seconds=8, output_dir=None, verbose=False, wait_latest=False):
    resolved_note = ""
    if not task_ids and wait_latest:
        task_ids, resolved_note = _resolve_latest_task_ids()
    raw_budget = float(wait_seconds or timeout_seconds or 150)
    budget = min(raw_budget, 240.0)
    deadline = time.time() + budget
    round_n = 0
    w = {"ok": True, "all_settled": True, "tasks": [], "results": []}
    while True:
        if time.time() >= deadline and round_n > 0:
            break
        round_n += 1
        remain = max(2.0, min(45.0, deadline - time.time()))
        w = web_engine.monitor_tasks(task_ids=task_ids, wait_seconds=remain, settle_s=settle_seconds, output_dir=output_dir, verbose=verbose)
        if w.get("all_settled") or time.time() >= deadline:
            break
    if task_ids:
        w["task_ids"] = list(task_ids)
    if resolved_note:
        w["wait_latest_note"] = resolved_note
    if raw_budget > budget:
        w["budget_capped_note"] = f"单次 wait 预算已封顶为 240 秒（您请求 {raw_budget:.0f} 秒）以避免外层工具超时；未完成部分请继续调 wait 续等，切勿重派。"
    # Auto-resume once on suspected stall when user opted in
    try:
        cfg = store.get_config()
        if cfg.get("auto_resume_on_stall"):
            for item in (w.get("tasks") or w.get("results") or []):
                if item.get("stalled_suspected") and not item.get("stalled_auto_resumed") and item.get("status") != "completed":
                    tid = item.get("task_id")
                    # Mark in DB so we never auto-resume same task twice in a loop
                    rec_now = db.get_task(tid) or {}
                    if "已自动续写过一次" not in (rec_now.get("model_set_note") or ""):
                        db.update_task(tid, {"model_set_note": (rec_now.get("model_set_note") or "") + " | 已自动续写过一次"})
                        r_res = web_engine.resume_continue(tid, timeout_s=120, is_auto=True)
                        item["auto_resume_result"] = {k: r_res.get(k) for k in ("ok", "status", "total_merged_chars", "note", "error") if k in r_res}
                        if r_res.get("ok"):
                            item["reply_text"] = r_res.get("reply_text", item.get("reply_text"))
                            item["status"] = r_res.get("status", item.get("status"))
                            item["settled"] = bool(r_res.get("settled"))
                            item["completed"] = bool(r_res.get("settled"))
                            item["ok"] = bool(r_res.get("ok"))
    except Exception:
        pass
    # Recompute all_settled honestly after any auto-resume updates
    arr = w.get("tasks") or w.get("results") or []
    if arr:
        w["all_settled"] = all(bool(x.get("settled")) for x in arr)
        w["all_ok"] = w["all_settled"]
        w["ok"] = not any(x.get("status") == "failed" for x in arr)
        w["completed_count"] = sum(1 for x in arr if x.get("settled"))
    return w


def get_task(task_id, force_refresh=None, section=None, start_line=None, line_count=None, start_char=None, max_chars=None):
    """Read task detail. Defaults to fast local read so slicing never launches browser unnecessarily.

    force_refresh=True explicitly pulls from Doubao live first; omitted (None) only pulls live if local reply is empty.
    """
    rec = db.find_task_by_prefix(str(task_id or ""))
    if not rec:
        return {"ok": False, "error": f"未找到任务 {task_id}"}
    need_live = (force_refresh is True) or (not (rec.get("reply_text") or "").strip() and force_refresh is not False)
    if need_live:
        live = web_engine.fetch_task_now(rec["id"], force_refresh=True)
        rec = db.get_task(rec["id"]) or rec
        if not (rec.get("reply_text") or "").strip() and isinstance(live, dict) and live.get("reply_text"):
            rec["reply_text"] = live["reply_text"]

    full_txt = rec.get("reply_text") or ""
    if not full_txt and rec.get("deliverable_dir"):
        md_p = os.path.join(rec["deliverable_dir"], "回复全文.md")
        if os.path.isfile(md_p):
            raw_md = open(md_p, encoding="utf-8").read()
            parts = raw_md.split("\n---\n\n", 1)
            full_txt = parts[1] if len(parts) > 1 else raw_md

    has_slice_param = any(v is not None for v in (section, start_line, line_count, start_char, max_chars))
    sl = local_tools.partial_read_text(
        full_txt, section=section, start_line=start_line, line_count=line_count,
        start_char=start_char, max_chars=(max_chars if max_chars is not None else (12000 if has_slice_param else 12000)),
    )
    sl["task_id"] = rec["id"]
    sl["title"] = rec.get("title")
    sl["status"] = rec.get("status")
    sl["settled"] = bool(rec.get("settled"))
    sl["model_used"] = rec.get("model_used")
    sl["cost_points"] = rec.get("cost_points")
    sl["session_url"] = rec.get("session_url")
    sl["deliverable_dir"] = os.path.normpath(rec["deliverable_dir"]) if rec.get("deliverable_dir") else ""
    sl["local_files"] = rec.get("local_files") or []
    if rec.get("parent_id"):
        sl["parent_id"] = rec["parent_id"]
    # Keep reply_text alias for callers used to reading reply_text
    sl["reply_text"] = sl.get("text", "")
    if sl.get("ok") and has_slice_param and sl.get("mode") != "full":
        sl["slice_note"] = "已按请求返回局部片段（未把全文灌入上下文）；继续用 next_start_char / next_start_line 翻页或指定 section。"
    return sl


def history(task_id=None, keyword="", status_filter="", limit=50, today_only=False):
    if task_id:
        r = db.find_task_by_prefix(task_id)
        return {"ok": True, "task": web_engine.attach_media_for_record(r)} if r else {"ok": False, "error": f"未找到任务 {task_id}"}
    keyword = keyword or ""
    status_filter = status_filter or ""
    rows = db.list_tasks(limit=int(limit or 50), keyword=keyword, status_filter=status_filter, today_only=bool(today_only))
    summary_rows = []
    for r in rows:
        r = web_engine.attach_media_for_record(dict(r))
        r["reply_preview"] = (r.get("reply_text") or "")[:240]
        if r.get("deliverable_dir"):
            r["deliverable_dir"] = os.path.normpath(r["deliverable_dir"])
        if r.get("finished_at") and r.get("created_at"):
            r["total_duration_s"] = round(max(0.0, float(r["finished_at"]) - float(r["created_at"])), 1)
        else:
            r["total_duration_s"] = r.get("duration_s")
        summary_rows.append(r)
    summ = db.count_tasks_summary()
    return {
        "ok": True, "count": len(summary_rows), "tasks": summary_rows,
        "total_count": summ["total_count"], "today_count": summ["today_count"],
        "applied_filter": {"keyword": keyword, "status_filter": status_filter, "today_only": bool(today_only)},
    }


def list_skills(refresh=True):
    import skill_plugin
    return skill_plugin.list_skills(refresh=refresh)


def control(action, url=None, task_id=None, mode=None, **kw):
    if action == "deploy":
        return deploy.deploy(mode=mode or kw.get("mode") or "skill+mcp", install_mode=kw.get("install_mode") or "upgrade")
    if action == "doctor":
        return doctor_report()
    if action == "uninstall":
        return deploy.uninstall()
    if action == "list_projects":
        return web_engine.list_projects()
    if action == "list_skills":
        return list_skills(refresh=kw.get("refresh", True))
    if action in ("list_stale_sessions", "session_candidates"):
        import session_manager
        return session_manager.list_candidates(days=kw.get("days"), include_archived=kw.get("include_archived", True))
    if action in ("archive_sessions", "session_archive"):
        import session_manager
        return session_manager.perform_action("archive", task_ids=kw.get("task_ids"), cids=kw.get("cids"), days=kw.get("days"))
    if action in ("unarchive_sessions", "session_unarchive"):
        import session_manager
        return session_manager.perform_action("unarchive", task_ids=kw.get("task_ids"), cids=kw.get("cids"))
    if action in ("delete_sessions", "session_delete"):
        import session_manager
        return session_manager.perform_action(
            "delete", task_ids=kw.get("task_ids"), cids=kw.get("cids"), days=kw.get("days"),
            confirm_user=kw.get("confirm_user", False), force=kw.get("force", False),
        )
    # Explicit user-initiated actions ONLY here bring windows forward.
    if action == "login":
        return web_engine.open_login_window(visible=True)
    if action == "open_main_chat":
        main_url = (store.get_config().get("project_main_url") or (web_engine.resolve_project_main() if store.get_config().get("project_name") else "")) or web_engine.BASE_CHAT
        return web_engine.open_url_visible(main_url)
    if action == "open_session":
        target = url
        if not target and task_id:
            rec = db.get_task(task_id)
            target = rec.get("session_url") if rec else None
        if not target:
            return {"ok": False, "error": "需要 url 或有效 task_id"}
        return web_engine.open_url_visible(target)
    if action == "open_folder":
        path = url or store.get_config().get("deliverables_dir") or store.get_data_dir()
        os.makedirs(path, exist_ok=True)
        try:
            os.startfile(path)
        except Exception:
            pass
        return {"ok": True, "path": path}
    return {"ok": False, "error": f"未知 action：{action}"}


def doctor_report():
    """Cross-PC environment self-check: browser, CDP port, login, viewport override, paths & permissions."""
    import platform
    checks = {}
    browser = web_engine.find_browser()
    checks["browser_path"] = browser or "(未找到 Edge/Chrome)"
    try:
        ver = web_engine.browser_version()
        checks["cdp_connected"] = bool(ver)
        checks["browser_engine"] = (ver or {}).get("Browser", "")
        checks["cdp_port"] = web_engine.CDP_PORT
    except Exception:
        checks["cdp_connected"] = False
    try:
        ls = web_engine.check_login_state()
        checks["logged_in"] = ls.get("logged_in")
    except Exception:
        checks["logged_in"] = None
    cfg = store.get_config()
    dd = cfg.get("deliverables_dir") or ""
    try:
        os.makedirs(dd, exist_ok=True)
        probe = os.path.join(dd, ".dwb_write_test")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(probe)
        checks["deliverables_writable"] = True
    except Exception:
        checks["deliverables_writable"] = False
    checks["deliverables_dir"] = dd
    checks["data_dir"] = store.get_data_dir()
    checks["wb_config_dir"] = deploy.wb_config_dir()
    checks["project_name"] = cfg.get("project_name") or "(未绑定项目，使用普通主对话)"
    checks["os_version"] = platform.platform()
    checks["viewport_fix"] = "1440x900 @ DPI 1 (仅后台自动化标签固定，消除跨电脑分辨率与缩放差异)"
    checks["version"] = store.APP_VERSION
    checks["summary_ok"] = bool(browser and checks["deliverables_writable"])
    return {"ok": True, "doctor": checks}


def error_payload(e):
    return {"ok": False, "error": str(e)}


TASK_TEMPLATES = [
    {
        "id": "cross_review", "name": "方案交叉评审", "icon_hint": "review",
        "desc": "让豆包以第三方视角挑刺评审方案/规划，给出可落地的修改建议（自动选型 review，优先 K3.2 Flash）",
        "fields": {
            "question": "请作为严格的第三方评审专家，对我的方案做一次独立交叉评审：找出逻辑漏洞、不切实际假设、遗漏风险与可量化改进点，并给出修改后的推荐版本。",
            "context": "【在此粘贴你的方案/规划正文或要点】\n约束条件（时间、预算、基础水平等）：……",
            "output_requirement": "分三部分输出：1) 3~5 个最关键问题（按严重程度排序，说明为什么有问题）；2) 每条对应的修改建议；3) 一段不超过 200 字的修订版核心结论。直接给评审正文，不要开场白。",
            "task_kind": "review", "model": None, "task_type": "chat", "target": "project", "skill": "",
        },
    },
    {
        "id": "pdf_read", "name": "PDF / 多文档精读归纳", "icon_hint": "doc",
        "desc": "适合把本地 PDF/讲义原件放 files 交给豆包读，提炼框架、重点与疑难点（task_kind=doc_read）",
        "fields": {
            "question": "请精读随附的资料文件，提炼核心知识框架、重点结论、关键数据/公式，以及容易误解或前后矛盾之处，并标明出自哪个文件/章节。",
            "context": "我的阅读目的（如备考重点梳理、论文综述、报告提取）：……\n我已有的基础与已知结论：……",
            "output_requirement": "输出：1) 一页式结构化思维导图大纲（Markdown 缩进列表）；2) 10 个核心要点（带原文位置/页码引用）；3) 3~5 个需要重点核对或容易踩坑的疑点。",
            "task_kind": "doc_read", "model": None, "task_type": "chat", "target": "project", "skill": "",
        },
    },
    {
        "id": "html_parallel", "name": "单页 HTML 网页制作", "icon_hint": "html",
        "desc": "自动挂载豆包「HTML」技能并回收本地 output.html，可直接复制到工作区不烧主模型输出积分",
        "fields": {
            "question": "请设计并制作一个完整可直接运行的单文件 HTML 网页（内嵌全部 CSS 和 JS，不依赖外部构建工具）。主题与页面内容：……",
            "context": "目标受众与用途：……\n希望包含的模块（如首屏、数据展示、交互组件、详情卡片）：……\n视觉风格偏好（如极简、暗色科技感、国风水墨）：……",
            "output_requirement": "交付完整可独立打开的单文件 HTML（优先提供可下载的 .html 文件，同时给出完整代码块备用）；排版精致、交互可用、响应式适配电脑屏幕；画面中不要出现任何平台水印或署名。",
            "task_kind": None, "model": "Kimi K3.2 Flash", "task_type": "html", "target": "project", "skill": "HTML",
        },
    },
    {
        "id": "math_hard", "name": "硬核数理攻坚 / 验算", "icon_hint": "math",
        "desc": "把复杂推导、计算或证明交给数理强项模型攻坚，结果可由主模型复核（task_kind=math_hard）",
        "fields": {
            "question": "请完整求解并详细推导以下数理问题：……（粘贴题目、已知条件与待证结论）",
            "context": "适用范围/教材约定/单位制：……\n我已经尝试过的思路或卡住的步骤（如有）：……",
            "output_requirement": "给出严谨分步推导（关键定理/公式写明依据）、最终明确答案（ boxed 标注），最后单独列出 2 个最容易算错或漏讨论的条件边界自查。格式直接输出正文。",
            "task_kind": "math_hard", "model": None, "task_type": "chat", "target": "project", "skill": "",
        },
    },
    {
        "id": "fact_check", "name": "事实检索与交叉核对", "icon_hint": "check",
        "desc": "低成本检索摘录与核对清单（task_kind=retrieval，优先 0.01x V4.1 Flash）",
        "fields": {
            "question": "请针对以下问题做事实核查与资料检索摘录，列出有依据的结论和存疑项，不要编造来源：……",
            "context": "需要核实的原始说法/文本：……\n关注的口径与时间点（如统计年份、版本）：……",
            "output_requirement": "用一张表格输出：待核查说法 | 核查结论（属实/部分属实/有误/无法确认） | 依据或数据出处 | 置信度说明。最后列 3 条仍需人工确认的点。",
            "task_kind": "retrieval", "model": None, "task_type": "chat", "target": "project", "skill": "",
        },
    },
]


def list_task_templates():
    return {"ok": True, "templates": TASK_TEMPLATES}


def merge_outputs(task_ids=None, latest_n=None, mode="markdown", title="豆包协同汇总", out_dir=None, output_dir=None):
    return local_tools.merge_tasks(task_ids=task_ids, latest_n=latest_n, mode=mode, title=title or "豆包协同汇总", out_dir=out_dir or output_dir)


def resume_continue(task_id=None, parent_task_id=None, instruction=None, wait_seconds=180, timeout_s=None, settle_seconds=8, output_dir=None):
    tid = task_id or parent_task_id
    if not tid:
        return {"ok": False, "error": "必须提供 task_id（要续写的原任务 ID）。"}
    return web_engine.resume_continue(
        tid, instruction=instruction,
        timeout_s=float(timeout_s or wait_seconds or 180), settle_s=float(settle_seconds or 8),
        output_dir=output_dir,
    )


# Whitelist of portable settings that NEVER contain secrets / cookies / tokens
SETTINGS_PACK_WHITELIST = [
    "project_name", "project_main_url", "default_model", "default_target", "deliverables_dir",
    "cleanup_inactive_days", "ui_theme", "ui_particles", "ui_mode", "ui_scene_enabled",
    "conservative_mode", "cons_max_per_hour", "cons_max_parallel", "cons_min_interval_s",
    "auto_resume_on_stall", "stall_minutes", "web_work_mode", "web_timeout_seconds",
]


def export_settings_pack(out_path=None):
    cfg = store.get_config()
    pack = {
        "kind": "doubao-work-bridge-settings-pack",
        "app_version": store.APP_VERSION,
        "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "privacy_note": "仅包含界面偏好与协同设置白名单，不含 Cookie、登录令牌、API 密钥或历史聊天记录。",
        "settings": {k: cfg.get(k) for k in SETTINGS_PACK_WHITELIST if k in cfg},
    }
    import json as _json
    raw = _json.dumps(pack, ensure_ascii=False, indent=2)
    # Hard safety assertion: never leak secret/token fields
    for bad in ("app_secret", "access_token", "refresh_token", "cookie", "Cookie"):
        assert f'"{bad}"' not in raw
    if not out_path:
        base = cfg.get("deliverables_dir") or os.path.join(os.path.expanduser("~"), "Documents")
        os.makedirs(base, exist_ok=True)
        out_path = os.path.join(base, time.strftime("协同桥配置迁移包-%Y%m%d-%H%M.json", time.localtime()))
    out_dir_p = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir_p, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(raw)
    return {
        "ok": True, "file_path": out_path, "settings": pack["settings"],
        "summary": f"已导出配置迁移包（{len(pack['settings'])} 项设置，不含任何 Cookie/密钥）：{out_path}。拷到另一台电脑部署后点「导入迁移包」即可恢复习惯配置。",
    }


def import_settings_pack(path=None, pack=None, mapping_file=None):
    import json as _json
    data = pack if isinstance(pack, dict) else None
    if data is None and path:
        if not os.path.isfile(path):
            return {"ok": False, "error": f"迁移包文件不存在：{path}"}
        try:
            data = _json.load(open(path, encoding="utf-8-sig"))
        except Exception as e:
            return {"ok": False, "error": f"迁移包 JSON 解析失败：{e}"}
    if not isinstance(data, dict):
        return {"ok": False, "error": "请提供迁移包 JSON 文件路径或 settings 字典。"}
    src = data.get("settings") if isinstance(data.get("settings"), dict) else data
    clean = {k: v for k, v in src.items() if k in SETTINGS_PACK_WHITELIST and v is not None}
    if not clean:
        return {"ok": False, "error": "迁移包里没有可识别的白名单设置字段。"}

    warnings = []
    # Cross-PC deliverables directory drive mapping: if old drive (like F:) doesn't exist here, fallback safely
    dd = clean.get("deliverables_dir")
    if dd and isinstance(dd, str):
        drive = os.path.splitdrive(dd)[0]
        if drive and not os.path.exists(drive + chr(92)):
            fallback = store.DEFAULT_DELIVERABLES
            clean["deliverables_dir"] = fallback
            warnings.append(f"原迁移包产出盘符 {drive} 在本机不存在，已自动改为本机默认目录：{fallback}（可在设置页修改）。")
        else:
            try:
                os.makedirs(dd, exist_ok=True)
            except OSError:
                clean["deliverables_dir"] = store.DEFAULT_DELIVERABLES
                warnings.append(f"原产出目录无法创建（可能无权限），已自动改用默认目录：{clean['deliverables_dir']}。")

    saved = store.save_config(clean)
    # Refresh installed SKILL.md so project binding stays consistent
    try:
        skill_path = os.path.join(deploy.wb_config_dir(), "skills", deploy.SERVER_NAME, "SKILL.md")
        if os.path.isfile(skill_path):
            from skill_template import build_skill_md
            exe_p = deploy.install_target_path()
            used = exe_p if os.path.isfile(exe_p) else ""
            with open(skill_path, "w", encoding="utf-8") as f:
                f.write(build_skill_md(saved, exe_path=used))
    except Exception:
        pass
    return {"ok": True, "imported_count": len(clean), "config": store.mask_config(saved), "warnings": warnings, "message": f"已成功导入 {len(clean)} 项配置。" + ("；" + "；".join(warnings) if warnings else "")}


def model_track_record():
    rec = db.model_track_record()
    return {"ok": True, "count_models": len(rec), "models": rec, "note": "纯本地统计本机 history.db 历史表现（已忽略字数过短的冒烟测试），用于 task_kind 自动选型时把高失败/超时模型降权。"}


def clear_cooldown():
    return guardrails.clear_cooldown()


def value_board():
    """Pure local SQLite aggregation for the 'Collaboration Value Board' (no network/model calls)."""
    now = time.time()
    week_ago = now - 7 * 86400
    rows = db.list_tasks(limit=1000)
    week_rows = [r for r in rows if float(r.get("created_at") or 0) >= week_ago]
    wk_done = sum(1 for r in week_rows if r.get("status") == "completed" or r.get("settled"))
    low_kw = ("flash", "lite", "turbo")
    low_n = 0
    for r in week_rows:
        mdl = str(r.get("model_used") or r.get("model_requested") or "").lower()
        if r.get("cost_points") == 0 or any(k in mdl for k in low_kw):
            low_n += 1
    file_cnt = 0
    for r in rows:
        lf = r.get("local_files") or []
        for f in lf:
            try:
                if os.path.isfile(f):
                    file_cnt += 1
            except Exception:
                pass
    cost_sum = round(sum(float(r.get("cost_points") or 0) for r in rows if r.get("cost_points") is not None), 2)
    wk_rate = round(wk_done * 100 / len(week_rows), 1) if week_rows else None
    low_pct = round(low_n * 100 / len(week_rows), 1) if week_rows else None
    return {
        "ok": True, "week_tasks": len(week_rows), "week_done": wk_done, "week_rate": wk_rate,
        "low_cost_count": low_n, "low_cost_pct": low_pct, "local_files_count": file_cnt,
        "doubao_cost_total": cost_sum, "total_tasks": len(rows),
    }

