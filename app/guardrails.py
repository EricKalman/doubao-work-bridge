# -*- coding: utf-8 -*-
"""Account safety guardrails (conservative mode + shared risk-control cooldown).

All checks are fast local file/config reads (microseconds). State is shared across all processes
(daemon, CLI, GUI, MCP) via a JSON file protected by a Windows named mutex.
"""

import json
import os
import time
from contextlib import contextmanager

import store

_GUARD_FILE = "guard-state.json"


@contextmanager
def _mutex(timeout_ms=8000):
    handle = None
    if os.name == "nt":
        try:
            import ctypes
            handle = ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\DoubaoWorkBridgeGuardLockV33")
            if handle:
                ctypes.windll.kernel32.WaitForSingleObject(handle, timeout_ms)
        except Exception:
            handle = None
    try:
        yield
    finally:
        if handle and os.name == "nt":
            try:
                import ctypes
                ctypes.windll.kernel32.ReleaseMutex(handle)
                ctypes.windll.kernel32.CloseHandle(handle)
            except Exception:
                pass


def _read_state():
    try:
        with open(os.path.join(store.get_data_dir(), _GUARD_FILE), "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _write_state(d):
    try:
        p = os.path.join(store.get_data_dir(), _GUARD_FILE)
        tmp = p + f".tmp{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, p)
    except Exception:
        pass


def trigger_cooldown(minutes=30, reason="触发风控保护"):
    until = time.time() + float(minutes) * 60
    try:
        store.save_config({"cooldown_until": until, "cooldown_reason": reason})
    except Exception:
        pass
    return {"cooldown_until": until, "cooldown_reason": reason}


def clear_cooldown():
    store.save_config({"cooldown_until": 0.0, "cooldown_reason": ""})
    return {"ok": True, "message": "已手动解除风控冷却保护。", "cooldown_until": 0}


def cooldown_status():
    cfg = store.get_config()
    cu = float(cfg.get("cooldown_until") or 0)
    now = time.time()
    active = cu > now
    return {
        "cooldown_active": active,
        "cooldown_until": cu if active else 0,
        "cooldown_remaining_s": max(0, int(cu - now)) if active else 0,
        "cooldown_reason": cfg.get("cooldown_reason") or "",
        "conservative_mode": bool(cfg.get("conservative_mode")),
    }


def check_dispatch_gate(num_new=1):
    """Fast pre-check before any network/browser work. Returns (ok_bool, error_dict_or_None)."""
    cfg = store.get_config()
    now = time.time()
    cu = float(cfg.get("cooldown_until") or 0)
    if cu > now:
        rem_min = max(1, int((cu - now) / 60) + 1)
        return False, {
            "ok": False, "cooldown_active": True, "cooldown_until": cu, "cooldown_remaining_s": int(cu - now),
            "error": f"账号风控保护冷却中（{cfg.get('cooldown_reason') or '自动保护'}），剩余约 {rem_min} 分钟。请勿硬冲或重复派发；可在软件设置页手动完成验证后点击「解除冷却」。",
        }

    if cfg.get("conservative_mode"):
        max_h = int(cfg.get("cons_max_per_hour") or 20)
        with _mutex():
            st = _read_state()
            ts_list = [float(t) for t in (st.get("session_ts") or []) if now - float(t) < 3600]
        if len(ts_list) + int(num_new or 1) > max_h:
            oldest_age = int((now - min(ts_list)) / 60) if ts_list else 60
            return False, {
                "ok": False, "conservative_limit": True,
                "error": f"保守模式每小时限额保护：最近 1 小时已派发 {len(ts_list)} 个任务（上限 {max_h}，最早一单在约 {oldest_age} 分钟前）。为保护豆包账号未发送。如需继续可在软件「设置与额度」调高每小时上限或暂时关闭保守模式。",
                "retry_after_s": max(60, int(3600 - (now - min(ts_list)))) if ts_list else 60,
            }
    return True, None


def wait_min_interval_in_lock():
    """Called INSIDE session creation lock so serialized session starts respect minimum interval."""
    cfg = store.get_config()
    if not cfg.get("conservative_mode"):
        return 0.0
    interval = float(cfg.get("cons_min_interval_s") or 20)
    if interval <= 0:
        return 0.0
    slept = 0.0
    with _mutex():
        st = _read_state()
        last_ts = float(st.get("last_create_ts") or 0)
    delta = time.time() - last_ts
    if last_ts > 0 and delta < interval:
        need = min(interval - delta, 35.0)  # cap single sleep so never hangs indefinitely
        if need > 0.2:
            time.sleep(need)
            slept = need
    return slept


def record_session_created():
    now = time.time()
    with _mutex():
        st = _read_state()
        ts_list = [float(t) for t in (st.get("session_ts") or []) if now - float(t) < 3600]
        ts_list.append(now)
        st["session_ts"] = ts_list
        st["last_create_ts"] = now
        _write_state(st)
