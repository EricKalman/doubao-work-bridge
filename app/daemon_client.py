# -*- coding: utf-8 -*-
"""Client helpers for the local bridge daemon (127.0.0.1 only, token-authenticated).

Never raises out of public functions: returns structured tuples so callers can safely fall back
to in-process execution when daemon is unreachable.
"""

import json
import os
import secrets
import socket
import subprocess
import time
import urllib.error
import urllib.request

import store

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_BREAKAWAY_FROM_JOB = 0x01000000


def _state_file():
    return os.path.join(store.get_data_dir(), "daemon-state.json")


def read_state():
    try:
        with open(_state_file(), "r", encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict):
                return d
    except Exception:
        pass
    return {}


def write_state(d):
    try:
        tmp = _state_file() + f".tmp{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, _state_file())
    except Exception:
        pass


def get_or_create_token():
    st = read_state()
    tok = st.get("token") or ""
    if len(tok) < 24:
        tok = secrets.token_hex(24)
        st["token"] = tok
        write_state(st)
    return tok


def health(port=None, token=None, timeout=0.8):
    st = read_state()
    p = int(port or st.get("port") or 0)
    if not p:
        return None
    tok = token or st.get("token") or get_or_create_token()
    req = urllib.request.Request(
        f"http://127.0.0.1:{p}/health",
        headers={"X-Bridge-Token": tok, "Host": f"127.0.0.1:{p}"},
    )
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
            if isinstance(data, dict) and data.get("ok"):
                data["_port"] = p
                return data
    except Exception:
        return None
    return None


def _port_free(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _clean_daemon_env():
    """Strip PyInstaller onefile internal env vars so a spawned EXE never attaches to caller's bootloader."""
    env = os.environ.copy()
    for k in list(env.keys()):
        if k.startswith("_PYI") or k.startswith("_MEI") or k in ("LD_LIBRARY_PATH", "TCL_LIBRARY", "TK_LIBRARY"):
            env.pop(k, None)
    # Prevent child from popping random pipes or attaching to parent console
    return env


def _spawn_daemon_process():
    """Start detached daemon process outside caller's Job Object (prevents PyInstaller parent from waiting on daemon)."""
    import sys
    cmd = ([sys.executable, "--daemon"] if getattr(sys, "frozen", False)
           else [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "daemon.py")])
    base_flags = CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW
    # Try BREAKAWAY_FROM_JOB first (critical for PyInstaller onefile job-object cleanup); fall back gracefully
    flag_sets = [base_flags | CREATE_BREAKAWAY_FROM_JOB | DETACHED_PROCESS, base_flags | DETACHED_PROCESS]
    for flags in flag_sets:
        try:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0
            kwargs = {
                "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
                "close_fds": True, "creationflags": flags, "startupinfo": si, "env": _clean_daemon_env(),
            }
            if os.name != "nt":
                kwargs.pop("creationflags", None)
                kwargs.pop("startupinfo", None)
                kwargs["start_new_session"] = True
            subprocess.Popen(cmd, **kwargs)
            return True
        except Exception:
            continue
    return False


def ensure_daemon(auto_start=True, wait_s=6.0, force_restart=False):
    """Ensure a daemon matching local store.APP_VERSION is running. Returns state dict or {}."""
    expected_ver = store.APP_VERSION
    st = read_state()
    tok = get_or_create_token()

    if not force_restart:
        h = health(timeout=0.8)
        if h and h.get("version") == expected_ver and h.get("port") == st.get("port"):
            return {"port": h["port"], "token": tok, "version": h["version"], "pid": h.get("pid")}
        # Healthy daemon but old version -> ask it to exit cleanly so new code takes over
        if h and h.get("version") != expected_ver:
            stop_daemon(timeout_s=5)

    if not auto_start:
        return {}

    # Choose a free port (persisted preferred port first)
    preferred = st.get("port") or 18420
    chosen_port = None
    candidates = [preferred] + [p for p in range(18420, 18436) if p != preferred]
    for p in candidates:
        if _port_free(p):
            chosen_port = p
            break
    if chosen_port is None:
        return {}

    st["token"] = tok
    st["port"] = chosen_port
    write_state(st)

    if not _spawn_daemon_process():
        return {}

    deadline = time.time() + max(1.0, wait_s)
    while time.time() < deadline:
        time.sleep(0.25)
        h = health(port=chosen_port, token=tok, timeout=0.6)
        if h and h.get("version") == expected_ver:
            st2 = read_state()
            st2["port"] = chosen_port
            st2["pid"] = h.get("pid")
            write_state(st2)
            return {"port": chosen_port, "token": tok, "version": h["version"], "pid": h.get("pid")}
    return {}


def stop_daemon(timeout_s=5):
    st = read_state()
    p = st.get("port")
    tok = st.get("token") or ""
    if p and tok:
        try:
            body = json.dumps({"token": tok}).encode("utf-8")
            req = urllib.request.Request(
                f"http://127.0.0.1:{p}/admin/shutdown", data=body, method="POST",
                headers={"Content-Type": "application/json", "X-Bridge-Token": tok, "Host": f"127.0.0.1:{p}"},
            )
            _OPENER.open(req, timeout=1.5).read()
        except Exception:
            pass
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            if not health(port=p, token=tok, timeout=0.4):
                return True
            time.sleep(0.25)
    return False


def rpc(action, args=None, mcp_name=None, timeout_s=60.0, auto_start=True):
    """Send an RPC to daemon. Returns (result_dict_or_None, connected_bool, error_str).

    - connected=False means we never established a healthy channel (safe for caller to run locally).
    - connected=True with result_dict=None means request failed mid-flight (caller must NOT blindly
      re-run non-idempotent actions like dispatch to avoid duplicate submissions!).
    """
    st = ensure_daemon(auto_start=auto_start, wait_s=5.0)
    if not st:
        return None, False, "守护进程未运行"
    tok = st["token"]
    port = st["port"]
    payload = {"action": action, "args": args or {}, "mcp_name": mcp_name}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/rpc", data=body, method="POST",
        headers={"Content-Type": "application/json", "X-Bridge-Token": tok, "Host": f"127.0.0.1:{port}"},
    )
    try:
        with _OPENER.open(req, timeout=max(5.0, float(timeout_s))) as r:
            data = json.loads(r.read().decode("utf-8"))
            if isinstance(data, dict):
                data.setdefault("_via_daemon", True)
                return data, True, ""
            return {"ok": False, "error": "守护进程返回非对象 JSON"}, True, "守护进程返回格式异常"
    except urllib.error.HTTPError as e:
        try:
            data = json.loads(e.read().decode("utf-8"))
            if isinstance(data, dict):
                return data, True, ""
        except Exception:
            pass
        return {"ok": False, "error": f"守护进程 HTTP 错误 {e.code}"}, True, f"HTTP {e.code}"
    except (ConnectionRefusedError, ConnectionResetError) as e:
        return None, False, f"守护进程连接被拒绝/重置: {e}"
    except urllib.error.URLError as e:
        reason = getattr(e, "reason", None)
        if isinstance(reason, (ConnectionRefusedError, ConnectionResetError, socket.gaierror)):
            return None, False, f"守护进程连接失败: {reason}"
        return None, True, f"守护进程请求中断/超时（已连接，为防止重复操作未重发）: {e}"
    except Exception as e:
        # TimeoutError / socket.timeout during read = already connected
        return None, True, f"守护进程请求超时或中断（已连接，为防止重复操作未重发）: {e}"
