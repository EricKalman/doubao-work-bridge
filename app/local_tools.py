# -*- coding: utf-8 -*-
"""Pure local, zero-model, zero-network helpers for partial reading and merging outputs.

Invoked ONLY on explicit get_task slice params or merge calls — never touches normal dispatch/wait paths.
"""

import csv
import json
import os
import re
import time

import db
import store

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
NUM_HEADING_RE = re.compile(r"^([一二三四五六七八九十]+、|第[一二三四五六七八九十\d]+[章节部分])[ \t]*(.{1,40})$")


def _find_sections(lines):
    """Return list of (start_idx, end_idx_exclusive, level, heading_text)."""
    heads = []
    in_code = False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s:
            continue
        m = HEADING_RE.match(s)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
            continue
        m2 = NUM_HEADING_RE.match(s)
        if m2 and not s.endswith("。") and len(s) <= 36:
            heads.append((i, 2, s))
    out = []
    for idx, (line_i, lvl, text) in enumerate(heads):
        end = len(lines)
        for j in range(idx + 1, len(heads)):
            if heads[j][1] <= lvl:
                end = heads[j][0]
                break
        out.append((line_i, end, lvl, text))
    return out


def partial_read_text(text, section=None, start_line=None, line_count=None, start_char=None, max_chars=None):
    text = text or ""
    total_chars = len(text)
    lines = text.splitlines()
    total_lines = len(lines)
    mode = "full"
    meta = {}

    if section:
        mode = "section"
        secs = _find_sections(lines)
        titles = [s[3] for s in secs]
        kw = section.strip().lower()
        chosen = None
        def _norm_h(t):
            return re.sub(r"^(第?[一二三四五六七八九十\d]+[、.．章节部分]\s*|[\d.]+\s*)", "", t.strip().lower())
        # 1) Exact match on normalized or raw title
        for s in secs:
            if _norm_h(s[3]) == kw or s[3].strip().lower() == kw:
                chosen = s
                break
        # 2) Substring match, preferring top-level sections over nested sub-headings
        if not chosen:
            sub_cands = [x for x in secs if kw in x[3].lower()]
            if sub_cands:
                sub_cands.sort(key=lambda x: (x[2], x[0]))
                chosen = sub_cands[0]
        if not chosen:
            return {
                "ok": False, "error": f"未找到匹配「{section}」的小节标题。",
                "available_sections": titles[:40], "total_chars": total_chars, "total_lines": total_lines,
            }
        sub_lines = lines[chosen[0]:chosen[1]]
        sliced = "\n".join(sub_lines).strip()
        meta = {"section_matched": chosen[3], "available_sections": titles[:40], "section_start_line": chosen[0] + 1}
        # Further allow start_char/max_chars inside section
        lines_for_char = sliced
        c_start = max(0, int(start_char or 0))
        cap = int(max_chars or 12000)
        cap = max(100, min(cap, 30000))
        chunk = lines_for_char[c_start:c_start + cap]
        return {
            "ok": True, "mode": mode, "text": chunk, **meta,
            "total_chars": len(lines_for_char), "returned_chars": len(chunk),
            "start_char": c_start, "has_more": (c_start + len(chunk)) < len(lines_for_char),
            "next_start_char": (c_start + len(chunk)) if (c_start + len(chunk)) < len(lines_for_char) else None,
        }

    if start_line is not None or line_count is not None:
        mode = "lines"
        sl = max(1, int(start_line or 1))
        idx0 = sl - 1
        lc = int(line_count) if line_count else None
        sub = lines[idx0:] if lc is None else lines[idx0:idx0 + max(1, lc)]
        chunk = "\n".join(sub)
        # Enforce hard char safety cap on very long lines
        max_c = max(100, min(int(max_chars or 12000), 30000))
        truncated_by_chars = len(chunk) > max_c
        if truncated_by_chars:
            chunk = chunk[:max_c]
        next_line = (idx0 + 1 + len(sub)) if not truncated_by_chars else (idx0 + 1 + chunk.count("\n"))
        has_more = next_line < total_lines
        meta = {
            "start_line": sl,
            "end_line": min(total_lines, idx0 + chunk.count("\n") + 1),
            "total_lines": total_lines, "returned_lines": chunk.count("\n") + (1 if chunk else 0),
            "has_more": has_more, "next_start_line": next_line if has_more else None,
        }
        return {"ok": True, "mode": mode, "text": chunk, "total_chars": total_chars, "returned_chars": len(chunk), **meta}

    mode = "chars"
    c_start = max(0, int(start_char or 0))
    cap = max(100, min(int(max_chars or 12000), 30000))
    chunk = text[c_start:c_start + cap]
    nxt = c_start + len(chunk)
    has_more = nxt < total_chars
    return {
        "ok": True, "mode": mode, "text": chunk,
        "total_chars": total_chars, "returned_chars": len(chunk),
        "start_char": c_start, "has_more": has_more, "next_start_char": nxt if has_more else None,
    }


def _extract_json_obj(text):
    if not text:
        return None
    s = text.strip()
    try:
        return json.loads(s)
    except Exception:
        pass
    # Look inside fenced code blocks first
    for m in re.finditer(r"```(?:json)?\s*([\s\S]*?)```", s):
        block = m.group(1).strip()
        try:
            return json.loads(block)
        except Exception:
            pass
    # Find first balanced {...} or [...]
    for open_ch, close_ch in (("{", "}"), ("[", "]")):
        start = s.find(open_ch)
        while start != -1:
            depth = 0
            in_str = False
            esc = False
            for i in range(start, len(s)):
                ch = s[i]
                if in_str:
                    if esc:
                        esc = False
                    elif ch == "\\":
                        esc = True
                    elif ch == '"':
                        in_str = False
                    continue
                if ch == '"':
                    in_str = True
                elif ch == open_ch:
                    depth += 1
                elif ch == close_ch:
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(s[start:i + 1])
                        except Exception:
                            break
            start = s.find(open_ch, start + 1)
    return None


def _rows_from_json(obj):
    """Flatten a JSON value into a list of flat row dicts for CSV."""
    if isinstance(obj, list):
        items = obj
    elif isinstance(obj, dict):
        # Prefer longest list-of-dicts field inside dict (e.g. {"checks": [...]} or {"zones": [...]})
        list_fields = [(k, v) for k, v in obj.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        if list_fields:
            list_fields.sort(key=lambda kv: len(kv[1]), reverse=True)
            items = list_fields[0][1]
        else:
            items = [obj]
    else:
        items = [{"value": obj}]

    rows = []
    for it in items:
        flat = {}
        for k, v in it.items():
            if isinstance(v, (dict, list)):
                flat[k] = json.dumps(v, ensure_ascii=False)
            else:
                flat[k] = "" if v is None else v
        rows.append(flat)
    return rows


def merge_tasks(task_ids=None, latest_n=None, mode="markdown", title="豆包协同汇总", out_dir=None):
    """Merge existing local task outputs. Never calls any model or network."""
    mode = "json_csv" if mode in ("json_csv", "csv", "json") else "markdown"
    selected = []
    if task_ids:
        for tid in task_ids:
            r = db.find_task_by_prefix(str(tid))
            if r:
                selected.append(r)
    elif latest_n:
        n = max(1, min(int(latest_n), 30))
        rows = db.list_tasks(limit=80, status_filter="已完成")
        good = [r for r in rows if (r.get("reply_text") or "").strip()][:n]
        selected = good
    else:
        return {"ok": False, "error": "请提供 task_ids 或 latest_n 指定要合并的任务。"}

    if not selected:
        return {"ok": False, "error": "没有找到可合并的已完成任务（请先用 doubao_history 核对任务 ID 或先完成派发任务）。"}

    out_root = out_dir or os.path.join(store.get_config().get("deliverables_dir") or os.path.expanduser("~"), "本地合并输出")
    folder = os.path.join(out_root, time.strftime("merge-%Y%m%d-%H%M%S", time.localtime()))
    os.makedirs(folder, exist_ok=True)

    if mode == "markdown":
        safe_title = re.sub(r'[\\/:*?"<>|\n\r]+', "_", title or "豆包协同汇总")[:60]
        doc_path = os.path.join(folder, f"{safe_title}.md")
        toc_lines = [f"# {title}\n", f"- 本地生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}", f"- 合并任务数：{len(selected)}\n", "## 目录"]
        body_parts = []
        for i, r in enumerate(selected, 1):
            t_title = (r.get("title") or r.get("question") or f"任务{i}").replace("\n", " ")[:60]
            cost_str = ("免费" if r.get("cost_points") == 0 else (f"{r.get('cost_points')} 积分" if r.get("cost_points") is not None else "未标注"))
            toc_lines.append(f"{i}. {t_title}（{r.get('model_used') or r.get('model_requested') or '默认模型'}，{cost_str}）")
            body = (r.get("reply_text") or "").strip()
            # Strip leading single H1 so heading hierarchy stays clean
            body = re.sub(r"^#\s+[^\n]+\n+", "", body, count=1)
            body_parts.append(f"\n\n---\n\n## {i}. {t_title}\n\n> 模型：{r.get('model_used') or '默认'} ｜ 消耗：{cost_str} ｜ 任务 ID：`{r['id'][:8]}`\n\n{body}\n")
        with open(doc_path, "w", encoding="utf-8") as f:
            f.write("\n".join(toc_lines) + "".join(body_parts))
        briefs = []
        for r in selected[:3]:
            t = re.sub(r"\s+", " ", (r.get("reply_text") or "")).strip()[:90]
            briefs.append(t)
        return {
            "ok": True, "mode": mode, "merged_count": len(selected),
            "output_file": doc_path, "file_path": doc_path,
            "summary": "已本地合并为总报告：" + " ｜ ".join(briefs)[:320] + f"（完整内容见文件 {doc_path}）",
            "total_chars": sum(len(r.get("reply_text") or "") for r in selected),
            "model_calls_made": 0,
        }

    # json_csv mode
    all_rows = []
    missing_json_titles = []
    for r in selected:
        obj = None
        jf = os.path.join(r.get("deliverable_dir") or "", "output.json") if r.get("deliverable_dir") else ""
        if jf and os.path.isfile(jf):
            try:
                obj = json.load(open(jf, encoding="utf-8"))
            except Exception:
                obj = None
        if obj is None:
            obj = _extract_json_obj(r.get("reply_text") or "")
        if obj is None:
            missing_json_titles.append((r.get("title") or r["id"][:8])[:30])
            continue
        src_label = (r.get("title") or r["id"][:8]).replace("\n", " ")[:30]
        for row in _rows_from_json(obj):
            all_rows.append({"_来源任务": src_label, **row})

    if not all_rows:
        return {
            "ok": False, "mode": mode,
            "error": "所选任务中未解析到可用 JSON（这些任务可能是纯文字报告，建议改用 mode='markdown' 合并）。",
            "tasks_without_json": missing_json_titles,
        }

    keys = []
    seen_k = set()
    for row in all_rows:
        for k in row.keys():
            if k not in seen_k:
                seen_k.add(k)
                keys.append(k)
    # Ensure _来源任务 is first column
    if "_来源任务" in keys:
        keys.remove("_来源任务")
    keys = ["_来源任务"] + keys

    csv_path = os.path.join(folder, "合并数据.csv")
    json_path = os.path.join(folder, "merged.json")
    # utf-8-sig BOM guarantees Excel/WPS double-click opens Chinese cleanly without garbling
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for row in all_rows:
            w.writerow({k: row.get(k, "") for k in keys})
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_rows, f, ensure_ascii=False, indent=2)

    return {
        "ok": True, "mode": mode, "merged_count": len(selected),
        "csv_file": csv_path, "json_file": json_path, "output_file": csv_path, "file_path": csv_path,
        "row_count": len(all_rows), "columns": keys[:20], "rows_preview_2": all_rows[:2],
        "tasks_without_json": missing_json_titles,
        "summary": f"已本地合并 {len(all_rows)} 行数据（{len(keys)} 列）到 CSV/JSON，可直接用 Excel/WPS 打开：{csv_path}",
        "model_calls_made": 0,
    }
