# -*- coding: utf-8 -*-
"""Quota fetching: summary API (percentage) + quota-balance-detail page (exact numbers)."""

import re

FETCH_QUOTA_JS = r"""
(async () => {
  try {
    const r = await fetch('https://www.doubao.com/alice/commerce/sale/subscription/quota/summary/?version_code=20800&language=zh&device_platform=web', {
      method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({product_line: 'membership'})
    });
    return {status: r.status, json: JSON.parse(await r.text())};
  } catch (e) {
    return {status: 0, error: String(e)};
  }
})()
"""


def _num(s):
    try:
        return float(str(s).replace(",", "").strip())
    except Exception:
        return None


def parse_detail_page_text(text):
    txt = text or ""
    m = re.search(r"可用额度\s*\n\s*([\d,]+(?:\.\d+)?)", txt)
    remaining = _num(m.group(1)) if m else None
    packs = []
    pattern = re.compile(r"([^\n]+额度|每日签到赠送)\n([^\n]+到期)\n已用\s*([\d,]+(?:\.\d+)?)/([\d,]+(?:\.\d+)?)")
    total_used = 0.0
    for pm in pattern.finditer(txt):
        name = pm.group(1).strip()
        expiry = pm.group(2).strip()
        used = _num(pm.group(3)) or 0.0
        cap = _num(pm.group(4)) or 0.0
        total_used += used
        packs.append({"name": name, "expiry": expiry, "used": used, "total": cap})
    active_packs = [p for p in packs if p["used"] < p["total"]][:8]
    for p in active_packs:
        p["remaining"] = round(max(0.0, p["total"] - p["used"]), 2)
    total = round(remaining + total_used, 2) if remaining is not None else None
    used = round(total_used, 2) if remaining is not None else None
    return remaining, total, used, active_packs, len(packs)


def combine_credits(summary_res, detail_text=None):
    j = summary_res.get("json") if summary_res else None
    d = (j or {}).get("data") or {}
    cs = d.get("current_subscription") or {}
    disp = cs.get("display") or {}
    sec = d.get("incentive_quota_section") or {}

    used_percent = None
    for wg in sec.get("window_limit_groups") or []:
        for w in wg.get("window_limits") or []:
            if w.get("used_percent") is not None:
                used_percent = w.get("used_percent")
                break
        if used_percent is not None:
            break
    remaining_percent = round(100.0 - float(used_percent), 2) if used_percent is not None else None

    remaining_api = _num(d.get("quota_remaining_amount"))
    remaining_det, total_det, used_det, active_packs, pack_count = parse_detail_page_text(detail_text)

    remaining = remaining_det if remaining_det is not None else remaining_api
    total = total_det
    used = used_det

    if remaining is not None:
        remaining_display = f"{remaining:,.0f} 积分" if float(remaining).is_integer() else f"{remaining:,.2f} 积分"
    elif remaining_percent is not None:
        remaining_display = f"剩余 {remaining_percent}%（已用 {used_percent}%）"
    else:
        remaining_display = "暂未读到额度数据"

    total_display = f"{total:,.0f}" if total is not None else (f"约 {round(remaining / max(remaining_percent, 1) * 100):,.0f}" if (remaining is not None and remaining_percent) else "—")
    used_display = f"{used:,.0f}" if used is not None else (f"已用 {used_percent}%" if used_percent is not None else "—")
    plan = disp.get("short_name") or disp.get("product_name") or "个人订阅"

    return {
        "ok": remaining is not None or remaining_percent is not None,
        "remaining": remaining,
        "total": total,
        "used": used,
        "total_display": total_display,
        "used_display": used_display,
        "used_percent": used_percent if used_percent is not None else 0,
        "remaining_percent": remaining_percent if remaining_percent is not None else 100,
        "remaining_display": remaining_display,
        "plan_name": plan,
        "product_name": disp.get("product_name") or "个人订阅",
        "plan_display": f"{plan} · 可用额度（赠送/签到）",
        "active_packs": active_packs,
        "pack_count": pack_count,
        "note": "点数来自豆包「额度明细」页精确读数，百分比来自官方额度接口；单次扣减以每条回复下方“消耗 X”为准。",
    }


def parse_cost_from_text(action_bar_text, raw_text=""):
    """Parse single-turn credit cost ONLY from the message action bar (never from article body text)."""
    bar = action_bar_text or ""
    m = re.search(r"(?:额度)?消耗\s*[:：]?\s*([\d.]+)", bar)
    if m:
        try:
            return float(m.group(1))
        except Exception:
            pass
    if "免费" in bar:
        return 0.0
    return None
