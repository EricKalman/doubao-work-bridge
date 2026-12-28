# -*- coding: utf-8 -*-
"""Doubao skills & plugins integration (list available items + mount skill chip into chat input).

Verified DOM mechanisms on Doubao web:
- Quick skill bar: `button[data-skill-id="skill_bar_button_*"]` (textContent holds full name, e.g. PPT 生成 / 图片生成 / 视频生成).
- More-skills inline panel: `skill-panel-v2` containing `button[data-skill-panel-action="item"]`
  (first line of innerText is the skill name, rest is description). Clicking a button mounts it
  as a native skill chip / skill mode in the current chat input.
- Plugins & installed skills overview: settings modal (`sidebar_footer_setting_entry` -> 插件·技能·连接器 -> 插件 tab).
"""

import time

import store
import web_engine

SKILL_NOTES = {
    "ppt 生成": "快速制作 PPT 幻灯片（也可传 task_type='ppt'）",
    "图片生成": "原生绘图模型生成图片（Seedream 系列，也可传 task_type='image'）",
    "视频生成": "原生视频生成技能（也可传 task_type='video'）",
    "帮我写作": "公文、文案、文章创作与润色",
    "录音转写": "语音/录音转文字与会议纪要整理",
    "音乐生成": "根据描述生成音乐或配乐",
    "ai 表格": "生成与分析表格、数据处理",
    "ppt": "生成、编辑和美化 PPT（内置技能）",
    "长文档写作": "书籍、手册与长文创作编辑",
    "word": "生成和编辑 Office Word 文件",
    "pdf": "阅读、创建、编辑与转换 PDF",
    "可视化": "把数据、流程、架构转成 ECharts 或 HTML/SVG 图表",
    "html": "单页 HTML 开发",
    "创意设计": "社媒封面、海报与电商套图视觉设计",
    "创意视频": "商业广告、口播视频与产品推广视频",
    "画板": "查看和编辑画板，绘制架构/流程/关系图",
    "markdown 笔记": "创建、上传与编辑 Markdown 文件",
    "云文档": "撰写、编辑、排版与优化云文档",
    "表格": "创建、编辑和分析在线表格",
    "多维表格": "搭建多维表格、跨表计算与图表分析",
}


def _norm(s):
    return "".join(ch for ch in str(s or "").lower() if ch.isalnum() or '\u4e00' <= ch <= '\u9fff')


def _note_for(name, kind):
    n = _norm(name)
    for k, v in SKILL_NOTES.items():
        if _norm(k) == n or (len(_norm(k)) >= 3 and _norm(k) in n):
            return v
    return "豆包插件（可自动挂载插件标签，或在任务开头显式指定调用）" if kind == "plugin" else "豆包内置/已安装技能（可直接挂载到对话输入框）"


def _pair_lines_to_items(text, kind, group_label=""):
    """Parse '<name>\\n<desc>' card pairs from settings pane text."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    out = []
    skip_exact = {"添加", "插件", "技能", "连接器", "豆包推荐", "精选", "办公管理", "金融", "营销增长", "电商", "内容创作", "教育科研", "效率工具"}
    i = 0
    while i < len(lines) - 1:
        a, b = lines[i], lines[i + 1]
        if a in skip_exact or a in ("豆包运营活动", "大家都在用", "查看全部", "Next slide") or b in skip_exact or (a.isdigit() and len(a) < 4):
            i += 1
            continue
        # Title short-ish and next line looks like description (not another short title)
        if len(a) <= 32 and len(b) >= 8 and not b.startswith("Version:"):
            out.append({"name": a, "desc": b, "kind": kind, "group": group_label})
            i += 2
        else:
            i += 1
    return out


def _find_bar_button_rect(conn, name):
    target = _norm(name)
    return web_engine.eval_js(conn, """
(() => {
  const ci = document.querySelector('[data-testid="chat_input"]') || document.body;
  const buttons = [...ci.querySelectorAll('button[data-skill-id^="skill_bar_button_"]')].filter(b => {
    const id = b.getAttribute('data-skill-id') || '';
    return id !== 'skill_bar_button_more';
  });
  const norm = s => [...String(s||'').toLowerCase()].filter(c => /[a-z0-9\\u4e00-\\u9fff]/.test(c)).join('');
  const t = norm("__NAME__");
  let hit = buttons.find(b => norm(b.textContent) === t);
  if (!hit) hit = buttons.find(b => t && (norm(b.textContent).includes(t) || (norm(b.textContent).length >= 2 && t.includes(norm(b.textContent)))));
  if (!hit) return null;
  hit.scrollIntoView({block: 'nearest'});
  const r = hit.getBoundingClientRect();
  if (r.width < 8) return null;
  return {x: r.left + r.width/2, y: r.top + r.height/2};
})()
""".replace("__NAME__", name))


def _open_skill_panel(conn):
    rect = web_engine.eval_js(conn, """
(() => {
  const ci = document.querySelector('[data-testid="chat_input"]') || document.body;
  // Work / cloud-computer mode exposes `general-agent-skill-button` (label 技能);
  // normal chat mode exposes `skill_bar_button_more` (label 更多技能).
  let b = ci.querySelector('[data-testid="general-agent-skill-button"]');
  if (!b || b.getBoundingClientRect().width <= 0) {
    const btns = [...ci.querySelectorAll('[data-testid="skill_bar_button_more"]')].filter(x => {
      const r = x.getBoundingClientRect();
      return r.width > 0 && ((x.textContent || '').includes('更多技能') || (x.textContent || '').trim() === '技能');
    });
    b = btns[0] || null;
  }
  if (!b) return null;
  b.scrollIntoView({block: 'nearest'});
  const r = b.getBoundingClientRect();
  if (r.width <= 0) return null;
  return {x: r.left + r.width/2, y: r.top + r.height/2};
})()
""")
    if rect:
        web_engine.page_click_rect(conn, rect)
        time.sleep(1.4)
        return bool(web_engine.eval_js(conn, "Boolean(document.querySelector('[data-testid=\"skill-panel-v2\"]') || document.querySelector('button[data-skill-panel-action=\"item\"]'))"))
    return False


def _find_panel_item_rect(conn, name):
    return web_engine.eval_js(conn, """
(() => {
  const buttons = [...document.querySelectorAll('button[data-skill-panel-action="item"]')];
  if (!buttons.length) return null;
  const norm = s => [...String(s||'').toLowerCase()].filter(c => /[a-z0-9\\u4e00-\\u9fff]/.test(c)).join('');
  const t = norm("__NAME__");
  const firstLine = b => (b.innerText || '').split('\\n')[0].trim();
  let hit = buttons.find(b => norm(firstLine(b)) === t);
  if (!hit) hit = buttons.find(b => { const n = norm(firstLine(b)); return t && n && (n.includes(t) || t.includes(n)); });
  if (!hit) return null;
  hit.scrollIntoView({block: 'center'});
  const r = hit.getBoundingClientRect();
  if (r.width < 20 || r.height < 10) return null;
  return {x: r.left + r.width/2, y: r.top + r.height/2, label: firstLine(hit)};
})()
""".replace("__NAME__", name))


def select_skill(conn, name):
    """Mount a Doubao skill or plugin by name into the CURRENT chat input (without sending).

    Returns dict with: ok, selected, mode ('quick_skill_bar' | 'skill_panel_chip' | 'plugin_chip' | 'prompt_directive'), message
    """
    name = str(name or "").strip()
    if not name:
        return {"ok": True, "selected": False, "mode": "none", "message": "未指定技能"}

    # 1. Quick skill bar button (e.g. PPT 生成 / 图片生成 / 视频生成)
    try:
        r = _find_bar_button_rect(conn, name)
        if r:
            web_engine.page_click_rect(conn, r)
            time.sleep(1.2)
            ci_txt = web_engine.eval_js(conn, "(document.querySelector('[data-testid=\"chat_input\"]')?.innerText || '')") or ""
            return {
                "ok": True, "selected": True, "mode": "quick_skill_bar",
                "message": f"已启用输入框技能「{name}」（原生技能输入模式）",
            }
    except Exception:
        pass

    # 2. Inline skill panel chip (`button[data-skill-panel-action="item"]`)
    try:
        if _open_skill_panel(conn):
            r2 = _find_panel_item_rect(conn, name)
            if r2:
                web_engine.page_click_rect(conn, r2)
                time.sleep(1.5)
                ci_txt = web_engine.eval_js(conn, "(document.querySelector('[data-testid=\"chat_input\"]')?.innerText || '')") or ""
                if _norm(name) in _norm(ci_txt) or _norm(r2.get("label")) in _norm(ci_txt):
                    return {
                        "ok": True, "selected": True, "mode": "skill_panel_chip",
                        "message": f"已在当前对话挂载技能标签「{r2.get('label') or name}」",
                    }
                # Fallback verification: panel closed and editor has chip span
                chip_present = web_engine.eval_js(conn, """
(() => {
  const ed = document.querySelector('[data-testid="chat_input_input"] .ProseMirror') || document.querySelector('.ProseMirror');
  return Boolean(ed && ed.querySelector('.input-inline-mention-node-view, button.mention, [data-skill-panel-item-id], [data-skill-id], [data-mention], .skill-tag, [class*="skill-chip"]'));
})()
""")
                if chip_present:
                    return {"ok": True, "selected": True, "mode": "skill_panel_chip", "message": f"已在当前对话挂载技能标签「{name}」（节点验证）"}
    except Exception:
        pass

    # 3. Plugin chip selector inside input (some modes expose a 插件 tab / plugin chip button)
    try:
        pl_rect = web_engine.eval_js(conn, """
(() => {
  const ci = document.querySelector('[data-testid="chat_input"]');
  if (!ci) return null;
  const cand = [...ci.querySelectorAll('button, [role="tab"]')].find(b => {
    const s = (b.textContent || '').trim();
    return s === '插件' && b.getBoundingClientRect().width > 0;
  });
  if (!cand) return null;
  const r = cand.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""")
        if pl_rect:
            web_engine.page_click_rect(conn, pl_rect)
            time.sleep(1.5)
            rp = web_engine.eval_js(conn, """
(() => {
  const buttons = [...document.querySelectorAll('button[data-skill-panel-action="item"], [role="menuitem"]')].filter(b => b.getBoundingClientRect().width > 0);
  const norm = s => [...String(s||'').toLowerCase()].filter(c => /[a-z0-9\\u4e00-\\u9fff]/.test(c)).join('');
  const t = norm("__NAME__");
  const b = buttons.find(x => norm(x.innerText.split('\\n')[0]) === t) || buttons.find(x => t && norm(x.innerText).includes(t));
  if (!b) return null;
  b.scrollIntoView({block:'center'});
  const r = b.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""".replace("__NAME__", name))
            if rp:
                web_engine.page_click_rect(conn, rp)
                time.sleep(1.2)
                return {"ok": True, "selected": True, "mode": "plugin_chip", "message": f"已在当前对话挂载插件「{name}」"}
    except Exception:
        pass

    # 4. Honest fallback: keep task flowing, instruct caller to prepend explicit plugin/skill invocation directive
    return {
        "ok": True, "selected": False, "mode": "prompt_directive",
        "message": f"未在输入框技能栏/技能面板中找到可直接挂载的「{name}」，已改为在任务正文前附加明确的调用「{name}」技能/插件指令",
    }


def list_skills(refresh=True):
    """List available Doubao quick skills, panel skills, installed skills and plugins (cached)."""
    cfg = store.get_config()
    if not refresh and cfg.get("cached_skills"):
        cached = cfg["cached_skills"]
        return {
            "ok": True, "cached": True, "items": cached,
            "skills": [x for x in cached if x.get("kind") != "plugin"],
            "plugins": [x for x in cached if x.get("kind") == "plugin"],
        }

    items = []
    seen_skill = {}
    seen_plug = {}
    conn, lock, tid = None, None, None
    try:
        conn, lock, tid = web_engine.open_page(None, new_tab=True, background=True)
        conn.call("Page.navigate", {"url": web_engine.BASE_CHAT}, timeout=20)
        # Wait for chat input area to mount
        deadline = time.time() + 25
        while time.time() < deadline:
            time.sleep(1.0)
            if web_engine.eval_js(conn, "Boolean(document.querySelector('[data-testid=\"chat_input\"]'))"):
                time.sleep(2)
                break

        # A. Quick skill bar buttons
        quick = web_engine.eval_js(conn, """
(() => {
  return [...document.querySelectorAll('button[data-skill-id^="skill_bar_button_"]')].map(b => {
    const id = b.getAttribute('data-skill-id') || '';
    const t = (b.textContent || '').trim();
    if (!t || id === 'skill_bar_button_more') return null;
    return {name: t, testid: b.getAttribute('data-testid') || ''};
  }).filter(Boolean);
})()
""") or []
        for q in quick:
            nm = q["name"]
            k = _norm(nm)
            if k not in seen_skill:
                seen_skill[k] = True
                items.append({"name": nm, "kind": "quick_skill", "category": "快捷技能", "desc": _note_for(nm, "skill"), "desc_short": _note_for(nm, "skill"), "mount": "skill_bar", "testid": q.get("testid", "")})

        # B. More-skills inline panel
        if _open_skill_panel(conn):
            panel_items = web_engine.eval_js(conn, """
(() => {
  return [...document.querySelectorAll('button[data-skill-panel-action="item"]')].map(b => {
    const lines = (b.innerText || '').split('\\n').map(s => s.trim()).filter(Boolean);
    if (!lines.length) return null;
    const sec = b.closest('section');
    const h3 = sec && sec.querySelector('h3[data-skill-panel-group-title]');
    return {name: lines[0], desc: lines.slice(1).join(' ') || '', group: h3 ? h3.innerText.trim() : ''};
  }).filter(Boolean);
})()
""") or []
            for p in panel_items:
                k = _norm(p["name"])
                note = p.get("desc") or _note_for(p["name"], "skill")
                if k not in seen_skill:
                    seen_skill[k] = True
                    items.append({"name": p["name"], "kind": "skill", "category": "内置技能", "group": p.get("group") or "技能", "desc": note, "mount": "skill_panel"})
                else:
                    # enrich existing quick entry with description
                    for it in items:
                        if _norm(it["name"]) == k and (not it.get("desc") or it["desc"] == _note_for(p["name"], "skill")):
                            it["desc"] = note

            # Close panel cleanly (click page title area outside input, ensure no search text typed)
            web_engine.eval_js(conn, "document.querySelector('[data-testid=\"editable_conversation_name\"]')?.dispatchEvent(new MouseEvent('click', {bubbles:true})); document.activeElement && document.activeElement.blur()")
            time.sleep(0.8)

        # C. Settings modal -> 插件·技能·连接器 -> 插件 tab & 技能 tab
        web_engine.eval_js(conn, "document.querySelector('[data-testid=\"sidebar_footer_setting_entry\"]')?.click()")
        time.sleep(2.8)
        nav_r = web_engine.eval_js(conn, """
(() => {
  const m = document.querySelector('[data-testid="settings_modal"]');
  const b = m && [...m.querySelectorAll('button')].find(x => (x.innerText||'').trim() === '插件·技能·连接器');
  if (!b) return null;
  const r = b.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""")
        if nav_r:
            web_engine.page_click_rect(conn, nav_r)
            time.sleep(2)
            for kind_key, tab_prefix in (("plugin", "插件"), ("installed_skill", "技能")):
                t_r = web_engine.eval_js(conn, f"""
(() => {{
  const m = document.querySelector('[data-testid="settings_modal"]');
  if (!m) return null;
  const b = [...m.querySelectorAll('button')].find(x => {{
    const s = (x.innerText||'').replace(/\\s/g, '');
    return s.length >= 2 && s.length <= 5 && s.startsWith('{tab_prefix}') && /\\d/.test(s.slice('{len(tab_prefix)}'));
  }});
  if (!b) return null;
  const r = b.getBoundingClientRect();
  return {{x: r.left+r.width/2, y: r.top+r.height/2}};
}})()
""")
                if t_r:
                    web_engine.page_click_rect(conn, t_r)
                    time.sleep(2.5)
                    pane_txt = web_engine.eval_js(conn, """
(() => {
  const m = document.querySelector('[data-testid="settings_modal"]');
  const pane = m && (m.querySelector('[class*="settingsPage"]') || m);
  return pane ? pane.innerText : '';
})()
""") or ""
                    pairs = _pair_lines_to_items(pane_txt, kind_key)
                    for p in pairs:
                        k = _norm(p["name"])
                        if kind_key == "plugin":
                            if k not in seen_plug and k not in seen_skill:
                                seen_plug[k] = True
                                items.append({"name": p["name"], "kind": "plugin", "category": "插件", "desc": p["desc"], "mount": "plugin"})
                        else:
                            if k not in seen_skill and k not in seen_plug:
                                seen_skill[k] = True
                                items.append({"name": p["name"], "kind": "skill", "category": "已安装扩展技能", "desc": p["desc"], "mount": "skill_panel"})

            # Close modal via top-right close button
            cr = web_engine.eval_js(conn, """
(() => {
  const m = document.querySelector('[data-testid="settings_modal"]');
  if (!m) return null;
  const mr = m.getBoundingClientRect();
  const b = [...m.querySelectorAll('button')].find(x => { const r = x.getBoundingClientRect(); return r.width>0 && r.top < mr.top + 60 && r.right > mr.right - 90; });
  if (!b) return null;
  const r = b.getBoundingClientRect();
  return {x: r.left+r.width/2, y: r.top+r.height/2};
})()
""")
            if cr:
                web_engine.page_click_rect(conn, cr)
    except Exception as e:
        return {"ok": False, "error": f"拉取豆包技能/插件列表失败：{e}", "items": cfg.get("cached_skills") or []}
    finally:
        if tid:
            try:
                web_engine.close_page_by_id(tid)
            except Exception:
                pass

    store.save_config({"cached_skills": items})
    skills = [x for x in items if x.get("kind") != "plugin"]
    plugins = [x for x in items if x.get("kind") == "plugin"]
    return {"ok": True, "cached": False, "count": len(items), "items": items, "skills": skills, "plugins": plugins}
