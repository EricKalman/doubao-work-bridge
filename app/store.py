# -*- coding: utf-8 -*-
"""Persistent configuration (JSON in APPDATA)."""

import copy
import json
import os
import subprocess
import tempfile

APP_VERSION = "3.3.0"

DEFAULT_DELIVERABLES = os.path.join(os.path.expanduser("~"), "Documents", "豆包协同产出")

DEFAULT_CONFIG = {
    "preferred_channel": "web",
    "project_name": "",
    "project_main_url": "",
    "default_model": "",
    "default_target": "main",
    "deliverables_dir": DEFAULT_DELIVERABLES,
    "client_auto_send": False,
    "web_work_mode": True,
    "web_timeout_seconds": 300,
    "openapi_app_id": "",
    "openapi_app_secret": "",
    "openapi_redirect_uri": "http://127.0.0.1:18765/callback",
    "openapi_scopes": "",
    "openapi_base_url": "https://open.doubao.com",
    "openapi_accounts_base_url": "https://accounts.doubao.com",
    "cached_models": [],
    "cached_skills": [],
    "cleanup_inactive_days": 30,
    "ui_theme": "forest",
    "ui_particles": "medium",
    "ui_mode": "light",
    "ui_scene_enabled": True,
    "last_known_total_quota": None,
    "conservative_mode": False,
    "cons_max_per_hour": 20,
    "cons_max_parallel": 2,
    "cons_min_interval_s": 20,
    "cooldown_until": 0.0,
    "cooldown_reason": "",
    "auto_resume_on_stall": False,
    "stall_minutes": 4,
}


def get_data_dir():
    d = os.environ.get("DOUBAO_BRIDGE_DATA_DIR")
    if not d:
        base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
        d = os.path.join(base, "DoubaoWorkBridge")
    os.makedirs(d, exist_ok=True)
    return d


def _restrict_acl(path):
    if os.name != "nt":
        return
    user = os.environ.get("USERNAME") or os.environ.get("USER")
    if user:
        try:
            subprocess.run(
                ["icacls", path, "/inheritance:r", "/grant:r", f"{user}:F"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5, creationflags=0x08000000,
            )
        except Exception:
            pass


def read_json(name, fallback=None):
    try:
        with open(os.path.join(get_data_dir(), name), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return fallback


def write_json(name, data):
    d = get_data_dir()
    full = os.path.join(d, name)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, full)
        _restrict_acl(full)
    finally:
        if os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return full


def get_config():
    saved = read_json("config.json", {}) or {}
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    cfg.update(saved)
    if not cfg.get("deliverables_dir"):
        cfg["deliverables_dir"] = DEFAULT_DELIVERABLES
    try:
        os.makedirs(cfg["deliverables_dir"], exist_ok=True)
    except Exception:
        pass
    return cfg


def save_config(patch):
    merged = get_config()
    for k in DEFAULT_CONFIG:
        if k in patch and patch[k] is not None:
            merged[k] = patch[k]
    write_json("config.json", merged)
    return merged


def mask_config(cfg):
    c = dict(cfg)
    c.pop("cached_models", None)
    if c.get("openapi_app_secret"):
        c["openapi_app_secret"] = "***"
    return c


def get_tokens():
    return read_json("tokens.json", None)


def save_tokens(tokens):
    existing = read_json("tokens.json", {}) or {}
    existing.update(tokens)
    write_json("tokens.json", existing)
    return existing


def clear_tokens():
    try:
        os.unlink(os.path.join(get_data_dir(), "tokens.json"))
        return True
    except OSError:
        return False


def save_task(task):
    tasks = read_json("tasks.json", {}) or {}
    old = tasks.get(task["id"], {})
    old.update(task)
    tasks[task["id"]] = old
    write_json("tasks.json", tasks)
    return old


def get_task(task_id):
    return (read_json("tasks.json", {}) or {}).get(task_id)


def save_reply(task_id, text):
    d = os.path.join(get_data_dir(), "replies")
    os.makedirs(d, exist_ok=True)
    safe = "".join(c if (c.isalnum() or c in "_-") else "_" for c in str(task_id))
    path = os.path.join(d, f"{safe}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text or "")
    return path
