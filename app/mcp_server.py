# -*- coding: utf-8 -*-
"""Thin MCP stdio shell.

Startup loads ONLY stdlib + store + mcp_tools + daemon_client (no web_engine / handlers).
- initialize / ping / notifications answered in-process instantly (never blocks on daemon).
- tools/list and tools/call run in a bounded worker pool so a long wait never blocks ping or other calls.
- Calls go to the resident local daemon (hot-upgradable without restarting WorkBuddy).
- If daemon is unreachable before sending, falls back to direct in-process execution for MCP safety.
- Never re-executes non-idempotent calls after a mid-flight timeout (avoids duplicate Doubao submissions).
"""

import concurrent.futures
import json
import os
import threading

import store
import mcp_tools
import daemon_client

TOOLS = mcp_tools.TOOLS


def _wrap_result(obj, is_error=False):
    return mcp_tools.wrap_mcp_result(obj, is_error)


def call_tool(name, args):
    args = dict(args or {})
    # Choose safe RPC read timeout bounded within WorkBuddy mcp.json 360s timeout
    if name == "doubao_dispatch":
        budget = min(float(args.get("wait_seconds") or 150), 240.0) if args.get("wait") else 40.0
        timeout_s = budget + 50.0
    elif name == "doubao_wait":
        budget = min(float(args.get("wait_seconds") or 150), 240.0)
        timeout_s = budget + 45.0
    elif name in ("doubao_list_models", "doubao_credits", "doubao_bridge_status", "doubao_control", "doubao_get_task"):
        timeout_s = 90.0
    else:
        timeout_s = 60.0

    res, connected, err = daemon_client.rpc("__mcp_call", args=args, mcp_name=name, timeout_s=timeout_s, auto_start=True)
    if isinstance(res, dict) and "mcp_result" in res:
        return res["mcp_result"]
    if not connected:
        # Daemon could not be reached before sending -> safe direct fallback inside this MCP process
        return mcp_tools.call_tool_local(name, args)
    # Mid-flight timeout/error: DO NOT blindly re-execute (prevent duplicate dispatch)
    out = {
        "ok": False,
        "error": err or "后台守护进程响应中断（已连接，为避免重复提交未自动重试）。",
        "hint": "若可能已派发，请先用 doubao_history(today_only=true) 或 doubao_wait(wait_latest=true) 查询确认，切勿直接重发。",
    }
    return _wrap_result(out, True)


def run_mcp():
    write_lock = threading.Lock()
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=6, thread_name_prefix="dwb-mcp")

    def send_obj(obj):
        raw = (json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        with write_lock:
            view = memoryview(raw)
            while len(view) > 0:
                try:
                    n = os.write(1, view)
                    view = view[n:]
                except OSError:
                    os._exit(0)

    def handle_tools_list(mid):
        try:
            res, connected, _ = daemon_client.rpc("__tools_list", args={}, timeout_s=10.0, auto_start=True)
            tools = res.get("tools") if (connected and isinstance(res, dict)) else None
            send_obj({"jsonrpc": "2.0", "id": mid, "result": {"tools": tools or TOOLS}})
        except Exception:
            send_obj({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})

    def handle_tools_call(mid, params):
        try:
            res = call_tool(params.get("name", ""), params.get("arguments") or {})
            send_obj({"jsonrpc": "2.0", "id": mid, "result": res})
        except Exception as e:
            send_obj({"jsonrpc": "2.0", "id": mid, "result": _wrap_result({"ok": False, "error": str(e)}, True)})

    def handle(msg):
        if not isinstance(msg, dict):
            return
        mid = msg.get("id")
        method = msg.get("method")
        params = msg.get("params") or {}
        is_notif = mid is None
        try:
            if method == "initialize":
                send_obj({
                    "jsonrpc": "2.0", "id": mid,
                    "result": {
                        "protocolVersion": params.get("protocolVersion") or "2024-11-05",
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": {"name": "doubao-work-bridge", "version": store.APP_VERSION},
                    },
                })
            elif method in ("notifications/initialized", "notifications/cancelled"):
                return
            elif method == "ping":
                if not is_notif:
                    send_obj({"jsonrpc": "2.0", "id": mid, "result": {}})
            elif method == "tools/list":
                if is_notif:
                    return
                executor.submit(handle_tools_list, mid)
            elif method == "tools/call":
                if is_notif:
                    return
                executor.submit(handle_tools_call, mid, dict(params))
            elif not is_notif:
                send_obj({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}})
        except Exception as e:
            if not is_notif:
                try:
                    send_obj({"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": str(e)}})
                except Exception:
                    pass

    buf = b""
    while True:
        try:
            chunk = os.read(0, 65536)
        except OSError:
            break
        if not chunk:
            break
        buf += chunk
        while buf:
            if buf.startswith(b"Content-Length:"):
                idx = buf.find(b"\r\n\r\n")
                sep = 4
                if idx == -1:
                    idx = buf.find(b"\n\n")
                    sep = 2
                if idx == -1:
                    break
                header = buf[:idx].decode("ascii", "ignore")
                length = 0
                for line in header.replace("\r\n", "\n").split("\n"):
                    if line.lower().startswith("content-length:"):
                        try:
                            length = int(line.split(":", 1)[1].strip())
                        except ValueError:
                            pass
                start = idx + sep
                if len(buf) - start < length:
                    break
                body = buf[start:start + length]
                buf = buf[start + length:]
                try:
                    handle(json.loads(body.decode("utf-8")))
                except Exception:
                    pass
                continue
            nl = buf.find(b"\n")
            if nl == -1:
                break
            line = buf[:nl].strip()
            buf = buf[nl + 1:]
            if line:
                try:
                    handle(json.loads(line.decode("utf-8")))
                except Exception:
                    pass
    os._exit(0)
