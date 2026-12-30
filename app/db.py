# -*- coding: utf-8 -*-
"""SQLite history store for Doubao Work Bridge (tasks + credit snapshots)."""

import json
import os
import sqlite3
import threading
import time

import store

_LOCK = threading.RLock()


def _db_path():
    return os.path.join(store.get_data_dir(), "history.db")


def _conn():
    con = sqlite3.connect(_db_path(), timeout=30)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    return con


def init_db():
    with _LOCK:
        con = _conn()
        try:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                finished_at REAL,
                title TEXT,
                question TEXT,
                context TEXT,
                output_requirement TEXT,
                files_json TEXT,
                model_requested TEXT,
                model_used TEXT,
                channel TEXT DEFAULT 'web',
                target TEXT DEFAULT 'main',
                project_name TEXT,
                session_url TEXT,
                session_id TEXT,
                prompt_marker TEXT,
                status TEXT DEFAULT 'running',
                settled INTEGER DEFAULT 0,
                reply_text TEXT DEFAULT '',
                links_json TEXT DEFAULT '[]',
                local_files_json TEXT DEFAULT '[]',
                cost_points REAL,
                cost_text TEXT DEFAULT '',
                remaining_before REAL,
                remaining_after REAL,
                duration_s REAL,
                deliverable_dir TEXT,
                error TEXT DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_tasks_created ON tasks(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
            CREATE TABLE IF NOT EXISTS credit_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL,
                remaining REAL,
                total REAL,
                used REAL,
                raw_json TEXT
            );
            """)
            try:
                con.execute("ALTER TABLE tasks ADD COLUMN model_set_note TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                con.execute("ALTER TABLE tasks ADD COLUMN media_json TEXT DEFAULT '[]'")
            except Exception:
                pass
            try:
                con.execute("ALTER TABLE tasks ADD COLUMN session_state TEXT DEFAULT 'active'")
            except Exception:
                pass
            try:
                con.execute("ALTER TABLE tasks ADD COLUMN parent_id TEXT DEFAULT ''")
            except Exception:
                pass
            con.commit()
            global _COLS_CACHE
            _COLS_CACHE = None
        finally:
            con.close()


def insert_task(rec):
    init_db()
    now = time.time()
    row = {
        "id": rec["id"],
        "created_at": now,
        "updated_at": now,
        "title": rec.get("title") or (rec.get("question", "")[:40]),
        "question": rec.get("question", ""),
        "context": rec.get("context", ""),
        "output_requirement": rec.get("output_requirement", ""),
        "files_json": json.dumps(rec.get("files") or [], ensure_ascii=False),
        "model_requested": rec.get("model_requested") or rec.get("model"),
        "model_used": rec.get("model_used"),
        "model_set_note": rec.get("model_set_note", ""),
        "channel": rec.get("channel", "web"),
        "target": rec.get("target", "main"),
        "project_name": rec.get("project_name", ""),
        "session_url": rec.get("session_url", ""),
        "session_id": rec.get("session_id", ""),
        "prompt_marker": rec.get("prompt_marker", ""),
        "status": rec.get("status", "running"),
        "settled": int(bool(rec.get("settled", False))),
        "remaining_before": rec.get("remaining_before"),
        "remaining_after": rec.get("remaining_after"),
        "reply_text": rec.get("reply_text", ""),
        "links_json": json.dumps(rec.get("links") or [], ensure_ascii=False),
        "local_files_json": json.dumps(rec.get("local_files") or [], ensure_ascii=False),
        "deliverable_dir": rec.get("deliverable_dir") or rec.get("deliverables_dir") or "",
        "parent_id": rec.get("parent_id") or "",
    }
    with _LOCK:
        con = _conn()
        try:
            allowed = _valid_columns(con)
            row = {k: v for k, v in row.items() if k in allowed}
            cols = ",".join(row.keys())
            ph = ",".join(["?"] * len(row))
            con.execute(f"INSERT OR REPLACE INTO tasks ({cols}) VALUES ({ph})", list(row.values()))
            con.commit()
        finally:
            con.close()


def _valid_columns(con):
    global _COLS_CACHE
    if _COLS_CACHE is None:
        _COLS_CACHE = {r[1] for r in con.execute("PRAGMA table_info(tasks)").fetchall()}
    return _COLS_CACHE


_COLS_CACHE = None


def session_id_claimed(session_id, exclude_task_id=None, within_hours=24):
    """Return True if session_id (Doubao chat CID) is already bound to another recent task.

    Enforces 1 task <-> 1 chat CID uniqueness so parallel tasks can never overwrite each
    other's results by scraping the same conversation. Runs inside submit_session_lock
    before lock release so cross-process checks are race-free.
    """
    sid = str(session_id or "").strip()
    if not sid:
        return False
    init_db()
    cutoff = time.time() - float(within_hours or 24) * 3600.0
    with _LOCK:
        con = _conn()
        try:
            if exclude_task_id:
                r = con.execute(
                    "SELECT id FROM tasks WHERE session_id = ? AND id != ? AND created_at >= ? LIMIT 1",
                    (sid, str(exclude_task_id), cutoff),
                ).fetchone()
            else:
                r = con.execute(
                    "SELECT id FROM tasks WHERE session_id = ? AND created_at >= ? LIMIT 1",
                    (sid, cutoff),
                ).fetchone()
            return r is not None
        finally:
            con.close()


def update_task(task_id, patch):
    init_db()
    if not patch:
        return
    patch = dict(patch)
    patch["updated_at"] = time.time()
    for src, dst in (("links", "links_json"), ("local_files", "local_files_json"), ("media_items", "media_json"), ("files", "files_json")):
        if src in patch:
            patch[dst] = json.dumps(patch.pop(src) or [], ensure_ascii=False)
    if "deliverables_dir" in patch and "deliverable_dir" not in patch:
        patch["deliverable_dir"] = patch.pop("deliverables_dir")
    patch.pop("deliverables_dir", None)
    if "settled" in patch:
        patch["settled"] = int(bool(patch["settled"]))
    with _LOCK:
        con = _conn()
        try:
            allowed = _valid_columns(con)
            patch = {k: v for k, v in patch.items() if k in allowed}
            # Preserve already-known non-null values against transient missing polls
            old = con.execute("SELECT cost_points, cost_text FROM tasks WHERE id=?", (task_id,)).fetchone()
            if old is not None:
                if patch.get("cost_points") is None and old[0] is not None and "cost_points" in patch:
                    patch.pop("cost_points", None)
                    if patch.get("cost_text") in ("", None):
                        patch.pop("cost_text", None)
            if not patch:
                return
            cols = ", ".join(f"{k}=?" for k in patch.keys())
            con.execute(f"UPDATE tasks SET {cols} WHERE id=?", list(patch.values()) + [task_id])
            con.commit()
        finally:
            con.close()


def list_unfinished_tasks(hours=24, limit=20):
    """Tasks submitted within `hours` hours that are still not completed (running or timeout_running)."""
    init_db()
    since = time.time() - float(hours or 24) * 3600
    with _LOCK:
        con = _conn()
        try:
            cur = con.execute(
                "SELECT * FROM tasks WHERE status IN ('running', 'timeout_running', 'suspicious_short_reply') AND settled=0 AND created_at >= ? ORDER BY created_at DESC LIMIT ?",
                (since, int(limit or 20)),
            )
            return [_row_to_dict(r) for r in cur.fetchall()]
        finally:
            con.close()


def _row_to_dict(r):
    d = dict(r)
    for jk, out in [("files_json", "files"), ("links_json", "links"), ("local_files_json", "local_files"), ("media_json", "media_items")]:
        try:
            d[out] = json.loads(d.get(jk) or "[]")
        except Exception:
            d[out] = []
        d.pop(jk, None)
    return d


def get_task(task_id):
    init_db()
    with _LOCK:
        con = _conn()
        try:
            r = con.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
            return _row_to_dict(r) if r else None
        finally:
            con.close()


def _normalize_status_filter(status_filter):
    sf = str(status_filter or "").strip()
    if not sf or sf == "全部":
        return None
    low = sf.lower()
    if sf in ("已完成",) or low in ("completed", "done", "success", "succeeded"):
        return ("completed",)
    if sf in ("进行中", "豆包处理中", "处理中") or low in ("running", "in_progress", "in-progress"):
        return ("running", "timeout_running")
    if sf in ("超时未完成", "超时未完") or low in ("timeout_running", "timeout"):
        return ("timeout_running",)
    if sf in ("失败", "需登录") or low in ("failed", "failure", "error", "needs_login"):
        return ("failed", "needs_login")
    return (sf,)


def _today_start_ts():
    lt = time.localtime()
    return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, lt.tm_wday, lt.tm_yday, -1))


def count_tasks_summary():
    init_db()
    ts0 = _today_start_ts()
    with _LOCK:
        con = _conn()
        try:
            total = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
            today = con.execute("SELECT COUNT(*) FROM tasks WHERE created_at >= ?", (ts0,)).fetchone()[0]
            return {"total_count": total, "today_count": today}
        finally:
            con.close()


def list_tasks(limit=50, keyword="", status_filter="", include_running_stale=False, today_only=False):
    init_db()
    sql = "SELECT * FROM tasks WHERE 1=1"
    args = []
    if keyword:
        sql += " AND (question LIKE ? OR title LIKE ? OR reply_text LIKE ? OR model_requested LIKE ?)"
        k = f"%{keyword}%"
        args += [k, k, k, k]
    vals = _normalize_status_filter(status_filter)
    if vals:
        sql += " AND status IN (" + ",".join("?" for _ in vals) + ")"
        args += list(vals)
    if today_only:
        sql += " AND created_at >= ?"
        args.append(_today_start_ts())
    sql += " ORDER BY created_at DESC LIMIT ?"
    args.append(int(limit or 50))
    with _LOCK:
        con = _conn()
        try:
            rows = [_row_to_dict(r) for r in con.execute(sql, args).fetchall()]
        finally:
            con.close()
    if not include_running_stale:
        for r in rows:
            if r.get("reply_text"):
                r["reply_preview"] = r["reply_text"][:300]
            else:
                r["reply_preview"] = ""
    return rows


def find_task_by_prefix(task_id):
    if not task_id:
        return None
    t = get_task(task_id)
    if t:
        return t
    with _LOCK:
        con = _conn()
        try:
            r = con.execute("SELECT * FROM tasks WHERE id LIKE ? ORDER BY created_at DESC LIMIT 1", (task_id + "%",)).fetchone()
            return _row_to_dict(r) if r else None
        finally:
            con.close()


def record_credit_snapshot(c):
    init_db()
    with _LOCK:
        con = _conn()
        try:
            con.execute(
                "INSERT INTO credit_snapshots (ts, remaining, total, used, raw_json) VALUES (?,?,?,?,?)",
                (time.time(), c.get("remaining"), c.get("total"), c.get("used"), json.dumps(c, ensure_ascii=False)),
            )
            con.commit()
        finally:
            con.close()


def latest_credit_snapshot():
    init_db()
    with _LOCK:
        con = _conn()
        try:
            row = con.execute("SELECT raw_json FROM credit_snapshots ORDER BY ts DESC LIMIT 1").fetchone()
            return json.loads(row[0]) if row and row[0] else None
        except Exception:
            return None
        finally:
            con.close()


def task_stats_today():
    init_db()
    start = time.mktime(time.strptime(time.strftime("%Y-%m-%d") + " 00:00:00", "%Y-%m-%d %H:%M:%S"))
    with _LOCK:
        con = _conn()
        try:
            r = con.execute(
                "SELECT COUNT(*) as cnt, SUM(cost_points) as cost FROM tasks WHERE created_at >= ? AND status='completed'",
                (start,),
            ).fetchone()
            return {"today_completed": r["cnt"] or 0, "today_cost_points": round(r["cost"] or 0.0, 2)}
        finally:
            con.close()


def model_track_record(max_rows=400):
    """Compute per-model track record from local history (pure local stats, zero model cost)."""
    init_db()
    with _LOCK:
        con = _conn()
        try:
            rows = con.execute(
                "SELECT model_used, status, settled, created_at, finished_at, duration_s, cost_points, length(question) AS qlen FROM tasks WHERE model_used IS NOT NULL AND model_used != '' ORDER BY created_at DESC LIMIT ?",
                (int(max_rows),),
            ).fetchall()
        finally:
            con.close()
    now = time.time()
    agg = {}
    for r in rows:
        if (r["qlen"] or 0) < 12:
            continue  # ignore tiny smoke-test prompts so ledger reflects real work
        # Ignore very fresh still-running tasks (<10 min) from failure denominator
        if r["status"] == "running" and r["settled"] == 0 and (now - (r["created_at"] or now)) < 600:
            continue
        m = str(r["model_used"]).strip()
        if m in ("快速", "专家", "自动"):
            continue
        item = agg.setdefault(m, {"model": m, "n": 0, "completed": 0, "bad": 0, "timeout": 0, "suspicious": 0, "failed": 0, "_dur_sum": 0.0, "_dur_n": 0, "_cost_sum": 0.0, "_cost_n": 0})
        item["n"] += 1
        st = r["status"]
        if st == "completed" and r["settled"]:
            item["completed"] += 1
            dur = (r["finished_at"] - r["created_at"]) if (r["finished_at"] and r["created_at"]) else r["duration_s"]
            if dur and dur > 0:
                item["_dur_sum"] += float(dur)
                item["_dur_n"] += 1
        elif st == "suspicious_short_reply":
            item["suspicious"] += 1
            item["bad"] += 1
        elif st in ("timeout_running",):
            item["timeout"] += 1
            item["bad"] += 1
        elif st in ("failed", "needs_login"):
            item["failed"] += 1
            item["bad"] += 1
        if r["cost_points"] is not None:
            item["_cost_sum"] += float(r["cost_points"])
            item["_cost_n"] += 1
    out = {}
    for m, it in agg.items():
        n = it["n"]
        out[m] = {
            "model": m, "samples": n,
            "completed": it["completed"],
            "success_rate": round(it["completed"] / n, 3) if n else None,
            "bad_count": it["bad"],
            "bad_rate": round(it["bad"] / n, 3) if n else 0.0,
            "timeout": it["timeout"], "suspicious": it["suspicious"], "failed": it["failed"],
            "avg_total_s": round(it["_dur_sum"] / it["_dur_n"], 1) if it["_dur_n"] else None,
            "avg_cost": round(it["_cost_sum"] / it["_cost_n"], 2) if it["_cost_n"] else None,
        }
    return out

