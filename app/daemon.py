# -*- coding: utf-8 -*-
"""Resident local bridge daemon (127.0.0.1 only).

Runs MCP tool calls and CLI actions inside a warm process so:
- repeated requests skip Python cold-start and heavy module imports;
- `--mcp` thin shell can stay alive across bridge EXE upgrades (daemon hot-restarts per version).
Low footprint by design:
- bounded concurrent RPC threads (default 8);
- zero background polling loops (idle CPU ~0%);
- auto-exits after 30 min of complete inactivity when no tasks are running.
"""

import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import store
import daemon_client

START_TIME = time.time()
LAST_ACTIVITY = time.time()
ACTIVE_COUNT = 0
LOCK = threading.Lock()
MAX_CONCURRENT = int(os.environ.get("DOUBAO_DAEMON_MAX_WORKERS") or 8)
SEM = threading.BoundedSemaphore(MAX_CONCURRENT)
IDLE_EXIT_S = int(os.environ.get("DOUBAO_DAEMON_IDLE_S") or 1800)  # 30 minutes default

# Allow test overrides of token/port via env
_PORT_ENV = os.environ.get("DOUBAO_DAEMON_PORT")


def _idle_watchdog(server):
    global LAST_ACTIVITY
    while True:
        time.sleep(20)
        with LOCK:
            idle_s = time.time() - LAST_ACTIVITY
            active = ACTIVE_COUNT
        if idle_s < IDLE_EXIT_S or active > 0:
            continue
        # Also avoid exiting while any bridge tasks are still running in Doubao
        try:
            import db
            unfinished = db.list_unfinished_tasks(hours=2, limit=1)
            if unfinished:
                LAST_ACTIVITY = time.time()  # extend life while work is pending
                continue
        except Exception:
            pass
        try:
            threading.Timer(0.3, lambda: os._exit(0)).start()
        except Exception:
            os._exit(0)
        break


class DaemonHandler(BaseHTTPRequestHandler):
    server_version = "DoubaoBridgeDaemon/3.3"

    def log_message(self, *args):
        pass

    def _token(self):
        return self.headers.get("X-Bridge-Token", "")

    def _authorized(self, body_token=None):
        expected = daemon_client.get_or_create_token()
        tok = self._token() or (body_token or "")
        if tok != expected:
            return False
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        if host and host not in ("127.0.0.1", "localhost"):
            return False
        origin = self.headers.get("Origin")
        if origin and not (origin.startswith("http://127.0.0.1") or origin.startswith("http://localhost")):
            return False
        return True

    def _send(self, code, obj):
        try:
            raw = json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
        except Exception:
            pass

    def do_GET(self):
        if self.path.split("?")[0] != "/health":
            self._send(404, {"ok": False, "error": "not found"})
            return
        if not self._authorized():
            self._send(403, {"ok": False, "error": "forbidden"})
            return
        with LOCK:
            idle_s = round(time.time() - LAST_ACTIVITY, 1)
            active = ACTIVE_COUNT
        self._send(200, {"ok": True, "version": store.APP_VERSION, "pid": os.getpid(), "port": self.server.server_address[1], "active_calls": active, "idle_for_s": idle_s, "uptime_s": round(time.time() - START_TIME, 1)})

    def do_POST(self):
        global LAST_ACTIVITY, ACTIVE_COUNT
        path = self.path.split("?")[0]
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 32 * 1024 * 1024:
                self._send(413, {"ok": False, "error": "payload too large"})
                return
            raw = self.rfile.read(length) if length else b"{}"
            b = json.loads(raw.decode("utf-8"))
            if not isinstance(b, dict):
                self._send(400, {"ok": False, "error": "JSON body must be object"})
                return
            if not self._authorized(b.get("token")):
                self._send(403, {"ok": False, "error": "forbidden"})
                return

            if path == "/admin/shutdown":
                self._send(200, {"ok": True, "message": "daemon shutting down"})
                threading.Timer(0.25, lambda: os._exit(0)).start()
                return

            if path != "/rpc":
                self._send(404, {"ok": False, "error": "not found"})
                return

            with LOCK:
                LAST_ACTIVITY = time.time()

            # Bound concurrent execution so machine never gets flooded
            acquired = SEM.acquire(timeout=30.0)
            if not acquired:
                self._send(503, {"ok": False, "error": "守护进程繁忙（并发已满），请稍后重试。"})
                return
            try:
                with LOCK:
                    ACTIVE_COUNT += 1
                    LAST_ACTIVITY = time.time()
                res = self._dispatch(b)
            except Exception as e:
                res = {"ok": False, "error": f"守护进程执行异常: {e}"}
            finally:
                with LOCK:
                    ACTIVE_COUNT = max(0, ACTIVE_COUNT - 1)
                    LAST_ACTIVITY = time.time()
                SEM.release()
            self._send(200, res if isinstance(res, dict) else {"ok": True, "result": res})
        except Exception as e:
            self._send(500, {"ok": False, "error": str(e)})

    def _dispatch(self, b):
        mcp_name = b.get("mcp_name")
        action = b.get("action") or ""
        args = b.get("args") or {}

        # Warm-up common modules once per daemon process
        import handlers
        import mcp_tools

        if action == "__tools_list":
            return {"ok": True, "tools": mcp_tools.TOOLS, "version": store.APP_VERSION}
        if action == "__mcp_call" or mcp_name:
            # Return wrapped tool result for MCP, or inner dict for direct RPC
            wrapped = mcp_tools.call_tool_local(mcp_name or action, args)
            if action == "__mcp_unwrap" or b.get("unwrap"):
                return {"ok": True, "mcp_result": wrapped}
            return {"ok": True, "mcp_result": wrapped}
        # Direct CLI action routing via main.run_cli_command (import lazily so module load is clean)
        import main as main_mod
        return main_mod.run_cli_command({"action": action, "args": args})


def run_daemon():
    expected_ver = store.APP_VERSION
    # Single-instance: if same version daemon already healthy, exit immediately
    st = daemon_client.read_state()
    tok = daemon_client.get_or_create_token()
    existing = daemon_client.health(token=tok, timeout=1.0)
    if existing and existing.get("version") == expected_ver and not os.environ.get("DOUBAO_DAEMON_PORT"):
        return 0
    if existing and existing.get("version") != expected_ver:
        daemon_client.stop_daemon(timeout_s=4)

    server = None
    port = 0
    if _PORT_ENV:
        candidates = [int(_PORT_ENV)]
    else:
        pref = st.get("port") or 18420
        candidates = [pref] + [p for p in range(18420, 18436) if p != pref]

    for p in candidates:
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), DaemonHandler)
            server.daemon_threads = True
            port = p
            break
        except OSError:
            continue
    if server is None:
        return 1

    st["port"] = port
    st["pid"] = os.getpid()
    st["version"] = expected_ver
    st["token"] = tok
    st["started_at"] = time.time()
    daemon_client.write_state(st)

    threading.Thread(target=_idle_watchdog, args=(server,), daemon=True).start()
    # Preload heavy modules once in background so first real dispatch is fast
    def _prewarm():
        try:
            import web_engine  # noqa
            import handlers  # noqa
            import local_tools  # noqa
        except Exception:
            pass
    threading.Timer(0.8, _prewarm).start()

    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    except Exception:
        pass
    os._exit(0)


if __name__ == "__main__":
    run_daemon()
