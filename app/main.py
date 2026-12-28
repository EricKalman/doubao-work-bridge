# -*- coding: utf-8 -*-
"""Bulletproof entry point for DoubaoWorkBridge.exe (safe under PyInstaller --windowed)."""

import json
import os
import sys
import threading
import traceback

if getattr(sys, "frozen", False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)


def _log_error(text):
    try:
        import store
        p = os.path.join(store.get_data_dir(), "error.log")
        with open(p, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception:
        pass


# Redirect sys.stderr/sys.excepthook so windowed builds never pop fatal error dialogs.
try:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
except Exception:
    sys.stderr = None


def _excepthook(t, v, tb):
    _log_error("".join(traceback.format_exception(t, v, tb)))


sys.excepthook = _excepthook
threading.excepthook = lambda args: _excepthook(args.exc_type, args.exc_value, args.exc_traceback)


def _write_json_and_exit(obj, exit_code=None):
    try:
        if isinstance(obj, dict) and obj.get("ok") is False:
            if not obj.get("error") or not isinstance(obj.get("error"), str):
                obj["error"] = obj.get("error") if isinstance(obj.get("error"), str) else "操作未成功（ok=false）：未提供详细错误文本，请检查参数或查看返回详情字段。"
        raw = (json.dumps(obj, ensure_ascii=False, indent=2, default=str) + "\n").encode("utf-8")
        view = memoryview(raw)
        while view:
            n = os.write(1, view)
            view = view[n:]
    except Exception as e:
        _log_error("stdout write failed: " + str(e))
    if exit_code is None:
        exit_code = 1 if (isinstance(obj, dict) and obj.get("ok") is False) else 0
    os._exit(int(exit_code))


def run_cli_command(payload):
    if not isinstance(payload, dict):
        return {"ok": False, "error": "CLI JSON 参数格式错误：顶层必须是 JSON 对象，形如 {\"action\": \"dispatch\", \"args\": {...}} 或直接平铺业务字段。"}
    action = payload.get("action") or payload.get("command") or "status"
    # Merge BOTH nested args and top-level flat business params (nested args take precedence). P1 compatibility.
    args = {}
    if isinstance(payload.get("args"), dict):
        args.update(payload.get("args"))
    for k, v in payload.items():
        if k not in ("action", "command", "args") and k not in args:
            args[k] = v

    import handlers
    if action in ("status", "bridge_status", "doubao_bridge_status"):
        return handlers.status(check_credits=args.get("check_credits", True))
    if action in ("credits", "doubao_credits"):
        return handlers.get_credits()
    if action in ("dispatch", "send", "send_task", "doubao_dispatch"):
        return handlers.dispatch(**args)
    if action in ("wait", "monitor", "doubao_wait"):
        return handlers.wait(**args)
    if action in ("history", "list_history", "doubao_history"):
        return handlers.history(**args)
    if action in ("get_task", "doubao_get_task"):
        return handlers.get_task(**args)
    if action in ("merge", "merge_outputs", "doubao_merge"):
        return handlers.merge_outputs(**args)
    if action in ("resume_continue", "continue_task"):
        return handlers.resume_continue(**args)
    if action in ("export_settings", "export_settings_pack"):
        return handlers.export_settings_pack(**args)
    if action in ("import_settings", "import_settings_pack"):
        return handlers.import_settings_pack(**args)
    if action in ("task_templates", "list_task_templates"):
        return handlers.list_task_templates()
    if action in ("model_ledger", "model_track_record"):
        return handlers.model_track_record()
    if action in ("clear_cooldown",):
        return handlers.clear_cooldown()
    if action in ("__tools_list",):
        import mcp_tools
        return {"ok": True, "tools": mcp_tools.TOOLS}
    if action in ("__mcp_call",) or payload.get("mcp_name"):
        import mcp_tools
        name = payload.get("mcp_name") or args.get("name")
        targs = args.get("args") if action == "__mcp_call" and "args" in args else args
        return {"ok": True, "mcp_result": mcp_tools.call_tool_local(name, targs or {})}
    if action in ("list_models", "models", "doubao_list_models"):
        return handlers.list_models(**args)
    if action in ("configure", "config", "doubao_configure"):
        return handlers.configure(**args)
    if action in ("resolve_project",):
        return handlers.resolve_project(**args)
    if action in ("control", "doubao_control"):
        return handlers.control(**args)
    return {"ok": False, "error": f"未知 action：{action}。"}


def _safe_run_cli(payload):
    try:
        return run_cli_command(payload)
    except Exception as e:
        _log_error(traceback.format_exc())
        return {"ok": False, "error": str(e), "detail": traceback.format_exc(limit=5)}


def _run_via_daemon_or_local(payload):
    """Route CLI through resident daemon when available; safe local fallback if never connected."""
    try:
        import time as _time
        import daemon_client
        action = (payload.get("action") or "status") if isinstance(payload, dict) else "status"
        # Estimate read timeout from wait budget (capped inside handlers at 240s)
        args = payload.get("args") if isinstance(payload.get("args"), dict) else {}
        wsec = min(float(args.get("wait_seconds") or payload.get("wait_seconds") or 60), 240.0)
        timeout_s = (wsec + 60.0) if action in ("dispatch", "send", "wait", "monitor", "doubao_dispatch", "doubao_wait") else 90.0
        res, connected, err = daemon_client.rpc(action, args=args, timeout_s=timeout_s, auto_start=True)
        if connected and isinstance(res, dict):
            # If inner mcp_result wrapper came back, unwrap safely
            if "mcp_result" in res and isinstance(res["mcp_result"], dict) and "content" in res["mcp_result"]:
                return {"ok": False, "error": "守护进程返回了包装结果（请直接传业务 action）"}
            res["via"] = "daemon"
            return res
        if connected and res is None:
            # Connected but timed out mid-flight -> NEVER re-run dispatch blindly
            if action in ("dispatch", "send", "send_task", "doubao_dispatch", "resume_continue"):
                return {"ok": False, "error": (err or "守护进程处理超时"), "hint": "为避免重复扣费未自动重发，请先用 history 或 wait(wait_latest=true) 核实任务状态。", "via": "daemon_timeout_no_retry"}
            # Read-only queries are safe to run locally once
        # Not connected (or safe read-only) -> direct local execution
        out = _safe_run_cli(payload)
        if isinstance(out, dict):
            out["via"] = "local"
            if err and isinstance(payload, dict) and not payload.get("_quiet"):
                out["daemon_note"] = "本次直接本地执行（原因：" + str(err)[:120] + "）"
        return out
    except Exception:
        return _safe_run_cli(payload)


def main():
    try:
        args = sys.argv[1:]
        if "--deploy" in args or "--uninstall" in args:
            import deploy as deploy_mod
            if "--deploy" in args:
                mode = "skill_only" if "--skill-only" in args else "skill+mcp"
                install_mode = "clean" if "--clean" in args else ("full_reset" if "--fresh" in args else "upgrade")
                try:
                    res = deploy_mod.deploy(mode=mode, install_mode=install_mode)
                except Exception as e:
                    res = {"ok": False, "error": str(e)}
                title = "豆包工作协同桥 - 部署完成" if res.get("ok") else "豆包工作协同桥 - 部署失败"
                if os.name == "nt":
                    import ctypes
                    ctypes.windll.user32.MessageBoxW(0, res.get("message") or res.get("error") or "", title, 0x40 if res.get("ok") else 0x10)
            else:
                res = deploy_mod.uninstall()
                if os.name == "nt":
                    import ctypes
                    ctypes.windll.user32.MessageBoxW(0, res.get("note", "已卸载"), "豆包工作协同桥 - 卸载完成", 0x40)
            try:
                import store as st
                st.write_json("last-deploy-result.json", res)
            except Exception:
                pass
            _write_json_and_exit(res)
        if "--daemon" in args or "--serve" in args:
            try:
                import daemon as daemon_mod
                daemon_mod.run_daemon()
            except Exception:
                _log_error(traceback.format_exc())
            os._exit(0)
        if "--selftest" in args:
            import websocket  # noqa
            import store
            _write_json_and_exit({"ok": True, "name": "doubao-work-bridge", "version": store.APP_VERSION, "frozen": bool(getattr(sys, "frozen", False)), "data_dir": store.get_data_dir()})

        if "--mcp" in args or "--stdio" in args:
            try:
                import mcp_server
                mcp_server.run_mcp()
            except Exception:
                _log_error(traceback.format_exc())
            os._exit(0)

        if "--cli-file" in args:
            i = args.index("--cli-file")
            if i + 1 >= len(args):
                _write_json_and_exit({"ok": False, "error": "--cli-file 需要文件路径"})
            import time as _t
            _t0 = _t.time()
            with open(args[i + 1], "r", encoding="utf-8-sig") as f:
                payload = json.load(f)
            _res = _run_via_daemon_or_local(payload)
            if isinstance(_res, dict):
                _res["cli_elapsed_s"] = round(_t.time() - _t0, 2)
            _write_json_and_exit(_res)

        if "--cli" in args:
            i = args.index("--cli")
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                payload = json.loads(args[i + 1])
            else:
                chunks = []
                while True:
                    b = os.read(0, 65536)
                    if not b:
                        break
                    chunks.append(b)
                payload = json.loads(b"".join(chunks).decode("utf-8"))
            import time as _t
            _t0 = _t.time()
            _res = _run_via_daemon_or_local(payload)
            if isinstance(_res, dict):
                _res["cli_elapsed_s"] = round(_t.time() - _t0, 2)
            _write_json_and_exit(_res)

        import gui_web
        gui_web.main()
    except Exception:
        _log_error(traceback.format_exc())
        os._exit(1)


if __name__ == "__main__":
    main()
