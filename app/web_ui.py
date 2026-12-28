# -*- coding: utf-8 -*-
"""Embedded modern HTML/CSS/JS dashboard served locally by gui_web.py."""

HTML_PAGE = r'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<link rel="icon" type="image/png" href="data:image/png;base64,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">
<meta name="theme-color" content="#eef4ec">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=IBM+Plex+Mono:wght@500;600;700&display=swap" rel="stylesheet">
<title>豆包工作协同桥</title>
<style>
/* DESIGN TOKENS — Industrial precision dashboard × Apple fluid material (no purple gradients) */
:root {
  --bg: #f4f3ee; --panel: rgba(255, 255, 253, 0.88); --solid: #fffefa; --soft: #eceee8;
  --border: rgba(22, 42, 38, 0.11); --border-strong: rgba(22, 42, 38, 0.2);
  --text: #172320; --sub: #55645f;
  --accent: #0d7a6f; --accent-ink: #ffffff; --accent2: #0d7a6f; --accent-soft: rgba(13, 122, 111, 0.1);
  --green: #0c7c59; --green-soft: rgba(12, 124, 89, 0.1); --orange: #b45309; --orange-soft: rgba(217, 119, 6, 0.12);
  --red: #c2413b; --red-soft: rgba(194, 65, 59, 0.1); --blue: #1d6fa5; --blue-soft: rgba(29, 111, 165, 0.1);
  --shadow: 0 1px 2px rgba(16, 38, 33, 0.04), 0 8px 24px -12px rgba(16, 38, 33, 0.1);
  --shadow-lg: 0 24px 64px -16px rgba(10, 28, 24, 0.25);
  --font-body: "Microsoft YaHei UI", "Microsoft YaHei", "PingFang SC", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: Consolas, "Cascadia Mono", "SFMono-Regular", "Courier New", monospace;
  --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-sheet: cubic-bezier(0.32, 0.72, 0, 1);
  --dur-fast: 160ms; --dur-base: 340ms;
  --radius-sm: 8px; --radius-md: 12px; --radius-lg: 18px;
}
[data-theme="dark"] {
  --bg: #0c1315; --panel: rgba(20, 30, 33, 0.88); --solid: #142024; --soft: #1c2b2f;
  --border: rgba(178, 220, 210, 0.11); --border-strong: rgba(178, 220, 210, 0.22);
  --text: #eaf2ef; --sub: #96aba4;
  --accent: #2fd3be; --accent-ink: #042a24; --accent2: #2fd3be; --accent-soft: rgba(47, 211, 190, 0.13);
  --green: #34d399; --green-soft: rgba(52, 211, 153, 0.12); --orange: #fbbf24; --orange-soft: rgba(251, 191, 36, 0.12);
  --red: #fb7185; --red-soft: rgba(251, 113, 133, 0.12); --blue: #60a5fa; --blue-soft: rgba(96, 165, 250, 0.12);
  --shadow: 0 2px 8px rgba(0, 0, 0, 0.25), 0 12px 32px -12px rgba(0, 0, 0, 0.5);
  --shadow-lg: 0 28px 72px rgba(0, 0, 0, 0.6);
}
* { box-sizing: border-box; }
html { background: var(--bg); }
body {
  margin: 0; font-family: var(--font-body); font-size: 14px; line-height: 1.65; letter-spacing: 0.012em;
  color: var(--text); background: var(--bg); -webkit-font-smoothing: antialiased;
  font-variant-numeric: tabular-nums;
}
/* Subtle atmospheric light field + top instrument tick-rule */
body::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: -1;
  background:
    radial-gradient(52rem 32rem at 8% -12%, rgba(13, 122, 111, 0.07), transparent 62%),
    radial-gradient(44rem 30rem at 100% 0%, rgba(217, 119, 6, 0.045), transparent 60%);
}
body::after {
  content: ""; position: fixed; top: 0; left: 0; right: 0; height: 6px; pointer-events: none; z-index: 10;
  background: repeating-linear-gradient(90deg, var(--border-strong) 0 1px, transparent 1px 12px);
  opacity: .45;
}
@media (prefers-reduced-motion: no-preference) {
  body { transition: background-color var(--dur-base) var(--ease-spring), color var(--dur-fast) ease; }
}
button, input, select, textarea { font-family: inherit; font-size: inherit; }
button { cursor: pointer; -webkit-tap-highlight-color: transparent; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 6px; }
.app { display: flex; min-height: 100vh; position: relative; }

/* Sidebar: precision instrument rail */
.sidebar {
  width: 246px; flex-shrink: 0; background: var(--panel); backdrop-filter: blur(22px) saturate(150%);
  -webkit-backdrop-filter: blur(22px) saturate(150%);
  border-right: 1px solid var(--border); padding: 26px 16px 18px; display: flex; flex-direction: column;
  position: sticky; top: 0; height: 100vh; z-index: 5;
}
.brand { display: flex; align-items: center; gap: 13px; padding: 0 8px 22px; margin-bottom: 8px; border-bottom: 1px solid var(--border); }
.brand-logo { width: 42px; height: 42px; border-radius: 11px; background: var(--accent); display: flex; align-items: center; justify-content: center; box-shadow: 0 6px 18px -6px rgba(13, 122, 111, 0.45); flex-shrink: 0; }
.brand-logo svg { stroke: var(--accent-ink) !important; }
.brand-title { font-size: 16px; font-weight: 800; letter-spacing: -0.015em; }
.brand-sub { font-size: 10.5px; font-family: var(--font-mono); color: var(--sub); letter-spacing: 0.04em; margin-top: 2px; }
.nav-btn {
  position: relative; display: flex; align-items: center; gap: 11px; width: 100%; text-align: left;
  border: 1px solid transparent; background: transparent; color: var(--sub);
  padding: 12px 14px; border-radius: 10px; margin-bottom: 4px; font-weight: 600; font-size: 13.5px;
  transition: background-color var(--dur-fast) var(--ease-spring), color var(--dur-fast) var(--ease-spring), transform 120ms ease-out;
}
.nav-btn:hover { background: var(--soft); color: var(--text); }
.nav-btn:active { transform: scale(0.98); }
.nav-btn.active { background: var(--accent-soft); color: var(--accent); border-color: rgba(13, 122, 111, 0.14); font-weight: 700; }
.nav-btn.active::before { content: ""; position: absolute; left: -1px; top: 9px; bottom: 9px; width: 3px; border-radius: 3px; background: var(--accent); }
.nav-btn svg { width: 18px; height: 18px; flex-shrink: 0; stroke-width: 1.85; }
.side-foot { margin-top: auto; background: var(--soft); border: 1px solid var(--border); border-radius: 14px; padding: 14px; }
#sideCredits { font-family: var(--font-mono); letter-spacing: -0.02em; font-size: 16px !important; margin-top: 4px; }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; background: var(--green); box-shadow: 0 0 0 4px var(--green-soft); }
.dot.red { background: var(--red); box-shadow: 0 0 0 4px var(--red-soft); }

/* Main stage */
.main { flex: 1; padding: 34px 38px 56px; max-width: 1400px; margin: 0 auto; min-width: 0; position: relative; z-index: 1; }
.topbar { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 26px; gap: 16px; flex-wrap: wrap; padding-bottom: 18px; border-bottom: 1px solid var(--border); }
.page-title { font-size: 29px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.15; margin: 0; }
.page-desc { color: var(--sub); font-size: 13px; margin-top: 6px; max-width: 70ch; }
.row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }

/* Buttons — press feedback on mousedown (Apple immediate response rule) */
.btn {
  border: 1px solid var(--border); background: var(--solid); color: var(--text);
  padding: 9px 15px; border-radius: 10px; font-weight: 600; font-size: 13px;
  display: inline-flex; align-items: center; gap: 6px;
  transition: transform 140ms var(--ease-spring), background-color var(--dur-fast) ease, border-color var(--dur-fast) ease, box-shadow var(--dur-fast) ease;
  box-shadow: 0 1px 2px rgba(0,0,0,.03); user-select: none;
}
.btn:hover { border-color: var(--accent); color: var(--accent); transform: translateY(-1px); }
.btn:active { transform: scale(0.97); }
.btn.primary { background: var(--accent); color: var(--accent-ink); border-color: transparent; padding: 10px 20px; font-size: 13.5px; box-shadow: 0 8px 20px -10px rgba(13, 122, 111, 0.5); }
.btn.primary:hover { color: var(--accent-ink); filter: brightness(1.06); box-shadow: 0 12px 24px -10px rgba(13, 122, 111, 0.55); }
.btn.sm { padding: 6px 12px; font-size: 12px; border-radius: 8px; min-height: 32px; }
.btn.ghost { background: transparent; box-shadow: none; border-color: transparent; }
.btn:disabled { opacity: .5; cursor: not-allowed; transform: none !important; }

/* KPI cards — sharp single accent edge, tabular figures, staggered reveal */
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 22px; }
.kpi {
  background: var(--panel); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border); border-top: 2px solid var(--accent); border-radius: var(--radius-md);
  padding: 18px 20px; box-shadow: var(--shadow); position: relative; overflow: hidden;
}
.kpi-top { display: flex; justify-content: space-between; align-items: center; color: var(--sub); font-size: 12px; font-weight: 600; letter-spacing: 0.03em; }
.kpi-ico { width: 30px; height: 30px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-family: var(--font-mono); }
.kpi-val { font-family: var(--font-mono); font-size: 26px; font-weight: 700; margin-top: 10px; letter-spacing: -0.04em; line-height: 1.2; }
.kpi-foot { font-size: 11.5px; color: var(--sub); margin-top: 7px; }
.bar-track { height: 5px; background: var(--soft); border-radius: 99px; margin-top: 10px; overflow: hidden; }
.bar-fill { height: 100%; background: var(--accent); border-radius: 99px; transition: width var(--dur-base) var(--ease-spring); }

/* Cards, forms and tags */
.grid { display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: 22px; align-items: start; }
.card {
  background: var(--panel); backdrop-filter: blur(18px) saturate(140%); -webkit-backdrop-filter: blur(18px) saturate(140%);
  border: 1px solid var(--border); border-radius: var(--radius-lg); box-shadow: var(--shadow); padding: 24px;
}
.card-h { font-size: 15.5px; font-weight: 800; letter-spacing: -0.015em; margin-bottom: 5px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.card-sub { font-size: 12.5px; color: var(--sub); margin-bottom: 18px; }
.field { margin-bottom: 15px; }
.label { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; font-size: 12.5px; font-weight: 700; color: var(--text); margin-bottom: 7px; }
.label span.hint { font-weight: 400; color: var(--sub); font-size: 11.5px; }
.input, select.input, textarea.input {
  width: 100%; border: 1px solid var(--border); background: var(--solid); color: var(--text);
  border-radius: 10px; padding: 10px 13px; outline: none; font-size: 13.5px;
  transition: border-color var(--dur-fast) ease, box-shadow var(--dur-fast) var(--ease-spring);
}
.input:hover { border-color: var(--border-strong); }
.input:focus { border-color: var(--accent); box-shadow: 0 0 0 3.5px var(--accent-soft); }
textarea.input { resize: vertical; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0 16px; }
.chip { font-size: 11.5px; padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border); background: var(--soft); color: var(--sub); cursor: pointer; font-weight: 600; transition: all var(--dur-fast) var(--ease-spring); }
.chip:hover { border-color: var(--accent); color: var(--accent); }
.chip:active { transform: scale(0.97); }
.chip.sel { background: var(--accent-soft); color: var(--accent); border-color: var(--accent); }
.model-preview { background: var(--soft); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; font-size: 12px; margin-bottom: 14px; }
.mp-tags { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 6px; }
.tag { font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 6px; display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; letter-spacing: 0.01em; }
.tag.green { background: var(--green-soft); color: var(--green); }
.tag.orange { background: var(--orange-soft); color: var(--orange); }
.tag.blue { background: var(--blue-soft); color: var(--blue); }
.tag.accent { background: var(--accent-soft); color: var(--accent); }
.tag.red { background: var(--red-soft); color: var(--red); }
details.adv summary { cursor: pointer; font-size: 12.5px; color: var(--sub); font-weight: 600; padding: 8px 0; user-select: none; }

/* Live task cards */
.task-item { padding: 14px 15px; border: 1px solid var(--border); background: var(--solid); border-radius: 12px; margin-bottom: 10px; cursor: pointer; transition: transform var(--dur-fast) var(--ease-spring), border-color var(--dur-fast) ease, box-shadow var(--dur-fast) ease; }
.task-item:hover { border-color: rgba(13, 122, 111, 0.4); transform: translateX(3px); box-shadow: var(--shadow); }
.task-item:active { transform: scale(0.99); }
.ti-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 7px; }
.ti-title { font-weight: 650; font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }
.ti-meta { display: flex; gap: 8px; align-items: center; font-size: 11.5px; color: var(--sub); flex-wrap: wrap; font-family: var(--font-mono); }
.pulse { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: var(--blue); margin-right: 4px; animation: pulse 1.4s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity: 1; transform: scale(1);} 50% { opacity: .35; transform: scale(1.3);} }
.spin { animation: spin 0.9s linear infinite; display: inline-block; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Notices & model cards */
.notice { border-radius: 12px; padding: 13px 16px; font-size: 12.5px; margin-bottom: 16px; border: 1px solid; line-height: 1.65; }
.notice.info { background: var(--accent-soft); border-color: rgba(13, 122, 111, 0.2); color: var(--text); }
.notice.warn { background: var(--orange-soft); border-color: rgba(217, 119, 6, 0.28); color: var(--text); }
.model-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(315px, 1fr)); gap: 16px; }
.mcard { background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 20px; box-shadow: var(--shadow); display: flex; flex-direction: column; transition: transform var(--dur-fast) var(--ease-spring), border-color var(--dur-fast) ease; }
.mcard:hover { transform: translateY(-2px); border-color: rgba(13, 122, 111, 0.32); }
.mcard-h { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 9px; }
.mcard-title { font-size: 15.5px; font-weight: 800; letter-spacing: -0.015em; }
.mcard-vendor { font-size: 11.5px; color: var(--sub); margin-top: 2px; }
.mcard-body { font-size: 12.5px; color: var(--text); margin: 6px 0; }
.mcard-label { color: var(--sub); font-weight: 600; font-size: 11.5px; }
.mcard-foot { margin-top: auto; padding-top: 14px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }

/* Tables */
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th { text-align: left; padding: 12px 12px; color: var(--sub); font-size: 11.5px; font-weight: 700; letter-spacing: 0.04em; border-bottom: 1px solid var(--border-strong); background: var(--soft); }
td { padding: 12px; border-bottom: 1px solid var(--border); vertical-align: middle; }
tbody tr { transition: background-color 120ms ease; }
tr:hover td { background: var(--soft); }
tr.click { cursor: pointer; }

/* Apple fluid sheet drawer (damping ratio ~0.8 curve) */
.drawer-mask { position: fixed; inset: 0; background: rgba(10, 24, 20, 0.28); backdrop-filter: blur(4px); opacity: 0; pointer-events: none; transition: opacity var(--dur-base) var(--ease-spring); z-index: 50; }
.drawer { position: fixed; top: 0; right: 0; bottom: 0; width: min(740px, 88vw); background: var(--solid); box-shadow: var(--shadow-lg); transform: translateX(104%); transition: transform 0.42s var(--ease-sheet); z-index: 51; display: flex; flex-direction: column; border-left: 1px solid var(--border); }
body.drawer-open .drawer-mask { opacity: 1; pointer-events: auto; }
body.drawer-open .drawer { transform: translateX(0); }
.drawer-h { padding: 22px 26px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.drawer-body { padding: 24px 26px; overflow-y: auto; flex: 1; }
.reply-box { background: var(--soft); border: 1px solid var(--border); border-radius: 14px; padding: 20px 22px; font-size: 14px; line-height: 1.8; white-space: pre-wrap; word-break: break-word; }
.reply-box h1, .reply-box h2, .reply-box h3 { margin: 14px 0 8px; line-height: 1.4; }

/* Toast & page transition */
.toast { position: fixed; top: 22px; right: 26px; background: rgba(20, 30, 28, 0.92); backdrop-filter: blur(16px); color: #eef6f3; padding: 12px 18px; border-radius: 12px; box-shadow: var(--shadow-lg); z-index: 100; opacity: 0; transform: translateY(-14px) scale(0.98); transition: all var(--dur-base) var(--ease-spring); pointer-events: none; font-size: 13px; max-width: 440px; border: 1px solid rgba(255,255,255,0.08); }
.toast.show { opacity: 1; transform: translateY(0) scale(1); }
.page { display: none; }
.page.active { display: block; }
@media (prefers-reduced-motion: no-preference) {
  .page.active { animation: stageIn var(--dur-base) var(--ease-spring) both; }
  .kpis .kpi:nth-child(1) { animation: stageIn var(--dur-base) var(--ease-spring) both; }
  .kpis .kpi:nth-child(2) { animation: stageIn var(--dur-base) 60ms var(--ease-spring) both; }
  .kpis .kpi:nth-child(3) { animation: stageIn var(--dur-base) 120ms var(--ease-spring) both; }
  .kpis .kpi:nth-child(4) { animation: stageIn var(--dur-base) 180ms var(--ease-spring) both; }
}
@keyframes stageIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

.meta-kv { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 16px; }
.kv { background: var(--soft); border: 1px solid var(--border); border-radius: 12px; padding: 13px 15px; }
.kv-k { font-size: 11.5px; color: var(--sub); font-weight: 600; }
.kv-v { font-size: 16px; font-weight: 800; margin-top: 4px; font-family: var(--font-mono); letter-spacing: -0.02em; }
.pack-item { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 11px 14px; background: var(--soft); border-radius: 10px; margin-bottom: 8px; font-size: 12.5px; }
pre.code { background: var(--soft); border: 1px solid var(--border); border-radius: 10px; padding: 12px; overflow-x: auto; font-size: 12px; font-family: var(--font-mono); }
.thumb-strip { display: flex; gap: 5px; align-items: center; flex-wrap: wrap; }
.thumb-img { width: 54px; height: 38px; object-fit: cover; border-radius: 7px; border: 1px solid var(--border); }
.media-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 12px; margin: 10px 0 18px; }
.media-card { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; background: var(--soft); }
.media-card img { width: 100%; height: 180px; object-fit: cover; display: block; cursor: zoom-in; transition: transform var(--dur-base) var(--ease-spring); }
.media-card img:hover { transform: scale(1.025); }
.media-card video { width: 100%; max-height: 260px; display: block; background: #0b0b0d; }
.media-card.wide { grid-column: 1 / -1; }
.media-card.wide video { max-height: 380px; }
.media-cap { padding: 8px 11px; font-size: 11px; color: var(--sub); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lightbox { position: fixed; inset: 0; background: rgba(10, 16, 15, 0.9); backdrop-filter: blur(8px); z-index: 200; display: none; align-items: center; justify-content: center; padding: 28px; cursor: zoom-out; }
.lightbox.show { display: flex; }
.lightbox img { max-width: 95vw; max-height: 92vh; border-radius: 10px; box-shadow: var(--shadow-lg); }

@media (max-width: 1020px) { .kpis { grid-template-columns: repeat(2, 1fr); } .grid { grid-template-columns: 1fr; } .sidebar { width: 78px; padding: 20px 10px; } .brand-txt, .nav-label, .side-foot .hide-sm { display: none; } .nav-btn { justify-content: center; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; transition-duration: 0.001ms !important; }
  .btn:hover, .task-item:hover, .mcard:hover { transform: none; }
}
/* <!-- Lucian UX/UI Prompt #435 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#435 --> */
/* <!-- Lucian UX/UI Prompt #426 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#426 --> */
/* <!-- Lucian UX/UI Prompt #039 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#039 --> */
/* <!-- Lucian UX/UI Prompt #434 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#434 --> */
/* ==================== Refactoring UI (Chinese Ed.) principles layer ====================
 * - P32-34: two font weights (500 body / 700 strong), three text colors by hue-adjusted contrast, not just size
 * - P36-38: no grey text on colored backgrounds -> same-hue saturated text colors
 * - P39-40: emphasize by de-emphasizing competitors; sidebar merges into page, only active item highlighted
 * - P52-54: button pyramid (1 solid primary / outline secondary / quiet tertiary); destructive stays quiet until confirm
 * - P60-63: non-linear spacing scale with >=25% adjacent step deltas: 4 / 8 / 12 / 16 / 24 / 32 / 48
 * - P83-84: ambiguous spacing — inside form group tight (6px), between groups wide (24px)
 * - P102-103: baseline alignment when mixing font sizes in one row
 * - P116-117: tight tracking on headings (-0.025em), wider tracking on all-caps labels (+0.08em)
 * - P124-133: 10-step hue-tinted neutral scale + 9-step accent scale; saturation preserved at lightness extremes
 * - P150-158: consistent top light source (top inner highlight, bottom ambient shadow), 4 elevation levels
 */
:root {
  color-scheme: light;
  /* 10-step warm-jade tinted neutral scale (hue ~168°, not pure black/white) */
  --n-50: #fafbf9; --n-100: #f4f5f1; --n-200: #eaede7; --n-300: #d9dfd7; --n-400: #b4beb8;
  --n-500: #7c8b84; --n-600: #556660; --n-700: #3a4c45; --n-800: #253831; --n-900: #172620;
  /* 9-step jade primary scale (HSL lightness extremes compensated with saturation & subtle hue shift) */
  --j-50: #eef8f5; --j-100: #dcf1eb; --j-200: #bce4da; --j-300: #8ecfc0; --j-400: #4fb6a2;
  --j-500: #229c88; --j-600: #138a77; --j-700: #0f6f5f; --j-800: #11584d; --j-900: #0e473e;

  --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px; --s5: 24px; --s6: 32px; --s8: 48px;
  --bg: var(--n-100); --solid: var(--n-50); --soft: var(--n-200); --panel: rgba(250, 251, 249, 0.88);
  --border: rgba(23, 38, 32, 0.08); --border-strong: rgba(23, 38, 32, 0.15);
  --text: var(--n-900); --sub: var(--n-600); --muted: var(--n-500);
  --accent: var(--j-700); --accent-ink: #f4fbf9; --accent-soft: var(--j-50); --accent-soft-hover: var(--j-100);
  --green: #0f6e4c; --green-soft: #e6f4ee; --orange: #9a4e08; --orange-soft: #fdf1e1;
  --red: #b8322a; --red-soft: #fcebe9; --blue: #1b5f92; --blue-soft: #e7f1fa;
  /* 4 elevation levels under single top light source */
  --z1: 0 1px 2px rgba(20, 40, 32, 0.05), 0 4px 14px -8px rgba(20, 40, 32, 0.08);
  --z2: 0 4px 12px -4px rgba(20, 40, 32, 0.1), 0 14px 30px -14px rgba(20, 40, 32, 0.14);
  --z3: 0 12px 28px -10px rgba(15, 32, 26, 0.2), 0 30px 64px -24px rgba(15, 32, 26, 0.28);
  --shadow: var(--z1); --shadow-lg: var(--z3);
}
[data-theme="dark"] {
  color-scheme: dark;
  --bg: #101816; --solid: #182320; --soft: #202e2a; --panel: rgba(24, 35, 32, 0.9);
  --border: rgba(180, 215, 202, 0.09); --border-strong: rgba(180, 215, 202, 0.18);
  --text: #e6efeb; --sub: #a3b6ae; --muted: #7c9188;
  --accent: #43ccb5; --accent-ink: #072b24; --accent-soft: rgba(67, 204, 181, 0.12); --accent-soft-hover: rgba(67, 204, 181, 0.2);
  --green: #5fd6a4; --green-soft: rgba(95, 214, 164, 0.12); --orange: #f4b860; --orange-soft: rgba(244, 184, 96, 0.12);
  --red: #f27d75; --red-soft: rgba(242, 125, 117, 0.12); --blue: #6bb3f0; --blue-soft: rgba(107, 179, 240, 0.12);
  --z1: 0 1px 2px rgba(0, 0, 0, 0.3), 0 6px 18px -8px rgba(0, 0, 0, 0.4);
  --z2: 0 6px 18px -6px rgba(0, 0, 0, 0.45), 0 16px 36px -14px rgba(0, 0, 0, 0.55);
  --z3: 0 18px 42px rgba(0, 0, 0, 0.55), 0 32px 72px rgba(0, 0, 0, 0.6);
}

/* Weight discipline: two weights (500 body/label, 700 title/numeric) instead of ubiquitous 800 */
body { font-weight: 400; line-height: 1.65; background: var(--bg); }
button, input, select, textarea, .label, .chip, .tag { font-weight: 500; }
.page-title { font-weight: 700; font-size: 28px; letter-spacing: -0.025em; }
.card-h { font-weight: 700; font-size: 15px; align-items: baseline; }
.brand-title { font-weight: 700; letter-spacing: -0.02em; }
.brand-sub { letter-spacing: 0.09em; font-size: 10px; font-weight: 500; color: var(--muted); text-transform: uppercase; }

/* De-emphasized sidebar so main content is the hero (P39-40) */
.sidebar { background: transparent; backdrop-filter: none; -webkit-backdrop-filter: none; border-right: 1px solid var(--border); box-shadow: none; }
.brand { border-bottom: 1px solid var(--border); padding-bottom: var(--s4); margin-bottom: var(--s3); }
.brand-logo { background: transparent !important; box-shadow: 0 5px 14px -4px rgba(10, 45, 38, 0.3) !important; border: none !important; overflow: hidden; padding: 0; }
.brand-logo img { width: 100%; height: 100%; object-fit: cover; display: block; border-radius: 10px; }
.nav-btn { font-weight: 500; color: var(--sub); padding: 11px 13px; border-radius: 10px; border-color: transparent; background: transparent; margin-bottom: var(--s1); }
.nav-btn.active { background: var(--accent-soft); color: var(--accent); border-color: transparent; font-weight: 700; }
.nav-btn.active::before { display: none; } /* clean flat pill, no double-indicator noise */
.nav-btn:not(.active):hover { background: var(--soft); color: var(--text); }
.side-foot { background: var(--n-100); border: 1px solid var(--border); box-shadow: none; }
[data-theme="dark"] .side-foot { background: var(--soft); }

/* Surface hierarchy without border-boxing every small box (Refactoring UI) */
.card { border: 1px solid var(--border); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45), var(--z1); background: var(--panel); }
[data-theme="dark"] .card { box-shadow: var(--z1); }
.kpi { border: 1px solid var(--border); border-top: 1px solid var(--border); box-shadow: var(--z1); background: var(--panel); }
.kpi::before { content: ""; position: absolute; left: 20px; top: 0; width: 28px; height: 3px; border-radius: 0 0 3px 3px; background: var(--accent); }
.kpi-val { font-weight: 700; font-size: 26px; letter-spacing: -0.03em; display: flex; align-items: baseline; min-height: 32px; }
.kpi-foot { color: var(--muted); font-size: 12px; font-weight: 400; }
.kpi-top { color: var(--sub); font-weight: 500; font-size: 12.5px; }
.kv, .pack-item, .model-preview { background: var(--soft); border-color: transparent; }

/* Form group spacing: tight label-input link (6px), generous group separation (24px) — P83-84 */
.field { margin-bottom: var(--s5); }
.label { font-weight: 500; color: var(--sub); font-size: 12.5px; margin-bottom: 6px; }
.label span.hint { color: var(--muted); font-weight: 400; }
.input, select.input, textarea.input { background: var(--solid); border: 1px solid var(--border-strong); font-weight: 400; transition: box-shadow .3s var(--ux-ease), border-color .2s ease; }
.input:focus { border-color: transparent; box-shadow: 0 0 0 1.5px var(--accent), 0 0 0 6px var(--accent-soft); }

/* Button pyramid — 1 solid primary, calm outline secondary, link-like tertiary (P52-54) */
.btn { font-weight: 500; border: 1px solid var(--border-strong); background: var(--solid); color: var(--text); box-shadow: none; }
.btn:hover { background: var(--soft); border-color: var(--border-strong); color: var(--text); transform: none; }
.btn.primary { background: var(--accent); color: var(--accent-ink); font-weight: 700; border-color: transparent; box-shadow: 0 1px 2px rgba(10, 50, 42, 0.18); }
.btn.primary:hover { background: var(--j-600); color: var(--accent-ink); filter: none; }
[data-theme="dark"] .btn.primary:hover { background: #6bdec9; color: #052b24; }
.btn.ghost, button.btn-link { background: transparent; border-color: transparent; box-shadow: none; color: var(--sub); }
button.btn-link:hover { color: var(--accent); background: var(--accent-soft); }
/* Make low-priority buttons that had blue/accent text calm down unless primary */
.row > .btn:not(.primary) { font-weight: 500; }

.tag { font-weight: 500; border-radius: 6px; }
.tag.green { background: var(--green-soft); color: var(--green); }
.tag.orange { background: var(--orange-soft); color: var(--orange); }
.tag.blue { background: var(--blue-soft); color: var(--blue); }
.tag.accent { background: var(--accent-soft); color: var(--accent); }
.tag.red { background: var(--red-soft); color: var(--red); }

/* Page-load orchestrated reveal (single moment, transform+opacity only) */
@media (prefers-reduced-motion: no-preference) {
  .card { animation: cardRise 480ms cubic-bezier(0.16, 1, 0.3, 1) both; }
}
@keyframes cardRise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }

/* ==================== Lucian Tokens mapped to project theme ==================== */
:root {
  --ux-page: var(--bg); --ux-surface: var(--solid); --ux-surface-2: var(--soft); --ux-surface-3: var(--soft);
  --ux-ink: var(--text); --ux-ink-2: var(--sub); --ux-ink-3: var(--muted);
  --ux-line: var(--border); --ux-line-2: var(--border-strong);
  --ux-accent: var(--accent); --ux-accent-soft: var(--accent-soft); --ux-mint: var(--green); --ux-warn: var(--orange); --ux-danger: var(--red);
  --ux-shadow: rgba(20, 40, 32, 0.12); --ux-shadow-strong: rgba(15, 35, 28, 0.3);
  --ux-ease: cubic-bezier(.2, .8, .2, 1); --ux-spring: cubic-bezier(.34, 1.45, .64, 1);
}
[data-theme="dark"] { --ux-shadow: rgba(0, 0, 0, 0.45); --ux-shadow-strong: rgba(0, 0, 0, 0.72); }
.ux, .ux *, .ux *::before, .ux *::after { box-sizing: border-box; }
.ux { font-family: var(--font-body); color: var(--ux-ink); -webkit-font-smoothing: antialiased; }
.ux :focus-visible { outline: 2px solid var(--ux-accent); outline-offset: 3px; }

/* Lucian #435 Toast — placement adapted to fixed bottom-right global notifications (footprint note) */
.u435{position:relative;width:340px;height:300px}
.u435-tr{position:absolute;left:50%;top:46px;height:40px;padding:0 22px;border:0;border-radius:999px;background:var(--ux-surface);box-shadow:0 0 0 1px var(--ux-line-2),0 6px 14px -8px var(--ux-shadow-strong);font-size:14px;font-weight:650;color:var(--ux-ink);transform:translateX(-50%) scale(var(--k,1));transition:transform .45s cubic-bezier(.34,1.7,.5,1),box-shadow .2s}
.u435-tr:hover{box-shadow:0 0 0 1px color-mix(in srgb,var(--ux-ink) 28%,transparent),0 8px 18px -8px var(--ux-shadow-strong)}
.u435-tr:active{--k:.92;transition:transform .1s var(--ux-ease)}
.u435 .u435-tr:focus-visible{outline:2px solid var(--ux-accent);outline-offset:3px}
.u435-rg{position:absolute;left:22px;right:22px;bottom:20px;height:76px}
.u435-t{position:absolute;left:0;right:0;bottom:0;height:56px;display:flex;align-items:center;gap:11px;padding:0 8px 0 14px;border-radius:16px;background:var(--ux-surface);background:light-dark(var(--ux-surface),var(--ux-surface-2));box-shadow:0 0 0 1px var(--ux-line-2),0 14px 30px -14px var(--ux-shadow-strong),0 2px 6px -2px var(--ux-shadow);transform-origin:50% 100%;transform:translate3d(var(--x,0px),var(--y,0px),0) scale(var(--s,1));opacity:var(--o,1);transition:transform .62s cubic-bezier(.3,1.42,.52,1),opacity .3s var(--ux-ease);touch-action:pan-y;user-select:none;-webkit-user-select:none;cursor:grab}
.u435-t.is-drag{transition:opacity .3s var(--ux-ease);cursor:grabbing}
.u435-t>*{transition:opacity .25s var(--ux-ease)}
.u435-t.is-back>*{opacity:0}
.u435-ic{position:relative;flex:none;width:22px;height:22px}
.u435-ic>span{position:absolute;inset:0;border-radius:50%;display:grid;place-items:center;transition:opacity .25s var(--ux-ease),transform .45s cubic-bezier(.34,1.6,.5,1)}
.u435-ic .ok{background:var(--ux-mint);color:var(--ux-surface)}
.u435-ic .bk{background:var(--ux-surface-3);color:var(--ux-ink-2);opacity:0;transform:scale(.4) rotate(-90deg)}
.u435-ic svg{width:13px;height:13px;fill:none;stroke:currentColor;stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}
.u435-ic .ok path{stroke-dasharray:18;stroke-dashoffset:18;animation:u435-draw .4s var(--ux-ease) .22s forwards}
.u435-t.is-in .u435-ic .ok{animation:u435-pop .5s cubic-bezier(.34,1.7,.5,1) .08s both}
@keyframes u435-draw{to{stroke-dashoffset:0}}
@keyframes u435-pop{from{transform:scale(.3)}}
.u435-t.is-undo .u435-ic .ok{opacity:0;transform:scale(.4) rotate(90deg)}
.u435-t.is-undo .u435-ic .bk{opacity:1;transform:none}
.u435-tx{flex:1;min-width:0;display:grid}
.u435-tx b{grid-area:1/1;font-size:13.5px;font-weight:600;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;transition:opacity .25s var(--ux-ease),transform .35s var(--ux-ease),filter .25s var(--ux-ease)}
.u435-tx b+b{opacity:0;transform:translateY(7px);filter:blur(3px)}
.u435-t.is-undo .u435-tx b:first-child{opacity:0;transform:translateY(-7px);filter:blur(3px)}
.u435-t.is-undo .u435-tx b+b{opacity:1;transform:none;filter:none}
.u435-un{flex:none;height:28px;padding:0 10px;border:0;border-radius:8px;background:var(--ux-surface-2);background:light-dark(var(--ux-surface-2),var(--ux-surface-3));font-size:12.5px;font-weight:650;color:var(--ux-ink);transition:opacity .2s var(--ux-ease),transform .3s var(--ux-ease),background-color .15s}
.u435-un:hover{background:var(--ux-surface-3)}
.u435-t.is-undo .u435-un{opacity:0;transform:scale(.9);pointer-events:none}
.u435-x{flex:none;width:26px;height:26px;padding:0;border:0;border-radius:8px;display:grid;place-items:center;background:none;color:var(--ux-ink-3);transition:background-color .15s,color .15s}
.u435-x:hover{background:var(--ux-surface-2);color:var(--ux-ink)}
.u435-x svg{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}
.u435 .u435-un:focus-visible,.u435 .u435-x:focus-visible{outline:2px solid var(--ux-accent);outline-offset:1px}
.u435-pb{position:absolute;left:16px;right:16px;bottom:0;height:2px;border-radius:2px;overflow:hidden}
.u435-pb i{display:block;height:100%;border-radius:inherit;background:var(--ux-mint);opacity:.75;transform-origin:0 50%;animation:u435-pb linear forwards}
.u435-t.is-undo .u435-pb i{background:var(--ux-ink-3)}
@keyframes u435-pb{from{transform:scaleX(1)}to{transform:scaleX(0)}}
.u435-rg.is-paused .u435-pb i{animation-play-state:paused}
.u435-live{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media (prefers-reduced-motion:reduce){.u435-pb{display:none}}
.ux.u435 { position: fixed; right: 24px; bottom: 24px; width: 348px; max-width: calc(100vw - 32px); height: 80px; z-index: 300; pointer-events: none; font-family: var(--font-body); }
.u435-rg { position: relative; left: auto; right: auto; bottom: auto; height: 76px; width: 100%; pointer-events: auto; }
.u435 .u435-t { background: var(--solid); height: 60px; border-radius: 16px; box-shadow: 0 0 0 1px var(--border), 0 18px 38px -16px rgba(10, 28, 22, 0.28), 0 3px 10px -4px rgba(10, 28, 22, 0.12); }
.u435 .u435-ic .ok { background: var(--green); color: #fff; }
.u435-pb i { background: var(--green); }
@media (max-width: 375px) { .ux.u435 { width: calc(100vw - 32px); right: 16px; } }

/* Lucian #426 Stats Odometer — only numeric parts kept, container size adapted to KPI slots */
.u426{position:relative;width:340px;height:300px;display:grid;place-items:center;color:var(--ux-ink)}
.u426-cd{display:grid;grid-template-columns:repeat(3,1fr);width:324px;margin:0;padding:22px 6px;border-radius:22px;background:var(--ux-surface);box-shadow:0 0 0 1px var(--ux-line),0 1px 2px var(--ux-shadow),0 20px 40px -26px var(--ux-shadow-strong);list-style:none}
.u426-c{position:relative;display:flex;flex-direction:column;align-items:center;gap:6px;padding:4px 0;cursor:default}
.u426-c+.u426-c::before{content:"";position:absolute;left:0;top:4px;bottom:4px;width:1px;background:var(--ux-line-2)}
.u426-n{display:flex;align-items:center;height:30px;font-size:24px;line-height:30px;font-weight:850;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.u426-n i{font-style:normal}
.u426-n i.st{margin-left:2px;font-size:18px;color:#F5B83D}

.u426-col{display:block;height:30px;overflow:hidden}
.u426-col span{display:flex;flex-direction:column;transform:translateY(calc(var(--d,0) * -30px));transition:transform 1.3s cubic-bezier(.25,1.12,.4,1);transition-delay:calc(var(--k,0) * 70ms)}
.u426-col span b{display:block;height:30px;padding:0 .5px;font-weight:inherit;text-align:center}
.u426-c small{font-size:11.5px;color:var(--ux-ink-3)}
@media (prefers-reduced-motion:reduce){.u426-col span{transition:none!important}}
.u426-n { font-size: 26px; font-weight: 700; height: 30px; font-family: var(--font-mono); letter-spacing: -0.03em; display: inline-flex; align-items: center; }
.u426-col { height: 30px; }
.u426-col span b { height: 30px; line-height: 30px; }
.u426-u { font-family: var(--font-body); font-size: 13px; font-weight: 500; color: var(--sub); margin-left: 5px; letter-spacing: 0; }

/* Lucian #039 Sliding pill tabs — tab bar adapted into history filter toolbar (width auto) */
.u039{position:relative;width:340px;height:380px}
.u039-tabs{position:relative;display:flex;padding:5px;border-radius:999px;background:var(--ux-surface);box-shadow:0 0 0 1px var(--ux-line)}
.u039-pill{position:absolute;left:0;top:5px;bottom:5px;width:var(--w,80px);border-radius:999px;background:var(--ux-ink);transform:translateX(var(--x,5px));box-shadow:0 8px 16px -10px var(--ux-shadow-strong);transition:transform .5s var(--ux-spring),width .5s var(--ux-spring)}
.u039-tab{position:relative;flex:1;height:42px;border:0;padding:0;border-radius:999px;background:none;font-size:14px;font-weight:680;color:var(--ux-ink-2);white-space:nowrap;transition:color .35s var(--ux-ease)}
.u039-tab[aria-selected="true"]{color:var(--ux-page)}
.u039-tab:focus-visible{outline:2px solid var(--ux-accent);outline-offset:2px}
.u039-panel{position:relative;height:312px;margin-top:14px;overflow:hidden;border-radius:22px}
.u039-list{position:absolute;inset:0;margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:8px}
.u039-row{display:flex;align-items:center;gap:12px;padding:10px;border-radius:18px;background:var(--ux-surface);box-shadow:0 0 0 1px var(--ux-line);transition:transform .55s var(--ux-spring),opacity .35s var(--ux-ease)}
.u039-art{position:relative;width:52px;height:52px;flex:none;border-radius:14px;background:var(--g);overflow:hidden}
.u039-art::after{content:"";position:absolute;inset:0;background:radial-gradient(circle at 30% 25%,rgba(255,255,255,.45),transparent 55%)}
.u039-row b{display:block;font-size:15px;font-weight:700;letter-spacing:-.02em}
.u039-row small{display:block;margin-top:3px;font-size:12.5px;color:var(--ux-ink-3)}
.u039-row em{margin-left:auto;font-style:normal;font-size:12.5px;font-weight:650;color:var(--ux-ink-3);font-variant-numeric:tabular-nums}
.u039-badge{margin-left:6px;padding:2px 6px;border-radius:6px;font-size:10.5px;font-weight:800;background:var(--ux-accent-soft);color:var(--ux-accent);vertical-align:2px}
.hist-tabs-wrap { margin-bottom: 14px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.u039-tabs { width: auto; display: inline-flex; }
.u039-tab { min-width: 82px; height: 38px; font-size: 13px; font-weight: 500; }
.u039-tab[aria-selected="true"] { color: var(--ux-page); font-weight: 600; }
[data-theme="dark"] .u039-tab[aria-selected="true"] { color: #072b24; }
.u039-pill { background: var(--ux-ink); }
[data-theme="dark"] .u039-pill { background: var(--accent); }
.ux.u039 { width: auto; height: auto; }
.u039-panel { display: none; }

/* Lucian #434 Input states — focus halo & error shake applied to .input */
.u434{position:relative;width:340px;height:300px;display:grid;place-items:center}
.u434-w{width:284px}
.u434-w label{display:block;margin:0 0 8px 2px;font-size:13px;font-weight:600;color:var(--ux-ink-2)}
.u434-f{position:relative;display:flex;align-items:center;height:52px;padding:0 12px 0 16px;border-radius:14px;background:var(--ux-surface);background:light-dark(var(--ux-surface),var(--ux-surface-2));box-shadow:0 0 0 1px var(--ux-line-2),0 8px 20px -14px var(--ux-shadow-strong);transition:box-shadow .3s var(--ux-ease)}
.u434-f.is-focus{box-shadow:0 0 0 1.5px var(--ux-accent),0 0 0 6px var(--ux-accent-soft),0 8px 20px -14px var(--ux-shadow-strong)}
.u434-f.is-err{box-shadow:0 0 0 1.5px var(--ux-danger),0 0 0 6px color-mix(in srgb,var(--ux-danger) 14%,transparent);animation:u434-shake .45s cubic-bezier(.36,.07,.19,.97)}
.u434-f.is-ok{box-shadow:0 0 0 1.5px var(--ux-mint),0 0 0 6px color-mix(in srgb,var(--ux-mint) 14%,transparent)}
@keyframes u434-shake{15%,85%{transform:translateX(-2px)}30%,70%{transform:translateX(5px)}45%,55%{transform:translateX(-7px)}}
.u434-in{flex:1;min-width:0;height:100%;padding:0;border:0;background:none;outline:none;font-size:15.5px;font-weight:500;color:var(--ux-ink)}
.u434 .u434-in:focus-visible{outline:none}
.u434-ic{position:relative;flex:none;width:26px;height:26px}
.u434-ic span{position:absolute;inset:0;border-radius:50%;display:grid;place-items:center;opacity:0;transform:scale(.2) rotate(-40deg);transition:opacity .15s,transform .25s var(--ux-ease)}
.u434-ic svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.u434-ic .ok{background:var(--ux-mint);color:var(--ux-surface)}
.u434-ic .no{background:var(--ux-danger);color:var(--ux-surface)}
.u434-f.is-ok .u434-ic .ok,.u434-f.is-err .u434-ic .no{opacity:1;transform:none;transition:opacity .15s,transform .6s cubic-bezier(.3,1.9,.5,1)}
.u434-ok path{stroke-dasharray:20;stroke-dashoffset:20}
.u434-f.is-ok .u434-ic .ok path{stroke-dashoffset:0;transition:stroke-dashoffset .35s var(--ux-ease) .12s}
.u434-ok path{transition:none}
.u434-msg{display:grid;margin:9px 0 0 2px;min-height:20px;font-size:13px;line-height:1.4}
.u434-msg span{grid-area:1/1;opacity:0;transform:translateY(-6px);transition:opacity .2s var(--ux-ease),transform .45s cubic-bezier(.3,1.5,.5,1)}
.u434-msg .h{color:var(--ux-ink-3)}
.u434-msg .e{color:var(--ux-danger)}
.u434-msg .s{color:var(--ux-mint)}
.u434-w[data-s="idle"] .u434-msg .h,.u434-w[data-s="err"] .u434-msg .e,.u434-w[data-s="ok"] .u434-msg .s{opacity:1;transform:none}
.input.is-ux-err { border-color: transparent !important; box-shadow: 0 0 0 1.5px var(--red), 0 0 0 6px var(--red-soft) !important; animation: u434-shake .45s cubic-bezier(.36,.07,.19,.97); }
.ux-err-hint { font-size: 12px; color: var(--red); margin-top: 7px; opacity: 0; transform: translateY(-4px); transition: opacity .2s var(--ux-ease), transform .4s cubic-bezier(.3, 1.5, .5, 1); display: none; }
.ux-err-hint.show { display: block; opacity: 1; transform: none; }


/* Odometer column guard (ensure digits stack vertically and only one row visible) */
.u426-n .u426-col { display: block !important; height: 30px !important; overflow: hidden !important; width: 0.62em; flex: none; }
.u426-n .u426-col > span { display: flex !important; flex-direction: column !important; width: 100%; }
.u426-n .u426-col > span > b { display: block !important; height: 30px !important; line-height: 30px !important; text-align: center; width: 100%; }

/* ==================== v3.0.0 SCENE THEMES (palette + scene silhouette tokens + particles) ==================== */
:root[data-scene="forest"] {
  --bg: #eef4ec; --solid: #fbfdf9; --soft: #e2ede0; --panel: rgba(251,253,249,0.82);
  --text: #12291c; --sub: #466652; --muted: #6d8b78;
  --accent: #1e8a5a; --accent-ink: #f4fff8; --accent2: #1e8a5a; --accent-soft: rgba(30,138,90,0.12);
  --green: #15803d; --orange: #b45309; --blue: #1d6fa5; --red: #c2413b;
  --sc-far: #7fb896; --sc-mid: #4c9672; --sc-near: #266b49; --border: rgba(24,68,44,0.12);
  --accent-soft: rgba(30,138,90,0.12);
}
:root[data-scene="forest"][data-theme="dark"] {
  --bg: #0a1610; --solid: #14241b; --soft: #1b2f23; --panel: rgba(20,36,27,0.8);
  --text: #e6f5ea; --sub: #9cc4ab; --muted: #749d84;
  --accent: #4ade80; --accent-ink: #052314; --accent2: #4ade80; --accent-soft: rgba(74,222,128,0.14);
  --green: #4ade80; --orange: #fbbf24; --blue: #60a5fa; --red: #f87171;
  --sc-far: #1d4d35; --sc-mid: #153b28; --sc-near: #0e2a1d; --border: rgba(130,230,170,0.12);
}
:root[data-scene="sakura"] {
  --bg: #fbf2f6; --solid: #fffafd; --soft: #f6e4ee; --panel: rgba(255,250,253,0.82);
  --text: #331724; --sub: #7a4b62; --muted: #a47a8f;
  --accent: #df4f86; --accent-ink: #ffffff; --accent2: #df4f86; --accent-soft: rgba(223,79,134,0.12);
  --green: #0f8a5f; --orange: #c26a0a; --blue: #4f6dd4; --red: #d9384e;
  --sc-far: #e9a7c4; --sc-mid: #d97ca5; --sc-near: #b34d7b; --border: rgba(140,50,95,0.12);
  --accent-soft: rgba(223,79,134,0.12);
}
:root[data-scene="sakura"][data-theme="dark"] {
  --bg: #180b15; --solid: #271220; --soft: #34182b; --panel: rgba(39,18,32,0.8);
  --text: #fce8f1; --sub: #d5a4bc; --muted: #aa7e95;
  --accent: #fb7aa8; --accent-ink: #2a0a1a; --accent2: #fb7aa8; --accent-soft: rgba(251,122,168,0.15);
  --green: #5fd6a4; --orange: #fbbf24; --blue: #93c5fd; --red: #fb7185;
  --sc-far: #5a2b45; --sc-mid: #3f1d31; --sc-near: #2b1222; --border: rgba(251,122,168,0.14);
}
:root[data-scene="aurora"] {
  --bg: #ebf6fa; --solid: #f9fdff; --soft: #dff0f6; --panel: rgba(249,253,255,0.82);
  --text: #0e2836; --sub: #3d6378; --muted: #6c8fa3;
  --accent: #0c95a8; --accent-ink: #f2feff; --accent2: #0c95a8; --accent-soft: rgba(12,149,168,0.12);
  --green: #0d8a74; --orange: #c2690c; --blue: #1d6fd4; --red: #d43b4f;
  --sc-far: #8fd3e0; --sc-mid: #52b0c4; --sc-near: #2b8098; --border: rgba(20,95,125,0.12);
  --accent-soft: rgba(12,149,168,0.12);
}
:root[data-scene="aurora"][data-theme="dark"] {
  --bg: #061322; --solid: #0d2236; --soft: #123049; --panel: rgba(13,34,54,0.78);
  --text: #e3f7ff; --sub: #9ccfe3; --muted: #6ca0bc;
  --accent: #2ee6d6; --accent-ink: #032a2b; --accent2: #2ee6d6; --accent-soft: rgba(46,230,214,0.15);
  --green: #34d399; --orange: #fbbf24; --blue: #38bdf8; --red: #fb7185;
  --sc-far: #184b63; --sc-mid: #103449; --sc-near: #0a2234; --border: rgba(46,230,214,0.15);
}
:root[data-scene="sunset"] {
  --bg: #fbf5ec; --solid: #fffdf8; --soft: #f5e9d7; --panel: rgba(255,253,248,0.82);
  --text: #352312; --sub: #75583a; --muted: #a0825f;
  --accent: #d96b13; --accent-ink: #fffaf3; --accent2: #d96b13; --accent-soft: rgba(217,107,19,0.12);
  --green: #4d8c2a; --orange: #c2590b; --blue: #3b7cc4; --red: #c93b3b;
  --sc-far: #f3c68d; --sc-mid: #e6a05c; --sc-near: #bd6e33; --border: rgba(120,70,20,0.13);
  --accent-soft: rgba(217,107,19,0.12);
}
:root[data-scene="sunset"][data-theme="dark"] {
  --bg: #19110b; --solid: #291b12; --soft: #362417; --panel: rgba(41,27,18,0.8);
  --text: #fdf0e0; --sub: #d6b48f; --muted: #a88768;
  --accent: #fbbf24; --accent-ink: #2c1702; --accent2: #fbbf24; --accent-soft: rgba(251,191,36,0.15);
  --green: #84cc16; --orange: #fb923c; --blue: #60a5fa; --red: #f87171;
  --sc-far: #66391e; --sc-mid: #4a2815; --sc-near: #331b0e; --border: rgba(251,191,36,0.14);
}
:root[data-scene="ink"] {
  --bg: #f5f1e7; --solid: #fcfaf5; --soft: #eae5d8; --panel: rgba(252,250,245,0.85);
  --text: #1e2624; --sub: #4d5a57; --muted: #7d8783;
  --accent: #2d4a43; --accent-ink: #f7f5ee; --accent2: #2d4a43; --accent-soft: rgba(45,74,67,0.11);
  --green: #3b6e55; --orange: #9c6a2e; --blue: #4c6473; --red: #a8443b;
  --sc-far: #b4beb8; --sc-mid: #8b9892; --sc-near: #5e6d67; --border: rgba(35,50,45,0.12);
  --accent-soft: rgba(45,74,67,0.11);
}
:root[data-scene="ink"][data-theme="dark"] {
  --bg: #121716; --solid: #1b2321; --soft: #232e2b; --panel: rgba(27,35,33,0.82);
  --text: #e8ebe4; --sub: #a8b3ad; --muted: #7f8b85;
  --accent: #9fc5b8; --accent-ink: #10201b; --accent2: #9fc5b8; --accent-soft: rgba(159,197,184,0.13);
  --green: #86c5a4; --orange: #d9b075; --blue: #93aab8; --red: #e0857d;
  --sc-far: #33433e; --sc-mid: #25332f; --sc-near: #19221f; --border: rgba(159,197,184,0.12);
}
:root[data-scene="cosmos"] {
  --bg: #eff1fa; --solid: #fbfcff; --soft: #e3e7f7; --panel: rgba(251,252,255,0.82);
  --text: #191d3a; --sub: #4c5482; --muted: #7a81a8;
  --accent: #4f5bd5; --accent-ink: #ffffff; --accent2: #4f5bd5; --accent-soft: rgba(79,91,213,0.11);
  --green: #0d8a67; --orange: #c26a14; --blue: #2b6de0; --red: #d43d5b;
  --sc-far: #a5b1e8; --sc-mid: #7a8ad9; --sc-near: #4f5fc2; --border: rgba(55,65,145,0.12);
  --accent-soft: rgba(79,91,213,0.11);
}
:root[data-scene="cosmos"][data-theme="dark"] {
  --bg: #090d1c; --solid: #131a30; --soft: #1a2442; --panel: rgba(19,26,48,0.78);
  --text: #eef1ff; --sub: #b0bce6; --muted: #7c8ac2;
  --accent: #8b9eff; --accent-ink: #0c1233; --accent2: #8b9eff; --accent-soft: rgba(139,158,255,0.15);
  --green: #34d399; --orange: #fbbf24; --blue: #60a5fa; --red: #fb7185;
  --sc-far: #27346b; --sc-mid: #1b254f; --sc-near: #121a3a; --border: rgba(139,158,255,0.16);
}

/* v3 theme-aware panels, shadows & atmosphere — readable text over translucent glass */
[data-theme="light"] .kpi, [data-theme="light"] .mcard, [data-theme="light"] .kv, [data-theme="light"] .task-item {
  --green-soft: color-mix(in srgb, var(--green) 11%, transparent);
  --orange-soft: color-mix(in srgb, var(--orange) 12%, transparent);
  --blue-soft: color-mix(in srgb, var(--blue) 12%, transparent);
  --red-soft: color-mix(in srgb, var(--red) 11%, transparent);
}
:root { --green-soft: rgba(21, 128, 61, 0.1); --orange-soft: rgba(180, 83, 9, 0.11); --blue-soft: rgba(29, 111, 165, 0.11); --red-soft: rgba(194, 65, 59, 0.1); }
:root[data-theme="dark"] { --green-soft: rgba(74, 222, 128, 0.13); --orange-soft: rgba(251, 191, 36, 0.13); --blue-soft: rgba(96, 165, 250, 0.13); --red-soft: rgba(248, 113, 113, 0.13); }

.btn.primary { background: var(--accent) !important; color: var(--accent-ink) !important; }
.btn.primary:hover { filter: brightness(1.07) !important; background: var(--accent) !important; }
.nav-btn.active { background: var(--accent-soft) !important; color: var(--accent) !important; }
.brand-logo { background: transparent !important; }

/* Background scene layers (SVG silhouettes + aurora + particles) */
.scene-layer { position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }
#sceneAurora { position: absolute; inset: -20% -10% auto -10%; height: 75vh; opacity: 0; transition: opacity 1.2s ease; filter: blur(38px); }
#sceneAurora.on { opacity: .55; }
[data-theme="dark"] #sceneAurora.on { opacity: .72; }
#sceneAurora.aurora-bands {
  background:
    radial-gradient(ellipse 65% 38% at 28% 38%, rgba(45, 232, 210, 0.65), transparent 70%),
    radial-gradient(ellipse 58% 35% at 70% 30%, rgba(68, 155, 255, 0.6), transparent 70%),
    radial-gradient(ellipse 42% 30% at 50% 55%, rgba(155, 110, 255, 0.38), transparent 72%);
}
#sceneSvgWrap { position: absolute; inset: 0; width: 100%; height: 100%; transition: opacity .8s ease; }
#sceneSvgWrap svg { width: 100%; height: 100%; display: block; }
#fxCanvas { position: fixed; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }
body { background: var(--bg); transition: background-color .6s ease; }
.scene-root-present .main, .scene-root-present .sidebar { position: relative; z-index: 2; }

/* Mood banner strip inside topbar page-desc (subtle, literary) */
.mood-line { display: inline-flex; align-items: center; gap: 8px; margin-top: 8px; padding: 4px 12px; border-radius: 999px; font-size: 11.5px; font-weight: 500; background: var(--accent-soft); color: var(--accent); letter-spacing: .04em; }

/* Theme gallery cards in Settings */
.theme-gallery { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-bottom: 16px; }
.theme-card {
  cursor: pointer; border: 2px solid var(--border); border-radius: 16px; overflow: hidden; background: var(--solid);
  transition: transform .3s cubic-bezier(.22, 1, .36, 1), box-shadow .3s ease, border-color .25s ease; position: relative;
}
.theme-card:hover { transform: translateY(-3px); box-shadow: 0 14px 30px -16px rgba(0,0,0,.25); }
.theme-card.sel { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.theme-preview { height: 112px; position: relative; overflow: hidden; }
.theme-preview svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.theme-info { padding: 11px 13px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.theme-name { font-size: 13.5px; font-weight: 700; color: var(--text); }
.theme-tag { font-size: 10.5px; color: var(--sub); margin-top: 2px; }
.theme-sel-badge { font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: var(--accent); color: var(--accent-ink); opacity: 0; }
.theme-card.sel .theme-sel-badge { opacity: 1; }

.seg-group { display: inline-flex; padding: 3px; border-radius: 10px; background: var(--soft); border: 1px solid var(--border); gap: 2px; flex-wrap: wrap; }
.seg-btn { border: 0; background: transparent; color: var(--sub); font-size: 12px; font-weight: 500; padding: 6px 12px; border-radius: 8px; cursor: pointer; transition: all .2s ease; }
.seg-btn.sel { background: var(--solid); color: var(--accent); font-weight: 700; box-shadow: 0 1px 4px rgba(0,0,0,.08); }

/* Deploy mode choice cards */
.deploy-opt { display: flex; align-items: flex-start; gap: 10px; padding: 11px 14px; border-radius: 12px; border: 1px solid var(--border); background: var(--solid); cursor: pointer; margin-bottom: 8px; transition: border-color .2s, background-color .2s; }
.deploy-opt:hover { border-color: var(--accent); }
.deploy-opt.sel { border-color: var(--accent); background: var(--accent-soft); }
.deploy-opt input { margin-top: 4px; accent-color: var(--accent); }
.deploy-opt b { font-size: 13px; display: block; color: var(--text); }
.deploy-opt span { font-size: 11.5px; color: var(--sub); line-height: 1.5; display: block; margin-top: 2px; }

@media (max-width: 900px) { .theme-gallery { grid-template-columns: 1fr; } }
@media (prefers-reduced-motion: reduce) { .theme-card, .scene-layer { transition: none !important; } }


/* Window-frosted glass panels: scenery silhouettes softly visible through cards without hurting text legibility */
:root[data-theme="light"] { --panel: var(--solid); --panel: color-mix(in srgb, var(--solid) 78%, transparent); }
:root[data-theme="dark"] { --panel: var(--solid); --panel: color-mix(in srgb, var(--solid) 75%, transparent); }
.kpi, .mcard { backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%); }

/* ==================== v3.1.0 TOP APP BAR (Linear / Vercel / Notion top-nav pattern; no AI-sidebar cliche) ====================
 * Reference pattern: 5 modules (<=7) -> lightweight top navigation, 48-64px height; compact product mark top-left (no subtitle),
 * primary destinations in middle, account/status/theme cluster top-right.
 */
.app { display: block !important; min-height: 100vh; }
.top-header {
  position: sticky; top: 0; z-index: 40;
  background: var(--panel); backdrop-filter: blur(24px) saturate(160%); -webkit-backdrop-filter: blur(24px) saturate(160%);
  border-bottom: 1px solid var(--border); box-shadow: none;
}
.th-inner { max-width: 1360px; margin: 0 auto; height: 60px; display: flex; align-items: center; gap: 26px; padding: 0 28px; }
.th-brand { display: flex; align-items: center; gap: 10px; cursor: pointer; flex-shrink: 0; user-select: none; }
.th-logo { width: 30px; height: 30px; border-radius: 8px; display: block; box-shadow: 0 2px 8px -2px rgba(10,40,38,0.22); }
.th-name { font-size: 15px; font-weight: 600; letter-spacing: -0.02em; color: var(--text); white-space: nowrap; }
.th-ver { font-size: 11px; font-weight: 500; color: var(--muted); font-family: var(--font-mono); letter-spacing: 0; margin-left: 1px; }
.th-nav { display: flex; align-items: stretch; gap: 2px; height: 100%; flex: 1; }
.th-nav .nav-btn {
  width: auto; height: 100%; padding: 0 15px; margin: 0; border-radius: 0; background: transparent !important;
  color: var(--sub); font-weight: 500; font-size: 13.5px; position: relative; border: 0; box-shadow: none;
  transition: color .18s ease, background-color .18s ease;
}
.th-nav .nav-btn:hover { color: var(--text); background: rgba(127,127,127,0.06) !important; transform: none; }
.th-nav .nav-btn.active { color: var(--accent) !important; font-weight: 600; background: transparent !important; }
.th-nav .nav-btn.active::before { display: none; }
.th-nav .nav-btn.active::after { content: ""; position: absolute; left: 14px; right: 14px; bottom: -1px; height: 2px; background: var(--accent); border-radius: 2px 2px 0 0; }
.th-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.th-status-pill { display: inline-flex; align-items: center; gap: 5px; padding: 5px 11px; border-radius: 999px; background: var(--soft); border: 1px solid var(--border); font-size: 12px; font-weight: 500; color: var(--sub); cursor: pointer; white-space: nowrap; }
.th-status-pill .dot { margin-right: 2px; width: 7px; height: 7px; }
.th-credit-pill { display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; border-radius: 999px; background: var(--soft); border: 1px solid var(--border); font-size: 12px; color: var(--sub); white-space: nowrap; }
#sideCredits { font-size: 12px !important; font-weight: 600; font-family: var(--font-mono); margin-top: 0 !important; color: var(--accent); letter-spacing: -0.01em; }
.th-cred-k { font-size: 11px; color: var(--muted); }
.th-theme-dots { display: flex; align-items: center; gap: 7px; padding: 0 3px; }
.th-dot { width: 14px; height: 14px; border-radius: 50%; cursor: pointer; border: 1px solid rgba(0,0,0,0.14); transition: transform .2s cubic-bezier(.22,1,.36,1), box-shadow .2s ease; flex: none; }
.th-dot:hover { transform: scale(1.2); }
.th-dot.sel { box-shadow: 0 0 0 2px var(--solid), 0 0 0 3.5px var(--text); transform: scale(1.06); }
.th-mode-btn { border: 1px solid var(--border); background: var(--soft); color: var(--text); font-size: 12px; font-weight: 500; border-radius: 999px; padding: 5px 11px; cursor: pointer; white-space: nowrap; transition: background-color .2s ease; }
.th-mode-btn:hover { background: var(--accent-soft); color: var(--accent); }

.main { max-width: 1280px !important; margin: 0 auto !important; padding: 26px 32px 64px !important; width: 100%; }
.scene-root-present .sidebar { display: none; }

.about-ver-line { margin-top: 22px; text-align: center; font-size: 11.5px; color: var(--muted); letter-spacing: 0.02em; }

@media (max-width: 1180px) {
  .th-inner { gap: 14px; padding: 0 18px; }
  .th-nav .nav-btn { padding: 0 11px; font-size: 13px; }
  .th-theme-dots { display: none; }
}
@media (max-width: 860px) {
  .th-inner { flex-wrap: wrap; height: auto; padding: 10px 14px 0; gap: 8px; }
  .th-nav { order: 3; width: 100%; overflow-x: auto; }
  .th-nav .nav-btn { height: 42px; white-space: nowrap; padding: 0 12px; }
  .th-right { margin-left: auto; }
  .th-credit-pill { display: none; }
  .main { padding: 20px 14px 50px !important; }
}


/* Seamless titlebar integration: HTML header acts as pure navigation bar right below native window bar */
.top-header { background: var(--bg); background: color-mix(in srgb, var(--bg) 86%, transparent); box-shadow: none; border-bottom: 1px solid var(--border); }
.th-inner { height: 50px; padding: 0 26px; gap: 20px; }
.th-nav .nav-btn { font-size: 13px; padding: 0 14px; }
.th-ver { font-size: 10.5px !important; color: var(--muted) !important; opacity: 0.72; background: transparent; border: 0; padding: 0 0 0 2px; font-family: var(--font-mono); user-select: none; }
@media (max-width: 1180px) { .th-ver { display: none; } }


.tpl-chip { border-radius: 999px !important; font-size: 12px !important; }
#cooldownBanner { max-width: 1280px; margin: 10px auto 0; padding: 10px 16px; border-radius: 10px; background: #dc2626; color: #fff; font-size: 12.5px; line-height: 1.5; }

/* v3.3.1 About & Value Board polish */
.about-pro-card { margin-top: 18px; padding: 22px 24px; }
.about-pro-top { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.about-pro-mark { width: 48px; height: 48px; border-radius: 13px; display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 600; color: #fff; background: var(--accent); box-shadow: 0 8px 20px -8px var(--accent); }
.about-pro-title { font-size: 17px; font-weight: 700; letter-spacing: -.02em; display: flex; align-items: center; gap: 8px; }
.about-pro-badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.about-pro-badges span { font-size: 11px; padding: 2px 9px; border-radius: 99px; background: var(--accent-soft); color: var(--accent); font-weight: 500; }
.about-pro-desc { font-size: 13px; color: var(--sub); line-height: 1.75; margin: 10px 0 12px; }
.about-pro-links { background: var(--soft); border: 1px solid var(--border); border-radius: 12px; padding: 11px 14px; font-size: 12.5px; display: flex; flex-direction: column; gap: 6px; }
.about-pro-links .k { display: inline-block; width: 76px; color: var(--sub); font-weight: 500; }
.about-pro-links a { color: var(--accent); text-decoration: none; font-weight: 500; }
.about-pro-links a:hover { text-decoration: underline; }
.about-det { margin-top: 10px; border: 1px solid var(--border); border-radius: 11px; padding: 10px 14px; background: var(--soft); }
.about-det summary { cursor: pointer; font-size: 12.5px; font-weight: 600; color: var(--text); user-select: none; }
.about-det-body { margin-top: 10px; font-size: 12.5px; line-height: 1.8; color: var(--sub); }
.about-det-body p { margin: 0 0 8px; }
.about-det-body code { font-family: var(--font-mono); font-size: 11.5px; background: var(--panel); padding: 1px 5px; border-radius: 4px; }
.vb-card { background: linear-gradient(180deg, color-mix(in srgb, var(--accent-soft) 30%, var(--solid)), var(--solid)) !important; }
.vb-gh-link { font-size: 11.5px; font-weight: 600; color: var(--accent); text-decoration: none; padding: 3px 10px; border-radius: 99px; background: var(--accent-soft); }
.vb-gh-link:hover { text-decoration: none; opacity: .85; }
.vb-grid { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 10px; }
.vb-item { background: var(--soft); border: 1px solid var(--border); border-radius: 12px; padding: 11px 13px; }
.vb-num { font-size: 24px; font-weight: 700; color: var(--text); font-family: var(--font-mono); letter-spacing: -.03em; }
.vb-num small { font-size: 12px; font-weight: 500; color: var(--sub); margin-left: 4px; font-family: var(--font-body); }
.vb-label { font-size: 11.5px; color: var(--sub); margin-top: 3px; }
@media (max-width: 1000px) { .vb-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }

</style>
</head>
<body>
<div class="scene-layer" aria-hidden="true">
  <div id="sceneAurora"></div>
  <div id="sceneSvgWrap"></div>
</div>
<canvas id="fxCanvas" aria-hidden="true"></canvas>
<div class="app">
  <header class="top-header">
    <div class="th-inner">
<nav class="th-nav" aria-label="主导航">
        <button class="nav-btn active" data-page="work">工作台</button>
        <button class="nav-btn" data-page="models">模型与计费</button>
        <button class="nav-btn" data-page="history">历史记录</button>
        <button class="nav-btn" data-page="guide">原理与省积分</button>
        <button class="nav-btn" data-page="settings">设置与额度</button>
      </nav>
      <div class="th-right">
        <div class="th-status-pill" onclick="document.querySelector('.nav-btn[data-page=\'settings\']').click()" title="豆包登录状态（点击打开设置与额度）">
          <span class="dot" id="sideDot"></span><span id="sideLogin">检测中…</span>
        </div>
        <div class="th-credit-pill" title="豆包剩余可用额度">
          <span class="th-cred-k">剩余</span><span id="sideCredits">—</span>
        </div>
        <div class="th-theme-dots" id="themeDots" title="主题场景"></div>
        <button class="th-mode-btn" id="themeBtn" onclick="toggleTheme()" title="切换浅色 / 深色外观">深色模式</button>
        <span class="th-ver" id="appVersionTag" title="软件版本号">v3.2.0</span>
      </div>
    </div>
  </header>

  <main class="main">
    <!-- PAGE 1: WORK -->
    <section class="page active" id="page-work">
      <div class="topbar">
        <div><h1 class="page-title">任务工作台</h1><div class="page-desc">默认目标：豆包「<b id="projLabel">主对话（未绑定项目）</b>」 ｜ 后台静默执行，不弹出浏览器抢焦点</div></div>
        <div class="row">
          <button class="btn sm" onclick="openMainChat()">打开项目主对话</button>
          <button class="btn sm" onclick="loadCredits(false)"><span id="credSpin"></span>刷新积分</button>
          
        </div>
      </div>

      <div class="kpis">
        <div class="kpi">
          <div class="kpi-top"><span>剩余可用积分</span><div class="kpi-ico" style="background:var(--accent-soft);color:var(--accent)">◈</div></div>
          <div class="kpi-val" id="kpiRem">读取中…</div>
          <div class="bar-track"><div class="bar-fill" id="kpiBar" style="width:0%"></div></div>
          <div class="kpi-foot" id="kpiRemFoot">正在拉取额度接口…</div>
        </div>
        <div class="kpi">
          <div class="kpi-top"><span>额度总量 / 已用</span><div class="kpi-ico" style="background:var(--blue-soft);color:var(--blue)">◎</div></div>
          <div class="kpi-val" id="kpiTotal" style="font-size:21px">—</div>
          <div class="kpi-foot" id="kpiTotalFoot">赠送及签到额度口径</div>
        </div>
        <div class="kpi">
          <div class="kpi-top"><span>今日已完成协同任务</span><div class="kpi-ico" style="background:var(--green-soft);color:var(--green)">✓</div></div>
          <div class="kpi-val" id="kpiDone" style="color:var(--green)">0</div>
          <div class="kpi-foot">包含 WorkBuddy 模型派发的任务</div>
        </div>
        <div class="kpi">
          <div class="kpi-top"><span>今日累计消耗积分</span><div class="kpi-ico" style="background:var(--orange-soft);color:var(--orange)">⚡</div></div>
          <div class="kpi-val" id="kpiCost" style="color:var(--orange)">0.00</div>
          <div class="kpi-foot">按回复卡片「消耗」标签汇总</div>
        </div>
      </div>

      <div class="card tpl-strip-card" style="margin-bottom:16px;padding:12px 18px">
        <div class="row" style="justify-content:space-between;flex-wrap:wrap;gap:10px">
          <div class="row" style="gap:8px;align-items:center;flex-wrap:wrap">
            <span style="font-size:13px;font-weight:600;color:var(--text)">常用协同模板</span>
            <button class="btn sm tpl-chip" onclick="applyTaskTemplate('cross_review')">方案交叉评审</button>
            <button class="btn sm tpl-chip" onclick="applyTaskTemplate('pdf_read')">PDF 精读归纳</button>
            <button class="btn sm tpl-chip" onclick="applyTaskTemplate('html_parallel')">单页 HTML 网页</button>
            <button class="btn sm tpl-chip" onclick="applyTaskTemplate('math_hard')">硬核数理验算</button>
            <button class="btn sm tpl-chip" onclick="applyTaskTemplate('fact_check')">事实检索核对</button>
          </div>
          <span id="taskKindBadge" style="display:none;font-size:12px;color:var(--accent);background:var(--accent-soft);padding:4px 10px;border-radius:999px">自动选型：<b id="taskKindVal"></b> <a href="javascript:clearTaskKind()" style="color:var(--sub);margin-left:6px">× 取消</a></span>
          <input type="hidden" id="inTaskKind" value="">
        </div>
      </div>
      <div class="grid">
        <div class="card">
          <div class="card-h">派发协同任务 <span class="tag accent">WorkBuddy 模型会自动填写</span></div>
          <div class="card-sub">在对话中模型会自动填好下方信息发给豆包；在这里也可手动派发。</div>
          <div id="formNotice"></div>

          <div class="field">
            <div class="label">豆包模型 <span class="hint">指定后自动切模型；留空保持主对话当前模型</span></div>
            <select class="input" id="selModel" onchange="onModelSelChange(); clearTaskKind(true);"></select>
            <div class="model-preview" id="modelPreview" style="margin-top:8px;margin-bottom:0"></div>
          </div>

          <div class="field">
            <div class="label">豆包技能 / 插件 <span class="hint">可选：自动在豆包当前对话挂载技能标签，或指定调用对应插件（模型派活时也会按需自动填）</span></div>
            <div class="row" style="flex-wrap:nowrap">
              <input class="input" id="inSkill" list="skillOptions" placeholder="留空 = 不指定；可输入或选择：PPT、图片生成、长文档写作、即梦…">
              <button class="btn sm" id="btnLoadSkills" onclick="loadSkillList(true)" style="white-space:nowrap">读取技能/插件</button>
            </div>
            <datalist id="skillOptions"></datalist>
          </div>

          <div class="label">快捷场景推荐 <span class="hint">省积分建议：生图/生视频/PPT 优先交给豆包，避免 WorkBuddy 高积分消耗</span></div>
          <div class="chips" id="quickChips">
            <div class="chip" onclick="applyPreset('flash')">日常核对 · 免费/超省 (DeepSeek Flash)</div>
            <div class="chip" onclick="applyPreset('kimi')">长文献/深度方案 (K3.1 Pro)</div>
            <div class="chip" onclick="applyPreset('m4')">前端/视觉 UI (MiniMax M4)</div>
            <div class="chip" onclick="applyPreset('image')">🖼 生图（交给豆包）</div>
            <div class="chip" onclick="applyPreset('video')">🎬 生视频（交给豆包）</div>
            <div class="chip" onclick="applyPreset('ppt')">📊 PPT 课件（交给豆包）</div>
          </div>

          <div class="field">
            <div class="label">任务目标 / 问题 <span class="hint">必填，写清要豆包解决什么</span></div>
            <textarea class="input" id="inQ" rows="3" placeholder="例如：帮我核对这组实验数据的结论是否严谨，并指出常见分析误区…"></textarea>
          </div>
          <div class="field">
            <div class="label">背景与上下文 <span class="hint">模型自动提炼主对话背景、条件、中间结论</span></div>
            <textarea class="input" id="inCtx" rows="3" placeholder="例如：相关背景、已知条件、约束与前文已得出的中间结论（模型会自动提炼成自包含摘要）…"></textarea>
          </div>
          <div class="field">
            <div class="label">期望输出要求 <span class="hint">交付格式与验收标准</span></div>
            <input class="input" id="inOut" placeholder="例如：先给一句话结论，再给推导步骤和对比表格，最后列 3 条易错点">
          </div>
          <div class="field">
            <div class="label">附件路径 <span class="hint">多个文件用分号 ; 分隔</span></div>
            <div class="row" style="flex-wrap:nowrap">
              <input class="input" id="inFiles" placeholder="本地文件绝对路径（可选）">
              <button class="btn sm" onclick="pickFiles()" style="white-space:nowrap">选择文件</button>
            </div>
          </div>

          <details class="adv">
            <summary>高级设置（目标位置 / 上下文隔离 / 任务类型）▾</summary>
            <div style="padding-top:10px">
              <div class="field">
                <div class="label">目标位置</div>
                <select class="input" id="selTarget">
                  <option value="main">绑定项目主对话（未绑定时用普通主对话，保持当前环境）</option>
                  <option value="project">项目内独立子会话（工作·云电脑，适合多题并行/长背景隔离）</option>
                </select>
              </div>
              <div class="field">
                <div class="label">任务类型（媒体生成更省积分）</div>
                <select class="input" id="selTaskType">
                  <option value="chat">模型问答 / 文本与代码分析</option>
                  <option value="image">图片生成（海报 / 插图 / 示意图）</option>
                  <option value="video">视频生成（短视频 / 过程演示）</option>
                  <option value="ppt">PPT 生成（复习课件 / 幻灯片）</option>
                  <option value="html">HTML 单页网页开发（自动挂载豆包 HTML 技能并回收 .html）</option>
                </select>
              </div>
            </div>
          </details>

          <div class="row" style="margin-top:16px;justify-content:space-between">
            <div style="font-size:12px;color:var(--sub)">产出默认保存：<b id="dirLabel">读取中…</b></div>
            <div class="row">
              <button class="btn" onclick="sendTask(true)">派发并取回结果</button>
              <button class="btn primary" id="btnSend" onclick="sendTask(false)">🚀 后台派发给豆包</button>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-h">实时任务动态 <span class="tag green">自动监控完成</span></div>
          <div class="card-sub">模型通过 MCP 或命令行派发的任务也会实时出现在这里，豆包完成后自动入库。</div>
          <div id="liveTasks"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 2: MODELS -->
    <section class="page" id="page-models">
      <div class="topbar">
        <div><h1 class="page-title">模型与计费指南</h1><div class="page-desc">从绑定项目的主对话（未绑定时自动切工作模式）后台读取完整模型列表，附能力标签、计费倍率与上下文说明</div></div>
        <div class="row">
          <button class="btn" id="btnRefreshModels" onclick="refreshModels()">从主对话刷新模型列表</button>
        </div>
      </div>
      <div class="notice info" id="ctxPolicyNote" style="line-height:1.75"></div>
      <div class="card" style="margin-bottom:20px">
        <div class="card-h">媒体生成能力（WorkBuddy 高积分项，推荐交给豆包执行）</div>
        <div class="card-sub">WorkBuddy 内生图/生视频会消耗较多积分，交给豆包可走豆包额度并拉回本地产物。</div>
        <div class="model-grid" id="mediaCards"></div>
      </div>
      <div class="row" style="margin-bottom:16px;justify-content:space-between">
        <div class="row">
          <input class="input" style="width:240px" id="modelKw" placeholder="搜索模型名 / 能力标签…" oninput="renderModels()">
          <select class="input" style="width:160px" id="priceFilter" onchange="renderModels()">
            <option value="">全部倍率档位</option>
            <option value="free">免费 / ≤0.03x 极省</option>
            <option value="low">低倍率 ≤0.1x</option>
            <option value="mid">中档 0.1–0.6x</option>
            <option value="high">高倍率 &gt;0.6x</option>
          </select>
        </div>
        <div style="font-size:12px;color:var(--sub)" id="modelCountTxt"></div>
      </div>
      <div class="model-grid" id="modelCards"></div>

      <div class="card" style="margin-top:24px">
        <div class="row" style="justify-content:space-between;margin-bottom:8px;align-items:center">
          <div><b style="font-size:14px">本机模型战绩账本（纯本地统计）</b><div style="font-size:12px;color:var(--sub)">来自本机历史任务的真实耗时、成本与准时交付表现；用于 task_kind 自动选型时对高超时/高前导句率模型自动降权（不消耗积分）</div></div>
          <button class="btn sm" onclick="loadModelLedger()">刷新战绩</button>
        </div>
        <div id="modelLedgerBox" style="overflow-x:auto;font-size:12.5px">进入本页或点击刷新加载。</div>
      </div>
      <div class="card" style="margin-top:26px">
        <div class="card-h">豆包技能与插件库 <span class="tag accent">在豆包对应对话里自动挂载</span></div>
        <div class="card-sub">WorkBuddy 模型判断任务需要豆包某项技能或插件时，会在派发参数里填 <code>skill</code>（或 <code>plugin</code>），协同桥在发送前自动在该对话中挂载对应技能标签或指定插件调用。你也可以在下方点「选用」手动指定。</div>
        <div class="row" style="margin-bottom:14px">
          <input class="input" style="width:260px" id="skillKw" placeholder="搜索技能 / 插件名称或简介…" oninput="renderSkillsLib()">
          <select class="input" style="width:150px" id="skillKindFilter" onchange="renderSkillsLib()">
            <option value="">全部类型</option><option value="skill">技能（直接挂载）</option><option value="plugin">插件（指定调用/挂载）</option>
          </select>
          <button class="btn sm primary" id="btnRefreshSkillsLib" onclick="loadSkillList(true)">从豆包刷新技能与插件列表</button>
        </div>
        <div class="model-grid" id="skillLibCards"><div style="font-size:13px;color:var(--sub)">点击「从豆包刷新技能与插件列表」读取你账号下的技能与插件（后台静默执行，不弹窗）。</div></div>
      </div>
    </section>

    <!-- PAGE 3: HISTORY -->
    <section class="page" id="page-history">
      <div class="topbar">
        <div><h1 class="page-title">历史记录</h1><div class="page-desc">全部协同任务的模型、上下文、产出、消耗积分与剩余额度存档（SQLite 持久保存）</div></div>
        <div class="row"><button class="btn sm" onclick="openFolder()">打开产出目录</button><button class="btn sm" onclick="loadHistory()">刷新</button></div>
      </div>

      <div class="card" style="margin-bottom:18px">
        <div class="row" style="justify-content:space-between;flex-wrap:wrap;gap:10px">
          <div>
            <div class="card-h">云端会话整理（清理豆包里越堆越多的协同会话）</div>
            <div class="card-sub" style="margin-bottom:0">只处理本桥历史库登记过的会话，自动排除项目主对话与你在豆包手动聊的其他对话。本地产物与本地历史永久保留，绝不随云端删除丢失。</div>
          </div>
          <button class="btn sm" onclick="toggleCleanupPanel()" id="cleanupToggleBtn">展开 / 收起整理面板</button>
        </div>
        <div id="cleanupPanel" style="display:none;margin-top:14px;padding-top:14px;border-top:1px solid var(--border)">
          <div class="row" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
            <span style="font-size:13px">超过</span>
            <input class="input" id="cleanupDays" type="number" min="0" step="1" value="30" style="width:80px">
            <span style="font-size:13px">天未使用的会话列入整理建议（已归档的会话始终列出）</span>
            <button class="btn primary sm" onclick="scanCleanup()">扫描整理建议（本地秒出，不花积分）</button>
          </div>
          <div id="cleanupSummary" style="font-size:12px;color:var(--sub);margin-bottom:10px">点击「扫描整理建议」查看可归档或清理的协同会话。所有复选框默认不勾选。</div>
          <div id="cleanupTableWrap" style="overflow-x:auto"></div>
          <div class="row" style="margin-top:12px;flex-wrap:wrap;gap:8px">
            <button class="btn sm" onclick="startCleanupAction('archive')">归档选中（移入豆包归档夹，可恢复）</button>
            <button class="btn sm" onclick="startCleanupAction('unarchive')">取消归档 / 恢复选中</button>
            <button class="btn sm" style="color:#dc2626;border-color:rgba(220,38,38,.4)" onclick="openDeleteConfirm()">删除选中云端会话…（需二次确认）</button>
          </div>
          <div id="cleanupProgress" style="margin-top:12px;font-size:12.5px"></div>
        </div>
      </div>

      <div class="card" id="handoffCardBox" style="margin-bottom:16px">
        <div class="row" style="justify-content:space-between;margin-bottom:8px;align-items:center">
          <div><b style="font-size:14px;color:var(--text)">最新完成交接卡</b> <span style="font-size:12px;color:var(--sub)">一键复制精简交接内容，直接粘贴到 WorkBuddy 对话即可无缝接力（无需重读全文）</span></div>
          <button class="btn sm" onclick="loadHandoffCards(true)">刷新交接卡</button>
        </div>
        <div id="handoffCardsWrap" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px"></div>
      </div>
      <div class="card">
        <div id="histMetaBar" style="font-size:12.5px;margin-bottom:12px;padding:8px 12px;border-radius:10px;background:var(--soft);color:var(--sub)">正在读取历史记录统计…</div>
        <div class="hist-tabs-wrap">
          <!-- Lucian UX/UI Prompt #039 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#039 -->
          <div class="ux u039" id="histTabsRoot">
            <div class="u039-tabs" role="tablist" aria-label="按状态筛选历史">
              <span class="u039-pill" aria-hidden="true"></span>
              <button class="u039-tab" type="button" role="tab" aria-selected="true">全部</button>
              <button class="u039-tab" type="button" role="tab" aria-selected="false">已完成</button>
              <button class="u039-tab" type="button" role="tab" aria-selected="false">处理中</button>
              <button class="u039-tab" type="button" role="tab" aria-selected="false">失败</button>
            </div>
          </div>
        </div>
        <div class="row" style="margin-bottom:14px;flex-wrap:wrap;gap:8px">
          <input class="input" style="width:280px" id="histKw" placeholder="搜索问题、回复或模型…" oninput="loadHistory(true)">
          <select class="input" style="display:none" id="histStatus" onchange="loadHistory(true)">
            <option value="">全部状态</option><option value="已完成">已完成</option><option value="进行中">进行中（含未等完仍在跑）</option><option value="失败">失败</option>
          </select>
          <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;cursor:pointer;padding:0 6px">
            <input type="checkbox" id="histToday" onchange="loadHistory(true)"> 只看今天
          </label>
          <button class="btn sm" onclick="resetHistoryFilter()">清除筛选</button>
          <button class="btn sm primary" onclick="loadHistory(true)">刷新历史记录</button>
        </div>
        <div style="overflow-x:auto">
          <table>
            <thead><tr><th>时间</th><th>任务摘要</th><th>模型</th><th>状态</th><th>消耗积分</th><th>耗时</th><th>操作</th></tr></thead>
            <tbody id="histTbody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- PAGE GUIDE: 工作原理与省积分 -->
    <section class="page" id="page-guide">
      <div class="topbar">
        <div><h1 class="page-title">工作原理与省积分指南</h1><div class="page-desc">看懂它怎么干活、怎么做到「省积分但不影响主模型大脑」、以及数据如何保护</div></div>
      </div>

      <div class="card" style="margin-bottom:18px">
        <div class="card-h">它是什么：本地双 Agent 协同桥（EXE 独立运行）</div>
        <div class="card-sub">不调用昂贵的云端第三方 API 中转，不依赖你的个人电脑路径；通过本机豆包账号额度与 WorkBuddy 对话配合。</div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;justify-content:center;padding:14px 0">
          <div class="kv" style="flex:1;min-width:140px;border:1px solid var(--border)"><div class="kv-k">1. 提出目标</div><div class="kv-v" style="font-size:14px">你在 WorkBuddy 提需求</div></div>
          <div style="color:var(--accent);font-weight:800">→</div>
          <div class="kv" style="flex:1;min-width:160px;background:var(--accent-soft);border:1px solid rgba(99,102,241,.25)"><div class="kv-k">2. 主模型当「大脑」</div><div class="kv-v" style="font-size:14px">拆解任务 / 写自包含背景 / 定验收标准</div></div>
          <div style="color:var(--accent);font-weight:800">→</div>
          <div class="kv" style="flex:1;min-width:150px;border:1px solid var(--border)"><div class="kv-k">3. 协同桥 EXE</div><div class="kv-v" style="font-size:14px">后台静默派活 / 内部等完 / 结果存文件</div></div>
          <div style="color:var(--accent);font-weight:800">→</div>
          <div class="kv" style="flex:1;min-width:150px;border:1px solid var(--border)"><div class="kv-k">4. 豆包并行干活</div><div class="kv-v" style="font-size:14px">项目主对话或独立子会话（云电脑并行）</div></div>
          <div style="color:var(--accent);font-weight:800">→</div>
          <div class="kv" style="flex:1;min-width:150px;background:var(--green-soft);border:1px solid rgba(16,185,129,.25)"><div class="kv-k">5. 回流整合</div><div class="kv-v" style="font-size:14px">本地文件/JSON/图片回流，主模型只把关整合</div></div>
        </div>
      </div>

      <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));margin-bottom:18px">
        <div class="card"><div class="card-h">持久免登录</div><div class="card-sub" style="margin-bottom:0">专用浏览器配置目录保存 Cookie 在你的本机账号目录下，一次扫码长期使用。Cookie 绝不离开本机，也不读取你日常浏览器的数据。</div></div>
        <div class="card"><div class="card-h">后台静默 + 媒体回流</div><div class="card-sub" style="margin-bottom:0">派发、拉模型、拉积分、监控全部在后台隐藏标签运行，不弹窗抢焦点。生图/视频/PPT 交给豆包省积分，产出自动下载并在历史详情里直接预览。</div></div>
        <div class="card"><div class="card-h">历史与隐私本地存</div><div class="card-sub" style="margin-bottom:0">SQLite 数据库与所有产出只保存在你自己的电脑上；没有任何外部中转服务器。交付网页/文档/图片默认无水印、无联合署名。</div></div>
      </div>

      <div class="card" style="margin-bottom:18px">
        <div class="card-h">怎么做到「更省 WorkBuddy 积分，且不动主模型的大脑」</div>
        <div class="card-sub">依据 WorkBuddy 官方模型配置文档与官方上下文管理博客整理（来源：workbuddy.cn/docs、codebuddy.cn/blog/31）。</div>
        <div class="notice info" style="margin-bottom:12px"><b>原理一句话</b>：大模型每回答一次，都要把「系统提示 + 工具定义 + 全部历史对话」重新读一遍计费。所以省积分的关键是<b>减少主模型醒来次数、减少灌进主模型的字数、保持上下文干净</b>——而不是把难题交给笨模型。</div>
        <div class="model-grid">
          <div class="mcard"><div class="mcard-title">1. 工具定义固定税（我们已大幅精简）</div><div class="mcard-body">官方博客指出：MCP 工具定义默认常驻每一轮对话上下文，即使没用也在花钱；Skill 存在上下文外、用时才加载。</div><div class="mcard-body">我们已把本桥 MCP 工具描述压缩到最短；更彻底的办法是切换<b>纯 Skill 模式</b>（关闭 MCP 挂载，走命令行调用，功能不变）。</div></div>
          <div class="mcard"><div class="mcard-title">2. 一次批量 + 内部等完</div><div class="mcard-body">桥接器支持多个子任务打包一次派发，并在自己的进程里循环等到全部完成才交卷。</div><div class="mcard-body">主模型只醒来一次，不再每 40 秒醒来重读一遍整段历史。</div></div>
          <div class="mcard"><div class="mcard-title">3. 文件交接，不灌原文</div><div class="mcard-body">默认只返回短摘要与本地文件路径；桥接器还会自动生成 <b>结果摘要.md</b> 和自动提取的 <b>output.json</b>。</div><div class="mcard-body">主模型用本地脚本合并数据，几千字原文不进上下文，输出 token 也省。</div></div>
          <div class="mcard"><div class="mcard-title">4. 官方：经济模式 + 默认窗口</div><div class="mcard-body">官方文档说明：「经济模式」（设置 → 智能体 → 经济模式，个人版默认开启）自动压缩冗余上下文降积分。</div><div class="mcard-body">官方明确「上下文窗口开大不会让模型变聪明，只会让每轮更贵」，日常保持默认窗口档位即可。</div></div>
          <div class="mcard"><div class="mcard-title">5. 官方：长会话及时整理</div><div class="mcard-body">会话拖太长每一轮都在为无关历史付费。官方博客建议长对话使用内置 <b>/summarize</b>（可压至原 15% 以内）或开新会话。</div><div class="mcard-body">换话题就开新会话，只带精简结论过去。</div></div>
          <div class="mcard"><div class="mcard-title">6. 外包体力活，留大脑活</div><div class="mcard-body">把调研初稿、长文/代码草稿、批量处理、生图/生视频/PPT 外包给豆包（日常文字用 0.01x 的 DeepSeek V4.1 Flash 常免费）。</div><div class="mcard-body">WorkBuddy 主模型专注拆解、核心判断与最终验收，智力水平完全保留。</div></div>
        </div>
      </div>

      <div class="card" style="margin-bottom:18px">
        <div class="card-h">一键部署 / 模式切换（把本软件装到当前电脑的 WorkBuddy）</div>
        <div class="card-sub">把安装包拷到另一台电脑时：先解压，再双击压缩包里的部署脚本，或在下方选择安装方式后一键部署。所有「重装」均把旧数据<strong>改名备份</strong>而非物理删除，绝不丢已下载产出。</div>
        <div style="max-width:780px;margin-bottom:14px">
          <label class="deploy-opt sel" data-im="upgrade"><input type="radio" name="installMode" value="upgrade" checked onchange="syncInstallOptUI()"><div><b>① 覆盖升级（推荐，日常更新 / 老电脑换新包）</b><span>保留全部应用配置、豆包登录状态、本地历史记录与已下载产出；只更新程序、图标、SKILL 与 MCP 连接器配置。</span></div></label>
          <label class="deploy-opt" data-im="clean"><input type="radio" name="installMode" value="clean" onchange="syncInstallOptUI()"><div><b>② 纯净重装（遇到怪配置、串号或想重新扫码登录）</b><span>把旧配置与登录 Cookie 改名备份为 .bak-时间戳（可找回），重新按全新默认配置生成；保留历史记录与已下载产出文件。</span></div></label>
          <label class="deploy-opt" data-im="full_reset"><input type="radio" name="installMode" value="full_reset" onchange="syncInstallOptUI()"><div><b>③ 彻底重置桥内数据（数据库损坏 / 想从头开始）</b><span>在②基础上把本地历史库也改名备份，重新建空库；已下载到产出目录的图片、视频、文档等文件依然原封不动保留。</span></div></label>
        </div>
        <div class="row" style="margin-bottom:12px">
          <button class="btn primary" onclick="doDeploy('skill+mcp')">一键部署（Skill + MCP 连接器）</button>
          <button class="btn" onclick="doDeploy('skill_only')">切换纯 Skill 最省模式（移除 MCP 常驻）</button>
          <button class="btn" onclick="runDoctor()">跨电脑环境自检</button>
          <button class="btn btn-link" onclick="doUninstall()">卸载本桥入口</button>
        </div>
        <div id="deployResult" style="font-size:12.5px;color:var(--sub)">提示：任何安装方式完成后都请彻底退出并重启一次 WorkBuddy（含托盘图标）生效。安装脚本对应：zip 内「一键部署到WorkBuddy.bat」＝覆盖升级，「一键部署-纯净重装.bat」＝纯净重装。</div>
      </div>
    </section>

    <!-- PAGE 4: SETTINGS -->
    <section class="page" id="page-settings">
      <div class="topbar">
        <div><h1 class="page-title">设置与额度</h1><div class="page-desc">账号登录、精确额度详情、默认产出目录与后台行为</div></div>
        <div class="row"><button class="btn sm" onclick="loadCredits(false)">重新拉取额度详情</button></div>
      </div>
      <div class="grid" style="grid-template-columns: minmax(0,1.1fr) minmax(0,1fr)">
      <div class="card" style="grid-column: 1 / -1; margin-bottom: 20px">
        <div class="row" style="justify-content:space-between;flex-wrap:wrap;margin-bottom:4px">
          <div>
            <div class="card-h">主题与氛围（主题配色 · 背景场景剪影 · 粒子动效）</div>
            <div class="card-sub" style="margin-bottom:0">选择后立即作用于整个软件界面与网页仪表盘；自动保存在本机，换电脑或重启依然保留。所有背景与粒子均为本地绘制，不消耗豆包积分。</div>
          </div>
          <div class="row" style="gap:12px">
            <div class="seg-group" id="modeSeg">
              <button class="seg-btn" data-mode="light" onclick="setSceneMode('light')">☀ 浅色</button>
              <button class="seg-btn" data-mode="dark" onclick="setSceneMode('dark')">🌙 深色</button>
            </div>
            <div class="seg-group" id="partSeg">
              <button class="seg-btn" data-p="off" onclick="setParticleLevel('off')">粒子关</button>
              <button class="seg-btn" data-p="low" onclick="setParticleLevel('low')">轻盈</button>
              <button class="seg-btn" data-p="medium" onclick="setParticleLevel('medium')">标准</button>
              <button class="seg-btn" data-p="high" onclick="setParticleLevel('high')">繁茂</button>
            </div>
            <button class="btn sm" id="sceneToggleBtn" onclick="toggleSceneDecor()">背景场景：开</button>
          </div>
        </div>
        <div class="theme-gallery" id="themeGallery"></div>
      </div>
        <div class="card">
          <div class="card-h">额度与套餐详情</div>
          <div class="card-sub" id="setPlanName">正在加载…</div>
          <div class="meta-kv">
            <div class="kv"><div class="kv-k">剩余可用积分</div><div class="kv-v" style="color:var(--green);font-size:20px" id="setRem">—</div></div>
            <div class="kv"><div class="kv-k">赠送/签到额度总量</div><div class="kv-v" id="setTotal">—</div></div>
            <div class="kv"><div class="kv-k">已用额度</div><div class="kv-v" style="color:var(--orange)" id="setUsed">—</div></div>
            <div class="kv"><div class="kv-k">剩余比例（接口口径）</div><div class="kv-v" id="setPct">—</div></div>
          </div>
          <div style="font-size:12.5px;font-weight:700;margin-bottom:8px">近期即将到期的可用额度包</div>
          <div id="packsBox" style="margin-bottom:10px"></div>
          <div style="font-size:11.5px;color:var(--sub)" id="creditNote"></div>
          <div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center">
            <span style="font-size:12.5px">登录状态：<b id="setLoginTxt">—</b></span>
            <button class="btn sm" onclick="post('/api/action', {action:'login'}).then(r=>toast(r.message||'已处理'))">打开登录窗口（仅掉线时需要）</button>
          </div>
        </div>

        <div class="card">
          <div class="card-h">默认参数与行为</div>
          <div class="card-sub">修改后立即对所有模型调用与手动派发生效</div>
          <div class="field">
            <div class="label">绑定豆包项目（留空则发往普通主对话）</div>
            <div class="row" style="flex-wrap:nowrap">
              <input class="input" id="cfgProj" placeholder="留空 = 普通主对话">
              <button class="btn sm" onclick="loadProjectOptions()" style="white-space:nowrap">读取我的项目</button>
            </div>
            <select class="input" id="projPicker" style="display:none;margin-top:6px" onchange="pickProjectFromList(this)"></select>
            <div style="font-size:11.5px;color:var(--sub);margin-top:4px">点「读取我的项目」可从你豆包侧边栏项目列表直接选择，会自动定位该项目主对话。</div>
          </div>
          <div class="field"><div class="label">主对话 URL</div><input class="input" id="cfgMainUrl"></div>
          <div class="field"><div class="label">默认模型（留空保持主对话当前模型）</div><input class="input" id="cfgModel" placeholder="例如 DeepSeek V4.1 Flash"></div>
          <div class="field">
            <div class="label">默认产出保存目录</div>
            <div class="row" style="flex-wrap:nowrap">
              <input class="input" id="cfgOutDir">
              <button class="btn sm" onclick="pickDir()" style="white-space:nowrap">浏览…</button>
            </div>
          </div>
          <div class="row" style="margin-top:12px">
            <button class="btn primary" onclick="saveConfig()">保存设置</button>
            <button class="btn" onclick="doDeploy('skill+mcp')">部署/修复到 WorkBuddy</button>
            <button class="btn" onclick="post('/api/shutdown', {}).then(()=>{toast('后台服务正在退出'); setTimeout(()=>window.close(), 800);})">退出软件</button>
          </div>
          <div style="font-size:11.5px;color:var(--sub);margin-top:14px">后台行为说明：日常协同派发、拉模型、拉积分、监控回复都在后台标签页执行，<b>不会把浏览器弹到前台抢你的焦点</b>。只有你主动点「打开项目主对话 / 打开登录窗口」时才会弹出可见窗口。</div>
        </div>
      </div>
      <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(360px,1fr));margin-top:18px">
        <div class="card">
          <div class="card-h">账号安全与保守模式</div>
          <div class="card-sub">硬性配额护栏：宁可慢一点，也不拿主账号硬撞风控。所有阈值跨进程即时生效。</div>
          <div class="row" style="margin:10px 0 12px;justify-content:space-between">
            <label style="display:flex;align-items:center;gap:8px;font-size:13.5px;font-weight:600;cursor:pointer"><input type="checkbox" id="cfgConsMode" onchange="saveConservativeSettings(true)"> 开启保守模式（限制频率与并发）</label>
            <button class="btn sm" onclick="saveConservativeSettings(false)">保存安全设置</button>
          </div>
          <div class="row" style="gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div style="flex:1;min-width:110px"><div style="font-size:12px;color:var(--sub);margin-bottom:4px">每小时最多任务数</div><input class="input" type="number" id="cfgConsPerHour" min="1" max="200" value="20"></div>
            <div style="flex:1;min-width:100px"><div style="font-size:12px;color:var(--sub);margin-bottom:4px">单批并发提交上限</div><input class="input" type="number" id="cfgConsParallel" min="1" max="8" value="2"></div>
            <div style="flex:1;min-width:110px"><div style="font-size:12px;color:var(--sub);margin-bottom:4px">建会话最小间隔(秒)</div><input class="input" type="number" id="cfgConsInterval" min="0" max="180" value="20"></div>
          </div>
          <div class="row" style="gap:10px;flex-wrap:wrap;margin-bottom:8px;align-items:end">
            <div style="flex:1;min-width:140px"><div style="font-size:12px;color:var(--sub);margin-bottom:4px">疑似卡死判定（分钟无内容变化）</div><input class="input" type="number" id="cfgStallMin" min="2" max="30" value="4"></div>
            <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--sub);padding-bottom:10px;cursor:pointer"><input type="checkbox" id="cfgAutoResume"> 疑似卡死自动原会话续写一次（默认关）</label>
          </div>
          <div id="cooldownInfoBox" style="margin-top:10px;font-size:12.5px;color:var(--sub)">冷却状态读取中…</div>
        </div>

        <div class="card">
          <div class="card-h">配置迁移包（换电脑一键同步习惯）</div>
          <div class="card-sub">仅导出项目绑定、默认目录、主题与模型/安全偏好白名单；<b>绝不包含 Cookie、登录令牌或聊天记录</b>。在另一台电脑覆盖升级后导入即可恢复你的习惯设置。</div>
          <div class="row" style="margin-top:14px;gap:10px;flex-wrap:wrap">
            <button class="btn primary" onclick="exportSettingsPack()">导出并下载迁移包</button>
            <button class="btn" onclick="document.getElementById('importPackFile').click()">从本地选择迁移包导入…</button>
            <input type="file" id="importPackFile" accept=".json,application/json" style="display:none" onchange="onImportPackFile(this)">
          </div>
          <div id="settingsPackMsg" style="margin-top:12px;font-size:12.5px;color:var(--sub)">提示：如果迁移包里的产出盘符在新电脑不存在，软件会自动映射到本机默认「文档\豆包协同产出」目录并提示你。</div>
        </div>
      </div>

      <div class="card about-pro-card">
        <div class="about-pro-top">
          <div class="about-pro-mark">∞</div>
          <div>
            <div class="about-pro-title">豆包工作协同桥 <span class="tag accent" id="aboutCardVer">v3.3.1</span></div>
            <div class="about-pro-badges"><span>完全免费</span><span>开源 MIT License</span><span>无内购 · 无广告</span><span>数据仅存本机</span></div>
          </div>
        </div>
        <p class="about-pro-desc">本软件为<b>完全免费的开源社区项目</b>，不收取任何费用、不设会员或积分内购、没有任何广告。全部源代码公开在 GitHub 上，欢迎 Star 关注、交流反馈与共同维护。</p>
        <div class="about-pro-links">
          <div><span class="k">作者 GitHub</span><a href="https://github.com/EricKalman" target="_blank" rel="noopener">github.com/EricKalman（@EricKalman）</a></div>
          <div><span class="k">开源仓库</span><a href="https://github.com/EricKalman/doubao-work-bridge" target="_blank" rel="noopener">github.com/EricKalman/doubao-work-bridge</a></div>
          <div><span class="k">最新版本</span><a href="https://github.com/EricKalman/doubao-work-bridge/releases" target="_blank" rel="noopener">github.com/EricKalman/doubao-work-bridge/releases</a></div>
        </div>
        <div class="row" style="margin-top:12px;gap:8px;flex-wrap:wrap">
          <a class="btn primary sm" href="https://github.com/EricKalman/doubao-work-bridge" target="_blank" rel="noopener" style="text-decoration:none;display:inline-flex;align-items:center">前往 GitHub 给个 Star 支持</a>
          <button class="btn sm" onclick="copyBridgeRepoUrl()">复制开源仓库链接</button>
        </div>
        <details class="about-det"><summary>免责声明与开源许可说明（点击展开阅读）</summary>
          <div class="about-det-body">
            <p><b>1. 免费与 MIT 许可：</b>本软件基于 MIT License 开源。软件按「原样（AS IS）」提供，作者与贡献者不对适销性、特定用途适用性或任何因使用软件造成的损失承担责任。二次分发或修改时请保留 LICENSE 文件中的许可声明。</p>
            <p><b>2. 第三方非官方声明：</b>本工具为个人/社区开发的第三方自动化工具，与豆包（字节跳动）、WorkBuddy（腾讯）无任何官方隶属或背书关系。请遵守豆包与 WorkBuddy 各自的用户协议与使用规范。</p>
            <p><b>3. 自动化与账号风险：</b>浏览器自动化存在触发平台滑块验证、限流等风控的可能。本软件内置保守模式与遇验证 30 分钟冷却保护以降低风险，但使用者应合理控制调用频率并自行承担使用风险。</p>
            <p><b>4. 产出准确性免责：</b>豆包侧各模型输出可能存在幻觉或误差（尤其低价 Flash 模型），本工具仅负责协同传递与取回，不对模型产出内容的准确性做担保，重要结论请自行核验。</p>
            <p><b>5. 云端会话操作：</b>归档可随时在豆包「已归档」列表恢复；云端会话删除不可恢复，软件仅在用户手动勾选并二次确认后执行，且绝不删除本机已下载的文件与历史记录。</p>
          </div>
        </details>
        <details class="about-det"><summary>隐私政策（点击展开阅读）</summary>
          <div class="about-det-body">
            <p><b>1. 数据存储位置（全部在本机）：</b>本软件没有外部中转服务器，不收集遥测数据。你的豆包登录 Cookie 只保存在本机专用浏览器目录（<code>%APPDATA%\DoubaoWorkBridge\web-profile</code>）；任务历史与配置保存在 <code>%APPDATA%\DoubaoWorkBridge\</code>（<code>history.db</code>、<code>config.json</code>）；下载的图片、视频、文档只写入你在设置里指定的「默认产出保存目录」。</p>
            <p><b>2. 本地通信安全：</b>后台守护进程仅监听本机回环地址 <code>127.0.0.1</code>，需随机令牌鉴权并校验请求来源，连续 30 分钟空闲自动退出；打开浏览器做后台自动化时不弹窗、不抢你的前台焦点。</p>
            <p><b>3. 数据共享与发送：</b>你的任务文本与附件只会经由本机浏览器发往豆包官方网页（doubao.com）。使用「配置迁移包」导出时只包含白名单偏好，不含 Cookie、令牌或历史记录。</p>
            <p><b>4. 数据清除权：</b>卸载软件不会删除你的本机产出文件与历史数据库；如需彻底清除，可在卸载后手动删除 <code>%APPDATA%\DoubaoWorkBridge</code> 文件夹（删除后该专用浏览器的豆包登录态也会一并清除）。</p>
          </div>
        </details>
      </div>
    </section>
  </main>
</div>

<!-- Strong confirmation modal for cloud session deletion (user-only decision) -->
<div id="deleteConfirmMask" style="display:none;position:fixed;inset:0;background:rgba(15,23,42,.5);z-index:999;align-items:center;justify-content:center;padding:20px">
  <div class="card" style="width:580px;max-width:100%;max-height:85vh;overflow-y:auto;box-shadow:0 24px 80px rgba(0,0,0,.3)">
    <div class="card-h" style="color:#dc2626">⚠️ 删除前请确认：是否删除以下豆包云端会话？</div>
    <div class="card-sub" style="margin-top:6px">删除后，豆包里的这些<b>云端聊天记录将不可恢复</b>（归档不会删除，只有删除会）。</div>
    <div class="notice info" style="margin:12px 0"><b>你的本地产物是安全的</b>：已下载到本地产出目录的图片、视频、文档、JSON 和回复全文<b>绝不会被删除</b>；协同桥的本地历史记录也会保留，并标记「云端已删·本地保留」。删除前软件还会再自动做一次本地产物落盘检查。</div>
    <div id="delConfirmList" style="max-height:240px;overflow-y:auto;border:1px solid var(--border);border-radius:12px;padding:10px;margin-bottom:14px;font-size:12.5px"></div>
    <label style="display:flex;align-items:flex-start;gap:8px;font-size:13px;cursor:pointer;margin-bottom:16px;padding:10px;border-radius:10px;background:var(--soft)">
      <input type="checkbox" id="delAckChk" onchange="$('btnConfirmDelete').disabled = !this.checked" style="margin-top:3px">
      <span>我已知悉云端会话删除后不可恢复，并确认上述<b>本地产物已经保存在本机</b>。我自愿删除以上选中的云端会话（不删除任何本地文件）。</span>
    </label>
    <div class="row" style="justify-content:flex-end;gap:10px">
      <button class="btn" onclick="$('deleteConfirmMask').style.display='none'">取消（不删除）</button>
      <button class="btn" id="btnConfirmDelete" disabled style="background:#dc2626;color:#fff;border-color:#dc2626" onclick="confirmDeleteSubmit()">确认删除云端会话</button>
    </div>
  </div>
</div>

<div class="drawer-mask" onclick="closeDrawer()"></div>
<div class="drawer">
  <div class="drawer-h">
    <div style="flex:1;min-width:0">
      <div style="font-size:16px;font-weight:700" id="dTitle">任务详情</div>
      <div class="row" style="margin-top:6px" id="dTags"></div>
    </div>
    <button class="btn sm" onclick="closeDrawer()">✕ 关闭</button>
  </div>
  <div class="drawer-body" id="dBody"></div>
</div>
<div class="toast" id="toastBox"></div>
<div class="lightbox" id="lightbox" onclick="this.classList.remove('show')"><img id="lbImg" src=""></div>


<!-- Lucian UX/UI Prompt #435 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#435 -->
<div class="ux u435" id="uxToastRoot" aria-live="polite"><section class="u435-rg" aria-label="通知"></section></div>

<script>
let MODELS = [];
let MEDIA = [];
let CACHED_CREDITS = null;
let CURRENT_DETAIL_ID = null;
let CURRENT_DETAIL_DATA = null;

const $ = id => document.getElementById(id);

async function api(url, opts={}) {
  const r = await fetch(url, Object.assign({headers:{'Content-Type':'application/json'}}, opts));
  return await r.json();
}
function post(url, body) { return api(url, {method:'POST', body: JSON.stringify(body || {})}); }

function toast(msg) {
  const t = $('toastBox');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(t._timer);
  t._timer = setTimeout(()=>t.classList.remove('show'), 3600);
}

// Navigation
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-btn').forEach(b=>b.classList.remove('active'));
    document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
    btn.classList.add('active');
    $('page-' + btn.dataset.page).classList.add('active');
    if (btn.dataset.page === 'history') loadHistory(true);
    if (btn.dataset.page === 'models') loadModels(false);
    if (btn.dataset.page === 'settings') renderCreditsFull();
  });
});

function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme');
  const next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  $('themeBtn').textContent = next === 'dark' ? '浅色模式' : '深色模式';
}

function esc(s) {
  return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function statusTag(s) {
  if (s === 'completed') return '<span class="tag green">已完成</span>';
  if (s === 'running' || s === 'in_progress') return '<span class="tag blue"><span class="pulse"></span>进行中</span>';
  if (s === 'timeout_running') return '<span class="tag blue">豆包处理中</span>';
  if (s === 'suspicious_short_reply') return '<span class="tag orange">前导句·续等正文</span>';
  if (s === 'failed') return '<span class="tag red">失败</span>';
  if (s === 'needs_login') return '<span class="tag red">需登录</span>';
  return `<span class="tag blue">${esc(s)}</span>`;
}

function priceTag(m) {
  const t = m.tag || '';
  let cls = 'blue';
  if (m.multiplier !== null && m.multiplier <= 0.05 || t.includes('免费')) cls = 'green';
  else if (m.multiplier !== null && m.multiplier > 0.6) cls = 'orange';
  return `<span class="tag ${cls}">${esc(t || '默认倍率')}</span>`;
}

function fmtCost(c) {
  if (c === null || c === undefined) return '<span style="color:var(--sub)">—</span>';
  return c === 0 ? '<span class="tag green">免费</span>' : `<span class="tag orange">${Number(c).toFixed(2)} 积分</span>`;
}

// ---- Bootstrap & credits ----
async function bootstrap() {
  const b = await api('/api/bootstrap');
  const realVer = 'v' + (b.version || '3.1.0');
  if ($('appVersionTag')) $('appVersionTag').textContent = realVer;
  if ($('aboutCardVer')) $('aboutCardVer').textContent = realVer;
  if (typeof fillConservativeForm === 'function') fillConservativeForm(b.config);
  $('projLabel').textContent = b.config.project_name ? (b.config.project_name + ' 主对话') : '普通主对话（未绑定项目）';
  $('dirLabel').textContent = b.config.deliverables_dir || '本机默认产出目录';
  $('cfgProj').value = b.config.project_name || '';
  $('cfgMainUrl').value = b.config.project_main_url || '';
  $('cfgModel').value = b.config.default_model || '';
  $('cfgOutDir').value = b.config.deliverables_dir || '';
  $('ctxPolicyNote').innerHTML = '<b>关于第三方模型上下文（实测与机制说明）</b>：' + esc(b.context_policy_note || '');
  MEDIA = b.media_capabilities || [];
  renderMediaCards();
  MODELS = (b.models && b.models.length) ? b.models : [];
  renderModelSelect();
  renderModels();
  updateKpiNumbers((b.today && b.today.today_completed) || 0, (b.today && b.today.today_cost_points) || 0);
  
  SKILLS_LIB = (b.cached_skills && b.cached_skills.length) ? b.cached_skills : SKILLS_LIB;
  renderSkillDatalist(SKILLS_LIB);
  renderSkillsLib();
  if ($('cleanupDays')) $('cleanupDays').value = b.cleanup_inactive_days || 30;
  try { if (!localStorage.getItem('dwb_scene_state') && b.config && b.config.ui_theme) { sceneState.key = b.config.ui_theme; if (b.config.ui_particles) sceneState.particles = b.config.ui_particles; if (b.config.ui_mode) sceneState.mode = b.config.ui_mode; if (typeof b.config.ui_scene_enabled === 'boolean') sceneState.sceneEnabled = b.config.ui_scene_enabled; applySceneTheme(sceneState.key, {persist: false}); } } catch(e) {}
  if (b.credits_cached) applyCredits(b.credits_cached);
  loadCredits();
  loadLoginStatus();
  loadLiveTasks();
}

async function loadLoginStatus() {
  try {
    const r = await api('/api/login-status');
    const logged = r && r.logged_in === true;
    $('sideLogin').textContent = logged ? '已持久登录' : '未登录（点设置登录）';
    $('sideDot').className = logged ? 'dot' : 'dot red';
    if ($('setLoginTxt')) $('setLoginTxt').textContent = logged ? '已持久登录（无需扫码）' : '未登录';
  } catch (e) {}
}

async function loadCredits(silent) {
  if (!silent) $('credSpin').innerHTML = '<span class="spin">⟳</span>';
  try {
    const r = await api('/api/credits');
    if (r && r.ok) applyCredits(r);
  } catch (e) {} finally {
    if (!silent) $('credSpin').innerHTML = '';
  }
}

function applyCredits(c) {
  if (!c) return;
  CACHED_CREDITS = c;
  $('sideCredits').textContent = c.remaining_display || '—';
  if (window.__odomRem) window.__odomRem.update((c.remaining !== null && c.remaining !== undefined) ? Number(c.remaining).toLocaleString('en-US') : (c.remaining_display || '—')); else $('kpiRem').textContent = c.remaining_display || '—';
  $('kpiBar').style.width = Math.max(0, Math.min(100, c.remaining_percent || 0)) + '%';
  $('kpiRemFoot').textContent = `剩余比例 ${c.remaining_percent}%（已用 ${c.used_percent}%）`;
  $('kpiTotal').textContent = `${c.total_display || '—'} / ${c.used_display || '—'}`;
  $('kpiTotalFoot').textContent = `套餐：${c.plan_name || '个人订阅'}（赠送及签到额度口径）`;
  renderCreditsFull();
}

function renderCreditsFull() {
  const c = CACHED_CREDITS;
  if (!c) { $('setPlanName').textContent = '点击右上角「重新拉取额度详情」获取最新额度'; return; }
  $('setPlanName').textContent = c.plan_display || `${c.plan_name} · 可用额度`;
  $('setRem').textContent = c.remaining_display || '—';
  $('setTotal').textContent = c.total_display || '—';
  $('setUsed').textContent = c.used_display || '—';
  $('setPct').textContent = `${c.remaining_percent}% 剩余（已用 ${c.used_percent}%）`;
  $('creditNote').textContent = c.note || '';
  const packs = c.active_packs || [];
  $('packsBox').innerHTML = packs.length ? packs.map(p => {
    const rem = Math.max(0, (p.total || 0) - (p.used || 0));
    return `<div class="pack-item"><span><b>${esc(p.name)}</b> · ${esc(p.expiry)}</span><span class="tag blue">剩余 ${rem} / 共 ${p.total}（已用 ${p.used}）</span></div>`;
  }).join('') : '<div style="font-size:12px;color:var(--sub)">额度包明细读取中，点右上角重新拉取试试</div>';
}

// ---- Model catalog ----
async function loadModels(refresh) {
  if (refresh) {
    $('btnRefreshModels').disabled = true;
    $('btnRefreshModels').innerHTML = '<span class="spin">⟳</span> 正在后台切主对话读取…';
  }
  try {
    const r = await api('/api/models?refresh=' + (refresh ? '1' : '0'));
    if (r.models && r.models.length) MODELS = r.models;
    if (r.context_policy_note) $('ctxPolicyNote').innerHTML = '<b>关于第三方模型上下文</b>：' + esc(r.context_policy_note);
    renderModelSelect();
    renderModels();
    if (refresh) toast(r.models ? `已从豆包主对话拉到 ${r.count} 个模型` : '模型列表已刷新');
  } catch (e) {
    toast('读取模型失败：' + e);
  } finally {
    $('btnRefreshModels').disabled = false;
    $('btnRefreshModels').textContent = '从主对话刷新模型列表';
  }
}
function refreshModels() { loadModels(true); }

function renderModelSelect() {
  const cur = $('selModel').value;
  let html = `<option value="">默认（保持主对话当前模型）</option>`;
  for (const m of MODELS) {
    html += `<option value="${esc(m.title)}">${esc(m.title)} ${m.tag ? '— ' + esc(m.tag) : ''}</option>`;
  }
  $('selModel').innerHTML = html;
  if (cur) $('selModel').value = cur;
  onModelSelChange();
}

function onModelSelChange() {
  const v = $('selModel').value;
  const box = $('modelPreview');
  if (!v) {
    box.innerHTML = '<div style="color:var(--sub)">保持当前对话正在使用的模型（倍率参考当前模型标签）。</div>';
    return;
  }
  const m = MODELS.find(x => x.title === v);
  if (!m) { box.innerHTML = '<div>自定义模型：' + esc(v) + '</div>'; return; }
  box.innerHTML = `<div class="mp-tags">${priceTag(m)}<span class="tag accent">${esc(m.vendor || '')}</span><span class="tag blue">${esc(m.price_level || '')}</span></div>
    <div><b>擅长：</b>${esc(m.best_for)}</div>
    <div style="margin-top:3px">${esc(m.notes)}</div>
    ${m.avoid ? `<div style="color:var(--orange);margin-top:3px"><b>注意：</b>${esc(m.avoid)}</div>` : ''}`;
}

function renderMediaCards() {
  $('mediaCards').innerHTML = MEDIA.map(mc => `<div class="mcard" style="background:var(--soft)">
    <div class="mcard-title">${esc(mc.name)}</div>
    <div class="mcard-body" style="margin-top:8px"><span class="mcard-label">为什么交给豆包：</span>${esc(mc.why)}</div>
    <div class="mcard-body"><span class="mcard-label">计费参考：</span>${esc(mc.cost_note)}</div>
    <div class="mcard-foot"><button class="btn sm primary" onclick="applyTaskType('${esc(mc.task_type)}')">用此模式派发</button></div>
  </div>`).join('');
}

function renderModels() {
  const kw = ($('modelKw').value || '').toLowerCase().trim();
  const pf = $('priceFilter').value;
  const filtered = MODELS.filter(m => {
    if (kw && !((m.title + ' ' + m.best_for + ' ' + m.notes + ' ' + m.vendor).toLowerCase().includes(kw))) return false;
    const mul = m.multiplier;
    if (pf === 'free' && !(mul !== null && mul <= 0.03)) return false;
    if (pf === 'low' && !(mul !== null && mul <= 0.1)) return false;
    if (pf === 'mid' && !(mul !== null && mul >= 0.1 && mul <= 0.6)) return false;
    if (pf === 'high' && !(mul !== null && mul > 0.6)) return false;
    return true;
  });
  $('modelCountTxt').textContent = `共 ${filtered.length} / ${MODELS.length} 个可用模型`;
  $('modelCards').innerHTML = filtered.map(m => `<div class="mcard">
    <div class="mcard-h"><div><div class="mcard-title">${esc(m.title)}</div><div class="mcard-vendor">${esc(m.vendor)}</div></div>${priceTag(m)}</div>
    <div class="mcard-body"><span class="mcard-label">能力备注：</span>${esc(m.notes)}</div>
    <div class="mcard-body"><span class="mcard-label">最适合：</span>${esc(m.best_for)}</div>
    ${m.avoid ? `<div class="mcard-body" style="color:var(--orange)"><span class="mcard-label">慎用场景：</span>${esc(m.avoid)}</div>` : ''}
    <details style="margin-top:4px;font-size:11.5px;color:var(--sub)"><summary style="cursor:pointer">上下文窗口与计费说明</summary><div style="margin-top:6px;line-height:1.6">${esc(m.context_note)}</div></details>
    <div class="mcard-foot"><span class="tag accent">${esc(m.price_level)}</span><button class="btn sm primary" onclick="chooseModel('${esc(m.title).replace(/'/g,"\\'")}')">选用此模型</button></div>
  </div>`).join('');
}

function chooseModel(name) {
  renderModelSelect();
  $('selModel').value = name;
  onModelSelChange();
  document.querySelector('.nav-btn[data-page="work"]').click();
  toast('已选择模型：' + name);
}

function applyTaskType(tt) {
  $('selTaskType').value = tt;
  document.querySelector('.nav-btn[data-page="work"]').click();
  $('inOut').value = tt === 'image' ? '直接生成图片交付，画面清晰美观，给出图片说明' : tt === 'video' ? '直接生成完整短视频交付，并给出视频内容说明' : tt === 'ppt' ? '制作完整 PPT 课件并交付在线文档/PPT 链接' : '';
  toast('已切换到「' + (tt === 'image' ? '生图' : tt === 'video' ? '生视频' : 'PPT') + '」任务类型，请补充具体要求后点发送');
}

function applyPreset(k) {
  if (k === 'flash') { chooseModelById('DeepSeek V4.1 Flash'); }
  else if (k === 'kimi') { chooseModelById('Kimi K3.1 Pro'); }
  else if (k === 'm4') { chooseModelById('MiniMax M4'); }
  else if (k === 'image') applyTaskType('image');
  else if (k === 'video') applyTaskType('video');
  else if (k === 'ppt') applyTaskType('ppt');
}
function chooseModelById(name) {
  $('selModel').value = name;
  if ($('selModel').value !== name) {
    const o = document.createElement('option'); o.value = name; o.text = name; $('selModel').appendChild(o); $('selModel').value = name;
  }
  onModelSelChange();
  toast('快捷预设已选：' + name);
}

// ---- Dispatch & live tasks ----
async function sendTask(andWait) {
  const q = $('inQ').value.trim();
  if (!q) { showUxFieldError($('inQ'), '请先填写具体的任务目标或问题，再派发给豆包'); return; }
  const btn = $('btnSend');
  btn.disabled = true;
  const files = $('inFiles').value.split(';').map(s=>s.trim()).filter(Boolean);
  const payload = {
    question: q, context: $('inCtx').value.trim(), output_requirement: $('inOut').value.trim(),
    model: $('selModel').value || null, files, target: $('selTarget').value, task_type: $('selTaskType').value,
    skill: $('inSkill').value.trim() || undefined, task_kind: $('inTaskKind').value || undefined,
    wait: andWait, wait_seconds: 40,
  };
  toast('正在后台静默派发任务到豆包…');
  $('formNotice').innerHTML = '';
  try {
    const r = await post('/api/dispatch', payload);
    if (!r.ok) {
      $('formNotice').innerHTML = `<div class="notice warn"><b>派发未完成：</b>${esc(r.error || '未知错误')}</div>`;
      toast('派发失败：' + (r.error || ''));
      return;
    }
    const fc = r.field_fill_check || {};
    $('formNotice').innerHTML = `<div class="notice info">✅ 已派发 ${r.task_ids.length} 个任务（${esc(r.target_mode)}）<br>目标位置：${esc(r.target_mode)} ｜ 后台任务会自动监控并把结果写入历史记录。</div>`;
    toast(`已派发 ${r.task_ids.length} 个任务！豆包后台执行中，完成后点任务查看结果`);
    if (andWait && r.wait_result) {
      if (r.wait_result.all_settled) toast('豆包已完成并取回结果，请点击右侧最新任务查看！');
      else toast('豆包还在处理中，可在右侧实时任务里查看进度');
    }
    loadLiveTasks();
    setTimeout(()=>loadCredits(true), 3000);
  } catch (e) {
    toast('请求异常：' + e);
  } finally {
    btn.disabled = false;
  }
}

async function pickFiles() {
  toast('请在弹出的系统窗口里选择附件文件…');
  const r = await post('/api/action', {action: 'pick_files'});
  if (r.files && r.files.length) {
    const cur = $('inFiles').value.trim();
    $('inFiles').value = (cur ? cur + ';' : '') + r.files.join(';');
  }
}

async function pickDir() {
  const r = await post('/api/action', {action: 'pick_dir', initial: $('cfgOutDir').value});
  if (r.dir) $('cfgOutDir').value = r.dir;
}

async function loadLiveTasks() {
  const r = await post('/api/query-history', {limit: 12});
  const rows = r.tasks || [];
  if (!rows.length) { $('liveTasks').innerHTML = '<div style="color:var(--sub);font-size:12.5px;text-align:center;padding:30px 0">还没有任务，派发一个试试</div>'; return; }
  $('liveTasks').innerHTML = rows.map(t => {
    const media = (t.media_items || []);
    const thumbs = media.filter(m => m.kind === 'image').slice(0, 2).map(m => `<img class="thumb-img" src="${esc(mediaSrc(m))}" loading="lazy" onerror="this.onerror=null;this.alt='图片加载中';">`).join('');
    const vids = media.filter(m => m.kind === 'video').length;
    return `<div class="task-item" onclick="openDetail('${t.id}')">
      <div class="ti-top"><div class="ti-title">${esc(t.title || t.question)}</div>${statusTag(t.status)}</div>
      ${media.length ? `<div class="thumb-strip" style="margin-bottom:6px">${thumbs}${media.length > thumbsCount(media) || media.length > 2 ? `<span class="tag accent">媒体 ${media.length}</span>` : ''}${vids ? `<span class="tag orange">视频 ${vids}</span>` : ''}</div>` : ''}
      <div class="ti-meta"><span>${esc(t.model_used || t.model_requested || '')}</span> · <span>${fmtCostInline(t.cost_points)}</span><span style="margin-left:auto">${fmtTime(t.created_at)}</span></div>
    </div>`;
  }).join('');
  return rows;
  // Update today KPIs occasionally
  const doneToday = rows.filter(t => t.status === 'completed' && isToday(t.created_at)).length;
  // also fetch server today stats from history
}
function fmtCostInline(c) { return (c === 0) ? '免费' : (c !== null && c !== undefined ? c + ' 积分' : '消耗统计中'); }
function fmtTime(ts) { if (!ts) return ''; const d = new Date(ts*1000); return d.toTimeString().slice(0,8); }
function isToday(ts) { const d = new Date(ts*1000), n = new Date(); return d.toDateString() === n.toDateString(); }

let _lastHistHtml = '';
function resetHistoryFilter() {
  $('histKw').value = '';
  $('histStatus').value = '';
  $('histToday').checked = false;
  loadHistory(true);
}

async function loadHistory(force) {
  if (window.__syncHistTabs) window.__syncHistTabs();
  const kw = $('histKw').value || '';
  const st = $('histStatus').value || '';
  const td = Boolean($('histToday') && $('histToday').checked);
  try {
    const body = {keyword: kw, status_filter: st, today_only: td, limit: 500};
    const r = await post('/api/query-history', body);
    if (!r || r.ok === false || !Array.isArray(r.tasks)) {
      const msg = (r && r.error) ? r.error : '返回数据格式异常';
      $('histMetaBar').innerHTML = `<span style="color:var(--orange)">历史记录读取异常（不是空数据）</span>`;
      $('histTbody').innerHTML = `<tr><td colspan="7" style="text-align:center;padding:30px"><div style="color:var(--orange);margin-bottom:10px">读取接口报错：${esc(msg)}</div><button class="btn sm primary" onclick="loadHistory(true)">立即重试</button></td></tr>`;
      _lastHistHtml = $('histTbody').innerHTML;
      return;
    }
    const rows = r.tasks;
    const total = (r.total_count !== undefined) ? r.total_count : rows.length;
    const todayN = (r.today_count !== undefined) ? r.today_count : 0;
    const hasFilter = Boolean(kw.trim() || st || td);
    let metaHtml = `库内共 <b>${total}</b> 条协同记录（今日 <b>${todayN}</b> 条） · 当前列表显示 <b>${rows.length}</b> 条`;
    if (hasFilter) {
      const parts = [];
      if (kw.trim()) parts.push('关键词“' + esc(kw.trim()) + '”');
      if (st) parts.push('状态=' + esc(st));
      if (td) parts.push('仅今天');
      metaHtml += ` <span class="tag" style="background:var(--orange-soft);color:var(--orange);margin-left:6px">正在筛选：${parts.join('、')}</span> <button class="btn sm" style="margin-left:8px;padding:2px 10px" onclick="resetHistoryFilter()">点此清除筛选显示全部</button>`;
    } else {
      metaHtml += ` <span style="color:var(--green);margin-left:6px">（未设筛选，显示全部）</span>`;
    }
    $('histMetaBar').innerHTML = metaHtml;

    let newHtml = '';
    if (rows.length) {
      newHtml = rows.map(t => `<tr class="click" onclick="openDetail('${t.id}')">
        <td style="white-space:nowrap;color:var(--sub);font-size:12px">${fmtTime(t.created_at)}</td>
        <td style="max-width:320px"><b>${esc((t.title || '').slice(0, 40))}</b></td>
        <td>${esc(t.model_used || t.model_requested || '')}</td>
        <td>${statusTag(t.status)}${t.session_state === 'deleted' ? '<div style="margin-top:4px;font-size:11px;color:var(--sub)">云端已删·本地保留</div>' : (t.session_state === 'archived' ? '<div style="margin-top:4px;font-size:11px;color:var(--orange)">云端已归档</div>' : '')}</td>
        <td>${fmtCost(t.cost_points)}</td>
        <td title="从派发到完成的端到端总耗时">${(t.total_duration_s || t.duration_s) ? (t.total_duration_s || t.duration_s) + 's' : '—'}</td>
        <td><button class="btn sm">详情</button></td>
      </tr>`).join('');
    } else if (total > 0) {
      newHtml = `<tr><td colspan="7" style="text-align:center;padding:32px">
        <div style="font-size:14px;margin-bottom:8px;color:var(--orange)">库内其实有 ${total} 条协同记录，只是被当前筛选条件过滤掉了（结果为 0）</div>
        <div style="font-size:12.5px;color:var(--sub);margin-bottom:14px">${kw.trim() ? '搜索框有内容：' + esc(kw.trim()) + '　' : ''}${st ? '状态下拉选中：' + esc(st) : ''}${td ? '　勾选了只看今天' : ''}</div>
        <button class="btn primary" onclick="resetHistoryFilter()">一键清除筛选 · 显示全部 ${total} 条记录</button>
      </td></tr>`;
    } else {
      newHtml = '<tr><td colspan="7" style="text-align:center;color:var(--sub);padding:36px">历史库暂时还没有协同记录，去「任务工作台」派发一个任务或让 WorkBuddy 交给豆包试试</td></tr>';
    }
    if (force || newHtml !== _lastHistHtml) {
      $('histTbody').innerHTML = newHtml;
      _lastHistHtml = newHtml;
    }
  } catch (e) {
    $('histMetaBar').innerHTML = `<span style="color:var(--orange)">历史记录请求异常</span>`;
    $('histTbody').innerHTML = `<tr><td colspan="7" style="text-align:center;padding:30px"><div style="color:var(--orange);margin-bottom:10px">请求历史接口异常：${esc(String(e))}</div><button class="btn sm primary" onclick="loadHistory(true)">立即重试</button></td></tr>`;
  }
}

// ---- Detail drawer ----
async function openDetail(id) {
  const r = await api('/api/task?id=' + encodeURIComponent(id));
  if (!r.task) { toast('未找到任务详情'); return; }
  const t = r.task;
  CURRENT_DETAIL_ID = id;
  CURRENT_DETAIL_DATA = t;
  $('dTitle').textContent = t.title || '任务详情';
  $('dTags').innerHTML = `${statusTag(t.status)} ${priceTag({tag: t.model_used || t.model_requested})} ${fmtCost(t.cost_points)} <span class="tag accent">耗时 ${t.duration_s || 0}s</span>`;
  const linksHtml = (t.links && t.links.length) ? `<div style="margin-top:14px"><div class="mcard-label" style="margin-bottom:6px">产出与相关链接</div>${t.links.map(l => `<div style="margin-bottom:5px;font-size:13px">🔗 <a href="${esc(l.href)}" target="_blank" style="color:var(--accent)">${esc(l.text || l.href)}</a></div>`).join('')}</div>` : '';
  const filesHtml = (t.local_files && t.local_files.length) ? `<div style="margin-top:14px"><div class="mcard-label" style="margin-bottom:6px">本地已保存产出文件（点击直接打开）</div>${t.local_files.map(p => `<div class="pack-item" style="cursor:pointer" onclick="openLocalPath('${encodeURIComponent(p)}')"><span style="font-size:12px">${esc(p)}</span><span class="tag green">打开</span></div>`).join('')}</div>` : '';
  const mediaHtml = renderMediaGallery(t.media_items || []);
  $('dBody').innerHTML = `
    ${mediaHtml}
    <div class="meta-kv">
      <div class="kv"><div class="kv-k">本次消耗积分</div><div class="kv-v">${t.cost_points !== null && t.cost_points !== undefined ? t.cost_points + '（' + esc(t.cost_text || '') + '）' : '统计中'}</div></div>
      <div class="kv"><div class="kv-k">剩余额度参考</div><div class="kv-v">${t.remaining_after || '见积分页'}</div></div>
      <div class="kv"><div class="kv-k">指定模型</div><div class="kv-v" style="font-size:13px">${esc(t.model_requested)}</div></div>
      <div class="kv"><div class="kv-k">实际使用模型</div><div class="kv-v" style="font-size:13px">${esc(t.model_used)}</div></div>
    </div>
    <div class="mcard-label">提问 / 任务目标</div>
    <div class="reply-box" style="padding:12px 16px;font-size:13px;margin:6px 0 14px">${esc(t.question)}</div>
    ${t.context ? `<div class="mcard-label">背景上下文</div><div style="font-size:12.5px;color:var(--sub);margin:4px 0 14px;white-space:pre-wrap">${esc(t.context)}</div>` : ''}
    ${t.output_requirement ? `<div class="mcard-label">输出要求</div><div style="font-size:12.5px;margin:4px 0 14px">${esc(t.output_requirement)}</div>` : ''}
    <div class="mcard-label" style="margin-bottom:6px">豆包回复正文</div>
    <div class="reply-box">${formatMd(t.reply_text || (t.status === 'running' ? '豆包正在生成回复中，稍后自动刷新…' : '暂无回复正文'))}</div>
    ${linksHtml}${filesHtml}
    <div class="row" style="margin-top:20px;padding-bottom:10px">
      <button class="btn primary" onclick="copyReply()">复制回复正文</button>
      <button class="btn" onclick="refetchTask('${t.id}')">重新拉取结果</button>
      <button class="btn" onclick="openLocalFolder('${encodeURIComponent(t.deliverable_dir || '')}')">打开产出文件夹</button>
      <button class="btn" onclick="post('/api/action',{action:'open_session', task_id:'${t.id}'})">在浏览器打开豆包会话</button>
    </div>`;
  document.body.classList.add('drawer-open');
}
function closeDrawer() { document.body.classList.remove('drawer-open'); }

function mediaSrc(m) { return m.local_path ? ('/media?path=' + encodeURIComponent(m.local_path)) : (m.url ? ('/media-proxy?url=' + encodeURIComponent(m.url)) : ''); }
function thumbsCount(media) { return media.filter(m => m.kind === 'image').length < 2 ? media.length : 2; }
function renderMediaGallery(items) {
  if (!items || !items.length) return '';
  const imgs = items.filter(m => m.kind === 'image');
  const vids = items.filter(m => m.kind === 'video');
  let h = '';
  if (imgs.length) {
    h += `<div class="mcard-label" style="margin-top:4px">图片产出预览（点击放大原图，共 ${imgs.length} 张）</div><div class="media-grid">` +
      imgs.map(m => `<div class="media-card"><img src="${esc(mediaSrc(m))}" loading="lazy" onclick="showLightbox(this.src)"><div class="media-cap">${esc(m.local_path ? m.local_path.split('\\\\').pop() : '在线图片')}</div></div>`).join('') + '</div>';
  }
  if (vids.length) {
    h += `<div class="mcard-label" style="margin-top:6px">视频产出（可直接播放 / 拖进度，共 ${vids.length} 个）</div><div class="media-grid">` +
      vids.map(m => `<div class="media-card wide"><video controls preload="metadata" src="${esc(mediaSrc(m))}"></video><div class="media-cap">视频 · ${esc(m.local_path ? m.local_path.split('\\\\').pop() : '在线视频')}</div></div>`).join('') + '</div>';
  }
  return h;
}
function showLightbox(src) { $('lbImg').src = src; $('lightbox').classList.add('show'); }

function formatMd(text) {
  let s = esc(text || '');
  s = s.replace(/```([\s\S]*?)```/g, '<pre class="code">$1</pre>');
  s = s.replace(/^### (.*)$/gm, '<h3>$1</h3>').replace(/^## (.*)$/gm, '<h2>$1</h2>').replace(/^# (.*)$/gm, '<h1>$1</h1>');
  s = s.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
  s = s.replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" style="color:var(--accent)">$1</a>');
  return s;
}

function copyReply() {
  if (!CURRENT_DETAIL_DATA) return;
  navigator.clipboard.writeText(CURRENT_DETAIL_DATA.reply_text || '').then(()=>toast('已复制完整回复正文'));
}
async function refetchTask(id) {
  toast('正在后台打开豆包会话实时拉取最新回复（含自动找回会话）…');
  try {
    const r = await post('/api/refetch-task', {task_id: id});
    toast(r && r.completed ? '已拉取到完整最新结果！' : '已重新拉取进度（豆包可能仍在生成中，后台会继续跟进）');
  } catch (e) { toast('拉取异常：' + e); }
  await openDetail(id);
  loadHistory(true);
  loadLiveTasks();
  loadCredits(true);
}
function openLocalPath(enc) { post('/api/action', {action:'open_file', path: decodeURIComponent(enc)}); }
function openLocalFolder(enc) {
  const p = decodeURIComponent(enc);
  if (!p) { toast('该任务尚未生成产出文件夹'); return; }
  post('/api/action', {action:'open_folder', url: p});
}
function openFolder() { post('/api/action', {action:'open_folder', url: $('cfgOutDir').value}); }
function openMainChat() { post('/api/action', {action:'open_main_chat'}).then(r=>toast(r.message||'已打开项目主对话')); }

async function saveConfig() {
  const r = await post('/api/configure', {
    project_name: $('cfgProj').value.trim(), project_main_url: $('cfgMainUrl').value.trim(),
    default_model: $('cfgModel').value.trim(), deliverables_dir: $('cfgOutDir').value.trim() || undefined,
  });
  $('dirLabel').textContent = $('cfgOutDir').value;
  toast(r.message || '已保存配置');
}

// Auto-refresh loops & heartbeat
let _knownCompletedIds = new Set();
let _seenLiveInitialized = false;
setInterval(async () => {
  const rows = (await loadLiveTasks()) || [];
  // Detect newly completed tasks -> refresh credits immediately (P7/P8) without extra API calls
  const ids = new Set(rows.filter(t => t.status === 'completed').map(t => t.id));
  if (_seenLiveInitialized) {
    let newly = false;
    ids.forEach(x => { if (!_knownCompletedIds.has(x)) newly = true; });
    if (newly) { loadCredits(true); }
  }
  _knownCompletedIds = ids;
  _seenLiveInitialized = true;
  const activePage = document.querySelector('.page.active') && document.querySelector('.page.active').id;
  if (activePage === 'page-history') loadHistory(false);
  if (activePage === 'page-settings') loadLoginStatus();
}, 5000);
// Silent periodic credit refresh (25s) and login check (12s) so all panels update automatically
setInterval(() => { loadCredits(true); }, 25000);
setInterval(() => { loadLoginStatus(); }, 12000);
setInterval(() => { post('/api/ping', {}); }, 5000);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) {
    loadCredits(true);
    loadLoginStatus();
    if (document.querySelector('.page.active') && document.querySelector('.page.active').id === 'page-history') loadHistory(true);
  }
});
setInterval(() => {
  // refresh today stats from server stats endpoint
  post('/api/today', {}).then(r => {
    updateKpiNumbers(r.today_completed || 0, r.today_cost_points || 0);
    
  });
}, 15000);


function syncInstallOptUI() {
  const val = (document.querySelector('input[name="installMode"]:checked') || {}).value || 'upgrade';
  document.querySelectorAll('.deploy-opt').forEach(el => el.classList.toggle('sel', el.dataset.im === val));
}
async function doDeploy(mode) {
  const im = (document.querySelector('input[name="installMode"]:checked') || {}).value || 'upgrade';
  if (im !== 'upgrade') {
    const tip = im === 'clean'
      ? '确定执行「纯净重装」吗？\n\n将备份并重置应用配置与豆包登录状态（之后需重新扫码登录一次）；保留历史记录与已下载产出文件。'
      : '确定执行「彻底重置桥内数据」吗？\n\n将备份并重置配置、登录状态与本地历史数据库（旧文件改名备份保留）；已下载到本地目录的产出文件不会被删除。';
    if (!confirm(tip)) return;
  }
  toast('正在后台执行部署 / 更新到 WorkBuddy…');
  const r = await post('/api/action', {action: 'deploy', mode, install_mode: im});
  const bk = (r.backups && r.backups.length) ? `<br>旧数据备份位置：<code style="font-size:11px">${esc(r.backups.join('；'))}</code>` : '';
  const msg = (r.message || r.error || '').replace(/\n/g, '<br>');
  if ($('deployResult')) $('deployResult').innerHTML = `<div class="notice ${r.ok ? 'info' : 'warn'}">${msg}<br>安装路径：${esc(r.installed_exe || '')}<br>Skill 路径：${esc(r.skill_path || '')}${bk}</div>`;
  toast(r.ok ? '部署完成！请重启一次 WorkBuddy 生效' : (r.error || '部署未成功'));
}
async function runDoctor() {
  const r = await post('/api/action', {action: 'doctor'});
  const d = (r && r.doctor) || {};
  const okBadge = d.summary_ok ? '<span class="tag green">核心环境正常</span>' : '<span class="tag orange">请检查浏览器或目录权限</span>';
  $('deployResult').innerHTML = `<div class="notice info"><b>跨电脑环境自检结果</b> ${okBadge}<br>
    版本：v${esc(d.version || '')} ｜ 浏览器：${esc(d.browser_path || '')}<br>
    CDP 连接：${d.cdp_connected ? '正常 (' + esc(d.browser_engine || '') + '，端口 ' + d.cdp_port + ')' : '未连接（首次派发时会自动拉起）'} ｜ 豆包登录态：${d.logged_in ? '已登录' : (d.logged_in === false ? '未登录' : '检测中')}<br>
    产出目录可写：${d.deliverables_writable ? '是' : '否（请在设置里换一个目录）'}<br>
    产出目录：<code style="font-size:11px">${esc(d.deliverables_dir || '')}</code><br>
    后台视口规范：${esc(d.viewport_fix || '')}</div>`;
  toast('环境自检完成');
}
async function doUninstall() {
  const r = await post('/api/action', {action: 'uninstall'});
  $('deployResult').innerHTML = `<div class="notice info">${esc(r.note || '已卸载入口')}<br>重启 WorkBuddy 后生效。</div>`;
  toast('已卸载入口（历史与产出保留）');
}
async function loadProjectOptions() {
  toast('正在后台静默读取你的豆包项目列表…');
  const r = await api('/api/projects');
  const items = r.projects || [];
  const sel = $('projPicker');
  if (!items.length) {
    toast('未在侧边栏读到项目（你可以直接在输入框填写项目名，或留空用普通主对话）');
    return;
  }
  sel.style.display = 'block';
  sel.innerHTML = '<option value="">请选择你的豆包项目（点击自动填入并定位）</option>' + items.map(p => `<option value="${esc(p.name)}" data-url="${esc(p.main_url||'')}">${esc(p.name)}</option>`).join('');
  toast('已读取到 ' + items.length + ' 个项目，请在下方下拉框选择');
}
function pickProjectFromList(sel) {
  const opt = sel.options[sel.selectedIndex];
  if (!opt || !opt.value) return;
  $('cfgProj').value = opt.value;
  if (opt.dataset.url) $('cfgMainUrl').value = opt.dataset.url;
  saveConfig();
  $('projLabel').textContent = opt.value + ' 主对话';
}

// ---- Skills & plugins library ----
let SKILLS_LIB = ['PPT 生成','图片生成','帮我写作','视频生成','录音转写','音乐生成','AI 表格','PPT','长文档写作','Word','PDF','可视化','HTML','画板','云文档','多维表格','AI 表格'].map(n => ({name: n, kind: 'skill', desc: ''}));

function renderSkillDatalist(items) {
  const box = $('skillOptions');
  if (!box) return;
  const names = new Set();
  const opts = [];
  (items || []).forEach(it => {
    if (it && it.name && !names.has(it.name)) {
      names.add(it.name);
      opts.push(`<option value="${esc(it.name)}">${esc((it.kind === 'plugin' ? '插件 · ' : '技能 · ') + (it.desc || '').slice(0, 40))}</option>`);
    }
  });
  box.innerHTML = opts.join('');
}

async function loadSkillList(refresh) {
  const btn = $('btnRefreshSkillsLib') || $('btnLoadSkills');
  if (btn) { btn.disabled = true; btn.textContent = '正在后台读取…'; }
  toast('正在后台读取豆包技能与插件（约 20–40 秒，不会弹出浏览器窗口）…');
  try {
    const r = await api('/api/skills?refresh=' + (refresh ? '1' : '0'));
    if (r.ok && (r.items || []).length) {
      SKILLS_LIB = r.items;
      renderSkillDatalist(SKILLS_LIB);
      renderSkillsLib();
      toast(`已读取 ${SKILLS_LIB.length} 个技能/插件（技能 ${(r.skills||[]).length}、插件 ${(r.plugins||[]).length}）`);
    } else {
      toast('读取未成功：' + (r.error || '使用当前已有列表'));
      renderSkillsLib();
    }
  } catch (e) {
    toast('读取异常：' + e);
  } finally {
    if ($('btnRefreshSkillsLib')) { $('btnRefreshSkillsLib').disabled = false; $('btnRefreshSkillsLib').textContent = '从豆包刷新技能与插件列表'; }
    if ($('btnLoadSkills')) { $('btnLoadSkills').disabled = false; $('btnLoadSkills').textContent = '读取技能/插件'; }
  }
}

function renderSkillsLib() {
  const box = $('skillLibCards');
  if (!box) return;
  const kw = (($('skillKw') || {}).value || '').toLowerCase().trim();
  const kf = (($('skillKindFilter') || {}).value || '');
  const filtered = SKILLS_LIB.filter(it => {
    if (kf === 'skill' && it.kind === 'plugin') return false;
    if (kf === 'plugin' && it.kind !== 'plugin') return false;
    if (kw && !((it.name + ' ' + (it.desc || '')).toLowerCase().includes(kw))) return false;
    return true;
  });
  box.innerHTML = filtered.length ? filtered.map(it => `<div class="mcard">
    <div class="mcard-h"><div class="mcard-title">${esc(it.name)}</div><span class="tag ${it.kind === 'plugin' ? 'accent' : 'green'}">${it.kind === 'plugin' ? '插件' : '技能'}</span></div>
    <div class="mcard-body">${esc(it.desc || '可在豆包对应对话中直接挂载调用')}</div>
    <div class="mcard-body" style="font-size:11.5px;color:var(--sub)">${it.kind === 'plugin' ? '挂载方式：优先挂载插件标签；若插件不支持直接挂载标签，自动在任务前附加显式插件调用指令并如实说明' : '挂载方式：在豆包对话输入框直接点击挂载对应原生技能后发送任务'}</div>
    <div class="mcard-foot"><span style="font-size:11.5px;color:var(--sub)">${esc(it.category || it.group || '')}</span><button class="btn sm primary" onclick="chooseSkillForTask('${esc(it.name).replace(/'/g, "\\'")}')">选用此项</button></div>
  </div>`).join('') : '<div style="font-size:13px;color:var(--sub)">没有匹配的技能或插件</div>';
}

function chooseSkillForTask(name) {
  $('inSkill').value = name;
  document.querySelector('.nav-btn[data-page="work"]').click();
  toast('已在当前任务指定豆包技能/插件：' + name + '，填写问题后点发送即可');
}

// ---- Cloud session lifecycle cleanup ----
let CLEANUP_ROWS = [];
let _cleanupPollTimer = null;
let _cleanupAutoScanned = false;

function toggleCleanupPanel() {
  const p = $('cleanupPanel');
  const show = p.style.display === 'none';
  p.style.display = show ? 'block' : 'none';
  if (show && !_cleanupAutoScanned) { _cleanupAutoScanned = true; scanCleanup(); }
}

async function scanCleanup() {
  const days = Number($('cleanupDays').value || 30);
  const r = await api('/api/stale-sessions?days=' + encodeURIComponent(days));
  CLEANUP_ROWS = r.candidates || [];
  const sum = r.summary || {};
  $('cleanupSummary').innerHTML = `共找到 <b>${CLEANUP_ROWS.length}</b> 个可整理建议（超期未归档 <b>${sum.active_overdue || 0}</b> 个、已归档 <b>${sum.archived || 0}</b> 个）。<br><span style="font-size:11.5px">${esc(r.scope_note || '')}</span>`;
  if (!CLEANUP_ROWS.length) {
    $('cleanupTableWrap').innerHTML = '<div style="padding:18px;text-align:center;color:var(--sub);font-size:13px">当前没有符合天数条件的超期或已归档协同会话，很干净！</div>';
    return;
  }
  $('cleanupTableWrap').innerHTML = `<table>
    <thead><tr><th style="width:42px"><input type="checkbox" onchange="toggleAllCleanup(this.checked)" title="全选/取消全选"></th><th>会话 / 任务标题</th><th>最后活跃</th><th>未用天数</th><th>本地已保存产物</th></tr></thead>
    <tbody>${CLEANUP_ROWS.map(c => `<tr>
      <td><input type="checkbox" class="cleanup-chk" value="${esc(c.task_id)}"></td>
      <td><b>${esc((c.title || '').slice(0, 36))}</b><div style="margin-top:3px">${c.session_state === 'archived' ? '<span class="tag" style="color:var(--orange)">已归档</span>' : `<span class="tag accent">${esc(c.reason)}</span>`} <span style="font-size:11px;color:var(--sub)">${esc(c.model_used || '')}</span></div></td>
      <td style="font-size:12px;color:var(--sub);white-space:nowrap">${esc(c.last_active_at)}</td>
      <td class="mono" style="font-size:12px">${c.age_days}</td>
      <td style="font-size:12px">${c.local.backup_ready ? `<span class="tag green">已落盘 ${c.local.files_count} 个文件</span>` : `<span class="tag" style="color:var(--orange)">删除前需先补齐</span>`}<div style="font-size:11px;color:var(--sub);max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${esc(c.local.dir)}">${esc(c.local.dir)}</div></td>
    </tr>`).join('')}</tbody>
  </table>`;
}

function toggleAllCleanup(on) {
  document.querySelectorAll('.cleanup-chk').forEach(c => { c.checked = on; });
}

function selectedCleanupIds() {
  return [...document.querySelectorAll('.cleanup-chk')].filter(c => c.checked).map(c => c.value);
}

async function startCleanupAction(action, extra) {
  const ids = selectedCleanupIds();
  if (!ids.length) { toast('请先勾选要操作的会话（复选框默认全部未勾选）'); return; }
  const labels = {archive: '归档', unarchive: '恢复（取消归档）', delete: '删除云端会话'};
  $('cleanupProgress').innerHTML = `<div class="notice info">正在后台执行「${labels[action] || action}」（0/${ids.length}）…后台操作不会弹出浏览器抢焦点。</div>`;
  try {
    const r = await post('/api/session-cleanup', Object.assign({action, task_ids: ids}, extra || {}));
    if (!r.ok || !r.job_id) {
      $('cleanupProgress').innerHTML = `<div class="notice warn">${esc(r.error || '未启动操作')}</div>`;
      toast(r.error || '未启动操作');
      return;
    }
    pollCleanupJob(r.job_id);
  } catch (e) {
    toast('操作异常：' + e);
  }
}

function pollCleanupJob(jid) {
  if (_cleanupPollTimer) clearInterval(_cleanupPollTimer);
  _cleanupPollTimer = setInterval(async () => {
    try {
      const j = await api('/api/session-job?id=' + encodeURIComponent(jid));
      if (j.status !== 'done') {
        $('cleanupProgress').innerHTML = `<div class="notice info">正在后台处理：${j.done || 0} / ${j.total || 0}${j.current ? ' · 当前：' + esc(j.current) : ''}…（浏览器全程后台运行，不抢焦点）</div>`;
        return;
      }
      clearInterval(_cleanupPollTimer); _cleanupPollTimer = null;
      const res = j.result || {};
      const items = res.results || [];
      $('cleanupProgress').innerHTML = `<div class="notice ${res.succeeded ? 'info' : 'warn'}">
        <b>${esc(res.action_label || '操作')}完成</b>：成功 ${res.succeeded || 0} / 共 ${res.total || items.length} 个。<br>${esc(res.notice || '')}
      </div>` + (items.length ? `<div style="margin-top:8px;max-height:220px;overflow-y:auto;border:1px solid var(--border);border-radius:10px;padding:8px">${items.map(it => `<div style="padding:5px 0;border-bottom:1px solid var(--border);font-size:12px"><b>${it.ok ? '✅' : (it.skipped ? '⏭️' : '⚠️')}</b> ${esc(it.title || '')} — <span style="color:${it.ok ? 'var(--green)' : 'var(--orange)'}">${esc(it.message || it.error || '')}</span></div>`).join('')}</div>` : '');
      toast('会话整理已完成，本地产物均已保留');
      loadHistory();
      scanCleanup();
    } catch (e) { /* keep polling */ }
  }, 2000);
}

function openDeleteConfirm() {
  const ids = selectedCleanupIds();
  if (!ids.length) { toast('请先勾选要删除的会话（软件不会默认帮你勾选任何一项）'); return; }
  const picked = CLEANUP_ROWS.filter(r => ids.includes(r.task_id));
  $('delConfirmList').innerHTML = picked.map(p => `<div style="padding:7px 4px;border-bottom:1px solid var(--border)"><b>${esc(p.title)}</b>（${p.age_days} 天未用）<br><span style="font-size:11.5px;color:var(--sub)">本地目录：${esc(p.local.dir)} ｜ ${p.local.backup_ready ? '本地产物已就绪' : '⚠️ 删除前将尝试自动补齐本地文本备份'}</span></div>`).join('');
  $('delAckChk').checked = false;
  $('btnConfirmDelete').disabled = true;
  $('deleteConfirmMask').style.display = 'flex';
}

function confirmDeleteSubmit() {
  if (!$('delAckChk').checked) return;
  $('deleteConfirmMask').style.display = 'none';
  startCleanupAction('delete', {confirm_user: true});
}

/* Lucian UX/UI adapted components (MIT License, code from official `get` CLI) */
<!-- Lucian UX/UI Prompt #435 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#435 -->
<!-- Lucian UX/UI Prompt #426 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#426 -->
<!-- Lucian UX/UI Prompt #039 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#039 -->
<!-- Lucian UX/UI Prompt #434 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#434 -->
function mountUx435(root) {
  var root = document.currentScript.previousElementSibling;
  var rg = root.querySelector('.u435-rg'); var tr = null;
  var rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T = { saved: 'Changes saved', undone: 'Undone', undo: 'Undo', close: 'Dismiss' };
  var H = 56, GAP = 8, LIFE = 4500, MAX = 3;
  var toasts = [], open = false, paused = false;

  function layout() {
    var live = toasts.filter(function (t) { return !t.gone; }), n = live.length;
    live.forEach(function (t, k) {
      var i = n - 1 - k;
      var y = open ? -i * (H + GAP) : -i * 11, s = open ? 1 : 1 - i * 0.055;
      t.el.style.setProperty('--y', y + 'px');
      t.el.style.setProperty('--s', s.toFixed(3));
      t.el.style.setProperty('--o', i < MAX ? 1 : 0);
      t.el.style.zIndex = String(20 - i);
      t.el.classList.toggle('is-back', !open && i > 0);
    });
    rg.style.height = (open && n > 1 ? n * H + (n - 1) * GAP : H + 20) + 'px';
  }
  function timer(t) {
    clearTimeout(t.tm);
    t.t0 = Date.now();
    if (!paused) t.tm = setTimeout(function () { if (root.isConnected) dismiss(t); }, t.left);
  }
  function bar(t, ms) {
    var pb = t.el.querySelector('.u435-pb');
    pb.innerHTML = '<i style="animation-duration:' + ms + 'ms"></i>';
    t.left = ms;
    timer(t);
  }
  var msgText = T.saved;
  function make(animate) {
    var el = document.createElement('div');
    el.className = 'u435-t';
    el.setAttribute('role', 'status');
    el.innerHTML = '<span class="u435-ic" aria-hidden="true"><span class="ok"><svg viewBox="0 0 24 24"><path d="m6 12.5 4 4 8-9"/></svg></span><span class="bk"><svg viewBox="0 0 24 24"><path d="M9 14 4.5 9.5 9 5"/><path d="M4.5 9.5h9a5.5 5.5 0 0 1 0 11H11"/></svg></span></span>' +
      '<span class="u435-tx"><b></b><b aria-hidden="true"></b></span><button type="button" class="u435-un"></button><button type="button" class="u435-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button><span class="u435-pb" aria-hidden="true"></span>';
    var bs = el.querySelectorAll('.u435-tx b');
    bs[0].textContent = msgText; bs[1].textContent = msgText;
    el.querySelector('.u435-un').textContent = T.undo;
    el.querySelector('.u435-x').setAttribute('aria-label', T.close);
    var t = { el: el };
    el.querySelector('.u435-un').style.display = 'none';
    el.querySelector('.u435-x').addEventListener('click', function () { dismiss(t); });
    el.querySelector('.u435-un').addEventListener('click', function () {
      if (t.undone) return;
      t.undone = true;
      el.classList.add('is-undo');
      bs[0].setAttribute('aria-hidden', 'true'); bs[1].removeAttribute('aria-hidden');
      el.querySelector('.u435-x').focus({ preventScroll: true });
      bar(t, 2000);
    });
    swipe(t);
    toasts.push(t);
    if (animate && !rm) {
      el.classList.add('is-in');
      el.style.setProperty('--y', '84px'); el.style.setProperty('--s', '.9'); el.style.setProperty('--o', '0');
      el.style.transition = 'none';
      rg.appendChild(el);
      void el.offsetWidth;
      el.style.transition = '';
    } else rg.appendChild(el);
    bar(t, LIFE);
    var live = toasts.filter(function (x) { return !x.gone; });
    if (live.length > MAX) dismiss(live[0], 0, true);
    layout();
    return t;
  }
  function dismiss(t, dir, quiet) {
    if (t.gone) return;
    t.gone = true;
    clearTimeout(t.tm);
    var el = t.el;
    if (el.contains(document.activeElement)) { var other = toasts.filter(function (x) { return !x.gone; }).pop(); var fb = (other ? other.el.querySelector('.u435-x') : null); if (fb) fb.focus({ preventScroll: true }); }
    el.style.pointerEvents = 'none';
    var done = function () { el.remove(); var i = toasts.indexOf(t); if (i >= 0) toasts.splice(i, 1); };
    layout();
    if (rm || !el.animate) { done(); return; }
    var y = el.style.getPropertyValue('--y') || '0px', s = el.style.getPropertyValue('--s') || '1';
    if (dir) {
      var v = Math.max(1.2, Math.abs(t.v || 0)), dist = 380, dur = Math.max(160, Math.min(320, dist / v));
      el.classList.add('is-drag');
      el.animate([{ transform: 'translate3d(' + (t.dx || 0) + 'px,' + y + ',0) scale(' + s + ')', opacity: 1 }, { transform: 'translate3d(' + dir * dist + 'px,' + y + ',0) scale(' + s + ') rotate(' + dir * 6 + 'deg)', opacity: 0 }], { duration: dur, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'forwards' }).onfinish = done;
    } else {
      el.animate([{ opacity: quiet ? 0 : 1 }, { transform: 'translate3d(0,calc(' + y + ' + 14px),0) scale(' + (s * 0.94) + ')', opacity: 0 }], { duration: 260, easing: 'cubic-bezier(.4,0,.6,1)', fill: 'forwards' }).onfinish = done;
    }
  }
  function swipe(t) {
    var el = t.el, on = false, x0 = 0, last = [];
    el.addEventListener('pointerdown', function (e) {
      if (e.button !== 0 || e.target.closest('button') || t.gone) return;
      on = true; x0 = e.clientX; t.dx = 0; t.v = 0; last = [[e.clientX, e.timeStamp]];
      el.classList.add('is-drag');
      try { el.setPointerCapture(e.pointerId); } catch (er) {  }
    });
    el.addEventListener('pointermove', function (e) {
      if (!on) return;
      var k = root.getBoundingClientRect().width / root.offsetWidth || 1;
      t.dx = (e.clientX - x0) / k;
      last.push([e.clientX, e.timeStamp]);
      if (last.length > 5) last.shift();
      el.style.setProperty('--x', t.dx.toFixed(1) + 'px');
      el.style.opacity = String(Math.max(0.35, 1 - Math.abs(t.dx) / 320));
    });
    var end = function () {
      if (!on) return;
      on = false;
      var a = last[0], b = last[last.length - 1], k = root.getBoundingClientRect().width / root.offsetWidth || 1;
      t.v = b && a && b[1] > a[1] ? (b[0] - a[0]) / k / (b[1] - a[1]) : 0;
      el.style.opacity = '';
      if (Math.abs(t.dx) > 80 || Math.abs(t.v) > 0.6) { dismiss(t, (Math.abs(t.v) > 0.6 ? t.v : t.dx) > 0 ? 1 : -1); return; }
      el.classList.remove('is-drag');
      el.style.setProperty('--x', '0px');
      t.dx = 0;
    };
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
  }
  function setOpen(v) {
    if (open === v) return;
    open = v;
    paused = v;
    rg.classList.toggle('is-paused', v);
    toasts.forEach(function (t) {
      if (t.gone) return;
      if (v) { clearTimeout(t.tm); t.left = Math.max(500, t.left - (Date.now() - t.t0)); } else timer(t);
    });
    layout();
  }
  var leaveT = 0;
  rg.addEventListener('pointerenter', function () { clearTimeout(leaveT); setOpen(true); });
  rg.addEventListener('pointerleave', function () { clearTimeout(leaveT); leaveT = setTimeout(function () { if (!rg.contains(document.activeElement)) setOpen(false); }, 120); });
  rg.addEventListener('focusin', function () { setOpen(true); });
  rg.addEventListener('focusout', function (e) { if (!rg.contains(e.relatedTarget)) setOpen(false); });
  rg.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var el = e.target.closest('.u435-t'), t = toasts.filter(function (x) { return x.el === el; })[0];
    if (t && !t.gone) { e.preventDefault(); e.stopPropagation(); dismiss(t); }
  });


  root.__pushToast = function (msg, kind) {
    msgText = msg || '';
    var accent = kind === 'warn' ? 'var(--ux-warn)' : (kind === 'error' ? 'var(--ux-danger)' : 'var(--ux-mint)');
    var before = rg.querySelectorAll('.u435-t').length;
    make(true);
    var all = rg.querySelectorAll('.u435-t');
    for (var i = before; i < all.length; i++) {
      all[i].style.setProperty('--ux-mint', accent);
    }
  };
}

function createOdometer(el, suffix) {
  /* Adapted from Lucian #426 Odometer roll mechanism (exact transition curve & delays) */
  var DIG = '01234567890123456789'.split('').map(function (d) { return '<b>' + d + '</b>'; }).join('');
  var rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lastKey = '';
  function render(str, animate) {
    str = String(str == null ? '' : str);
    var key = str;
    if (key === lastKey && el.childNodes.length > 0) return;  /* do not re-roll unchanged numbers */
    lastKey = key;
    el.innerHTML = '';
    var cols = [], k = 0;
    str.split('').forEach(function (ch) {
      if (/\d/.test(ch)) {
        var c = document.createElement('span');
        c.className = 'u426-col';
        c.innerHTML = '<span>' + DIG + '</span>';
        c.firstChild.style.setProperty('--k', k++);
        c.firstChild.setAttribute('data-d', ch);
        el.appendChild(c); cols.push(c.firstChild);
      } else {
        var i = document.createElement('i');
        i.textContent = ch;
        el.appendChild(i);
      }
    });
    if (suffix) {
      var u = document.createElement('small');
      u.className = 'u426-u';
      u.textContent = suffix;
      el.appendChild(u);
    }
    cols.forEach(function (c) {
      var d = +c.getAttribute('data-d');
      if (!animate || rm) { c.style.transition = 'none'; c.style.setProperty('--d', d + 10); void el.offsetWidth; c.style.transition = ''; return; }
      c.style.transition = 'none'; c.style.setProperty('--d', 0);
    });
    if (animate && !rm) {
      void el.offsetWidth;
      cols.forEach(function (c) { c.style.transition = ''; c.style.setProperty('--d', +c.getAttribute('data-d') + 10); });
    }
  }
  return { update: function (str) { render(str, true); }, setSuffix: function (s) { suffix = s; } };
}

function updateKpiNumbers(doneN, costN) {
  if (window.__odomDone) window.__odomDone.update(String(doneN));
  if (window.__odomCost) window.__odomCost.update(Number(costN || 0).toFixed(2));
}
function toast(msg, kind) {
  var r = document.getElementById('uxToastRoot');
  if (r && r.__pushToast) { r.__pushToast(String(msg || ''), kind || 'ok'); return; }
  console.log('[toast]', msg);
}

(function () {
  /* Adapted from Lucian #039 Sliding pill tabs (original pill stretch/glide & keyboard behavior) */
  var root = document.getElementById('histTabsRoot');
  if (!root) return;
  var tabs = Array.prototype.slice.call(root.querySelectorAll('.u039-tab'));
  var pill = root.querySelector('.u039-pill');
  var vals = ['', '已完成', '进行中', '失败'];
  var cur = 0;
  function movePill(animate) {
    var t = tabs[cur];
    if (!t) return;
    if (!animate) pill.style.transition = 'none';
    pill.style.setProperty('--x', t.offsetLeft + 'px');
    pill.style.setProperty('--w', t.offsetWidth + 'px');
    if (!animate) { void pill.offsetWidth; pill.style.transition = ''; }
  }
  function select(i, fromUser) {
    if (i < 0) i = 0;
    cur = i;
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', String(k === i)); t.tabIndex = k === i ? 0 : -1; });
    movePill(true);
    if (fromUser && $('histStatus')) {
      $('histStatus').value = vals[i] || '';
      loadHistory(true);
    }
  }
  window.__syncHistTabs = function () {
    var v = $('histStatus') ? $('histStatus').value : '';
    var idx = vals.indexOf(v);
    if (idx < 0) idx = (v === '超时未完成' || v === 'timeout_running') ? 2 : 0;
    if (idx !== cur) select(idx, false); else movePill(true);
  };
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(i, true); });
    t.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (d) { e.preventDefault(); var ni = (i + d + tabs.length) % tabs.length; select(ni, true); tabs[ni].focus(); }
    });
  });
  window.addEventListener('resize', function () { movePill(false); });
  var pg = document.getElementById('page-history');
  if (pg) {
    var obs = new MutationObserver(function () { setTimeout(function () { movePill(false); }, 20); });
    obs.observe(pg, { attributes: true, attributeFilter: ['class'] });
  }
  setTimeout(function () { movePill(false); }, 300);
})();


function showUxFieldError(inputEl, msg) {
  if (!inputEl) return;
  var field = inputEl.closest('.field') || inputEl.parentElement;
  inputEl.classList.remove('is-ux-err');
  void inputEl.offsetWidth;
  inputEl.classList.add('is-ux-err');
  var hint = field.querySelector('.ux-err-hint');
  if (!hint) {
    hint = document.createElement('div');
    hint.className = 'ux-err-hint';
    field.appendChild(hint);
  }
  hint.textContent = msg || '请填写此项后再继续';
  hint.classList.remove('show');
  void hint.offsetWidth;
  hint.classList.add('show');
  clearTimeout(inputEl._uxErrT);
  inputEl._uxErrT = setTimeout(function () { inputEl.classList.remove('is-ux-err'); if (hint) hint.classList.remove('show'); }, 2800);
  inputEl.focus();
}

(function initUxWidgets() {
  mountUx435(document.getElementById('uxToastRoot'));
  window.__odomRem = createOdometer(document.getElementById('kpiRem'), '积分');
  window.__odomDone = createOdometer(document.getElementById('kpiDone'), '');
  window.__odomCost = createOdometer(document.getElementById('kpiCost'), '');
})();

// ==================== v3 SCENE THEMES & PARTICLE PHYSICS ENGINE (offline, inline SVG + Canvas) ====================
const THEMES = {
  forest: { name: '青葱森屿', tag: '森林剪影 · 落叶与萤光', mood: '苔痕上阶绿，草色入帘青', color: '#1e8a5a', previewBg: 'linear-gradient(180deg,#dff2e2,#9fd4b4)', particle: 'leaf' },
  sakura: { name: '夜樱吹雪', tag: '樱花枝影 · 飘落花瓣', mood: '樱花将灿，雾尽风暖', color: '#df4f86', previewBg: 'linear-gradient(180deg,#fde4ef,#f5a9c9)', particle: 'petal' },
  aurora: { name: '星海极光', tag: '极光光带 · 雪峰与星辉', mood: '在极夜的尽头，追一束自由的光', color: '#0c95a8', previewBg: 'linear-gradient(180deg,#071d36,#2dd4bf)', particle: 'star', aurora: true },
  sunset: { name: '落日熔金', tag: '落日沙丘 · 暖色余烬', mood: '大漠孤烟直，长河落日圆', color: '#d96b13', previewBg: 'linear-gradient(180deg,#ffcf87,#e07b39)', particle: 'ember' },
  ink: { name: '月白墨韵', tag: '水墨远山 · 流云雾气', mood: '行到水穷处，坐看云起时', color: '#2d4a43', previewBg: 'linear-gradient(180deg,#f3eee2,#c7cfc9)', particle: 'ink' },
  cosmos: { name: '星穹漫游', tag: '行星环影 · 星尘与流星', mood: '宇宙浩瀚，步履不停', color: '#4f5bd5', previewBg: 'linear-gradient(180deg,#151c3d,#4a58a8)', particle: 'cosmos' },
};
let sceneState = { key: 'forest', mode: 'light', particles: 'medium', sceneEnabled: true };

// Scene SVGs use fill="var(--sc-far/mid/near)" so light/dark swaps colors without rebuilding DOM.
function sceneSvgMarkup(key, preview) {
  const h = preview ? '180' : '600';
  if (key === 'forest') return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <defs><linearGradient id="fogF" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="var(--sc-far)" stop-opacity="0"/><stop offset="35%" stop-color="var(--sc-far)" stop-opacity=".55"/><stop offset="100%" stop-color="var(--sc-far)" stop-opacity=".85"/></linearGradient></defs>
    <path d="M0,560 L180,420 L340,510 L560,330 L780,490 L1010,350 L1230,480 L1440,360 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".38"/>
    <path d="M0,620 L150,490 L290,575 L470,430 L640,565 L830,420 L1040,555 L1230,450 L1440,565 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".55"/>
    ${pineLayer(70, 610, 18, 'var(--sc-mid)', 0.82)}
    ${pineLayer(30, 560, 12, 'var(--sc-near)', 0.95)}
  </svg>`;
  if (key === 'sakura') return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <circle cx="1150" cy="130" r="88" fill="var(--sc-far)" opacity=".32"/>
    <path d="M0,640 Q280,500 560,610 T1120,560 T1440,590 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".42"/>
    <path d="M0,720 Q360,600 720,680 T1440,650 L1440,900 L0,900 Z" fill="var(--sc-mid)" opacity=".5"/>
    <path d="M1440,10 C1310,20 1200,40 1070,95 C965,140 890,130 790,165 M1235,30 C1170,95 1130,155 1030,205 M1355,10 C1300,110 1310,190 1240,260" stroke="var(--sc-near)" stroke-width="13" fill="none" stroke-linecap="round" opacity=".75"/>
    ${blossomClusters()}
    <path d="M0,795 Q400,735 820,795 T1440,765 L1440,900 L0,900 Z" fill="var(--sc-near)" opacity=".62"/>
  </svg>`;
  if (key === 'aurora') return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <path d="M0,610 L160,460 L270,530 L440,330 L620,540 L790,370 L960,530 L1140,345 L1320,500 L1440,425 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".5"/>
    <path d="M0,680 L220,560 L410,650 L600,530 L810,655 L1030,530 L1260,655 L1440,580 L1440,900 L0,900 Z" fill="var(--sc-mid)" opacity=".65"/>
    <path d="M0,760 L300,695 L600,740 L920,685 L1220,750 L1440,710 L1440,900 L0,900 Z" fill="var(--sc-near)" opacity=".88"/>
    <path d="M380,380 L440,330 L500,400 M760,415 L790,370 L835,440" stroke="#ffffff" stroke-width="3" opacity=".28" fill="none"/>
  </svg>`;
  if (key === 'sunset') return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <circle cx="1175" cy="195" r="105" fill="var(--sc-far)" opacity=".62"/>
    <circle cx="1175" cy="195" r="160" fill="var(--sc-far)" opacity=".2"/>
    <path d="M0,600 Q320,470 680,590 T1440,550 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".6"/>
    <path d="M0,690 Q400,565 860,700 T1440,655 L1440,900 L0,900 Z" fill="var(--sc-mid)" opacity=".75"/>
    <path d="M0,780 Q480,690 960,785 T1440,745 L1440,900 L0,900 Z" fill="var(--sc-near)" opacity=".95"/>
    <path d="M420,145 q12,-12 24,0 q12,-12 24,0 M480,115 q10,-10 20,0 q10,-10 20,0" stroke="var(--sc-near)" stroke-width="3" fill="none" opacity=".65"/>
  </svg>`;
  if (key === 'ink') return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <path d="M0,620 Q220,410 430,585 T890,545 T1440,560 L1440,900 L0,900 Z" fill="var(--sc-far)" opacity=".4"/>
    <path d="M0,700 Q280,555 580,685 T1120,645 T1440,685 L1440,900 L0,900 Z" fill="var(--sc-mid)" opacity=".55"/>
    <path d="M0,790 Q450,735 900,785 T1440,765 L1440,900 L0,900 Z" fill="var(--sc-near)" opacity=".65"/>
    <path d="M610,683 q55,16 120,0 l-18,18 h-84 Z" fill="var(--sc-near)" opacity=".8"/>
    <line x1="668" y1="681" x2="672" y2="647" stroke="var(--sc-near)" stroke-width="3" opacity=".8"/>
    <path d="M260,170 q12,-14 24,0 q12,-14 24,0 M305,148 q10,-12 20,0 q10,-12 20,0" stroke="var(--sc-near)" stroke-width="2.5" fill="none" opacity=".6"/>
  </svg>`;
  // cosmos
  return `<svg viewBox="0 0 1440 900" preserveAspectRatio="none">
    <circle cx="1170" cy="340" r="290" fill="var(--sc-far)" opacity=".22"/>
    <circle cx="1170" cy="340" r="235" fill="var(--sc-far)" opacity=".35"/>
    <ellipse cx="1170" cy="340" rx="390" ry="62" fill="none" stroke="var(--sc-mid)" stroke-width="12" opacity=".38" transform="rotate(-18 1170 340)"/>
    <ellipse cx="1170" cy="340" rx="430" ry="75" fill="none" stroke="var(--sc-far)" stroke-width="5" opacity=".3" transform="rotate(-18 1170 340)"/>
    <path d="M0,745 Q380,680 760,745 T1440,725 L1440,900 L0,900 Z" fill="var(--sc-near)" opacity=".65"/>
  </svg>`;
}

function pineLayer(startY, baseY, count, color, op) {
  let s = '';
  const step = 1440 / count;
  for (let i = 0; i <= count; i++) {
    const x = i * step + ((i * 37) % 23) - 10;
    const h = 85 + ((i * 53) % 95);
    const w = h * 0.32;
    const y = baseY + ((i * 19) % 25);
    s += `<path d="M${x},${y - h} L${x - w},${y} L${x + w},${y} Z M${x},${y - h * 0.78} L${x - w * 1.2},${y - h * 0.12} L${x + w * 1.2},${y - h * 0.12} Z" fill="${color}" opacity="${op}"/>`;
  }
  return `<rect x="0" y="${baseY - 10}" width="1440" height="460" fill="${color}" opacity="${op * 0.85}"/>` + s;
}

function blossomClusters() {
  const pts = [[1270, 55], [1150, 115], [1035, 175], [955, 155], [1285, 205], [1175, 235], [875, 158], [815, 165], [1360, 95], [1235, 145]];
  let out = '';
  pts.forEach(([x, y], idx) => {
    for (let k = 0; k < 6; k++) {
      const a = (k / 6) * Math.PI * 2 + idx;
      const cx = x + Math.cos(a) * 16, cy = y + Math.sin(a) * 12;
      out += `<circle cx="${cx}" cy="${cy}" r="13" fill="var(--sc-mid)" opacity=".78"/>`;
    }
    out += `<circle cx="${x}" cy="${y}" r="9" fill="var(--sc-near)" opacity=".65"/>`;
  });
  return out;
}

function renderThemeGallery() {
  const box = document.getElementById('themeGallery');
  if (!box) return;
  box.innerHTML = Object.keys(THEMES).map(k => {
    const t = THEMES[k];
    // Mini preview uses dark-mode scenic tokens so silhouettes pop nicely inside the card
    const miniVars = themePreviewVars(k);
    return `<div class="theme-card ${sceneState.key === k ? 'sel' : ''}" data-theme-key="${k}" onclick="applySceneTheme('${k}')">
      <div class="theme-preview" style="background:${t.previewBg}">
        <div style="${miniVars};position:absolute;inset:0"><div style="position:relative;width:100%;height:100%">${sceneSvgMarkup(k, true)}</div></div>
      </div>
      <div class="theme-info">
        <div><div class="theme-name">${t.name}</div><div class="theme-tag">${t.tag}</div></div>
        <span class="theme-sel-badge">使用中</span>
      </div>
    </div>`;
  }).join('');
}

function themePreviewVars(k) {
  const map = {
    forest: '--sc-far:#7fb896;--sc-mid:#4c9672;--sc-near:#1f5c3d;',
    sakura: '--sc-far:#f7b8d4;--sc-mid:#e58bb2;--sc-near:#a8436e;',
    aurora: '--sc-far:#8fd3e0;--sc-mid:#52b0c4;--sc-near:#16455e;',
    sunset: '--sc-far:#f3c68d;--sc-mid:#e6a05c;--sc-near:#8f431b;',
    ink: '--sc-far:#c8cfcb;--sc-mid:#9aa6a0;--sc-near:#55645e;',
    cosmos: '--sc-far:#8ea0f0;--sc-mid:#6d80e0;--sc-near:#2c3c8c;',
  };
  return map[k] || map.forest;
}


(function renderThemeDots() {
  const box = document.getElementById('themeDots');
  if (!box) return;
  const colors = { forest: '#2d9c6c', sakura: '#ec74a6', aurora: '#18c5cf', sunset: '#eea12c', ink: '#6c8078', cosmos: '#6c7ef2' };
  box.innerHTML = Object.keys(THEMES).map(k => `<span class="th-dot" data-key="${k}" title="${THEMES[k].name}" style="background:${colors[k] || THEMES[k].color}" onclick="applySceneTheme('${k}')"></span>`).join('');
})();


function syncNativeTitlebar(key, mode) {
  try {
    var meta = document.querySelector('meta[name="theme-color"]');
    var bg = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim() || (mode === 'dark' ? '#0d1614' : '#f2f4f0');
    if (meta) meta.setAttribute('content', bg);
    // color-scheme helps Edge pick light/dark native title bar text color
    document.documentElement.style.colorScheme = mode === 'dark' ? 'dark' : 'light';
  } catch (e) {}
}

function applySceneTheme(key, opts) {
  setTimeout(function(){ document.querySelectorAll('#themeDots .th-dot').forEach(d => d.classList.toggle('sel', d.dataset.key === key)); }, 0);
  if (!THEMES[key]) key = 'forest';
  sceneState.key = key;
  if (opts && opts.mode) sceneState.mode = opts.mode;
  document.documentElement.dataset.scene = key;
  document.documentElement.dataset.theme = sceneState.mode;
  syncNativeTitlebar(key, sceneState.mode);
  const wrap = document.getElementById('sceneSvgWrap');
  const aur = document.getElementById('sceneAurora');
  document.body.classList.toggle('scene-root-present', sceneState.sceneEnabled);
  if (wrap) {
    wrap.style.display = sceneState.sceneEnabled ? 'block' : 'none';
    wrap.innerHTML = sceneSvgMarkup(key, false);
  }
  if (aur) {
    aur.classList.toggle('on', !!(sceneState.sceneEnabled && THEMES[key].aurora));
    aur.classList.toggle('aurora-bands', true);
  }
  const tb = document.getElementById('themeBtn');
  if (tb) tb.textContent = sceneState.mode === 'dark' ? '浅色模式' : '深色模式';
  const sideSel = document.getElementById('sideThemeSel');
  if (sideSel && sideSel.value !== key) sideSel.value = key;
  // Update segmented buttons
  document.querySelectorAll('#modeSeg .seg-btn').forEach(b => b.classList.toggle('sel', b.dataset.mode === sceneState.mode));
  document.querySelectorAll('#partSeg .seg-btn').forEach(b => b.classList.toggle('sel', b.dataset.p === sceneState.particles));
  const stBtn = document.getElementById('sceneToggleBtn');
  if (stBtn) stBtn.textContent = '背景场景：' + (sceneState.sceneEnabled ? '开' : '关');
  document.querySelectorAll('.theme-card').forEach(c => c.classList.toggle('sel', c.dataset.themeKey === key));
  // Mood line in workbench topbar description
  document.querySelectorAll('.mood-line').forEach(el => el.remove());
  const desc = document.querySelector('#page-work .topbar .page-desc');
  if (desc) {
    const m = document.createElement('div');
    m.className = 'mood-line';
    m.textContent = THEMES[key].name + ' · ' + THEMES[key].mood;
    desc.parentElement.appendChild(m);
  }
  rebuildParticles();
  try { localStorage.setItem('dwb_scene_state', JSON.stringify(sceneState)); } catch (e) {}
  if (!opts || opts.persist !== false) {
    try { post('/api/configure', {ui_theme: key, ui_mode: sceneState.mode, ui_particles: sceneState.particles, ui_scene_enabled: sceneState.sceneEnabled}); } catch (e) {}
  }
}

function setSceneMode(m) { sceneState.mode = m; applySceneTheme(sceneState.key, { mode: m }); }
function setParticleLevel(l) { sceneState.particles = l; applySceneTheme(sceneState.key); }
function toggleSceneDecor() { sceneState.sceneEnabled = !sceneState.sceneEnabled; applySceneTheme(sceneState.key); }

/* Particle Engine — physics-based leaves, sakura petals, stars, embers, ink mist, cosmos meteors */
const fxCanvas = document.getElementById('fxCanvas');
const fctx = fxCanvas ? fxCanvas.getContext('2d') : null;
let particles = [];
let meteors = [];
let W = 0, H = 0, rafId = null, lastT = 0;

function resizeFx() {
  if (!fxCanvas) return;
  W = window.innerWidth || document.documentElement.clientWidth || 1280;
  H = window.innerHeight || document.documentElement.clientHeight || 800;
  var dpr = Math.min(2, window.devicePixelRatio || 1);
  fxCanvas.width = Math.round(W * dpr);
  fxCanvas.height = Math.round(H * dpr);
  fxCanvas.style.width = W + 'px';
  fxCanvas.style.height = H + 'px';
  if (fctx) fctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
window.addEventListener('resize', resizeFx);
resizeFx();

function makeParticle(initAnywhere) {
  const type = THEMES[sceneState.key].particle;
  const isDark = sceneState.mode === 'dark';
  const rnd = (a, b) => a + Math.random() * (b - a);
  const p = {
    type, x: rnd(0, W), y: initAnywhere ? rnd(0, H) : (type === 'ember' || type === 'star' ? H + 15 : -20),
    size: 0, vx: 0, vy: 0, rot: rnd(0, Math.PI * 2), vr: rnd(-0.04, 0.04), phase: rnd(0, Math.PI * 2), alpha: rnd(0.45, 0.9),
  };
  if (type === 'leaf') { p.size = rnd(7, 13); p.vx = rnd(-0.6, 0.7); p.vy = rnd(0.6, 1.5); }
  else if (type === 'petal') { p.size = rnd(6, 11); p.vx = rnd(0.4, 1.4); p.vy = rnd(0.8, 1.7); p.flip = rnd(0, Math.PI * 2); }
  else if (type === 'star') { p.size = rnd(1.2, 3.0); p.vx = rnd(-0.15, 0.15); p.vy = rnd(-0.55, -0.2); }
  else if (type === 'ember') { p.size = rnd(1.6, 3.8); p.vx = rnd(-0.25, 0.25); p.vy = rnd(-1.1, -0.4); }
  else if (type === 'ink') { p.size = rnd(8, 24); p.vx = rnd(-0.2, 0.3); p.vy = rnd(-0.12, 0.12); p.alpha = rnd(0.06, 0.18); }
  else { p.size = rnd(1, 2.5); p.vx = rnd(-0.3, 0.3); p.vy = rnd(0.1, 0.4); }
  return p;
}

function rebuildParticles() {
  const counts = { off: 0, low: 26, medium: 48, high: 82 };
  const n = (sceneState.sceneEnabled === false && sceneState.particles === 'off') ? 0 : (counts[sceneState.particles] || 0);
  particles = [];
  for (let i = 0; i < n; i++) particles.push(makeParticle(true));
  meteors = [];
  if (!rafId && fctx) { lastT = performance.now(); rafId = requestAnimationFrame(tickFx); }
}

function drawLeaf(ctx, p) {
  ctx.beginPath();
  ctx.moveTo(0, -p.size);
  ctx.quadraticCurveTo(p.size * 0.9, -p.size * 0.2, 0, p.size);
  ctx.quadraticCurveTo(-p.size * 0.9, -p.size * 0.2, 0, -p.size);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 0.8;
  ctx.beginPath(); ctx.moveTo(0, -p.size * 0.8); ctx.lineTo(0, p.size * 0.8); ctx.stroke();
}

function drawPetal(ctx, p) {
  const f = 0.45 + 0.55 * Math.abs(Math.cos(p.flip));
  ctx.beginPath();
  ctx.ellipse(0, 0, p.size * f, p.size * 0.72, 0, 0, Math.PI * 2);
  ctx.fill();
}

function drawStar(ctx, p, glowColor) {
  ctx.save();
  ctx.globalAlpha = p.alpha * (0.55 + 0.45 * Math.sin(p.phase));
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, p.size * 4);
  g.addColorStop(0, glowColor); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(0, 0, p.size * 4, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.beginPath(); ctx.arc(0, 0, p.size * 0.85, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

function tickFx(now) {
  rafId = null;
  if (!fctx) return;
  const dt = Math.min(0.05, (now - lastT) / 1000 || 0.016); lastT = now;
  if (document.hidden) { rafId = requestAnimationFrame(tickFx); return; }
  fctx.clearRect(0, 0, W, H);
  const key = sceneState.key, isDark = sceneState.mode === 'dark';
  const t = now / 1000;
  for (const p of particles) {
    p.phase += dt * 2.2; p.rot += p.vr;
    if (p.type === 'leaf') {
      p.x += (p.vx + Math.sin(t * 1.5 + p.phase) * 0.8) * 60 * dt;
      p.y += p.vy * 60 * dt;
    } else if (p.type === 'petal') {
      p.flip += dt * 3.2;
      p.x += (p.vx + Math.sin(t * 1.8 + p.phase) * 1.1) * 60 * dt;
      p.y += p.vy * 60 * dt;
    } else if (p.type === 'star') {
      p.x += (p.vx + Math.sin(t + p.phase) * 0.12) * 60 * dt;
      p.y += p.vy * 60 * dt;
    } else if (p.type === 'ember') {
      p.x += (p.vx + Math.sin(t * 2.5 + p.phase) * 0.35) * 60 * dt;
      p.y += p.vy * 60 * dt;
    } else if (p.type === 'ink') {
      p.x += (p.vx + Math.sin(t * 0.5 + p.phase) * 0.08) * 60 * dt;
      p.y += (p.vy + Math.cos(t * 0.4 + p.phase) * 0.05) * 60 * dt;
    } else {
      p.x += p.vx * 60 * dt; p.y += p.vy * 60 * dt;
    }
    if (p.y > H + 30) { Object.assign(p, makeParticle(false)); p.y = -20; }
    if (p.y < -35 && p.vy < 0) { Object.assign(p, makeParticle(false)); p.y = H + 20; }
    if (p.x > W + 40) p.x = -30; if (p.x < -40) p.x = W + 30;

    ctxSaveDraw(p, isDark);
  }
  // Occasional shooting star for cosmos theme
  if (key === 'cosmos' && sceneState.particles !== 'off' && Math.random() < 0.003) {
    meteors.push({ x: Math.random() * W * 0.8 + W * 0.1, y: Math.random() * H * 0.25, vx: 9, vy: 4, life: 1 });
  }
  for (let i = meteors.length - 1; i >= 0; i--) {
    const m = meteors[i]; m.x += m.vx * 60 * dt; m.y += m.vy * 60 * dt; m.life -= dt * 1.1;
    if (m.life <= 0) { meteors.splice(i, 1); continue; }
    const g = fctx.createLinearGradient(m.x, m.y, m.x - 90, m.y - 40);
    g.addColorStop(0, `rgba(180,200,255,${m.life})`); g.addColorStop(1, 'rgba(180,200,255,0)');
    fctx.strokeStyle = g; fctx.lineWidth = 2; fctx.beginPath(); fctx.moveTo(m.x, m.y); fctx.lineTo(m.x - 90, m.y - 40); fctx.stroke();
  }
  rafId = requestAnimationFrame(tickFx);
}

function ctxSaveDraw(p, isDark) {
  fctx.save();
  fctx.translate(p.x, p.y);
  fctx.rotate(p.rot);
  fctx.globalAlpha = p.alpha;
  if (p.type === 'leaf') {
    fctx.fillStyle = isDark ? '#4ade80' : (p.size > 10 ? '#3da66e' : '#67bf83');
    drawLeaf(fctx, p);
  } else if (p.type === 'petal') {
    fctx.fillStyle = isDark ? '#fb8cb8' : (p.size > 8 ? '#f48fb8' : '#fbc0d6');
    drawPetal(fctx, p);
  } else if (p.type === 'star') {
    fctx.globalAlpha = 1; fctx.save(); drawStar(fctx, p, isDark ? 'rgba(46,230,214,0.55)' : 'rgba(12,149,168,0.4)'); fctx.restore();
  } else if (p.type === 'ember') {
    fctx.globalAlpha = 1; fctx.save(); drawStar(fctx, p, isDark ? 'rgba(251,191,36,0.55)' : 'rgba(234,126,35,0.45)'); fctx.restore();
  } else if (p.type === 'ink') {
    fctx.fillStyle = isDark ? '#9fc5b8' : '#2d4a43';
    fctx.beginPath(); fctx.arc(0, 0, p.size, 0, Math.PI * 2); fctx.fill();
  } else {
    fctx.fillStyle = isDark ? '#a5b4fc' : '#6366f1';
    fctx.beginPath(); fctx.arc(0, 0, p.size, 0, Math.PI * 2); fctx.fill();
  }
  fctx.restore();
}

// Init theme state on load (prefer localStorage so it's instant & offline, then sync with backend config)
(function initSceneFromLocal() {
  const sel = document.getElementById('sideThemeSel');
  if (sel) sel.innerHTML = Object.keys(THEMES).map(k => `<option value="${k}">${THEMES[k].name}</option>`).join('');
  let initKey = 'forest', initMode = 'light';
  try {
    const saved = JSON.parse(localStorage.getItem('dwb_scene_state') || 'null');
    if (saved && saved.key) { sceneState = Object.assign(sceneState, saved); }
  } catch (e) {}
  // Default dark mode of aurora/cosmos feels much better on first pick? Respect saved mode or light default.
  renderThemeGallery();
  applySceneTheme(sceneState.key, { persist: false });
})();

// Hook existing themeBtn click so toggling dark/light updates scene theme tokens too
document.addEventListener('click', function (e) {
  const btn = e.target.closest('#themeBtn');
  if (btn) {
    setTimeout(function () {
      sceneState.mode = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
      applySceneTheme(sceneState.key, { mode: sceneState.mode });
    }, 0);
  }
});

// Also allow bootstrap config ui_theme to apply on first load if no localStorage preference
if (typeof bootstrap === 'function') {
  const origBootstrap = bootstrap;
  bootstrap = async function () {
    await origBootstrap();
    try {
      // If localStorage didn't have explicit key, use server config default
      
    } catch (e) {}
  };
}
let CONFIG_BOOT_THEME = null;


/* ---------- v3.3.0 Handoff cards, templates, ledger, settings pack, cooldown ---------- */
let _tplCache = null, _handoffSig = '';
async function applyTaskTemplate(tid) {
  // Load built-in task templates once from local backend
  if (!_tplCache) {
    try {
      const r = await fetch('/api/query-task-templates').then(x => x.json());
      _tplCache = (r && r.templates) || [];
    } catch (e) { _tplCache = []; }
  }
  const t = (_tplCache || []).find(x => x.id === tid);
  if (!t) { toast('模板加载失败，请重试'); return; }
  const f = t.fields || {};
  $('inQ').value = f.question || '';
  $('inCtx').value = f.context || '';
  $('inOut').value = f.output_requirement || '';
  if (f.skill) $('inSkill').value = f.skill;
  if (f.task_type && [...$('selTaskType').options].some(o => o.value === f.task_type)) $('selTaskType').value = f.task_type;
  if (f.target) $('selTarget').value = f.target;
  if (f.model) {
    $('selModel').value = f.model;
    if ($('selModel').value !== f.model) {
      const o = document.createElement('option'); o.value = f.model; o.text = f.model; $('selModel').appendChild(o); $('selModel').value = f.model;
    }
  } else {
    $('selModel').value = '';
  }
  if (f.task_kind) {
    $('inTaskKind').value = f.task_kind;
    $('taskKindVal').textContent = f.task_kind + '（豆包列表实时自动选模型）';
    $('taskKindBadge').style.display = '';
    $('modelPreview').innerHTML = '<span class="tag green">已启用按场景自动选模型（task_kind=' + esc(f.task_kind) + '），模型将随可用性与战绩账本智能挑选</span>';
  } else {
    clearTaskKind(true);
    if (typeof onModelSelChange === 'function') onModelSelChange();
  }
  toast('已套用模板「' + t.name + '」，请补充具体内容后派发');
}

function clearTaskKind(keepPreview) {
  $('inTaskKind').value = '';
  $('taskKindBadge').style.display = 'none';
  if (!keepPreview && typeof onModelSelChange === 'function') onModelSelChange();
}

async function loadHandoffCards(manual) {
  const wrap = $('handoffCardsWrap');
  if (!wrap) return;
  try {
    const r = await fetch('/api/handoff-cards').then(x => x.json());
    const cards = (r && r.cards) || [];
    const sig = JSON.stringify(cards.map(c => [c.task_id, c.brief, c.cost_text]));
    if (sig === _handoffSig && !manual) return;
    _handoffSig = sig;
    window._handoffMap = {};
    if (!cards.length) {
      wrap.innerHTML = '<div style="font-size:12.5px;color:var(--sub);padding:8px 0">最近还没有已完成且带回正文的任务。完成任务后这里会自动生成交接卡。</div>';
      return;
    }
    wrap.innerHTML = cards.map((c, i) => {
      window._handoffMap[c.task_id] = c.handoff_text;
      return `<div style="border:1px solid var(--border);border-radius:12px;padding:12px 14px;background:var(--soft)">
        <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-bottom:6px">
          <b style="font-size:13px;color:var(--text);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:75%">${esc(c.title)}</b>
          <span class="tag green" style="flex:none">${esc(c.cost_text)}</span>
        </div>
        <div style="font-size:11.5px;color:var(--sub);margin-bottom:6px">${esc(c.model)}</div>
        <div style="font-size:12.5px;line-height:1.6;color:var(--text);margin-bottom:10px">${esc(c.brief)}</div>
        <div class="row" style="gap:8px">
          <button class="btn sm primary" onclick="copyHandoffText('${c.task_id}')">复制给 WorkBuddy</button>
          <button class="btn sm" onclick="openDetail('${c.task_id}')">详情</button>
          <button class="btn sm" onclick="resumeTaskContinue('${c.task_id}', this)" title="在豆包原会话发送断点续写（不重开新会话）">原会话续写</button>
        </div>
      </div>`;
    }).join('');
  } catch (e) {}
}

async function copyHandoffText(tid) {
  const txt = (window._handoffMap || {})[tid] || '';
  if (!txt) { toast('交接内容为空'); return; }
  let ok = false;
  try { await navigator.clipboard.writeText(txt); ok = true; } catch (e) {
    try {
      const ta = document.createElement('textarea'); ta.value = txt; document.body.appendChild(ta); ta.select(); ok = document.execCommand('copy'); ta.remove();
    } catch (e2) {}
  }
  toast(ok ? '已复制交接摘要，直接粘贴到 WorkBuddy 对话即可' : '复制失败，请点「详情」手动复制');
}

async function resumeTaskContinue(tid, btn) {
  if (!confirm('将在豆包该任务的原会话里发送「断点续写」指令（不重开新会话，不重复上传附件），并在完成后自动拼接回正文。确定继续吗？')) return;
  const r = await post('/api/action', {action: 'resume_continue', task_id: tid});
  if (r.ok) {
    toast(r.message || '已开始原会话续写');
    setTimeout(() => { loadHistory(true); loadHandoffCards(true); }, 12000);
  } else toast(r.error || '续写启动失败');
}

async function loadModelLedger() {
  const box = $('modelLedgerBox');
  if (!box) return;
  const r = await fetch('/api/model-ledger').then(x => x.json()).catch(() => ({}));
  const models = Object.values((r && r.models) || {}).sort((a, b) => (b.samples || 0) - (a.samples || 0));
  if (!models.length) {
    box.innerHTML = '<div style="color:var(--sub);padding:10px 0">历史库暂未有足够样本生成战绩（模型任务跑几次后自动统计）。</div>';
    return;
  }
  box.innerHTML = `<table style="width:100%;border-collapse:collapse"><thead><tr style="text-align:left;color:var(--sub);border-bottom:1px solid var(--border)">
    <th style="padding:8px 6px">模型</th><th>样本</th><th>完成率</th><th>超时/前导/失败</th><th>平均耗时</th><th>平均消耗</th><th>自动选型建议</th></tr></thead><tbody>` +
    models.map(m => {
      const demote = (m.samples >= 3 && m.bad_rate >= 0.4);
      const rate = m.success_rate != null ? Math.round(m.success_rate * 100) + '%' : '—';
      return `<tr style="border-bottom:1px solid var(--border)">
        <td style="padding:8px 6px;font-weight:600">${esc(m.model)}</td><td>${m.samples}</td><td>${rate}</td><td>${m.bad_count} 次 (${Math.round((m.bad_rate||0)*100)}%)</td>
        <td>${m.avg_total_s != null ? m.avg_total_s + 's' : '—'}</td><td>${m.avg_cost != null ? m.avg_cost : '—'}</td>
        <td>${demote ? '<span class="tag orange">已自动降权至末位</span>' : '<span class="tag green">正常优先级</span>'}</td></tr>`;
    }).join('') + '</tbody></table>';
}

function fillConservativeForm(cfg) {
  if (!cfg) return;
  if ($('cfgConsMode')) $('cfgConsMode').checked = !!cfg.conservative_mode;
  if ($('cfgConsPerHour')) $('cfgConsPerHour').value = cfg.cons_max_per_hour || 20;
  if ($('cfgConsParallel')) $('cfgConsParallel').value = cfg.cons_max_parallel || 2;
  if ($('cfgConsInterval')) $('cfgConsInterval').value = cfg.cons_min_interval_s != null ? cfg.cons_min_interval_s : 20;
  if ($('cfgStallMin')) $('cfgStallMin').value = cfg.stall_minutes || 4;
  if ($('cfgAutoResume')) $('cfgAutoResume').checked = !!cfg.auto_resume_on_stall;
  updateCooldownUI();
}

async function saveConservativeSettings(fromToggle) {
  const body = {
    conservative_mode: !!$('cfgConsMode').checked,
    cons_max_per_hour: parseInt($('cfgConsPerHour').value || '20', 10),
    cons_max_parallel: parseInt($('cfgConsParallel').value || '2', 10),
    cons_min_interval_s: parseInt($('cfgConsInterval').value || '20', 10),
    stall_minutes: parseInt($('cfgStallMin').value || '4', 10),
    auto_resume_on_stall: !!$('cfgAutoResume').checked,
  };
  const r = await post('/api/configure', body);
  if (r.ok) toast(fromToggle ? (body.conservative_mode ? '已开启保守模式保护' : '已关闭保守模式') : '安全设置已保存');
  else toast(r.error || '保存失败');
}

async function updateCooldownUI() {
  const box = $('cooldownInfoBox');
  const cb = $('cooldownBanner');
  try {
    const c = await fetch('/api/cooldown').then(x => x.json());
    if (cb) {
      if (c.cooldown_active) {
        const mins = Math.ceil((c.cooldown_remaining_s || 0) / 60);
        cb.style.display = 'block';
        cb.innerHTML = `<b>风控保护冷却中</b>（剩余约 ${mins} 分钟）：${esc(c.cooldown_reason || '触发安全保护')}。<a href="javascript:clearCooldownNow()" style="color:#fff;text-decoration:underline;margin-left:8px">我已手动完成验证，立即解除</a>`;
      } else cb.style.display = 'none';
    }
    if (box) {
      if (c.cooldown_active) {
        box.innerHTML = `<div class="notice warn" style="margin:0">当前处于保护冷却期（剩余 ${Math.ceil((c.cooldown_remaining_s||0)/60)} 分钟）：${esc(c.cooldown_reason)} <button class="btn sm" style="margin-left:8px" onclick="clearCooldownNow()">解除冷却</button></div>`;
      } else {
        box.innerHTML = '当前未处于风控冷却状态。一旦派发或续写时检测到人机滑块验证，会自动冻结 30 分钟保护账号，并在页面顶部亮红灯提醒。';
      }
    }
  } catch (e) {}
}

async function clearCooldownNow() {
  const r = await post('/api/action', {action: 'clear_cooldown'});
  if (r.ok) { toast('已解除冷却保护'); updateCooldownUI(); }
}

async function exportSettingsPack() {
  const r = await post('/api/action', {action: 'export_settings'});
  if (!r.ok) { toast(r.error || '导出失败'); return; }
  // Trigger browser download to user's chosen download folder
  const a = document.createElement('a');
  a.href = '/api/download?path=' + encodeURIComponent(r.file_path);
  a.download = '';
  document.body.appendChild(a); a.click(); a.remove();
  $('settingsPackMsg').innerHTML = `<div class="notice info" style="margin:0">迁移包已生成并开始下载！文件同时保存在：<code style="font-size:11px">${esc(r.file_path)}</code></div>`;
  toast('配置迁移包已导出，可在下载列表找到它');
}

function onImportPackFile(input) {
  const file = input.files && input.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = async function () {
    try {
      const pack = JSON.parse(String(reader.result || '{}'));
      const r = await post('/api/action', {action: 'import_settings', pack});
      if (r.ok) {
        $('settingsPackMsg').innerHTML = `<div class="notice info" style="margin:0">${esc(r.message)}</div>`;
        toast('配置迁移包导入成功！');
        if (typeof bootstrap === 'function') bootstrap();
        if (r.config) fillConservativeForm(r.config);
      } else {
        toast(r.error || '导入失败');
      }
    } catch (e) {
      toast('文件不是有效的迁移包 JSON');
    }
    input.value = '';
  };
  reader.readAsText(file, 'utf-8');
}

// Wire periodic refreshers (non-blocking, no flicker)
setInterval(() => { updateCooldownUI(); }, 20000);
setInterval(() => {
  const active = document.querySelector('.page.active');
  if (active && active.id === 'page-history') loadHandoffCards(false);
}, 15000);

// Initialize handoff cards & model ledger & conservative form on startup
setTimeout(() => { loadHandoffCards(false); updateCooldownUI(); }, 2500);
setInterval(() => { const p = document.querySelector('.page.active'); if (p && p.id === 'page-models' && !$('modelLedgerBox').dataset.loaded) { $('modelLedgerBox').dataset.loaded = '1'; loadModelLedger(); } }, 2000);

/* ---------- v3.3.1 Value Board & About helpers ---------- */
let _vbSig = '';
function ensureValueBoard() {
  if ($('valueBoardCard')) return;
  const kpis = document.querySelector('.kpis');
  if (!kpis || !kpis.parentNode) return;
  const card = document.createElement('div');
  card.id = 'valueBoardCard';
  card.className = 'card vb-card';
  card.style.marginBottom = '18px';
  card.innerHTML = `<div class="row" style="justify-content:space-between;margin-bottom:10px;align-items:center">
      <div><b style="font-size:13.5px;color:var(--text)">协同价值看板</b> <span style="font-size:11.5px;color:var(--sub)">纯本地统计 · 不花任何额外积分</span></div>
      <a href="https://github.com/EricKalman/doubao-work-bridge" target="_blank" rel="noopener" class="vb-gh-link" title="本软件完全免费开源，欢迎 Star 支持">免费开源 · GitHub ★</a>
    </div><div id="valueBoardBody" style="font-size:12.5px;color:var(--sub)">正在统计本地协同数据…</div>`;
  kpis.insertAdjacentElement('afterend', card);
}

async function loadValueBoard() {
  ensureValueBoard();
  const body = $('valueBoardBody');
  if (!body) return;
  try {
    const r = await fetch('/api/value-board').then(x => x.json());
    if (!r || !r.ok) return;
    const sig = JSON.stringify(r);
    if (sig === _vbSig) return;
    _vbSig = sig;
    const rateTxt = r.week_rate != null ? r.week_rate + '%' : '—';
    const lowPct = r.low_cost_pct != null ? r.low_cost_pct : 0;
    const costTxt = r.doubao_cost_total != null ? r.doubao_cost_total + ' 积分' : '—';
    body.innerHTML = `<div class="vb-grid">
      <div class="vb-item"><div class="vb-num">${r.week_tasks}<small>单</small></div><div class="vb-label">近 7 天派发任务 · 完成率 ${rateTxt}</div></div>
      <div class="vb-item"><div class="vb-num">${r.low_cost_pct != null ? r.low_cost_pct + '%' : '—'}</div><div class="vb-label">近 7 天免费/低倍率模型占比</div></div>
      <div class="vb-item"><div class="vb-num">${r.local_files_count}<small>个</small></div><div class="vb-label">本机已落盘产物文件数</div></div>
      <div class="vb-item"><div class="vb-num" style="font-size:20px">${costTxt}</div><div class="vb-label">累计消耗豆包侧积分（非 WorkBuddy）</div></div>
    </div>
    <div style="margin-top:10px"><div style="display:flex;justify-content:space-between;font-size:11px;color:var(--sub);margin-bottom:4px"><span>体力活外包比例（免费/Flash/Turbo 档）</span><span>${lowPct}%</span></div>
    <div style="height:6px;border-radius:99px;background:var(--soft);overflow:hidden"><div style="height:100%;width:${lowPct}%;border-radius:99px;background:var(--primary-grad, var(--accent));transition:width .5s cubic-bezier(.22,1,.36,1)"></div></div></div>`;
  } catch (e) {}
}

function copyBridgeRepoUrl() {
  const u = 'https://github.com/EricKalman/doubao-work-bridge';
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(() => toast('开源仓库链接已复制'), () => toast(u));
  else toast('仓库地址：' + u);
}

setTimeout(() => { ensureValueBoard(); loadValueBoard(); }, 1600);
setInterval(() => {
  const p = document.querySelector('.page.active');
  if (p && p.id === 'page-work') loadValueBoard();
}, 20000);

bootstrap();
</script>
</body>
</html>
'''
