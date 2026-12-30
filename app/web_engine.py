# -*- coding: utf-8 -*-
"""
Doubao web collaboration engine v2.1 via CDP on system Edge.

Key properties:
- ALL background automation opens tabs with background=True + Emulation.setFocusEmulationEnabled,
  never calls bringToFront, and launches the browser minimized (--start-minimized) so user focus stays put.
- Model list is collected from the bound project main conversation (or main work-mode chat) with virtual-scroll paging,
  enriched with curated capability/pricing/context-window notes.
- Credits combines quota/summary API (percent) + quota-balance-detail page (exact points) with zero None display values.
"""

import concurrent.futures
import contextlib
import json
import os
import queue
import random
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import uuid

import websocket


import credits as credits_mod
import db
import model_notes
import guardrails
import store

BASE_CHAT = "https://www.doubao.com/chat/"
QUOTA_DETAIL_URL = "https://www.doubao.com/member/quota-balance-detail?enter_method=context_window"
CDP_PORT = 9333
_NO_PROXY_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

_CONNS = {}
_LOCKS = {}
_MGR_LOCK = threading.RLock()


def _extract_conv_id(url):
    m = re.search(r"/chat/(\d{6,})(?:[/?#]|$)", str(url or ""))
    return m.group(1) if m else ""


def _compact(s):
    return re.sub(r"\s+", "", str(s or ""))


def find_browser():
    env = os.environ.get("DOUBAO_EDGE_PATH")
    if env and os.path.isfile(env):
        return env
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\Edge\Application\msedge.exe"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    hit = next((c for c in candidates if os.path.isfile(c)), "")
    if hit:
        return hit
    # Cross-PC fallback: read Windows registry App Paths and PATH (for customized install locations)
    if os.name == "nt":
        try:
            import winreg
            for exe in ("msedge.exe", "chrome.exe"):
                for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                    try:
                        with winreg.OpenKey(hive, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe}") as k:
                            p = winreg.QueryValueEx(k, None)[0]
                            if p and os.path.isfile(p):
                                return p
                    except OSError:
                        pass
        except Exception:
            pass
    try:
        import shutil
        return shutil.which("msedge") or shutil.which("msedge.exe") or shutil.which("chrome") or ""
    except Exception:
        return ""


def _http_json(url, timeout=4, method="GET"):
    req = urllib.request.Request(url, method=method)
    with _NO_PROXY_OPENER.open(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def browser_version(port=None):
    p = int(port or CDP_PORT)
    try:
        return _http_json(f"http://127.0.0.1:{p}/json/version", timeout=2)
    except Exception:
        return None


def _is_port_free(port):
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def ensure_browser(minimized=True):
    global CDP_PORT
    rt = store.read_json("cdp_runtime.json", {}) or {}
    saved_port = rt.get("port")
    # Reuse persisted dedicated bridge CDP port if still alive (prevents multi-CLI port split-brain)
    probe_ports = []
    for p in ([saved_port] if saved_port else []) + [CDP_PORT]:
        if p and int(p) not in probe_ports:
            probe_ports.append(int(p))
    for p in probe_ports:
        if browser_version(port=p):
            CDP_PORT = int(p)
            return True
    # Pick a free port (avoid ports occupied by other non-CDP apps) and persist for all bridge processes
    chosen = None
    for cand in [CDP_PORT] + list(range(9333, 9346)):
        if _is_port_free(cand):
            chosen = cand
            break
    if chosen is None:
        raise RuntimeError("CDP 调试端口 9333~9345 均被占用，请关闭占用端口的程序或重启电脑后再试。")
    CDP_PORT = chosen
    try:
        store.write_json("cdp_runtime.json", {"port": CDP_PORT, "updated_at": time.time()})
    except Exception:
        pass
    exe = find_browser()
    if not exe:
        raise RuntimeError("未找到系统 Edge/Chrome 浏览器。可设置环境变量 DOUBAO_EDGE_PATH 指定路径。")
    profile = os.path.join(store.get_data_dir(), "web-profile")
    os.makedirs(profile, exist_ok=True)
    args = [
        exe, f"--remote-debugging-port={CDP_PORT}", f"--user-data-dir={profile}",
        "--no-first-run", "--no-default-browser-check", "--disable-blink-features=AutomationControlled", "--exclude-switches=enable-automation",
        "--disable-session-crashed-bubble", "--hide-crash-restore-bubble", "--no-proxy-server",
    ]
    if minimized:
        args.append("--start-minimized")
    args.extend(["--new-window", BASE_CHAT])

    popen_kwargs = {}
    if os.name == "nt":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 7  # SW_SHOWMINNOACTIVE — do not activate window
        popen_kwargs["startupinfo"] = si
    subprocess.Popen(args, **popen_kwargs)
    for _ in range(50):
        time.sleep(0.4)
        if browser_version():
            return True
    raise RuntimeError("Edge 启动调试端口超时，请检查是否有残留专用浏览器进程。")


class CdpConn:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = websocket.create_connection(
            ws_url, timeout=30, suppress_origin=True,
            http_proxy_host=None, http_proxy_port=None, http_no_proxy=["127.0.0.1", "localhost"],
        )
        self.ws.settimeout(30)
        self._nid = 0
        self._responses = {}
        self.events = queue.Queue()
        self.cond = threading.Condition()
        self.closed = False
        self.t = threading.Thread(target=self._reader, daemon=True)
        self.t.start()

    def _reader(self):
        try:
            while not self.closed:
                raw = self.ws.recv()
                if not raw:
                    continue
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8", "ignore")
                if not raw.strip():
                    continue
                msg = json.loads(raw)
                if "id" in msg:
                    with self.cond:
                        self._responses[msg["id"]] = msg
                        self.cond.notify_all()
                else:
                    self.events.put(msg)
        except Exception:
            pass
        self.closed = True
        with self.cond:
            self.cond.notify_all()

    def call(self, method, params=None, timeout=30):
        if self.closed:
            raise RuntimeError("CDP 连接已关闭")
        self._nid += 1
        cid = self._nid
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        deadline = time.time() + timeout
        with self.cond:
            while cid not in self._responses:
                rem = deadline - time.time()
                if rem <= 0 or self.closed:
                    raise RuntimeError(f"CDP 连接断开或超时于 {method}") if self.closed else TimeoutError(f"CDP {method} 超时")
                self.cond.wait(min(rem, 0.5))
            msg = self._responses.pop(cid)
        if "error" in msg:
            raise RuntimeError(f"CDP {method} 错误: {msg['error']}")
        return msg.get("result", {})

    def close(self):
        self.closed = True
        try:
            self.ws.close()
        except Exception:
            pass


def _targets():
    return [t for t in _http_json(f"http://127.0.0.1:{CDP_PORT}/json/list") if t.get("type") == "page"]


def _get_conn(target_info):
    tid = target_info["id"]
    with _MGR_LOCK:
        lock = _LOCKS.setdefault(tid, threading.RLock())
        last_err = None
        for _ in range(2):
            c = _CONNS.get(tid)
            if c is not None and not c.closed:
                return c, lock
            c = None
            try:
                c = CdpConn(target_info["webSocketDebuggerUrl"])
                c.call("Page.enable", timeout=10)
                c.call("Runtime.enable", timeout=10)
                # Focus emulation allows real mouse/keyboard events on background tabs without focusing window.
                try:
                    c.call("Emulation.setFocusEmulationEnabled", {"enabled": True}, timeout=5)
                except Exception:
                    pass
                _CONNS[tid] = c
                return c, lock
            except Exception as e:
                last_err = e
                if c:
                    c.close()
                _CONNS.pop(tid, None)
                time.sleep(0.2)
        raise RuntimeError(f"无法连接标签调试会话：{last_err}")


def open_page(target_url=None, new_tab=False, background=True, reuse=False):
    """Always returns (conn, lock, target_id). For background automation, always creates a dedicated background tab
    unless reuse=True explicitly asked, so we never hijack or navigate a visible foreground Doubao tab."""
    ensure_browser(minimized=background)
    if reuse and not new_tab and target_url:
        cid = _extract_conv_id(target_url)
        if cid:
            for t in _targets():
                if _extract_conv_id(t.get("url", "")) == cid:
                    conn, lock = _get_conn(t)
                    return conn, lock, t["id"]

    info = browser_version()
    bws = CdpConn(info["webSocketDebuggerUrl"])
    try:
        r = bws.call("Target.createTarget", {"url": "about:blank", "background": bool(background)}, timeout=15)
        target_id = r.get("targetId")
    finally:
        bws.close()

    for _ in range(40):
        time.sleep(0.2)
        for t in _targets():
            if t.get("id") == target_id:
                conn, lock = _get_conn(t)
                if background:
                    try:
                        conn.call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False}, timeout=8)
                    except Exception:
                        pass
                    _neutralize_popups(conn)
                if target_url:
                    navigate_to(conn, target_url, wait_editor=not background or bool(_extract_conv_id(target_url)))
                return conn, lock, target_id
    raise RuntimeError("新建豆包网页标签失败")


def close_page_by_id(target_id):
    with _MGR_LOCK:
        c = _CONNS.pop(target_id, None)
        _LOCKS.pop(target_id, None)
    if c:
        c.close()
    try:
        _http_json(f"http://127.0.0.1:{CDP_PORT}/json/close/{target_id}", timeout=3)
    except Exception:
        pass


def eval_js(conn, expr, timeout=30):
    r = conn.call("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, timeout=timeout)
    if "exceptionDetails" in r:
        raise RuntimeError(f"页面脚本异常: {str(r['exceptionDetails'])[:200]}")
    return (r.get("result") or {}).get("value")


def navigate_to(conn, url, wait_editor=True, timeout=35):
    cur = eval_js(conn, "location.href", timeout=10) or ""
    if _extract_conv_id(cur) != _extract_conv_id(url) or (not _extract_conv_id(url) and cur.rstrip("/") != url.rstrip("/")):
        conn.call("Page.navigate", {"url": url}, timeout=20)
    if not wait_editor:
        return True
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(0.7)
        try:
            if eval_js(conn, "Boolean(document.querySelector('[data-testid=\"chat_input_input\"] .ProseMirror') || document.querySelector('[data-testid=\"chat_input\"] [contenteditable=\"true\"]') || document.querySelector('.ProseMirror[contenteditable=\"true\"]'))", timeout=8):
                time.sleep(0.5)
                return True
        except Exception:
            pass
    raise RuntimeError(f"豆包页面加载超时：{url}")


def is_logged_in(conn):
    v = eval_js(conn, "Boolean(document.querySelector('[data-testid=\"to_login_button\"]'))", timeout=10)
    return not bool(v)


def page_click_rect(conn, rect):
    x, y = float(rect["x"]), float(rect["y"])
    # Move cursor along a short human-like path to target, then press & release with slight pause
    for frac in (0.35, 0.7, 1.0):
        mx = x - (1 - frac) * random.uniform(12, 45)
        my = y - (1 - frac) * random.uniform(6, 24)
        try:
            conn.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": mx, "y": my}, timeout=5)
        except Exception:
            pass
        time.sleep(random.uniform(0.02, 0.06))
    conn.call("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1}, timeout=10)
    time.sleep(random.uniform(0.06, 0.14))
    conn.call("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}, timeout=10)


def press_escape(conn):
    for t in ("keyDown", "keyUp"):
        conn.call("Input.dispatchKeyEvent", {"type": t, "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27, "nativeVirtualKeyCode": 27}, timeout=10)


def _center_of_selector(selector):
    return f"""
(() => {{
  const el = document.querySelector({json.dumps(selector)});
  if (!el) return null;
  el.scrollIntoView({{block: 'center', behavior: 'instant'}});
  const r = el.getBoundingClientRect();
  return {{x: r.left + r.width/2, y: r.top + r.height/2, w: r.width, h: r.height}};
}})()
"""


def get_model_info(conn):
    return eval_js(conn, """
(() => {
  const m = document.querySelector('[data-testid="chat_input_action_model"]');
  const md = document.querySelector('[data-testid="chat_input_action_mode"]');
  return {
    model: m ? (m.innerText || '').trim() : '',
    model_first: m ? (m.innerText || '').trim().split('\\n')[0] : '',
    env: md ? (md.innerText || '').trim() : '',
  };
})()
""") or {}


def _menuitems_open(conn):
    return eval_js(conn, "document.querySelectorAll('[role=\"menuitem\"]').length > 0") or False


def close_model_menu(conn):
    if _menuitems_open(conn):
        press_escape(conn)
        time.sleep(0.35)
    if _menuitems_open(conn):
        conn.call("Input.dispatchMouseEvent", {"type": "mousePressed", "x": 5, "y": 5, "button": "left", "clickCount": 1})
        conn.call("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": 5, "y": 5, "button": "left", "clickCount": 1})
        time.sleep(0.3)


def open_model_menu(conn):
    close_model_menu(conn)
    rect = eval_js(conn, _center_of_selector('[data-testid="chat_input_action_model"]'))
    if not rect:
        raise RuntimeError("找不到模型选择按钮 chat_input_action_model")
    page_click_rect(conn, rect)
    for _ in range(14):
        time.sleep(0.3)
        if _menuitems_open(conn):
            return True
    raise RuntimeError("模型下拉菜单未打开")


def _is_effort_item(title):
    t = (title or "").strip()
    return t.startswith("推理强度") or t.startswith("思考强度") or t in ("推理", "思考")


def _build_credit_expiry_hint():
    try:
        packs = []
        if _CREDIT_CACHE.get("data"):
            packs = _CREDIT_CACHE["data"].get("active_packs") or []
        if not packs:
            # Read last snapshot from DB if present (cheap local query)
            try:
                rows = db.list_credit_snapshots(limit=1) if hasattr(db, "list_credit_snapshots") else []
            except Exception:
                rows = []
        if not packs:
            # Quick parse from a non-expensive cached config field if stored
            packs = store.get_config().get("cached_active_packs") or []
        import datetime
        urgent = []
        today = datetime.date.today()
        for p in packs or []:
            exp = str(p.get("expiry") or "")
            m = re.search(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})", exp)
            d = None
            if m:
                try:
                    d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                except Exception:
                    d = None
            else:
                m2 = re.search(r"(\d{1,2})\s*月\s*(\d{1,2})", exp)
                if m2:
                    try:
                        mm, dd = int(m2.group(1)), int(m2.group(2))
                        d = datetime.date(today.year, mm, dd)
                        if d < today:
                            d = datetime.date(today.year + 1, mm, dd)
                    except Exception:
                        d = None
            if d:
                days = (d - today).days
                rem = p.get("remaining") if p.get("remaining") is not None else max(0, (p.get("total") or 0) - (p.get("used") or 0))
                if days <= 7 and rem and float(rem) > 0:
                    urgent.append({"name": p.get("name"), "expiry": exp, "days_left": days, "remaining_est": round(float(rem), 1)})
        if urgent:
            urgent.sort(key=lambda x: x["days_left"])
            desc = "；".join(f"「{u['name']}」约 {u['remaining_est']} 积分将于 {u['days_left']} 天后到期" for u in urgent[:2])
            return f"【额度快到期提醒】{desc}。建议：在 7 天内到期的额度抓紧用于有价值的高难度/高倍率任务（如长文献精读、深度推理或视觉创作），避免到期作废；但仍以任务匹配度为第一前提。"
    except Exception:
        pass
    return ""


def _collect_model_menu_items(conn):
    open_model_menu(conn)
    collected = {}
    last_count = -1
    stable_rounds = 0
    for _ in range(40):
        items = eval_js(conn, r"""
(() => {
  const items = [...document.querySelectorAll('[role="menuitem"]')];
  return items.map(e => {
    const lines = (e.innerText || '').split('\n').map(s => s.trim()).filter(Boolean);
    return {title: lines[0] || '', tag: lines.slice(1).join(' '), full: (e.innerText || '').trim().replace(/\s+/g,' ')};
  });
})()
""") or []
        for it in items:
            if it.get("title") and not _is_effort_item(it["title"]):
                collected[it["title"]] = it
        eval_js(conn, """
(() => {
  const it = document.querySelector('[role="menuitem"]');
  if (!it) return false;
  let p = it.parentElement;
  while (p) {
    if (p.scrollHeight > p.clientHeight + 20) {
      p.scrollTop = p.scrollTop + Math.max(100, p.clientHeight * 0.7);
      return true;
    }
    p = p.parentElement;
  }
  return false;
})()
""")
        time.sleep(0.35)
        if len(collected) == last_count:
            stable_rounds += 1
        else:
            stable_rounds = 0
        last_count = len(collected)
        if stable_rounds >= 4 and last_count > 0:
            break
    close_model_menu(conn)
    return collected


def list_models(refresh=True):
    """Collect full model list with work-mode fallback and expiry-aware credit hints."""
    cfg = store.get_config()
    if not refresh and cfg.get("cached_models"):
        return {
            "ok": True, "models": cfg["cached_models"], "from_cache": True,
            "project_main_url": cfg.get("project_main_url") or BASE_CHAT,
            "context_policy_note": model_notes.CONTEXT_POLICY_NOTE,
            "media_capabilities": model_notes.MEDIA_CAPABILITIES,
            "credit_expiry_hint": _build_credit_expiry_hint(),
        }

    main_url = (resolve_project_main(project_name=cfg.get("project_name")) if cfg.get("project_name") else cfg.get("project_main_url") or "")
    conn, lock, tid = open_page(None, new_tab=True, background=True)
    try:
        with lock:
            navigate_to(conn, main_url or BASE_CHAT)
            mode_note = ""
            collected = {}
            # In chat mode the model button only shows 快速/专家; full model list requires Work mode (云电脑)
            if not main_url or (get_model_info(conn).get("env", "") == "对话"):
                sw = switch_work_env(conn, "云电脑")
                mode_note = f"已尝试切换到工作·云电脑模式（{'成功' if sw else '未确认成功'}）"
            collected = _collect_model_menu_items(conn)
            titles = list(collected.keys())
            # Fallback: if only 快速/专家 appeared, force work mode and retry once
            if len(titles) <= 3 or set(titles).issubset({"快速", "专家"}):
                switch_work_env(conn, "云电脑")
                time.sleep(1.5)
                collected = _collect_model_menu_items(conn)
                mode_note += "；检测到对话档位菜单后已强制切工作模式重拉"
            current_model = get_model_info(conn).get("model_first", "")
            enriched = [model_notes.enrich_model(v) for v in collected.values()]
            try:
                store.save_config({"cached_models": enriched})
            except Exception:
                pass
            return {
                "ok": True, "models": enriched, "count": len(enriched), "from_cache": False,
                "project_main_url": main_url or BASE_CHAT, "current_model": current_model,
                "mode_note": mode_note,
                "context_policy_note": model_notes.CONTEXT_POLICY_NOTE,
                "media_capabilities": model_notes.MEDIA_CAPABILITIES,
                "credit_expiry_hint": _build_credit_expiry_hint(),
            }
    finally:
        close_page_by_id(tid)


def switch_work_env(conn, env_keyword="云电脑"):
    info = get_model_info(conn)
    cur_env = info.get("env", "")
    if cur_env and cur_env != "对话" and (not env_keyword or env_keyword in cur_env or "工作" in cur_env):
        return True

    for attempt in range(3):
        rect = eval_js(conn, _center_of_selector('[data-testid="chat_input_action_mode"]'))
        if not rect:
            break
        page_click_rect(conn, rect)
        time.sleep(random.uniform(0.9, 1.3))
        pos = eval_js(conn, f"""
(() => {{
  const items = [...document.querySelectorAll('[role="menuitem"]')];
  const kw = {json.dumps(env_keyword or '云电脑')};
  const vis = items.filter(e => e.getBoundingClientRect().width > 0);
  const hit = vis.find(e => (e.innerText || '').includes('工作') && (e.innerText || '').includes(kw))
           || vis.find(e => (e.innerText || '').includes(kw) && !(e.innerText || '').includes('对话'))
           || vis.find(e => (e.innerText || '').includes('工作'))
           || vis.find(e => (e.innerText || '').trim() === kw);
  if (!hit) return null;
  const r = hit.getBoundingClientRect();
  return {{x: r.left + r.width/2, y: r.top + r.height/2}};
}})()
""")
        if pos:
            page_click_rect(conn, pos)
            # Verify mode button actually switched away from 对话
            vdead = time.time() + 8
            while time.time() < vdead:
                time.sleep(0.8)
                env_now = get_model_info(conn).get("env", "")
                if env_now and env_now != "对话":
                    time.sleep(1.0)
                    return True
        else:
            press_escape(conn)
            time.sleep(0.6)
        close_model_menu(conn)

    # Fallback: dedicated 'New Work Task' button on sidebar if present
    try:
        fb = eval_js(conn, _center_of_selector('[data-testid="create_office_task_button"]'))
        if fb and fb.get("w", 0) > 0:
            page_click_rect(conn, fb)
            time.sleep(3.0)
            env_now = get_model_info(conn).get("env", "")
            return bool(env_now and env_now != "对话")
    except Exception:
        pass
    return False


def _norm_model_title(s):
    return re.sub(r"\s+", " ", str(s or "").strip()).lower()


def _model_title_matches(cur_title, requested):
    """Strict title match avoiding 'MiniMax M4' matching 'MiniMax M4 高速' accidentally."""
    c = _norm_model_title(cur_title)
    r = _norm_model_title(requested)
    if not c or not r:
        return False
    if c == r:
        return True
    # Allow requested partial without version suffix ONLY if exact head line matches and no 高速/turbo suffix mismatch
    return False


def set_model(conn, model_name):
    model_name = str(model_name or "").strip()
    if not model_name or model_name in ("默认", "保持当前", "auto_keep"):
        return {"ok": True, "skipped": True, "model": get_model_info(conn).get("model_first")}

    last_cur = get_model_info(conn).get("model_first", "")
    for attempt in range(4):
        cur_first = get_model_info(conn).get("model_first", "")
        if cur_first in ("快速", "专家", "") or "对话" in str(get_model_info(conn).get("env", "")):
            switch_work_env(conn, "云电脑")
            time.sleep(1.0)

        open_model_menu(conn)
        time.sleep(1.2)  # give virtual menu time to mount items before scanning
        found_pos = None
        last_first = ""
        for step in range(32):
            pos = eval_js(conn, f"""
(() => {{
  const items = [...document.querySelectorAll('[role="menuitem"]')].filter(e => {{
    const t = (e.innerText || '').trim();
    const r = e.getBoundingClientRect();
    return r.width > 0 && t && !/^推理强度|^思考强度/.test(t);
  }});
  const norm = s => (s || '').replace(/\\s+/g, ' ').trim().toLowerCase();
  const target = norm({json.dumps(model_name)});
  let hit = items.find(e => norm((e.innerText || '').split('\\n')[0]) === target);
  if (hit) {{
    hit.scrollIntoView({{block: 'center'}});
  }}
  return hit ? {{found: false, needsRemeasure: true, title: (hit.innerText||'').split('\\n')[0].trim()}} : null;
}})()
""")
            if pos and pos.get("needsRemeasure"):
                time.sleep(0.35)  # let scrollIntoView settle virtualized item positions
                pos2 = eval_js(conn, f"""
(() => {{
  const items = [...document.querySelectorAll('[role="menuitem"]')].filter(e => {{
    const t = (e.innerText || '').trim();
    return t && !/^推理强度|^思考强度/.test(t);
  }});
  const norm = s => (s || '').replace(/\\s+/g, ' ').trim().toLowerCase();
  const target = norm({json.dumps(model_name)});
  const hit = items.find(e => norm((e.innerText || '').split('\\n')[0]) === target);
  if (!hit) return null;
  const r = hit.getBoundingClientRect();
  if (r.width <= 0) return null;
  return {{found: true, x: r.left + r.width/2, y: r.top + r.height/2, title: (hit.innerText || '').split('\\n')[0].trim()}};
}})()
""")
                if pos2 and pos2.get("found"):
                    found_pos = pos2
                    break
            # Scroll list further down
            sc = eval_js(conn, """
(() => {
  const items = [...document.querySelectorAll('[role="menuitem"]')];
  const firstItem = items[0];
  if (!firstItem) return {before: 0, after: 0, noScroll: true};
  let p = firstItem.parentElement;
  while (p) {
    if (p.scrollHeight > p.clientHeight + 20) {
      const before = p.scrollTop;
      p.scrollTop += Math.max(110, p.clientHeight * 0.65);
      return {found: false, before, after: p.scrollTop, noScroll: false};
    }
    p = p.parentElement;
  }
  return {before: 0, after: 0, noScroll: true};
})()
""") or {}
            if sc.get("noScroll") or sc.get("before") == sc.get("after"):
                break
            time.sleep(0.3)

        if found_pos:
            page_click_rect(conn, found_pos)
            time.sleep(1.5)
            close_model_menu(conn)
            time.sleep(0.6)
            last_cur = get_model_info(conn).get("model_first", "")
            if _model_title_matches(last_cur, model_name):
                return {"ok": True, "verified": True, "requested": model_name, "selected_title": last_cur, "model": last_cur, "note": f"已二次核验切换生效：{last_cur}"}
            # Not matched: retry loop
            time.sleep(0.8)
            continue

        close_model_menu(conn)
        time.sleep(0.6)

    last_cur = get_model_info(conn).get("model_first", "")
    return {"ok": False, "requested": model_name, "model": last_cur, "verified": False,
            "note": f"指定模型「{model_name}」重试 4 次后仍未生效（当前模型为「{last_cur}」）"}


def _run_summary_api():
    summary_res = None
    for t in _targets():
        if "doubao.com" in (t.get("url") or ""):
            try:
                conn, lock = _get_conn(t)
                with lock:
                    summary_res = eval_js(conn, credits_mod.FETCH_QUOTA_JS, timeout=20)
                if summary_res and summary_res.get("status") == 200:
                    return summary_res
            except Exception:
                continue
    conn, lock, tid = open_page(BASE_CHAT, new_tab=True, background=True)
    try:
        with lock:
            navigate_to(conn, BASE_CHAT)
            return eval_js(conn, credits_mod.FETCH_QUOTA_JS, timeout=20)
    finally:
        close_page_by_id(tid)


def get_credits(force_detail=False):
    """Fetch credits quickly: live summary API every call + detail page cached for 45s (reusing hidden detail tab)."""
    now = time.time()
    detail_text = _CREDIT_CACHE.get("detail_text") or ""
    summary_res = None
    try:
        summary_res = _run_summary_api()
    except Exception:
        pass

    need_detail = force_detail or not detail_text or (now - _CREDIT_CACHE.get("detail_ts", 0)) > 45
    if need_detail:
        new_detail = None
        conn, lock, tid = None, None, None
        try:
            conn, lock, tid = open_page(None, new_tab=True, background=True)
            with lock:
                conn.call("Page.navigate", {"url": QUOTA_DETAIL_URL}, timeout=15)
                deadline = time.time() + 12
                while time.time() < deadline:
                    time.sleep(0.8)
                    txt = eval_js(conn, "(document.body ? document.body.innerText : '')", timeout=8) or ""
                    if "可用额度" in txt and "已用" in txt:
                        new_detail = txt[:12000]
                        break
        except Exception:
            pass
        finally:
            if tid:
                try:
                    close_page_by_id(tid)
                except Exception:
                    pass
        if new_detail:
            detail_text = new_detail
            _CREDIT_CACHE["detail_text"] = new_detail
            _CREDIT_CACHE["detail_ts"] = now
        elif detail_text:
            # Stale fallback is still shown instead of failing with None
            pass

    out = credits_mod.combine_credits(summary_res, detail_text or None)
    if out.get("ok"):
        _CREDIT_CACHE["data"] = out
        _CREDIT_CACHE["ts"] = now
        try:
            store.save_config({"cached_active_packs": out.get("active_packs") or []})
        except Exception:
            pass
        try:
            db.record_credit_snapshot(out)
        except Exception:
            pass
    out["fetched_at"] = time.strftime("%H:%M:%S")
    out["detail_cached"] = bool(detail_text and not need_detail)
    return out


def check_login_state():
    """Real-time login check using page's own authenticated profile request (with 10s cache)."""
    now = time.time()
    if _LOGIN_CACHE.get("data") is not None and (now - _LOGIN_CACHE["ts"]) < 10:
        return _LOGIN_CACHE["data"]
    res = {"ok": False, "logged_in": False}
    try:
        conn, lock, tid = open_page(None, new_tab=True, background=True)
        try:
            with lock:
                navigate_to(conn, BASE_CHAT, wait_editor=False, timeout=20)
                time.sleep(2.5)
                res_js = eval_js(conn, """
(async () => {
  try {
    const r = await fetch('https://www.doubao.com/alice/profile/self?version_code=20800&language=zh&device_platform=web', {
      method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({avatar_format: 'png'})
    });
    const t = await r.text();
    let hasLoginBtn = Boolean(document.querySelector('[data-testid="to_login_button"]'));
    return {status: r.status, bodyHead: t.slice(0, 200), hasLoginBtn};
  } catch (e) {
    return {status: 0, hasLoginBtn: Boolean(document.querySelector('[data-testid="to_login_button"]'))};
  }
})()
""", timeout=20) or {}
                logged = False
                if res_js.get("status") == 200 and not res_js.get("hasLoginBtn"):
                    logged = True
                elif not res_js.get("hasLoginBtn"):
                    logged = is_logged_in(conn)
                res = {"ok": True, "logged_in": bool(logged), "checked_at": time.strftime("%H:%M:%S")}
        finally:
            close_page_by_id(tid)
    except Exception as e:
        res = {"ok": False, "logged_in": False, "error": str(e)}
    _LOGIN_CACHE["ts"] = now
    _LOGIN_CACHE["data"] = res
    return res


def open_login_window(visible=True):
    """Explicit user action: open the persistent browser window visibly for login/inspection."""
    ensure_browser(minimized=not visible)
    exe = find_browser()
    # Open a normal new Edge window on the persistent profile via command line so it's visible and maximized/restored.
    subprocess.Popen([exe, f"--user-data-dir={os.path.join(store.get_data_dir(), 'web-profile')}", "https://www.doubao.com/chat/"])
    return {"ok": True, "message": "已为你打开专用浏览器窗口。若已登录可直接关闭窗口；只有显示未登录时才需扫码一次。"}


def open_url_visible(url):
    ensure_browser(minimized=False)
    exe = find_browser()
    subprocess.Popen([exe, f"--user-data-dir={os.path.join(store.get_data_dir(), 'web-profile')}", url])
    return {"ok": True, "url": url, "message": "已为你打开对应豆包页面。"}



def list_projects():
    """Read user's Doubao sidebar projects (name + main chat URL) in a silent background tab."""
    try:
        conn, lock, tid = open_page(BASE_CHAT, new_tab=True, background=True)
        try:
            with lock:
                navigate_to(conn, BASE_CHAT)
                rows = eval_js(conn, r"""
(() => {
  const sec = document.querySelector('[data-testid="project-grouped-section"]');
  if (!sec) return [];
  const rows = [...sec.querySelectorAll('div[class*="project-row"]')];
  const out = [];
  for (const r of rows) {
    const name = (r.innerText || '').trim().split('\n')[0].trim();
    if (!name) continue;
    let p = r, link = null;
    for (let i = 0; i < 4 && p && p !== sec.parentElement; i++) {
      const a = p.querySelector('a[href*="/chat/"]');
      if (a) { link = a.href; break; }
      p = p.parentElement;
    }
    if (!out.some(x => x.name === name)) out.push({name, main_url: link || ''});
  }
  return out;
})()
""") or []
                return {"ok": True, "projects": rows, "count": len(rows)}
        finally:
            close_page_by_id(tid)
    except Exception as e:
        return {"ok": False, "projects": [], "error": str(e)}


def resolve_project_main(project_name=None):
    """Resolve main chat URL for a named Doubao project. Returns '' if not found (never guesses wrong project)."""
    cfg = store.get_config()
    project_name = (project_name if project_name is not None else cfg.get("project_name") or "").strip()
    if not project_name:
        return (cfg.get("project_main_url") or "").strip()

    conn, lock, tid = open_page(BASE_CHAT, new_tab=True, background=True)
    try:
        with lock:
            navigate_to(conn, BASE_CHAT)
            info = eval_js(conn, f"""
(() => {{
  const secs = [...document.querySelectorAll('[data-testid="project-grouped-section"]')];
  const target = {json.dumps(project_name)};
  const sec = secs.find(s => {{
    const row = s.querySelector('div[class*="project-row"]');
    const rn = row ? (row.innerText || '').trim().split('\n')[0].trim() : '';
    return rn === target;
  }}) || secs.find(s => (s.innerText || '').includes(target));
  if (!sec) return {{found: false, url: ''}};
  const links = [...sec.querySelectorAll('a[href*="/chat/"]')];
  const main = links.find(a => (a.innerText || '').trim() === '主对话') || links[0];
  return {{found: true, url: main ? main.href : ''}};
}})()
""")
            if info and info.get("found") and info.get("url"):
                final_url = info["url"]
                store.save_config({"project_name": project_name, "project_main_url": final_url})
                return final_url
            return ""
    except Exception:
        return ""
    finally:
        close_page_by_id(tid)


def _wait_files_uploaded(conn, total_bytes, expect_count=1):
    """Wait for Doubao to finish uploading attachments (poll attachment presence / uploading indicator)."""
    budget = min(75.0, max(10.0, 6.0 + (total_bytes / (1024 * 1024)) * 2.0))
    deadline = time.time() + budget
    stable_rounds = 0
    while time.time() < deadline:
        time.sleep(1.2)
        try:
            st = eval_js(conn, """
(() => {
  const ci = document.querySelector('[data-testid="chat_input"]') || document.body;
  const txt = ci ? (ci.innerText || '') : '';
  const uploading = /上传中|正在上传|uploading/i.test(txt);
  // Count visible attachment chips/cards inside input area (non-button images or file cards)
  const cards = ci ? ci.querySelectorAll('[class*="file-card"], [class*="fileCard"], [class*="attachment-item"], [class*="attachmentItem"], [data-testid*="file"], [data-testid*="attachment"]').length : 0;
  return {uploading, txtLen: txt.length, cards, hasPdfOrFileExt: /\\.(pdf|docx?|xlsx?|pptx?|csv|txt|md|zip)\\b/i.test(txt)};
})()
""") or {}
            if not st.get("uploading"):
                stable_rounds += 1
                if stable_rounds >= 2:
                    return True
            else:
                stable_rounds = 0
        except Exception:
            pass
    return True  # proceed after timeout budget rather than hanging forever


def _install_file_click_hook(conn):
    eval_js(conn, """
(() => {
  window.__bridgeFileInputs = [];
  if (!window.__origFileInputClick) window.__origFileInputClick = HTMLInputElement.prototype.click;
  HTMLInputElement.prototype.click = function() {
    if (this.type === 'file') {
      if (!window.__bridgeFileInputs.includes(this)) window.__bridgeFileInputs.push(this);
      window.__bridgeFileInput = this;
      return;  // suppress native OS file dialog completely
    }
    return window.__origFileInputClick.call(this);
  };
  return true;
})()
""")


def _restore_file_click_hook(conn):
    try:
        eval_js(conn, """
(() => {
  if (window.__origFileInputClick) {
    HTMLInputElement.prototype.click = window.__origFileInputClick;
    window.__origFileInputClick = null;
  }
  return true;
})()
""")
    except Exception:
        pass


def _trigger_upload_menu_for_hook(conn):
    """Trigger Doubao's upload entry so React creates/clicks its hidden file input (hook suppresses dialog)."""
    # 1) Visible upload_file_button (some modes)
    r1 = eval_js(conn, _center_of_selector('[data-testid="upload_file_button"]'))
    if r1 and r1.get("w", 0) > 0:
        page_click_rect(conn, r1)
        time.sleep(1.0)
        # It may open a small popup menu containing an upload item -> click that item if present
        r_menu = eval_js(conn, """
(() => {
  const els = [...document.querySelectorAll('[role="menuitem"], [role="option"], button, div')].filter(e => {
    const r = e.getBoundingClientRect();
    const t = (e.innerText || '').trim();
    return r.width > 20 && r.height > 10 && r.height < 80 && t.length > 3 && t.length < 20 && t.startsWith('上传文件');
  });
  if (!els.length) return null;
  const el = els[els.length - 1];
  const r = el.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""")
        if r_menu:
            page_click_rect(conn, r_menu)
            time.sleep(1.5)
            return True

    # 2) Cloud / agent mode: open '@' suggestion menu and click '上传文件或图片' option
    eval_js(conn, """
(() => {
  const ed = document.querySelector('.ProseMirror[contenteditable="true"]') || document.querySelector('[contenteditable="true"]');
  if (!ed) return false;
  ed.focus();
  return true;
})()
""")
    conn.call("Input.insertText", {"text": "@"}, timeout=10)
    time.sleep(1.5)
    r2 = eval_js(conn, """
(() => {
  const opts = [...document.querySelectorAll('[role="option"], [role="menuitem"]')].filter(e => e.getBoundingClientRect().width > 0);
  const t = opts.find(e => (e.innerText||'').trim().startsWith('上传文件或图片')) || opts.find(e => (e.innerText||'').includes('上传文件'));
  if (!t) return null;
  const r = t.getBoundingClientRect();
  return {x: r.left + r.width/2, y: r.top + r.height/2};
})()
""")
    if r2:
        page_click_rect(conn, r2)
        time.sleep(1.5)
    # Clean the '@' trigger char out of editor (never leave stray text)
    eval_js(conn, """
(() => {
  const ed = document.querySelector('.ProseMirror[contenteditable="true"]') || document.querySelector('[contenteditable="true"]');
  if (ed && (ed.innerText || '').replace(/\\s+/g, '') === '@') {
    ed.focus();
    document.execCommand('selectAll', false, null);
    document.execCommand('delete', false, null);
  }
  return true;
})()
""")
    time.sleep(0.5)
    return bool(r2)


def _set_files_via_object_id(conn, abs_files):
    """Pick the captured file input (prefer one accepting all file extensions) and pass files via objectId."""
    # Prefer last captured input (the one actually clicked by upload action)
    for expr in ("window.__bridgeFileInput", "(window.__bridgeFileInputs && window.__bridgeFileInputs[window.__bridgeFileInputs.length-1])", "document.querySelector('input[type=\"file\"]')"):
        try:
            r = conn.call("Runtime.evaluate", {"expression": expr, "returnByValue": False}, timeout=8)
            obj = r.get("result") or {}
            obj_id = obj.get("objectId")
            if obj_id and obj.get("subtype") == "node":
                conn.call("DOM.setFileInputFiles", {"files": abs_files, "objectId": obj_id}, timeout=30)
                time.sleep(1.5)
                cnt = eval_js(conn, f"((() => {{ const ins = document.querySelectorAll('input[type=\"file\"]'); return window.__bridgeFileInput ? window.__bridgeFileInput.files.length : (ins[0] ? ins[0].files.length : 0); }})())")
                if cnt and int(cnt) >= 1:
                    return True
        except Exception:
            continue
    return False


def upload_files(conn, files):
    """Upload local files to Doubao WITHOUT DOM.setInterceptFileChooserDialog (removed in new Chromium).

    Strategy A (preferred): directly set files on existing hidden <input type="file"> via DOM.setFileInputFiles (nodeId).
    Strategy B: hook HTMLInputElement.prototype.click to capture React-created file input without opening OS dialog,
                then DOM.setFileInputFiles via objectId (works in both 对话 and 工作·云电脑 modes).
    Strategy C (last resort): Browser.setInterceptFileChooserDialog (Browser domain in new Chromium).
    """
    if not files:
        return {"ok": True, "count": 0, "method": "none"}
    abs_files = [os.path.abspath(str(f)) for f in files]
    missing = [f for f in abs_files if not os.path.isfile(f)]
    if missing:
        raise RuntimeError("附件文件不存在：" + ", ".join(missing))
    total_bytes = sum(os.path.getsize(f) for f in abs_files)

    conn.call("Page.enable")
    conn.call("DOM.enable")
    try:
        conn.call("Runtime.enable")
    except Exception:
        pass

    # ---- Strategy A: existing hidden <input type="file"> in DOM ----
    try:
        doc = conn.call("DOM.getDocument", {"depth": 0})
        root_id = doc["root"]["nodeId"]
        nodes = conn.call("DOM.querySelectorAll", {"nodeId": root_id, "selector": 'input[type="file"]'}).get("nodeIds", [])
        for nid in nodes:
            try:
                conn.call("DOM.setFileInputFiles", {"files": abs_files, "nodeId": nid}, timeout=30)
                time.sleep(1.5)
                cnt = eval_js(conn, "(() => { const ins = document.querySelectorAll('input[type=\"file\"]'); let m = 0; ins.forEach(i => { if (i.files.length > m) m = i.files.length; }); return m; })()") or 0
                if int(cnt) >= 1:
                    _wait_files_uploaded(conn, total_bytes, len(abs_files))
                    return {"ok": True, "count": len(abs_files), "method": "direct_input_node"}
            except Exception:
                continue
    except Exception:
        pass

    # ---- Strategy B: hook prototype click + trigger upload menu + objectId injection ----
    try:
        _install_file_click_hook(conn)
        try:
            _trigger_upload_menu_for_hook(conn)
            time.sleep(1.0)
            ok_b = _set_files_via_object_id(conn, abs_files)
            if ok_b:
                _wait_files_uploaded(conn, total_bytes, len(abs_files))
                return {"ok": True, "count": len(abs_files), "method": "hooked_input_objectid"}
        finally:
            _restore_file_click_hook(conn)
    except Exception:
        try:
            _restore_file_click_hook(conn)
        except Exception:
            pass

    # ---- Strategy C: Browser-domain interception fallback (never call DOM.setInterceptFileChooserDialog) ----
    try:
        conn.call("Browser.setInterceptFileChooserDialog", {"enabled": True})
        while True:
            try:
                conn.events.get_nowait()
            except queue.Empty:
                break
        _trigger_upload_menu_for_hook(conn)
        deadline = time.time() + 8
        ev = None
        while time.time() < deadline:
            try:
                m = conn.events.get(timeout=max(0.1, deadline - time.time()))
                if m.get("method") == "Page.fileChooserOpened":
                    ev = m.get("params", {})
                    break
            except queue.Empty:
                break
        if ev and (ev.get("backendNodeId") or ev.get("nodeId")):
            p = {"files": abs_files}
            if ev.get("backendNodeId"):
                p["backendNodeId"] = ev["backendNodeId"]
            else:
                p["nodeId"] = ev["nodeId"]
            conn.call("DOM.setFileInputFiles", p)
            _wait_files_uploaded(conn, total_bytes, len(abs_files))
            return {"ok": True, "count": len(abs_files), "method": "browser_intercept"}
    except Exception:
        pass
    finally:
        try:
            conn.call("Browser.setInterceptFileChooserDialog", {"enabled": False})
        except Exception:
            pass

    raise RuntimeError("附件上传失败：已尝试隐藏 input 直传、原型拦截与 Browser 域拦截均未成功挂载到豆包输入框（已取消本次发送，避免不带附件空跑）。")


def _select_skill_chip(conn, task_type):
    if not task_type or task_type in ("chat", "auto", "text"):
        return False
    target_label = {"image": "图片生成", "video": "视频生成", "ppt": "PPT 生成"}.get(task_type, "")
    if not target_label:
        return False
    try:
        rect = eval_js(conn, f"""
(() => {{
  const root = document.querySelector('[data-testid="chat_input"]') || document.body;
  const btns = [...root.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width >= 10);
  // Prefer dedicated skill bar button with exact textContent label
  let hit = btns.find(b => (b.getAttribute('data-testid') || '').startsWith('skill_bar_button_') && ((b.textContent || '').trim() === {json.dumps(target_label)}));
  if (!hit) hit = btns.find(b => ((b.textContent || '').trim() === {json.dumps(target_label)}));
  if (!hit) hit = btns.find(b => (((b.innerText || '') + ' ' + (b.textContent || '')).trim()).includes({json.dumps(target_label)}) && (b.textContent || '').trim().length < 20);
  if (!hit) return null;
  hit.scrollIntoView({{block: 'center'}});
  const r = hit.getBoundingClientRect();
  if (r.width < 10) return null;
  return {{x: r.left + r.width/2, y: r.top + r.height/2}};
}})()
""")
        if rect:
            page_click_rect(conn, rect)
            # Wait until skill mode UI is mounted AND a fresh visible ProseMirror editor is ready (editor DOM is rebuilt on switch!)
            deadline = time.time() + 10
            while time.time() < deadline:
                time.sleep(0.6)
                ok_ready = eval_js(conn, f"""
(() => {{
  const ci = document.querySelector('[data-testid="chat_input"]');
  if (!ci) return false;
  const txt = (ci.innerText || '').replace(/\\s+/g, '');
  const kw = {json.dumps(target_label.replace(" 生成", ""))};
  const ed = ci.querySelector('.ProseMirror[contenteditable="true"]') || ci.querySelector('[contenteditable="true"]');
  const r = ed ? ed.getBoundingClientRect() : {{width: 0}};
  return r.width > 40 && (txt.includes(kw) || txt.includes('Seedream') || txt.includes('生成'));
}})()
""")
                if ok_ready:
                    time.sleep(0.8)  # settle after re-mount
                    return True
            return True
    except Exception:
        pass
    return False


def _compose_prompt(question, context="", output_requirement="", files=None, task_type="chat", no_preamble=False):
    parts = []
    if no_preamble:
        parts.append("【格式硬要求】不要输出任何开场白或计划说明，第一行直接输出正式结论正文。")
    if task_type == "image":
        parts.append("【图片生成任务】请调用豆包图片生成能力，直接生成符合要求的图片，不要只给文字提示词。")
    elif task_type == "video":
        parts.append("【视频生成任务】请调用豆包视频生成能力，直接生成符合要求的视频，不要只给脚本。")
    elif task_type == "ppt":
        parts.append("【PPT生成任务】请调用豆包 PPT 技能，直接制作完整幻灯片并交付可下载的 PPT 文件或在线文档链接。")
    elif task_type == "html":
        parts.append("【HTML网页开发任务】请调用豆包 HTML / 单页网页开发技能，直接产出完整可独立运行的单文件 HTML 网页，优先交付可下载的 .html 文件（若附带完整 HTML 源码请放在单个代码块中完整给出，不要省略），包含全部 CSS 与 JS，不要只写大纲或片段。")
    parts.append(question)
    if context:
        parts.append(f"【背景与上下文（来自 WorkBuddy 协同任务）】\n{context}")
    if task_type in ("image", "video"):
        clean_req = output_requirement or ""
        if "无水印" not in clean_req:
            clean_req = (clean_req + "\n" if clean_req else "") + "画面纯净无水印，不要添加任何平台水印、品牌标识或署名文字。"
        output_requirement = clean_req
    if output_requirement:
        parts.append(f"【期望交付与输出要求】\n{output_requirement}")
    if files:
        names = "、".join(os.path.basename(str(f)) for f in files)
        parts.append(f"【随附资料文件】\n随消息附带 {len(files)} 个文件（{names}），请读取并基于附件实际内容分析，不要凭空猜测附件内容。")
    parts.append("【执行要求】请一次性给出完整最终交付内容，不要中途反问等待确认（信息不足处可基于合理假设完成并在末尾简要标注假设），不要只输出计划或大纲。")
    return "\n\n".join(parts)


def submit_one(spec, remaining_before=None, task_id=None):
    cfg = store.get_config()
    task_id = task_id or str(uuid.uuid4())
    question = str(spec.get("question") or "").strip()
    context = spec.get("context") or ""
    out_req = spec.get("output_requirement") or ""
    files = spec.get("files") or []
    model = spec.get("model") if spec.get("model") is not None else (cfg.get("default_model") or "")
    project_name = spec.get("project_name") if spec.get("project_name") is not None else (cfg.get("project_name") or "")
    target = spec.get("target") or cfg.get("default_target") or "main"
    new_session = bool(spec.get("new_session", False))
    task_type = spec.get("task_type") or "chat"

    m_low = (str(model or "") + " " + str(spec.get("task_kind") or "")).lower()
    no_pre = (task_type not in ("image", "video", "ppt")) and (
        (not m_low.strip()) or ("pro" in m_low) or ("max" in m_low) or (spec.get("task_kind") in ("review", "math_hard", "deep_plan"))
    )
    full_prompt = _compose_prompt(question, context, out_req, files, task_type, no_preamble=no_pre)
    marker = _compact(question)[:22]

    target_note = ""
    init_cid = ""
    if target == "main" and not new_session:
        url = resolve_project_main(project_name) if project_name else (cfg.get("project_main_url") or "")
        if not url:
            url = BASE_CHAT
            if project_name:
                target_note = f"未在侧边栏找到项目「{project_name}」，已发至普通新对话（可在软件设置中绑定正确项目）。"
        target_note = target_note or f"目标：{project_name + ' 主对话' if project_name else '豆包主对话'}"
        init_cid = _extract_conv_id(url)
    else:
        url = BASE_CHAT
        target_note = f"并行子会话（项目：{project_name or '默认空间'}）"

    # Account safety gate (cooldown & conservative hourly cap) — fast local check before touching browser
    _g_ok, _g_err = guardrails.check_dispatch_gate(1)
    if not _g_ok:
        return {"id": None, "title": question[:60], "status": "blocked_by_guardrail", **_g_err}

    # Serialize (create session + type + send + get formal URL) across threads AND processes.
    # Reply monitoring happens AFTER releasing this lock so multiple sessions still run in parallel.
    with submit_session_lock():
        guardrails.wait_min_interval_in_lock()
        conn, lock, tid = open_page(None, new_tab=True, background=True)
        try:
            with lock:
                navigate_to(conn, url, timeout=40)
                if not is_logged_in(conn):
                    return {
                        "id": None, "ok": False, "needs_login": True, "status": "needs_login",
                        "error": "网页持久会话未登录，需登录一次（调用 control(action='login') 后扫码一次即可长期免登）。",
                        "session_url": url,
                    }
                # Risk control check: detect captcha / security verify overlays before hammering
                try:
                    has_verify = eval_js(conn, r"""(() => { const t = (document.body ? document.body.innerText : '').slice(0, 2500); return /安全验证|人机验证|拖动滑块|完成拼图/.test(t) && Boolean(document.querySelector('[class*=verify], [class*=captcha], [id*=captcha]')); })()""")
                    if has_verify:
                        _cd = guardrails.trigger_cooldown(30, "派发时检测到豆包人机安全验证，自动冻结 30 分钟保护账号")
                        return {"id": None, "ok": False, "needs_human_verify": True, "status": "needs_human_verify", "cooldown_minutes": 30, "cooldown_until": _cd["cooldown_until"], "error": "豆包触发了人机安全校验。已自动开启 30 分钟冷却保护（避免加重风控）。请先在软件点「打开登录窗口/打开项目主对话」手动完成一次滑块验证，再在设置页解除冷却。", "session_url": url}
                except Exception:
                    pass
                # Anti-bot pacing: small pause after page load before interacting
                _rand_sleep(1.0, 2.2)

                if target != "main" or new_session:
                    _try_select_project_for_new(conn, project_name)

                if (target != "main" or new_session) and not spec.get("local_env") and task_type not in ("image", "video", "ppt"):
                    sw = switch_work_env(conn, "云电脑")
                    if not sw:
                        target_note += "（提示：自动切工作·云电脑模式未确认成功）"
                model_res = set_model(conn, model) if model else {"skipped": True}
                model_used = get_model_info(conn).get("model_first", "")
                if model and not model_res.get("skipped") and not _model_title_matches(model_used, model):
                    return {"id": None, "ok": False, "status": "model_select_failed", "needs_login": False,
                            "error": f"指定模型「{model}」未能切换生效（当前仍为「{model_used}」），为避免用错模型扣积分已取消发送，未向豆包发出任何消息。",
                            "session_url": url}

                # Clear editor text before skill mount
                eval_js(conn, """
(() => {
  const ed = document.querySelector('[data-testid="chat_input_input"] .ProseMirror') || document.querySelector('.ProseMirror[contenteditable="true"]');
  if (!ed) return false;
  ed.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  return true;
})()
""")
                time.sleep(0.3)

                upload_info = {"count": 0, "method": "none"}
                if files:
                    upload_info = upload_files(conn, files)
                files_note = f"附件:已上传{upload_info.get('count', len(files))}个({upload_info.get('method', '')})" if files else ""

                skill_req = str(spec.get("skill") or spec.get("plugin") or "").strip()
                skill_sel_note = ""
                if skill_req:
                    import skill_plugin
                    sr = skill_plugin.select_skill(conn, skill_req)
                    skill_sel_note = sr.get("message") or ""
                    if sr.get("mode") == "prompt_directive":
                        full_prompt = (
                            f"【指定技能/插件调用要求】本次任务请优先调用并使用你已安装/可用的技能或插件「{skill_req}」来处理，"
                            f"不要只用通用文本替代；若该插件当前未连接/需要用户额外授权导致无法调用，请在回复中明确说明需要授权哪个插件。\n\n"
                            + full_prompt
                        )
                else:
                    _select_skill_chip(conn, task_type)

                # Focus editor and collapse cursor to END (never select-all chip nodes!)
                eval_js(conn, """
(() => {
  const ed = document.querySelector('[data-testid="chat_input_input"] .ProseMirror') || document.querySelector('.ProseMirror[contenteditable="true"]') || document.querySelector('[contenteditable="true"]');
  if (!ed) return false;
  ed.focus();
  const sel = window.getSelection();
  const r = document.createRange();
  r.selectNodeContents(ed);
  r.collapse(false);
  sel.removeAllRanges();
  sel.addRange(r);
  return true;
})()
""")
                time.sleep(random.uniform(0.3, 0.7))
                # Human-like chunked input for very long prompts (paste-style chunks)
                if len(full_prompt) > 1200:
                    step = max(400, len(full_prompt) // 6)
                    for idx in range(0, len(full_prompt), step):
                        conn.call("Input.insertText", {"text": full_prompt[idx:idx + step]}, timeout=30)
                        time.sleep(random.uniform(0.15, 0.35))
                else:
                    conn.call("Input.insertText", {"text": full_prompt}, timeout=30)
                time.sleep(0.5)

                # Verify text actually landed in the LIVE editor (skill-mode switch may rebuild nodes)
                for _try in range(3):
                    landed = eval_js(conn, r"""(() => { const ci = document.querySelector('[data-testid="chat_input"]') || document; const ed = ci.querySelector('.ProseMirror[contenteditable="true"]') || ci.querySelector('[contenteditable="true"]'); return ed ? (ed.innerText || '').trim().length : 0; })()""") or 0
                    if int(landed) >= 4:
                        break
                    # Re-focus freshly mounted editor and re-insert
                    eval_js(conn, r"""(() => { const ci = document.querySelector('[data-testid="chat_input"]') || document; const ed = ci.querySelector('.ProseMirror[contenteditable="true"]') || ci.querySelector('[contenteditable="true"]'); if (!ed) return false; ed.focus(); const sel = window.getSelection(); const r = document.createRange(); r.selectNodeContents(ed); r.collapse(false); sel.removeAllRanges(); sel.addRange(r); return true; })()""")
                    time.sleep(0.4)
                    conn.call("Input.insertText", {"text": full_prompt[:8000]}, timeout=30)
                    time.sleep(0.8)

                # Simulate reviewing prompt briefly before hitting send
                _rand_sleep(0.8, 1.6)

                # Send button mounts ONLY after editor has text (verified on Doubao web); poll for it up to 6s
                send_rect = None
                sdead = time.time() + 6
                while time.time() < sdead:
                    send_rect = eval_js(conn, _center_of_selector('[data-testid="chat_input_send_button"]'))
                    if send_rect and send_rect.get("w", 0) > 0:
                        break
                    time.sleep(0.5)
                if send_rect and send_rect.get("w", 0) > 0:
                    page_click_rect(conn, send_rect)
                else:
                    for t in ("keyDown", "keyUp"):
                        conn.call("Input.dispatchKeyEvent", {"type": t, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13}, timeout=10)

                # Wait for Doubao SPA route to move from local_ draft to a UNIQUE formal /chat/<digits> URL.
                # Never persist a local_ URL, initial draft CID, or a CID already claimed by another task.
                def _is_fresh_session(u):
                    cid_cand = _extract_conv_id(u or "")
                    if not cid_cand:
                        return False
                    if init_cid and cid_cand == init_cid:
                        return False
                    try:
                        if db.session_id_claimed(cid_cand, within_hours=24):
                            return False
                    except Exception:
                        pass
                    return True

                cur_url = eval_js(conn, "location.href") or url
                formal_url = ""
                t_url0 = time.time()
                deadline = t_url0 + 55
                while time.time() < deadline:
                    time.sleep(1.0)
                    cur_url = eval_js(conn, "location.href") or cur_url
                    ed_text = eval_js(conn, r"""document.querySelector('[data-testid="chat_input_input"]')?.innerText?.trim() || document.querySelector('.ProseMirror')?.innerText?.trim() || ''""") or ""
                    editor_cleared = not (ed_text and ed_text[:20] in full_prompt[:40])
                    if _is_fresh_session(cur_url) and (editor_cleared or time.time() - t_url0 > 10):
                        time.sleep(1.5)  # confirm URL is stable after replaceState
                        stable_url = eval_js(conn, "location.href") or cur_url
                        if _extract_conv_id(stable_url) == _extract_conv_id(cur_url) and _is_fresh_session(stable_url):
                            formal_url = stable_url
                            break

                if not formal_url:
                    # Fallback: locate own conversation in sidebar by distinctive opening + tail probes
                    formal_url = _find_formal_url_in_sidebar(
                        None, question, exclude_cids=[init_cid] if init_cid else [], outer_conn=conn
                    )
                if formal_url and not _is_fresh_session(formal_url):
                    formal_url = ""
                if not formal_url:
                    # Never persist an unverified root/local_ URL as a real dispatched task (caused P0-2 / false ghost tasks)
                    return {
                        "id": None, "ok": False, "status": "submit_unverified",
                        "error": "未确认消息成功进入豆包正式会话（未检测到正式会话 ID，已取消本次任务登记避免产生空壳任务）。请重试一次或检查豆包页面状态。",
                        "session_url": cur_url,
                    }

                final_url = formal_url
                cid = _extract_conv_id(final_url)
                rec = {
                    "id": task_id, "ok": True, "status": "running", "settled": False,
                    "title": (spec.get("title") or question).replace("\n", " ")[:60],
                    "skill_note": skill_sel_note,
                    "question": question, "context": context, "output_requirement": out_req,
                    "files": files, "model": model, "model_requested": model or "默认（跟随当前）",
                    "model_used": model_used, "channel": "web",
                    "target": target, "project_name": project_name,
                    "session_url": final_url, "session_id": cid or final_url,
                    "prompt_marker": marker, "remaining_before": remaining_before,
                    "model_set_note": ("已核验模型: " + model_used) + ((" | " + str(model_res.get("note"))) if model_res.get("note") and not model_res.get("skipped") else "") + (" | " + target_note if target_note else "") + (" | 技能/插件: " + skill_sel_note if skill_sel_note else "") + (" | " + files_note if files_note else ""),
                    "deliverables_dir": spec.get("output_dir") or cfg.get("deliverables_dir"),
                }
                db.insert_task(rec)
                guardrails.record_session_created()
                # Random spacing between successive session creations (anti risk-control)
                time.sleep(random.uniform(2.0, 4.5) if not store.get_config().get("conservative_mode") else 1.0)
                return rec
        finally:
            try:
                close_page_by_id(tid)
            except Exception:
                pass


def _find_formal_url_in_sidebar(conn=None, question_text="", exclude_cids=None, outer_conn=None):
    """Locate this task's own formal /chat/<digits> conversation in the sidebar.

    Fixes v3.3.2 parallel collision bug:
      - Never navigate the outer submit tab `conn`; always drive our own c_conn tab.
      - Skip CIDs already bound to other recent tasks in SQLite (1 task = 1 chat CID).
      - Match BOTH opening and tail probes of `question_text` inside the first user bubble
        (not a shared 14-char prefix), so similar prompts never cross-match.
    """
    exclude_cids = set(str(c) for c in (exclude_cids or []) if c)
    drv_conn = outer_conn or conn
    q_norm = _compact(question_text or "")
    if not q_norm or drv_conn is None:
        return ""
    # Distinctive probes: opening 20 chars, middle 20 chars, tail 22 chars
    probes = [q_norm[:20]]
    mid = max(0, len(q_norm) // 2 - 10)
    probes.append(q_norm[mid:mid + 20])
    if len(q_norm) > 22:
        probes.append(q_norm[-22:])
    probes = [p for p in dict.fromkeys(probes) if len(p) >= 10]

    try:
        hrefs = eval_js(drv_conn, r"""
(() => {
  [...document.querySelectorAll('div[class*="project-row"] button[aria-expanded="false"]')].forEach(b => { try { b.click(); } catch(e){} });
  const links = [...document.querySelectorAll('a[href*="/chat/"]')].map(a => a.getAttribute('href')).filter(h => /\/chat\/\d{6,}/.test(h || ''));
  return [...new Set(links)].slice(0, 20);
})()
""") or []
    except Exception:
        hrefs = []
    cids = []
    for h in hrefs:
        cid = _extract_conv_id(h)
        if not cid or cid in exclude_cids or cid in cids:
            continue
        try:
            if db.session_id_claimed(cid, within_hours=24):
                continue
        except Exception:
            pass
        cids.append(cid)

    for cid in cids[:12]:
        c_conn, l_lock, t_id = None, None, None
        try:
            c_conn, l_lock, t_id = open_page("https://www.doubao.com/chat/" + cid, new_tab=True, background=True)
            with l_lock:
                time.sleep(1.5)
                first_user_js = r"""
(() => {
  const items = [...document.querySelectorAll('[data-message-id]')];
  for (const el of items) {
    const cls = (el.className || '').toString();
    if (cls.includes('justify-end')) return el.innerText || '';
  }
  return '';
})()
"""
                user_txt = eval_js(c_conn, first_user_js, timeout=20) or ""
                u_norm = _compact(user_txt)
                if len(u_norm) < 10:
                    # Page may still be hydrating; one short retry
                    time.sleep(2.0)
                    user_txt = eval_js(c_conn, first_user_js, timeout=20) or ""
                    u_norm = _compact(user_txt)
                if not u_norm:
                    continue
                # Require opening probe + at least one independent mid/tail probe (when prompt is long enough)
                hit_open = probes[0] in u_norm
                extra_hits = sum(1 for p in probes[1:] if p in u_norm)
                need_extra = 1 if len(probes) > 1 else 0
                if hit_open and extra_hits >= need_extra:
                    still_free = True
                    try:
                        if db.session_id_claimed(cid, within_hours=24):
                            still_free = False
                    except Exception:
                        pass
                    if still_free and cid not in exclude_cids:
                        return "https://www.doubao.com/chat/" + cid
        except Exception:
            pass
        finally:
            if t_id:
                try:
                    close_page_by_id(t_id)
                except Exception:
                    pass
    return ""


def _try_select_project_for_new(conn, project_name):
    if not project_name:
        return False
    cur = eval_js(conn, f"Boolean((document.querySelector('[data-testid=\"chat_input\"]')?.innerText || '').includes({json.dumps(project_name)}))")
    if cur:
        return True
    try:
        rect = eval_js(conn, """
(() => {
  const root = document.querySelector('[data-testid="chat_input"]');
  if (!root) return null;
  const cand = [...root.querySelectorAll('button, [role="button"], div')].find(e => (e.innerText || '').trim() === '项目' || (e.getAttribute('aria-label') || '') === '项目');
  if (!cand) return null;
  const r = cand.getBoundingClientRect();
  return {x: r.left + r.width/2, y: r.top + r.height/2};
})()
""")
        if not rect:
            return False
        page_click_rect(conn, rect)
        time.sleep(1.0)
        pos = eval_js(conn, f"""
(() => {{
  const items = [...document.querySelectorAll('[role="menuitem"], [role="option"]')];
  const hit = items.find(e => (e.innerText || '').includes({json.dumps(project_name)}));
  if (!hit) return null;
  const r = hit.getBoundingClientRect();
  return {{x: r.left + r.width/2, y: r.top + r.height/2}};
}})()
""")
        if pos:
            page_click_rect(conn, pos)
            time.sleep(0.8)
            return True
    except Exception:
        pass
    return False


_READ_JS = r"""
((args) => {
  const marker = (args.marker || '').replace(/\s+/g, '');
  const normNoSpace = s => (s || '').replace(/\s+/g, '');
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const thinkSel = '[class*="reasoning"], [data-testid*="reasoning"], [class*="thinking"], [data-testid*="thinking"], [class*="think_chain"]';
  const inThinking = el => { try { return Boolean(el.closest(thinkSel)); } catch (e) { return false; } };

  let turns = [...document.querySelectorAll('[data-testid="union_message"]')].map(el => ({
    el,
    kind: el.querySelector('[data-testid="send_message"]') ? 'user' : (el.querySelector('[data-testid="receive_message"]') ? 'ai' : 'other')
  }));
  if (!turns.some(t => t.kind === 'user')) {
    turns = [...document.querySelectorAll('[data-testid="send_message"], [data-testid="receive_message"]')].map(el => ({
      el,
      kind: el.getAttribute('data-testid') === 'send_message' ? 'user' : 'ai'
    }));
  }

  let userIdx = -1;
  if (marker) {
    for (let i = turns.length - 1; i >= 0; i--) {
      if (turns[i].kind === 'user' && normNoSpace(turns[i].el.textContent || '').includes(marker)) { userIdx = i; break; }
    }
    if (userIdx < 0 && marker.length > 12) {
      const shortM = marker.slice(0, 12);
      for (let i = turns.length - 1; i >= 0; i--) {
        if (turns[i].kind === 'user' && normNoSpace(turns[i].el.textContent || '').includes(shortM)) { userIdx = i; break; }
      }
    }
  }
  const userTurnCount = turns.filter(t => t.kind === 'user').length;
  if (userIdx < 0 && userTurnCount === 1) userIdx = turns.findIndex(t => t.kind === 'user');

  let replyEl = null;
  if (userIdx >= 0) {
    for (let i = userIdx + 1; i < turns.length; i++) {
      if (turns[i].kind === 'ai') { replyEl = turns[i].el; break; }
      if (turns[i].kind === 'user' && i > userIdx) break;
    }
  }
  if (!replyEl) return {found: false, userTurnCount, msgCount: turns.length};

  const bar = replyEl.querySelector('[data-testid="message_action_bar"]');
  const barText = bar ? (bar.innerText || '').trim() : '';
  const hasCopy = Boolean(replyEl.querySelector('[data-testid="message_action_copy"], [data-testid="message_action_regenerate"]'));
  const costTag = (/(?:额度)?消耗\s*[:：]?\s*[\d.]+|免费/.test(barText));

  // Thinking chain text (tracked separately so growing reasoning resets quiet timer and is NOT mixed into reply_text)
  const thinkEls = [...replyEl.querySelectorAll(thinkSel)].filter(e => !e.querySelector(thinkSel));
  let thinkingText = thinkEls.map(e => (e.innerText || '').trim()).filter(Boolean).join('\n');

  let mb = [...replyEl.querySelectorAll('.flow-markdown-body')].filter(e => !inThinking(e));
  const leaf = mb.filter(b => !mb.some(o => o !== b && b.contains(o)));
  mb = leaf.length ? leaf : mb;
  let text = mb.map(e => (e.innerText || '').trim()).filter(Boolean).join('\n\n');
  if (!text) {
    const tcs = [...replyEl.querySelectorAll('[data-testid="message_text_content"]')].filter(e => !inThinking(e));
    text = tcs.map(e => (e.innerText || '').trim()).filter(Boolean).join('\n\n');
  }
  if (!text) {
    const rc = replyEl.querySelector('[data-testid="receive_message"]') || replyEl;
    const clone = rc.cloneNode(true);
    clone.querySelectorAll(thinkSel + ', [data-testid="message_action_bar"]').forEach(n => n.remove());
    let raw = (clone.innerText || '');
    if (barText) raw = raw.replace(barText, '');
    raw = raw.replace(/^(已处理\s*[\d.]+\s*秒\n?[^\n]*\n?)+/, '').trim();
    text = raw;
  }

  const pageText = document.body ? (document.body.innerText || '') : '';
  let stopBtn = Boolean(document.querySelector('[data-testid="chat_input_stop_button"], [data-testid*="stop_button"], [data-testid*="stop-generate"], button[aria-label*="停止"]'));
  if (!stopBtn) {
    stopBtn = [...document.querySelectorAll('button, [role="button"], div, span')].some(e => {
      if (e.children.length > 3) return false;
      const t = (e.textContent || '').trim();
      if (t !== '停止生成' && t !== '停止') return false;
      if (!vis(e)) return false;
      const r = e.getBoundingClientRect();
      return r.top > window.innerHeight * 0.4;
    });
  }
  const thinkingActive = [...replyEl.querySelectorAll('div, span, button')].some(e => {
    if (!vis(e) || e.children.length > 4) return false;
    const t = (e.textContent || '').replace(/\s+/g, '');
    if (!t || t.length > 24 || t.startsWith('已思考')) return false;
    return /^(正在思考|正在深度思考|深度思考中|思考中|正在推理|推理中|正在分析中)/.test(t);
  });
  const statusOnly = /^已处理\s*[\d.]+\s*秒/.test(text) && !costTag && !hasCopy;

  const links = [];
  const seen = new Set();
  for (const a of replyEl.querySelectorAll('a[href]')) {
    if (inThinking(a)) continue;
    const h = a.href || '';
    if (h.startsWith('http') && !seen.has(h)) { seen.add(h); links.push({text: (a.innerText || '').trim().slice(0, 120), href: h}); }
  }
  const imgs = [];
  for (const img of replyEl.querySelectorAll('img[src]')) {
    if ((img.naturalWidth || 0) >= 80 && img.src.startsWith('http') && !imgs.includes(img.src)) imgs.push(img.src);
  }
  const vids = [];
  for (const v of replyEl.querySelectorAll('video[src], video source[src]')) {
    if (v.src && !vids.includes(v.src)) vids.push(v.src);
  }
  return {
    found: true, text, bar_text: barText, timer_tag: (pageText.match(/已处理\s*([\d.]+)\s*秒/) ? pageText.match(/已处理\s*([\d.]+)\s*秒/)[1] : ''), links, images: imgs.slice(0, 12), videos: vids.slice(0, 5),
    has_action_ui: Boolean(hasCopy || barText || costTag || links.length || imgs.length || vids.length),
    has_final_bar: Boolean(hasCopy || costTag),
    thinking_len: thinkingText.length, thinking_tail: thinkingText.slice(-100),
    thinking_active: Boolean(thinkingActive),
    generating: Boolean(stopBtn || statusOnly || thinkingActive),
    msgCount: turns.length, userTurnCount
  };
})(%s)
"""


def read_state(conn, session_url, marker):
    cur = eval_js(conn, "location.href", timeout=10) or ""
    cid_target = _extract_conv_id(session_url)
    if cid_target and _extract_conv_id(cur) != cid_target:
        navigate_to(conn, session_url, wait_editor=False, timeout=30)
    return eval_js(conn, _READ_JS % json.dumps({"marker": marker or ""}, ensure_ascii=False), timeout=20) or {"found": False}


def recover_session_url(rec):
    """Recover the real formal /chat/<digits> URL for a task whose stored URL is local_ or stale (P0-2 / P16)."""
    marker = _compact(rec.get("prompt_marker") or rec.get("question") or "")[:16]
    title_kw = (rec.get("title") or "").replace("\n", " ").strip()[:10]
    if not marker and not title_kw:
        return ""
    conn, lock, tid = open_page(None, new_tab=True, background=True)
    try:
        with lock:
            navigate_to(conn, BASE_CHAT, wait_editor=False, timeout=30)
            time.sleep(3)
            # Exit archived filter if stuck in it
            eval_js(conn, """document.querySelector('[data-testid="conversation-list-v2-clear-archived-filter"]')?.click()""")
            time.sleep(1.5)
            eval_js(conn, """
(() => {
  [...document.querySelectorAll('div[class*="project-row"] button[aria-expanded="false"]')].forEach(b => { try { b.click(); } catch(e){} });
  const sc = [...document.querySelectorAll('div')].filter(d => d.scrollHeight > d.clientHeight + 100 && d.getBoundingClientRect().left < 310 && d.getBoundingClientRect().width > 150 && d.getBoundingClientRect().width < 340);
  if (sc[0]) sc[0].scrollTop = 0;
  return true;
})()
""")
            time.sleep(2)
            hrefs = eval_js(conn, r"""
(() => {
  const links = [...document.querySelectorAll('a[href*="/chat/"]')].map(a => a.getAttribute('href')).filter(h => /\/chat\/\d{6,}/.test(h || ''));
  return [...new Set(links)].slice(0, 45);
})()
""") or []
        # Check candidate conversations (newest first) for our prompt marker
        exclude_cid = _extract_conv_id(rec.get("session_url") or "")
        checked = 0
        for h in hrefs:
            cid = _extract_conv_id(h)
            if not cid or cid == exclude_cid:
                continue
            # Skip configured project main chat
            cfg_main = _extract_conv_id(store.get_config().get("project_main_url") or "")
            if cfg_main and cid == cfg_main:
                continue
            checked += 1
            if checked > 25:
                break
            u_conn, u_lock, u_tid = open_page(None, new_tab=True, background=True)
            try:
                with u_lock:
                    conn.call("Page.navigate", {"url": "https://www.doubao.com/chat/" + cid}, timeout=15)
                    time.sleep(3.2)
                    m_norm = re.sub(r"\s+", "", marker)[:12]
                    found = eval_js(conn, rf"((document.body ? document.body.innerText : '').replace(/\s+/g, '').includes({json.dumps(m_norm)}))")
                    if found:
                        formal = "https://www.doubao.com/chat/" + cid
                        db.update_task(rec["id"], {"session_url": formal, "session_id": cid})
                        return formal
            except Exception:
                pass
            finally:
                if u_tid:
                    try:
                        close_page_by_id(u_tid)
                    except Exception:
                        pass
    finally:
        try:
            close_page_by_id(tid)
        except Exception:
            pass
    return ""


def _download_artifact(url, dest_dir):
    try:
        name = os.path.basename(urllib.parse.urlparse(url).path) or f"file_{uuid.uuid4().hex[:6]}"
        name = re.sub(r'[\\/:*?"<>|]', "_", urllib.parse.unquote(name))
        if "." not in name:
            name += ".jpg"
        dest = os.path.join(dest_dir, name[:90])
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with _NO_PROXY_OPENER.open(req, timeout=45) as r:
            data = r.read(80 * 1024 * 1024)
        with open(dest, "wb") as f:
            f.write(data)
        return dest
    except Exception:
        return None


def _persist_deliverables(rec, result, output_dir=None):
    base = output_dir or rec.get("deliverables_dir") or rec.get("deliverable_dir") or store.get_config().get("deliverables_dir") or os.path.join(os.path.expanduser("~"), "Documents", "豆包协同产出")
    folder = os.path.join(base, time.strftime("%Y%m%d-%H%M", time.localtime(rec.get("created_at") or time.time())) + "-" + re.sub(r'[\\/:*?"<>|\s]+', "_", (rec.get("title") or rec["id"]))[:24])
    os.makedirs(folder, exist_ok=True)

    text = result.get("reply_text") or ""
    links = result.get("links") or []
    local_files = []
    md_path = os.path.join(folder, "回复全文.md")
    dur_total = result.get("total_duration_s") or result.get("duration_s") or 0
    header = (
        f"# {rec.get('title') or '豆包协同产出'}\n\n"
        f"- 任务 ID: `{rec['id']}`\n- 豆包会话: {rec.get('session_url', '')}\n"
        f"- 指定模型: {rec.get('model_requested', '')}（实际: {rec.get('model_used', '')}）\n"
        f"- 本次消耗积分: {result.get('cost_points')}（标签: {result.get('cost_text', '')}）\n"
        f"- 端到端耗时: {dur_total} 秒 | 状态: {'已完成' if result.get('settled') else '仍在处理中'}\n\n---\n\n"
    )
    links_md = "\n".join(f"- [{l.get('text') or l.get('href')}]({l.get('href')})" for l in links)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(header + text + (f"\n\n---\n\n## 相关链接\n{links_md}\n" if links_md else ""))
    local_files.append(md_path)

    summary_path = os.path.join(folder, "结果摘要.md")
    brief = text[:420].strip() + ("..." if len(text) > 420 else "")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"# 结果摘要\n\n- 状态：{'已完成' if result.get('settled') else '处理中'} | 消耗积分：{result.get('cost_points')} | 模型：{rec.get('model_used')}\n\n{brief}\n")
    local_files.append(summary_path)

    # Auto-extract structured JSON into output.json
    try:
        s1, e1 = text.find("["), text.rfind("]")
        s2, e2 = text.find("{"), text.rfind("}")
        candidate = ""
        if 0 <= s1 < e1 and (not (0 <= s2 < e2) or s1 < s2):
            candidate = text[s1:e1 + 1]
        elif 0 <= s2 < e2:
            candidate = text[s2:e2 + 1]
        if candidate:
            parsed = json.loads(candidate)
            jp = os.path.join(folder, "output.json")
            with open(jp, "w", encoding="utf-8") as jf:
                json.dump(parsed, jf, ensure_ascii=False, indent=2)
            local_files.append(jp)
    except Exception:
        pass

    # Auto-extract HTML document from fenced code block into output.html (P17)
    try:
        html_code = ""
        m_html = re.search(r"```html\s*\n([\s\S]*?)</html>", text, re.IGNORECASE)
        if m_html:
            html_code = m_html.group(1).strip()
        else:
            m_doctype = re.search(r"(<!DOCTYPE\s+html[\s\S]*?</html>)", text, re.IGNORECASE)
            if m_doctype:
                html_code = m_doctype.group(1).strip()
        if html_code and "</html>" in html_code.lower():
            if not html_code.lower().startswith("<!doctype"):
                html_code = "<!DOCTYPE html>\n" + html_code
            hp = os.path.join(folder, "output.html")
            with open(hp, "w", encoding="utf-8") as hf:
                hf.write(html_code)
            local_files.append(hp)
    except Exception:
        pass

    direct_ext = (".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".zip", ".csv", ".txt", ".md", ".html", ".htm", ".png", ".jpg", ".jpeg", ".mp4", ".webm")
    dl_count = 0
    for l in links:
        u = l.get("href", "")
        if dl_count >= 12:
            break
        clean = u.split("?")[0].lower()
        # Skip online document/chat web pages (don't download SPA HTML shells)
        if ("larkoffice.com" in u or "feishu.cn" in u) and "/file/" not in u and "/drive/" not in u:
            continue
        if any(x in clean for x in ("/chat/", "/docx/", "/docs/", "/wiki/")) and clean.endswith((".html", ".htm")):
            continue
        if clean.endswith(direct_ext) or "/download" in u or "attachment" in u or "filename=" in u:
            p = _download_artifact(u, folder)
            if p:
                local_files.append(p)
                dl_count += 1
    for u in (result.get("images") or [])[:8]:
        p = _download_artifact(u, folder)
        if p:
            local_files.append(p)
    for u in (result.get("videos") or [])[:4]:
        p = _download_artifact(u, folder)
        if p:
            local_files.append(p)

    with open(os.path.join(folder, "结果元数据.json"), "w", encoding="utf-8") as f:
        json.dump({"task": rec.get("title"), "result": result, "local_files": local_files}, f, ensure_ascii=False, indent=2)
    return local_files, folder


_MONITORING_LOCKS = set()
_MON_LOCK_GUARD = threading.Lock()
_SUBMIT_THREAD_LOCK = threading.RLock()
_CREDIT_CACHE = {"ts": 0, "data": None, "detail_text": "", "detail_ts": 0}
_LOGIN_CACHE = {"ts": 0, "data": None}


def _rand_sleep(a=0.6, b=1.4):
    time.sleep(random.uniform(a, b))


@contextlib.contextmanager
def submit_session_lock(timeout_ms=180000):
    """Cross-process named Mutex + thread lock to serialize session creation / input / send.

    Prevents concurrent dispatch threads/processes from racing Doubao's SPA routing (local_ draft collisions).
    Lock is released right after formal /chat/<digits> URL is obtained; waiting for replies stays parallel.
    """
    with _SUBMIT_THREAD_LOCK:
        handle = None
        acquired = False
        if os.name == "nt":
            try:
                import ctypes
                handle = ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\DoubaoWorkBridgeSubmitLockV23")
                if handle:
                    r = ctypes.windll.kernel32.WaitForSingleObject(handle, timeout_ms)
                    acquired = r in (0, 0x80)  # WAIT_OBJECT_0 or WAIT_ABANDONED
            except Exception:
                handle = None
        try:
            yield
        finally:
            if handle and os.name == "nt":
                try:
                    import ctypes
                    if acquired:
                        ctypes.windll.kernel32.ReleaseMutex(handle)
                    ctypes.windll.kernel32.CloseHandle(handle)
                except Exception:
                    pass


def _neutralize_popups(conn):
    """Block window.open popups in automated background tabs so no foreground Doubao windows pop up."""
    try:
        conn.call("Page.addScriptToEvaluateOnNewDocument", {"source": (
            "window.open = function(){ return null; };"
            "window.__bridgeIsAutoTab = true;"
        )}, timeout=5)
    except Exception:
        pass


import re as _re_pre
_PLAN_PAT = _re_pre.compile(
    r"(我会先|我会按|我将先|我将按|接下来我|下面我(先|将|来)?|让我先|首先我|我先来|我先从|按以下(步骤|顺序)|分几步来|分别核对|逐一核对|依次核对|先梳理.{0,12}再|先核对.{0,12}再|本次任务我|好的[，,]\s*我(先|来|将)|明白[，,]\s*我(先|来|将))"
)


def _looks_like_preamble(text):
    """Detect short plan/preamble-only outputs like '我会按原声时间戳分别核对...' (not final answers)."""
    t = (text or "").strip()
    if not t or len(t) >= 110:
        return False
    if len(t) < 80 and _PLAN_PAT.search(t):
        return True
    if len(t) < 45 and ("核对" in t or "计划如下" in t or "步骤" in t):
        return True
    return False


def _monitor_single_task(rec, timeout_s, settle_s, output_dir):
    tid = rec["id"]
    with _MON_LOCK_GUARD:
        if tid in _MONITORING_LOCKS:
            return {"ok": True, "task_id": tid, "status": rec.get("status", "running"), "settled": False, "note": "已有监控线程在处理中"}
        _MONITORING_LOCKS.add(tid)
    try:
        return _monitor_inner(rec, timeout_s, settle_s, output_dir)
    finally:
        with _MON_LOCK_GUARD:
            _MONITORING_LOCKS.discard(tid)


def _monitor_inner(rec, timeout_s, settle_s, output_dir):
    tid = rec["id"]
    mon_start = time.time()
    sess_url = rec.get("session_url") or ""
    if not _extract_conv_id(sess_url):
        recovered = recover_session_url(rec)
        if recovered:
            sess_url = recovered
            rec["session_url"] = recovered

    try:
        conn, lock, page_tid = open_page(None, new_tab=True, background=True)
    except Exception as e:
        return {"task_id": tid, "submitted_ok": True, "completed": False, "status": "running", "error": f"无法打开后台监控标签：{e}", "ok": False}

    last_sig = None
    last_change = time.time()
    last_content_sig = None
    last_content_change = time.time()
    stall_s = max(120.0, float(store.get_config().get("stall_minutes") or 4) * 60.0)
    best = {"found": False, "text": "", "links": []}
    base_timeout = float(timeout_s or 40)
    deadline = time.time() + base_timeout
    grace_extended = False
    settled = False
    base_settle = max(8.0, min(float(settle_s or 8), 30.0))
    recovery_tried = False
    m_chk = ((rec.get("model_used") or "") + " " + (rec.get("model_requested") or "")).lower()
    slow_model = ("pro" in m_chk) or ("max" in m_chk)

    try:
        with lock:
            try:
                if sess_url and _extract_conv_id(sess_url):
                    navigate_to(conn, sess_url, wait_editor=False, timeout=30)
            except Exception:
                pass

            while True:
                if time.time() >= deadline:
                    cur_txt = best.get("text") or ""
                    still_busy = bool(best.get("generating") or best.get("thinking_active"))
                    # Grace extension ONCE when caught in preamble or active deep thinking so we never return 37-char plan as final
                    if not grace_extended and (_looks_like_preamble(cur_txt) or (cur_txt and still_busy)):
                        grace_extended = True
                        deadline = time.time() + max(45.0, min(90.0, base_timeout * 0.6))
                        continue
                    break

                try:
                    cur_href = eval_js(conn, "location.href", timeout=8) or ""
                    cur_cid = _extract_conv_id(cur_href)
                    if cur_cid and cur_cid != _extract_conv_id(sess_url):
                        sess_url = cur_href
                        rec["session_url"] = cur_href
                        db.update_task(tid, {"session_url": cur_href, "session_id": cur_cid})

                    st = read_state(conn, sess_url, rec.get("prompt_marker", "")) if sess_url else {"found": False}
                    if (not st.get("found")) and not recovery_tried and (time.time() - mon_start) > 12:
                        recovery_tried = True
                        recovered = recover_session_url(rec)
                        if recovered and recovered != sess_url:
                            sess_url = recovered
                            rec["session_url"] = recovered
                            navigate_to(conn, sess_url, wait_editor=False, timeout=25)
                            st = read_state(conn, sess_url, rec.get("prompt_marker", ""))
                except Exception:
                    st = {"found": False}

                if st.get("found"):
                    txt = st.get("text") or ""
                    th_len = st.get("thinking_len") or 0
                    sig = (txt, txt[-80:], th_len, st.get("thinking_tail") or "", bool(st.get("generating")), bool(st.get("has_final_bar")), st.get("timer_tag") or "")
                    if sig != last_sig:
                        last_sig = sig
                        last_change = time.time()
                    csig = (txt, th_len, st.get("thinking_tail") or "", st.get("bar_text") or "")
                    if csig != last_content_sig:
                        last_content_sig = csig
                        last_content_change = time.time()
                    best = st
                    quiet = time.time() - last_change
                    is_generating = bool(st.get("generating"))
                    min_quiet = max(base_settle, 12.0) if (slow_model or th_len > 0) else base_settle
                    has_media_out = bool(st.get("images") or st.get("videos"))
                    has_final_ui = bool(st.get("has_final_bar")) or (has_media_out and quiet >= 10.0)
                    preamble = _looks_like_preamble(txt)

                    if (txt or has_media_out) and not is_generating and not st.get("status_only") and not preamble:
                        if (has_final_ui and quiet >= min_quiet) or (quiet >= max(min_quiet, 26.0) and (has_media_out or len(txt) >= 300)):
                            settled = True
                            break
                time.sleep(2.2)

        if (not settled) and not (best.get("text") or "") and not recovery_tried:
            recovered = recover_session_url(rec)
            if recovered and recovered != sess_url:
                sess_url = recovered
                rec["session_url"] = recovered
                navigate_to(conn, sess_url, wait_editor=False, timeout=25)
                time.sleep(2)
                st = read_state(conn, sess_url, rec.get("prompt_marker", ""))
                if st.get("found") and (st.get("text") or st.get("images") or st.get("videos")):
                    best = st
                    if not st.get("generating") and not st.get("thinking_active") and not _looks_like_preamble(st.get("text") or ""):
                        settled = True

        final_text = best.get("text") or ""
        cost_txt = (best.get("bar_text") or "")[:80]
        cost_points = parse_cost_from_text(best.get("bar_text"))
        preamble_only = bool(final_text) and _looks_like_preamble(final_text)
        if settled:
            status = "completed"
        elif preamble_only:
            status = "suspicious_short_reply"
        else:
            status = "failed" if (not best.get("found") and rec.get("status") == "failed") else "timeout_running"

        created_ts = float(rec.get("created_at") or mon_start)
        total_dur = round(max(0.0, time.time() - created_ts), 1)
        mon_dur = round(time.time() - mon_start, 1)
        warn = "豆包目前只抓到简短前导/计划句，正式长正文很可能仍在深度思考生成中。切勿把前导句当最终结论；请继续用相同 task_ids 调 wait 等待完整正文。" if preamble_only else ""

        partial_result = {
            "status": status, "settled": settled, "reply_text": final_text,
            "links": (best.get("links") or [])[:40], "images": best.get("images") or [], "videos": best.get("videos") or [],
            "cost_points": cost_points, "cost_text": cost_txt, "duration_s": total_dur,
            "total_duration_s": total_dur, "gen_duration_s": mon_dur,
        }

        should_save = settled or (len(final_text) > 0 and len(final_text) > len(rec.get("reply_text") or "") and not preamble_only) or bool(best.get("images") or best.get("videos"))
        local_files = rec.get("local_files") or []
        folder = rec.get("deliverable_dir") or ""
        if should_save or not folder:
            local_files, folder = _persist_deliverables(rec, partial_result, output_dir=output_dir)
        media_items = _collect_media_items(local_files, partial_result)
        patch = {
            "status": status, "settled": settled,
            "local_files": local_files,
            "media_json": json.dumps(media_items, ensure_ascii=False),
            "deliverable_dir": folder, "session_url": sess_url, "duration_s": total_dur,
        }
        if final_text:
            patch["reply_text"] = final_text
        if cost_points is not None:
            patch["cost_points"] = cost_points
            patch["cost_text"] = cost_txt
        if settled:
            patch["finished_at"] = time.time()
            patch["error"] = ""
        db.update_task(tid, patch)

        stagnant_s = int(time.time() - last_content_change)
        stalled_suspected = (not settled) and (stagnant_s >= int(stall_s))
        if stalled_suspected and not settled:
            stall_hint = f"卡死看护：连续约 {stagnant_s // 60} 分钟正文/思考内容无变化（状态={status}，未判完成）。建议先实时查看会话，或用 resume_continue 在原会话续写，避免重开新任务重复扣费。"
            try:
                db.update_task(tid, {"error": stall_hint})
            except Exception:
                pass
        return {
            "ok": bool(settled), "submitted_ok": True, "completed": bool(settled),
            "task_id": tid, "status": status, "settled": settled,
            "stalled_suspected": bool(stalled_suspected), "stalled_for_s": stagnant_s,
            "suspicious_short": bool(preamble_only), "warning": warn,
            "title": rec.get("title"), "question": rec.get("question"),
            "session_url": sess_url, "model_requested": rec.get("model_requested"), "model_used": rec.get("model_used"),
            "reply_text": final_text[:14000] + (f"\n...[已截断，完整原文见本地文件：{folder}]" if len(final_text) > 14000 else ""),
            "links": partial_result["links"][:6], "local_files": local_files, "media_items": media_items, "deliverable_dir": folder,
            "cost_points": cost_points if cost_points is not None else (rec.get("cost_points") if settled else None), "cost_text": cost_txt,
            "duration_s": total_dur, "total_duration_s": total_dur, "gen_duration_s": mon_dur,
        }
    except Exception as e:
        db.update_task(tid, {"status": "failed", "error": str(e)})
        return {"ok": False, "submitted_ok": True, "completed": False, "task_id": tid, "status": "failed", "error": str(e)}
    finally:
        try:
            close_page_by_id(page_tid)
        except Exception:
            pass



def _merge_texts(a, b):
    """Concatenate continuation b onto original a, removing overlapping seam text if model repeated tail."""
    a = (a or "").rstrip()
    b = (b or "").lstrip()
    if not a:
        return b
    if not b:
        return a
    max_ov = min(len(a), len(b), 500)
    ov = 0
    for k in range(max_ov, 7, -1):
        if a[-k:] == b[:k]:
            ov = k
            break
    sep = "" if ov > 0 else "\n\n"
    return a + sep + b[ov:]


def _looks_already_complete_note(text):
    t = (text or "").strip()
    return len(t) <= 24 and ("上条已完整" in t or "已完整结束" in t or "已完整" in t)


def resume_continue(parent_task_id, instruction=None, timeout_s=180, settle_s=8, output_dir=None, is_auto=False):
    """Continue a task inside its ORIGINAL Doubao conversation (no new session, no repeated file upload).

    Monitors the new reply turn and merges continuation text onto parent's saved reply.
    Never fabricates a new session URL; refuses if formal session cannot be resolved.
    """
    rec = db.find_task_by_prefix(str(parent_task_id)) if not isinstance(parent_task_id, dict) else parent_task_id
    if not rec:
        return {"ok": False, "error": f"未找到原任务 {parent_task_id}。"}
    orig_tid = rec["id"]

    ok_g, g_err = guardrails.check_dispatch_gate(1)
    if not ok_g:
        return {**g_err, "parent_task_id": orig_tid}

    sess_url = rec.get("session_url") or ""
    if not _extract_conv_id(sess_url):
        recovered = recover_session_url(rec)
        if recovered:
            sess_url = recovered
            db.update_task(orig_tid, {"session_url": sess_url})

    cid_target = _extract_conv_id(sess_url)
    if not cid_target:
        return {"ok": False, "parent_task_id": orig_tid, "error": "未找到该任务对应的豆包正式会话地址（local_ 草稿无法续写，且绝不自动开新会话冒充续写）。"}

    prompt_txt = (instruction or "").strip() or (
        "【断点续写指令】请直接接着你上一条回复的最后一个字继续输出未完成的部分"
        "（从断句处无缝续写，不要重复已经输出过的任何段落、不要重写标题或开场白，直接输出剩余正文）。"
        "如果上一条其实已经完整结束、没有遗漏，请仅回复「（上条已完整）」五个字。"
    )
    marker = _compact(prompt_txt)[:22]

    sent_info = {"ok": False}
    with submit_session_lock():
        guardrails.wait_min_interval_in_lock()
        conn, lock, page_tid = open_page(None, new_tab=True, background=True)
        try:
            with lock:
                navigate_to(conn, sess_url, wait_editor=False, timeout=30)
                time.sleep(2.5)
                if not is_logged_in(conn):
                    return {"ok": False, "parent_task_id": orig_tid, "needs_login": True, "error": "网页持久会话未登录，请扫码登录后再续写。"}
                has_verify = eval_js(conn, r"""(() => { const t = (document.body ? document.body.innerText : '').slice(0, 2500); return /安全验证|人机验证|拖动滑块|完成拼图/.test(t) && Boolean(document.querySelector('[class*=verify], [class*=captcha], [id*=captcha]')); })()""")
                if has_verify:
                    guardrails.trigger_cooldown(30, "续写时检测到人机安全验证，自动冻结 30 分钟保护账号")
                    return {"ok": False, "parent_task_id": orig_tid, "needs_human_verify": True, "error": "检测到人机安全验证，已触发 30 分钟冷却保护，请手动验证后再续写。"}

                pre_u = eval_js(conn, r"""document.querySelectorAll('[data-testid="send_message"]').length""") or 0
                # Clear editor text cleanly then focus at end
                eval_js(conn, r"""
(() => {
  const ed = document.querySelector('[data-testid="chat_input_input"] .ProseMirror') || document.querySelector('.ProseMirror[contenteditable="true"]') || document.querySelector('[contenteditable="true"]');
  if (!ed) return false;
  ed.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  const sel = window.getSelection();
  const r = document.createRange();
  r.selectNodeContents(ed); r.collapse(false); sel.removeAllRanges(); sel.addRange(r);
  return true;
})()
""")
                time.sleep(0.4)
                conn.call("Input.insertText", {"text": prompt_txt}, timeout=30)
                time.sleep(0.8)

                send_rect = None
                sdead = time.time() + 6
                while time.time() < sdead:
                    send_rect = eval_js(conn, _center_of_selector('[data-testid="chat_input_send_button"]'))
                    if send_rect and send_rect.get("w", 0) > 0:
                        break
                    time.sleep(0.5)
                if send_rect and send_rect.get("w", 0) > 0:
                    page_click_rect(conn, send_rect)
                else:
                    for t in ("keyDown", "keyUp"):
                        conn.call("Input.dispatchKeyEvent", {"type": t, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13}, timeout=10)

                sent_ok = False
                cur_sess_url = sess_url
                sdead = time.time() + 22
                while time.time() < sdead:
                    time.sleep(1.0)
                    cur_href = eval_js(conn, "location.href") or sess_url
                    c_new = _extract_conv_id(cur_href)
                    if c_new:
                        cur_sess_url = cur_href
                    u_now = eval_js(conn, r"""document.querySelectorAll('[data-testid="send_message"]').length""") or 0
                    if u_now > int(pre_u) or (c_new and c_new != cid_target):
                        sent_ok = True
                        break
                if not sent_ok:
                    return {"ok": False, "parent_task_id": orig_tid, "error": "在原会话发送续写指令未确认成功（输入框未清空或未出现新提问块），未启动监控，未重复发送。"}
                guardrails.record_session_created()
                sent_info = {"ok": True, "session_url": cur_sess_url, "model_used": rec.get("model_used") or rec.get("model_requested") or ""}
        finally:
            try:
                close_page_by_id(page_tid)
            except Exception:
                pass

    # Create a child continuation row so _monitor_inner tracks the NEW user turn without overwriting parent blindly
    child_id = str(uuid.uuid4())
    child_rec = {
        "id": child_id, "ok": True, "status": "running", "settled": False,
        "parent_id": orig_tid,
        "title": ((rec.get("title") or "续写任务")[:42] + "（续写）"),
        "question": prompt_txt, "context": rec.get("context") or "",
        "model": sent_info.get("model_used") or "", "model_requested": rec.get("model_requested") or "",
        "model_used": sent_info.get("model_used") or "",
        "model_set_note": "原会话续写子记录（父任务：" + orig_tid[:8] + "）",
        "session_url": sent_info["session_url"], "session_id": _extract_conv_id(sent_info["session_url"]) or "",
        "prompt_marker": marker, "channel": "web", "target": rec.get("target") or "project",
        "project_name": rec.get("project_name") or "",
        "deliverables_dir": output_dir or rec.get("deliverable_dir") or store.get_config().get("deliverables_dir"),
    }
    db.insert_task(child_rec)
    sub = _monitor_inner(child_rec, timeout_s=float(timeout_s or 180), settle_s=float(settle_s or 8), output_dir=output_dir)
    child_full = (db.get_task(child_id) or {}).get("reply_text") or sub.get("reply_text") or ""
    already_complete = _looks_already_complete_note(child_full)

    # Reload fresh parent text (may have been updated by auto-monitor meanwhile)
    fresh_parent = db.get_task(orig_tid) or rec
    parent_txt = fresh_parent.get("reply_text") or ""
    if already_complete:
        merged = parent_txt
    else:
        merged = _merge_texts(parent_txt, child_full)

    new_settled = bool(sub.get("settled"))
    new_status = "completed" if (new_settled and merged.strip()) else ("suspicious_short_reply" if _looks_like_preamble(merged) else (fresh_parent.get("status") or "timeout_running"))
    # Never downgrade an already completed parent to running
    if fresh_parent.get("settled") and fresh_parent.get("status") == "completed":
        new_settled = True
        new_status = "completed"

    p_cost = fresh_parent.get("cost_points")
    c_cost = sub.get("cost_points")
    merged_cost = None
    if p_cost is not None or c_cost is not None:
        merged_cost = round(float(p_cost or 0.0) + float(c_cost or 0.0), 2)

    # Persist merged full text into parent deliverables file so local file matches merged DB text
    merged_partial = {
        "reply_text": merged, "links": (sub.get("links") or []), "images": [], "videos": [],
        "cost_points": merged_cost, "cost_text": f"合并累计 {merged_cost} 积分" if merged_cost is not None else "",
        "settled": new_settled, "duration_s": sub.get("total_duration_s") or 0, "total_duration_s": sub.get("total_duration_s") or 0,
    }
    local_files, folder = _persist_deliverables(fresh_parent, merged_partial, output_dir=output_dir)

    p_patch = {
        "reply_text": merged, "status": new_status, "settled": new_settled,
        "local_files": local_files, "deliverable_dir": folder,
    }
    if merged_cost is not None:
        p_patch["cost_points"] = merged_cost
        p_patch["cost_text"] = f"累计消耗 {merged_cost}"
    if new_settled:
        p_patch["finished_at"] = time.time()
        p_patch["error"] = ""
    db.update_task(orig_tid, p_patch)

    return {
        "ok": bool(merged.strip()) and (new_settled or len(merged) > len(parent_txt)),
        "parent_task_id": orig_tid, "continuation_task_id": child_id,
        "session_url": sent_info["session_url"], "status": new_status, "settled": new_settled,
        "already_complete": bool(already_complete), "auto_triggered": bool(is_auto),
        "prev_chars": len(parent_txt), "added_chars": 0 if already_complete else max(0, len(merged) - len(parent_txt)),
        "total_merged_chars": len(merged), "cost_points": merged_cost,
        "markdown_file": os.path.join(folder, "回复全文.md") if folder else "",
        "reply_text": merged if len(merged) <= 12000 else (merged[:600] + "\n...[前段省略，完整合并全文已更新至本地 markdown_file]...\n" + merged[-11000:]),
        "note": "续写内容已拼接合并回原任务正文并更新本地文件，无需重开新会话。" if not already_complete else "豆包确认上一条回复已完整结束，原正文保持不变。",
    }




def parse_cost_from_text(bar, txt=""):
    return credits_mod.parse_cost_from_text(bar, txt)


def _collect_media_items(local_files, partial_result=None):
    items = []
    seen = set()
    exts_img = (".png", ".jpg", ".jpeg", ".webp", ".gif")
    exts_vid = (".mp4", ".webm", ".mov", ".m4v")
    # Prefer local downloaded files so preview works reliably and offline
    for f in (local_files or []):
        low = f.lower().split("?")[0]
        if low.endswith(exts_img) or low.endswith(exts_vid):
            kind = "video" if low.endswith(exts_vid) else "image"
            if f not in seen:
                seen.add(f)
                items.append({"kind": kind, "local_path": f, "url": ""})
    local_imgs = [x for x in items if x.get("kind") == "image" and x.get("local_path")]
    if local_imgs and (partial_result or {}).get("images"):
        # Prefer locally downloaded verified images; skip duplicate remote URLs that may expire or fail referer checks
        partial_result = dict(partial_result or {}, images=[])
    for p in partial_result.get("videos") or []:
        if p and p not in seen:
            seen.add(p)
            items.append({"kind": "video", "local_path": "", "url": p})
    for p in partial_result.get("images") or []:
        # Add remote image if it wasn't already downloaded locally
        base_name = os.path.basename(p.split("?")[0])
        has_local = any(os.path.basename(x.get("local_path", "")).startswith(base_name[:18]) for x in items if x.get("local_path"))
        if not has_local and len(items) < 12:
            items.append({"kind": "image", "local_path": "", "url": p})
    return items[:16]


def attach_media_for_record(r):
    """Enrich a DB task record with displayable local/remote media items (also scans deliverable_dir for old tasks)."""
    if not r:
        return r
    items = list(r.get("media_items") or [])
    folder = r.get("deliverable_dir") or ""
    exts_img = (".png", ".jpg", ".jpeg", ".webp", ".gif")
    exts_vid = (".mp4", ".webm", ".mov", ".m4v")
    known = {x.get("local_path") for x in items}
    if folder and os.path.isdir(folder):
        for fn in sorted(os.listdir(folder)):
            full = os.path.join(folder, fn)
            low = fn.lower()
            if low.endswith(exts_img + exts_vid) and full not in known:
                items.append({"kind": "video" if low.endswith(exts_vid) else "image", "local_path": full, "url": ""})
    # Keep items whose local file exists on disk; drop duplicate remote-only placeholders when local images exist
    local_ok = [x for x in items if x.get("local_path") and os.path.isfile(x.get("local_path"))]
    if local_ok:
        kept = [x for x in items if x.get("local_path") or x.get("kind") == "video"]
        # Deduplicate local_path entries
        seen_lp = set()
        dedup = []
        for x in kept:
            lp = x.get("local_path")
            if lp:
                if lp in seen_lp:
                    continue
                seen_lp.add(lp)
            dedup.append(x)
        items = dedup
    if items or r.get("reply_text"):
        r["media_items"] = items[:16]
    return r


def monitor_tasks(task_ids=None, wait_seconds=40, settle_s=8, max_workers=4, output_dir=None, verbose=False):
    m_start = time.time()
    rows = []
    if task_ids:
        for tid in task_ids:
            r = db.find_task_by_prefix(tid)
            if r:
                rows.append(r)
    else:
        rows = db.list_unfinished_tasks(hours=24, limit=20)

    if not rows:
        return {"ok": True, "all_ok": True, "tasks": [], "all_settled": True, "summary": "没有找到匹配的任务。"}

    results = []
    running = [r for r in rows if not r.get("settled") and r.get("status") != "completed"]
    for r in rows:
        if r.get("settled") or r.get("status") == "completed":
            results.append(_summary_from_db(r))

    if running:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_workers, max(1, len(running)))) as ex:
            futs = [ex.submit(_monitor_single_task, r, float(wait_seconds or 40), float(settle_s or 8), output_dir) for r in running]
            for f in futs:
                try:
                    results.append(f.result())
                except Exception as e:
                    results.append({"ok": False, "submitted_ok": True, "completed": False, "error": str(e)})

    remaining_after = None
    remaining_display = ""
    # Fast credits refresh (summary live + detail cache) — no 15s blocking tail
    try:
        cr = get_credits()
        if cr.get("ok"):
            remaining_after = cr.get("remaining")
            remaining_display = cr.get("remaining_display")
            for r in results:
                if r.get("settled") and r.get("task_id"):
                    db.update_task(r["task_id"], {"remaining_after": remaining_after})
                    r["remaining_after"] = remaining_after
                    if r.get("remaining_before") is not None and remaining_after is not None:
                        r["remaining_delta"] = round(r["remaining_before"] - remaining_after, 2)
    except Exception:
        pass

    for r in results:
        r["remaining_credits_display"] = remaining_display
        rec = db.find_task_by_prefix(r.get("task_id", "")) or {}
        if rec:
            r["cost_points"] = r.get("cost_points") if r.get("cost_points") is not None else rec.get("cost_points")
            if rec.get("total_duration_s") and rec.get("finished_at"):
                pass
        r["media_items"] = attach_media_for_record(rec).get("media_items") or r.get("media_items") or []
        lf = r.get("local_files") or []
        r["markdown_file"] = next((f for f in lf if f.endswith("回复全文.md")), "")
        r["summary_file"] = next((f for f in lf if f.endswith("结果摘要.md")), "")
        r["json_file"] = next((f for f in lf if f.endswith("output.json")), "")
        r["html_file"] = next((f for f in lf if f.endswith("output.html")), "") or next((f for f in lf if f.lower().endswith((".html", ".htm"))), "")
        if "total_duration_s" not in r:
            r["total_duration_s"] = r.get("duration_s")
        if "submitted_ok" not in r:
            r["submitted_ok"] = bool(r.get("task_id")) or r.get("status") not in ("failed",)
        r["completed"] = bool(r.get("settled"))
        if not verbose:
            txt_full = r.get("reply_text") or ""
            if len(txt_full) > 220:
                r["reply_text"] = txt_full[:220] + f"…（共 {len(txt_full)} 字，完整全文已存本地 markdown_file）"

    all_settled = bool(results) and all(r.get("settled") for r in results)
    has_failed = any(r.get("status") == "failed" for r in results)
    has_susp = any(r.get("suspicious_short") or r.get("status") == "suspicious_short_reply" for r in results)
    elapsed = round(time.time() - m_start, 1)
    return {
        "ok": not has_failed, "all_ok": all_settled, "all_settled": all_settled,
        "completed_count": sum(1 for r in results if r.get("settled")), "total_count": len(results),
        "remaining_credits": remaining_after, "remaining_display": remaining_display, "tasks": results,
        "monitor_elapsed_s": elapsed,
        "suspicious_short_hint": ("本批有任务返回 status=suspicious_short_reply（只抓到模型计划开场白，正文尚未生成完），请勿把前导句当结果，请继续用相同 task_ids 调 wait 拉取。" if has_susp else ""), "next_hint": "仍有任务在豆包处理中（status=timeout_running 表示本轮等待窗口内未出最终结果，并非失败；ok=false 表示尚未完成、submitted_ok=true 表示已提交受理）。请勿重复派发，稍后继续调用 wait 传入相同 task_ids 继续取回。" if not all_settled else "全部任务已完成并取回结果（每个任务项 ok=true / completed=true），可将结果整合回主对话。",
    }


def _summary_from_db(r):
    dur_total = r.get("duration_s") if r.get("finished_at") and r.get("created_at") else r.get("duration_s")
    if r.get("finished_at") and r.get("created_at"):
        dur_total = round(float(r["finished_at"]) - float(r["created_at"]), 1)
    lf = r.get("local_files") or []
    out = {
        "ok": bool(r.get("settled")), "submitted_ok": True, "completed": bool(r.get("settled")),
        "task_id": r["id"], "status": r["status"], "settled": bool(r.get("settled")),
        "title": r.get("title"), "question": r.get("question"),
        "session_url": r.get("session_url"), "model_requested": r.get("model_requested"), "model_used": r.get("model_used"),
        "reply_text": (r.get("reply_text") or "")[:16000], "links": (r.get("links") or [])[:15], "media_items": attach_media_for_record(dict(r)).get("media_items") or [],
        "local_files": lf, "deliverable_dir": r.get("deliverable_dir"),
        "cost_points": r.get("cost_points"), "cost_text": r.get("cost_text"),
        "duration_s": dur_total, "total_duration_s": dur_total, "remaining_before": r.get("remaining_before"), "remaining_after": r.get("remaining_after"),
    }
    out["markdown_file"] = next((f for f in lf if f.endswith("回复全文.md")), "")
    out["summary_file"] = next((f for f in lf if f.endswith("结果摘要.md")), "")
    out["json_file"] = next((f for f in lf if f.endswith("output.json")), "")
    out["html_file"] = next((f for f in lf if f.endswith("output.html")), "") or next((f for f in lf if f.lower().endswith((".html", ".htm"))), "")
    return out


def fetch_task_now(task_id, force_refresh=True):
    """Actually go to Doubao in a background tab and pull the latest reply (not just read stale local DB)."""
    r = db.find_task_by_prefix(task_id)
    if not r:
        return {"ok": False, "error": f"未找到任务 {task_id}"}
    if not force_refresh:
        return _summary_from_db(r)
    res = _monitor_inner(r, timeout_s=35 if not r.get("settled") else 15, settle_s=4, output_dir=None)
    fresh = db.get_task(r["id"])
    merged = _summary_from_db(fresh) if fresh else {}
    merged.update({k: v for k, v in res.items() if k in ("reply_text", "cost_points", "cost_text", "session_url", "status", "settled", "ok", "completed", "error")})
    if merged.get("settled") and merged.get("reply_text"):
        merged["ok"] = True
    merged["note"] = "已实时前往豆包后台重新拉取该会话最新回复与积分信息（若原 URL 失效已尝试自动找回会话）。"
    return merged
