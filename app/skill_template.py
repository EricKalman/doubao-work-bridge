# -*- coding: utf-8 -*-
# Generates a clean, emoji-free, context-lean SKILL.md tailored to local user config.


def build_skill_md(cfg, exe_path=""):
    import os
    exe_path = exe_path or os.path.join(
        os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"),
        "Programs", "DoubaoWorkBridge", "DoubaoWorkBridge.exe",
    )
    proj = (cfg.get("project_name") or "").strip()
    out_dir = cfg.get("deliverables_dir") or ""

    if proj:
        target_line = f'默认项目为豆包「{proj}」（target="main" 发往该项目主对话，target="project" 在项目下开独立并行子会话；可在软件设置里更换项目，或用 action="list_projects" 查看账号下所有项目）。'
    else:
        target_line = '尚未绑定特定豆包项目：默认发往普通主对话/新对话。可在软件「设置与额度」里从账号项目列表选择绑定，或用 action="list_projects" 读取项目列表。'

    return f'''---
name: doubao-work-bridge
description: 当用户明确要求交给豆包/豆包工作协同处理，或模型自主判断借助豆包并行与外部模型有助于质量、速度或省积分时使用。典型场景：复杂问题交叉验证、多子任务并行处理、调研与长文/代码初稿、单页 HTML 网页制作、本地 PDF/图片/文档原件分析，以及生图、生视频、做PPT等媒体生成（交给豆包可节省 WorkBuddy 高额积分）。
---

# 豆包工作协同桥（Skill 模式 · 本地 EXE 调用）

通过本地独立程序 `DoubaoWorkBridge.exe` 把任务派给豆包并行处理，再取回产物。与电脑客户端同一豆包账号（专用持久浏览器配置保存 Cookie，正常无需反复登录），后台静默执行、不弹窗抢焦点，交付物默认纯净无水印、无联合署名。

{target_line}

## 何时使用（自主判断 + 用户要求）

- 用户明确要求交给豆包、让豆包协同/核对/读附件/画 HTML 网页/生图/做视频/做 PPT，或指定豆包某模型时：直接使用。
- 模型自主判断可明显提升性价比或速度时（简要告知用户即可）：多子任务并行、第二模型交叉验证复杂推理、长文/报告/单页 HTML 初稿、需要直接读取本地 PDF/图片原件（WorkBuddy 读图贵或解析重）、生图/生视频/PPT 等高积分媒体任务。

## 调用方式与参数契约（严格照此格式写 JSON）

### 方式 A：MCP 工具（若当前会话已挂载 `doubao-work-bridge` 连接器）
直接调用 `doubao_dispatch`、`doubao_wait`、`doubao_list_models`、`doubao_credits`、`doubao_history`、`doubao_bridge_status`、`doubao_control`。MCP 工具参数直接传字段对象（不要额外传 `action` 字段）。

### 方式 B：命令行 CLI（纯 Skill 模式默认方式；不占 MCP 工具常驻上下文）
1. 用 Write 写 JSON 参数文件到 `<工作区>/.workbuddy/dwb_<时间戳>.json`。
2. **CLI JSON 标准格式是 `{{"action": "动作", "args": {{业务参数}}}}` 嵌套结构**（也兼容顶层平铺业务字段，但请统一用标准 `args` 嵌套，不要用 MCP 的无 action 格式直接写进文件）。真实示例：

   派发示例（`dwb_dispatch.json`）：
   ```json
   {{"action": "dispatch", "args": {{"question": "对比A/B两种方案优劣", "context": "自包含背景摘要...", "output_requirement": "输出对比表格与明确结论", "model": "DeepSeek V4.1 Flash", "files": [], "target": "main", "wait": true, "wait_seconds": 150}}}}
   ```

   继续等待示例（`dwb_wait.json`；单次预算封顶 240 秒）：
   ```json
   {{"action": "wait", "args": {{"task_ids": ["任务ID1", "任务ID2"], "wait_seconds": 120}}}}
   ```
   若忘了任务 ID 或上下文被压缩，改用 `{{"action": "wait", "args": {{"wait_latest": true, "wait_seconds": 120}}}}` 自动取回最近一批任务。

   局部读取（只看指定小节或区间，不把全文灌进上下文）：
   `{{"action": "get_task", "args": {{"task_id": "ID", "section": "风险"}}}}`（或传 `start_char` + `max_chars` / `start_line` + `line_count` 翻页；默认秒读本地库，需去豆包实时重拉才传 `force_refresh: true`）。

   本地零模型合并（不花任何模型积分与 token）：
   拼总报告：`{{"action": "merge", "args": {{"task_ids": ["ID1", "ID2"], "mode": "markdown", "title": "汇总报告"}}}}`；
   JSON 合 CSV 表：`{{"action": "merge", "args": {{"latest_n": 3, "mode": "json_csv"}}}}`（返回文件路径与两行预览，直接程序处理）。

   原会话续写（长报告被截断/断尾时优先用它，不要重开新会话重复扣费）：
   `{{"action": "resume_continue", "args": {{"task_id": "原任务ID", "wait_seconds": 180}}}}`（回到原豆包会话发送断点续写指令，把新增正文自动拼接合并回原任务并更新本地 `回复全文.md`）。

   其他动作：`"credits"`（`args: {{}}`）、`"list_models"`（`args: {{"refresh": false}}`）、`"history"`（`args: {{"today_only": true}}`）、`"list_skills"`（`args: {{"refresh": true}}`）、`"control"`（`args: {{"action": "list_stale_sessions", "days": 30}}`）。
3. Bash 执行（不要加 cd）：
   `"{exe_path}" --cli-file "<参数文件绝对路径>"`
   - **退出码语义**：`rc=0` 表示顶层 `ok: true`；**`rc=1` 表示 `ok: false`（失败）**。stdout 始终输出结构化 JSON，失败时必带 `error` 字符串。
   - **失败处理铁律**：若 `ok: false`（或 `task_ids` 为空），**严禁调用 `wait`**，直接阅读 `error` 字段判断原因并修正（桥内失败时已自动停止等待并返回 `next_step` 提示）。
4. **Bash `timeout` 参数必须留足余量（极重要）**：CLI 冷启动连接浏览器 + 建会话串行间隔 + 完成稳定判定有约 15~40 秒固定开销。
   - 外层 Bash `timeout` 毫秒数必须设为 **`(wait_seconds + 90) * 1000`**（例如 `wait_seconds: 240` 时 Bash `timeout` 设为 `330000`）。若外层超时提前杀掉桥进程，任务会在豆包变成孤儿任务。
5. 解析 stdout JSON 结果。临时参数文件用后删除，不要留在用户工作区根目录。

## 派发必须自动补全的四个核心字段与提示词撰写规范（P10）

每次 `dispatch` 都必须填全以下四项，**由你把用户口语加工成高质量自包含任务书**：

- `question`：清晰、具体、无歧义的任务目标与动作指令（避免一句话敷衍；写清要做什么、不做什么）。
- `context`：从当前对话提炼的自包含背景摘要——相关已知条件、数据、前文关键结论、约束与禁忌。**不要假设豆包能看到主对话历史，也不要粘贴无关闲聊**。关键数据直接写进来（但本地 PDF/图片原件不要大段硬塞文字，优先放 `files` 让豆包直接读原件）。
- `output_requirement`：明确的交付格式、结构骨架、篇幅与验收标准（如「先给一句话结论，再给 3 列对比表，最后列 3 条风险；中文 800 字以内」或「交付完整单文件 HTML」）。
- `files`：本地文件**真实绝对路径**数组（支持 PDF、图片、Word/Excel/PPT、txt/md、HTML 原件自动上传给豆包解析，已在 v2.2.2+ 修复新版 Chromium 上传接口）。**有原件附件务必放 `files`**（不要只用文字转述）；没有传 `[]`。

   高质量填写范例（对比类）：
   `question` 写「请从成本、交付周期、可维护性三个维度独立对比方案 A 与方案 B，给出带条件的选型建议」，
   `context` 写「项目为内部工具，团队 3 人，预算上限 5 万/年，已有方案 A（自研）与方案 B（采购 SaaS）的核心参数如下：……」，
   `output_requirement` 写「一张 3 列对比表 + 不超过 250 字的最终推荐结论 + 2 个需要用户确认的前提」。
   （桥接器已自动为所有 prompt 追加「一次性给出完整最终交付、不中途反问等待确认、不只输出大纲」指令。）

参数补充：
- `target`：单任务默认 `main`（不新增多余项目子会话）；多任务并行或长背景隔离用 `target: "project"`（自动在「工作·云电脑」环境建独立会话并行，不占本机）。
- 桥接器已内置**跨进程串行建会话锁**（建会话+填问题+发送串行排队，发完立即并行处理）与拟人节奏，并发多任务不会再抢路由或卡在 `local_` 草稿地址。
- `output_dir`（保存目录）：**默认留空不要传**，所有产物自动保存到软件「默认产出保存目录」（当前本机为 `{out_dir}`）。只有用户明确要求另存别处时才传。

## 结果语义与状态解读（严禁误判）

- 派发返回 `ok: true` 且 `task_ids` 非空 = 任务已提交豆包受理；`ok: false` = 未发送成功（看 `error`）。
- `wait` / `dispatch(wait=true)` 返回的 `results`（或 `tasks`）数组里每一项：
  - `ok` 与 `completed` 和 `settled`：`true` 才代表**已完成并拉回结果**；
  - `submitted_ok: true`：表示**已提交豆包受理**（即便还在跑也是 true）；
  - `status: "timeout_running"`：**表示本轮等待窗口内豆包还在生成中，不是失败！** 此时 `ok` 为 `false`，请稍后继续用相同 `task_ids` 调 `wait` 拉取（软件后台也会持续自动监控取回并更新到软件历史记录），**严禁重复派发同一问题**。
- `status: "suspicious_short_reply"`：表示抓到的只是几十字的模型开场白/计划句（正文还在深度思考中），**绝不是最终答案**！`settled` 为 false，请继续用相同 `task_ids` 调 `wait` 拉取，桥会自动延长等待直到完整正文稳定，不会把前导句标记成 `completed`。
- 若历史里发现某条任务卡在 `local_` 或显示「豆包明明答完了这里没拉到」，在软件详情点「重新拉取结果」（或调用 `get_task`）会自动按问题文本在豆包侧边栏找回正式会话并拉回结果。

## 模型选型三原则（能力匹配 × 性价比 × 快到期积分抓紧用）

1. **能力匹配第一（不动主模型判断力）**：按任务突出能力选模型，先保证质量。
2. **性价比与倍率**：同等胜任时优先低倍率（见下方速查，实时列表与倍率用 `list_models` 获取）。
3. **积分有效期激励（快到期抓紧用）**：留意 `list_models` / 界面额度包返回的 `credit_expiry_hint`（若账号有 ≤7 天内到期的赠送/签到积分包，会提示剩余预估量与到期天数）。当存在快到期积分且任务本身有质量需求时，**优先用这批快过期积分支持更高能力/更高倍率模型**（如长文献精读、深度推理或视觉创作）尽快把积分用掉，避免到期作废，并向用户简短说明理由。

常用模型速查（倍率随账号与版本实时变动，以 `list_models(refresh=true)` 实时拉取为准）：
- **全能主力 `Kimi K3.2 Flash`（0.08x）**：日常复杂分析、方案交叉评审、文档归纳、图文理解首选（综合接近 K3.1 Pro 但快约 4 倍、便宜 12 倍）。
- **同价互备 `GLM 5.3 Flash`（0.08x）**：图表/截图识别、多模态读图，与 K3.2 Flash 互备。
- **粗活/检索/脚本 `DeepSeek V4.1 Flash`（0.01x，常免费）**：检索摘录、数理验算、代码脚本、大批量核对；数理强但**幻觉控制偏弱（43.89）**，关键事实与最终评审结论必须交叉核对，勿单独拍板。
- **中文初稿/润色 `豆包 2.2 Turbo`（0.05x）** / `Qwen 3.8 Flash`（0.05x）：中文写作、答疑润色、翻译改写。
- **硬核数理攻坚 `Qwen 4 Max`（0.47x）**：SuperCLUE 数理最高，真正硬数理与复杂方案攻坚用；精确格式指令需在 `output_requirement` 中写死（其指令遵循分偏低）。
- **多模态/前端视觉备选 `MiniMax M4`（0.38x，少用）**：仅前端审美/视觉创意备选，非主力。
- **特定长文专用 `Kimi K3.1 Pro`（0.95x，慢且贵）**：仅超长难文献/PDF 精读或特定长程规划用（速度仅 33–37 tok/s，日常已被 0.08x K3.2 Flash 覆盖；本桥已加「禁前导句」与思考中防截断保护）；高速版 1.44x 非紧急勿用。
- **不推荐 `DeepSeek V4 Pro`（0.46x）**：8 月旧款，能力已被 0.01x V4.1 Flash 和 0.08x K3.2 Flash 双双超越，**不要推荐或选用它**。
- `GLM 5.4`（0.80x）、`GLM 5.3`（0.80x）、`Qwen 3.8 Max`（0.74x）属高价或旧代低性价比款，非必要不选；`MiMo V2.6 Pro`（0.07x）只作低成本多视角交叉参考。
- 不用标注「即将下线」的模型（`Kimi K3`、`豆包 2.1 Pro`）；菜单里的「自动」模型调度不可控，重要任务不用「自动」，改用明确模型或下方 `task_kind` 自动选型。

### 按任务类型自动选模型（推荐，免去背模型名）
- 方式一：直接传 `task_kind`（如 `"task_kind": "review"`），或在 `model` 里写别名 `"model": "auto:review"`。桥会实时读取可用模型列表，自动过滤「即将下线」与旧代 V4 Pro，返回 `auto_picked_model`、`pick_reason`、`auto_candidates` 供核对。
- 支持值：
  - `retrieval`（检索摘录核对）→ V4.1 Flash 优先；`script`（脚本/验算）→ V4.1 Flash 优先；
  - `draft`（中文初稿润色）→ 豆包 2.2 Turbo 优先；`review`（方案交叉评审）→ **Kimi K3.2 Flash** 优先；
  - `math_hard`（硬核数理）→ Qwen 4 Max 优先；`vision`（读图截图）→ K3.2 Flash / GLM 5.3 Flash；
  - `doc_read`（多文档归纳）→ K3.2 Flash；`deep_plan`（深度规划）→ Qwen 4 Max / K3.1 Pro（长文必要时）→ K3.2 Flash。

## 豆包技能与插件库的正确调用（尤其生成 HTML 网页，P17）

- **生成 HTML 网页 / 单页前端**：优先直接传 **`task_type: "html"`**（或 `skill: "HTML"`）。桥会自动在豆包对应对话输入框**挂载豆包内置「HTML」单页网页开发技能**后发送，并在产出目录自动下载 `.html` 文件或从代码块提取 **`output.html`**（返回字段里有 `html_file` 本地路径）。
  - **省积分做法**：拿到 `html_file` 后用一句本地脚本（`shutil.copyfile(html_file, 目标路径)`）复制到用户工作区，**不要把几千行 HTML 源码读进上下文再 Write 一遍**。
- **其他内置技能速查（传 `skill: "名称"`）**：`PPT 生成` / `PPT`（做 PPT）、`图片生成`（生图，也可 `task_type: "image"`）、`视频生成`（生视频，`task_type: "video"`）、`帮我写作`、`AI 表格`、`长文档写作`（长文/报告/书籍初稿）、`Word`、`PDF`、`可视化`（图表）、`画板`、`云文档`、`多维表格`。
- 想查账号下全部可用技能与已安装插件（如 `即梦`、`地图` 等），调 `control` 的 `action="list_skills"`（或 CLI `{{"action":"list_skills","args":{{"refresh":true}}}}`）。
- 插件挂载：优先挂插件标签；不支持直接挂标签时自动在任务前附加显式调用指令并如实说明，不会谎称已挂载。需授权的第三方插件（飞书/企微等）提示用户在豆包授权一次。

## 最省 WorkBuddy 积分的操作规范

1. 一次批量打包 + 桥内等完：`tasks` 数组 + `wait: true` + `wait_seconds: 150`，主模型只调用一次，不在桥外频繁轮询。
2. 文件交接（`verbose` 默认 `false`）：只接收短预览与路径；桥自动落盘 `回复全文.md`、`结果摘要.md`、自动提取的 `output.json` 和 `output.html`。合并数据用本地 Python 脚本读写文件，不把几千字原文灌进上下文。
3. 少输出中间过程播报，完成后一次性简洁汇报；长会话建议用户用官方 `/summarize` 或开新会话（可配合 WorkBuddy 设置中的「经济模式」与默认上下文窗口档位）。

## 会话整理与产物安全（严禁 AI 自行删除）

- 所有产物自动下载保存在本机默认产出目录；**云端会话被归档或删除不影响本机任何文件与软件历史记录**。
- **AI 严禁自行删除豆包会话**。用户嫌会话多时，只能调用 `list_stale_sessions`（可传 `days` 默认 30）列出本桥超期候选（自动排除主对话和用户手聊会话），引导用户到软件「历史记录 → 云端会话整理」自行勾选并在弹窗中确认删除（删除前桥强制本地备份校验）。用户明确要求归档时可用 `archive_sessions` 执行原生归档（可恢复）。

## 异常处理

- 返回 `needs_login: true`：调 `control` `action="login"` 打开窗口请用户扫码一次（之后持久免登）。
- 返回人机校验/安全验证提示（`needs_human_verify` 或类似）：停止连续重发，桥会自动触发 30 分钟保护冷却；引导用户手动完成滑块验证并在软件设置页解除冷却后再试。
- 返回 `cooldown_active: true` 或 `conservative_limit: true`（`ok: false`）：说明被账号安全护栏拦截，**严禁立刻重试或换参数绕过**，如实告知用户原因并建议等待冷却或在软件设置调整。
- 指定模型未选中：查看返回 `model_used` 与 `model_set_note`，如实说明实际使用模型。
'''
