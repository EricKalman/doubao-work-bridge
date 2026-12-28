<p align="center">
  <img src="assets/logo.png" alt="Doubao Work Bridge Logo" width="112" />
</p>

<h1 align="center">豆包工作协同桥 · Doubao Work Bridge</h1>

<p align="center">
  <b>让 WorkBuddy 主模型当「大脑」，把外包子任务并行交给豆包处理，再把产物与积分数据安全带回本机</b><br/>
  后台静默 · 持久免登 · 技能与模型联动 · 省积分而不削弱主模型智力
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2d9c6c.svg?style=for-the-badge" alt="License MIT" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-1f6feb.svg?style=for-the-badge" alt="Platform Windows" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20(Build)-d97706.svg?style=for-the-badge" alt="Python" />
  <img src="https://img.shields.io/badge/Version-3.3.0-0d9488.svg?style=for-the-badge" alt="Version 3.3.0" />
</p>

<p align="center">
  <a href="https://github.com/EricKalman/doubao-work-bridge/releases">下载安装包</a> ·
  <a href="docs/部署指南.md">新手部署指南</a> ·
  <a href="docs/功能与省积分说明.md">功能与省积分详解</a> ·
  <a href="CONTRIBUTING.md">参与贡献</a> ·
  <a href="SECURITY.md">安全报告</a> ·
  <a href="PRIVACY.md">隐私与风险</a> ·
  <a href="THIRD_PARTY_NOTICES.md">第三方署名</a>
</p>

---

## 这是什么？
## 这是什么？

在 WorkBuddy 里处理复杂任务时，直接开子 Agent 或反复长推理会消耗较多积分；而生图、生视频、PPT 初稿、资料粗读、批量核对等体力活，交给豆包并行处理往往性价比更高。

**豆包工作协同桥（Doubao Work Bridge）** 是一个完全在本地运行的双 Agent 协同工具：

- **主模型只做大脑**：WorkBuddy 模型自主判断（或按你的要求）提炼「任务目标、背景上下文、输出要求、附件路径」四要素，一次打包派发，并负责最终的科学核验、逻辑判断与代码整合。
- **豆包并行干活**：通过专用持久 Edge 浏览器（CDP 后台标签，不弹窗、不抢焦点、与你日常浏览器隔离）把任务发往豆包主对话或项目内的云电脑并行子会话，自动选择模型、挂载技能/插件、上传本地附件原件。
- **产物回流本机**：自动监控直到回复稳定完成，把正文、图片、视频、HTML、JSON 自动下载到你指定的本地产出目录，写入 SQLite 历史库并提供现代图形界面。

```text
你提需求
  ↓
WorkBuddy 主模型（大脑：拆解、选型、核验）
  │  自动填 question / context / output_requirement / files
  │  可选 model 或 task_kind（自动选模型）、skill / plugin
  ▼
薄 MCP 壳 / CLI ──► 本地常驻守护进程（127.0.0.1，令牌鉴权）
  │                    │  跨进程串行建会话锁（杜绝路由串号）+ 并行等回复
  │                    ▼
  │              专用持久 Edge（后台 CDP，免反复扫码）
  │                    ├─► 豆包子会话 A（评审 / K3.2 Flash）
  │                    ├─► 豆包子会话 B（检索 / DeepSeek V4.1 Flash）
  │                    └─► 豆包子会话 C（生图 / 生视频 / HTML / 读 PDF）
  ▼
本地文件回流（回复全文.md / output.json / output.html / 图片视频）
  ↓
WorkBuddy 按需局部读取或本地脚本合并（不重复烧输出积分）
```

---

## 核心特性

- **省积分且不牺牲主模型智力**
  - 薄 MCP 工具描述精简；支持**纯 Skill 最省模式**（0 MCP 工具定义常驻开销）。
  - 一次批量派发 + 桥内等完（单次预算封顶 240 秒），避免主模型频繁醒来轮询。
  - **局部读取**（按小节/行/字数区间精准取片段）与**本地零模型合并**（拼 Markdown 总报告、JSON 合 CSV），主模型不必复述几千字全文。
- **Agent 级任务编排**
  - 自动填写四要素并校验完整度；支持 `target: "project"` 在项目内开独立并行子会话。
  - **自动选模型 `task_kind`**：内置 `retrieval / script / draft / review / math_hard / vision / doc_read / deep_plan` 场景候选顺序，结合本机**模型战绩账本**（真实超时率、前导句率）动态降权不稳模型。
  - **豆包技能与插件联动**：指定 `skill`（如 `HTML`、`PPT`、`长文档写作`、`图片生成`）或 `plugin`，在发送前自动在豆包对应对话输入框挂载技能标签（chip）；`task_type: "html"` 还会自动回收本地 `output.html`。
- **稳定性与防误判（实战打磨）**
  - 跨进程串行建会话锁：先拿到 `/chat/<纯数字>` 正式地址再并发等回复，拒绝 `local_` 草稿地址入库，防漏拉、防串台。
  - **前导句防截停**：深度思考模型（如 Kimi Pro 系）先输出几十字计划开场白时绝不误判完成；分离追踪思考链增长与停止按钮，前导句返回 `suspicious_short_reply` 可继续 `wait`。
  - **`resume_continue` 原会话续写**：长文截断/卡死时回到原会话续写并自动拼接去重，不重开新会话重复扣费；附防卡死看护（只提醒不乱花钱，自动续写可选关闭）。
  - **新版 Chromium 附件上传**：绕开已移除的 `DOM.setInterceptFileChooserDialog`，直接对隐藏 `<input type="file">` 注入，或使用原型 click 钩子 + `objectId` 注入（云电脑模式同样支持）。
- **云端会话整理与数据安全**
  - 扫描本桥登记的「超过 N 天未使用」会话（自动排除主对话与手动聊天的会话）。
  - **归档**可逆恢复；**删除**必须由用户在软件弹窗手动确认（后端强制 `confirm_user=True`），删除前强制本地产物落盘校验；云端删除后**本地文件和历史库 100% 保留**。
- **保护账号安全**：可选**保守模式**（每小时限额、并发上限、最小建会话间隔）；一旦遇到人机滑块验证自动触发 **30 分钟冷却保护** 并亮红灯提醒，绝不硬冲风控。
- **跨电脑易部署**：一键脚本支持**覆盖升级**（保留全部配置/登录/历史）、**纯净重装**（改名备份旧配置与 Cookie 后重置）、**彻底重置**三种方式；兼容 OneDrive 桌面重定向、高分屏 DPI、动态 CDP 端口与多进程复用。
- **好看的仪表盘**：顶部一体化导航、6 套主题场景（青葱森屿 / 夜樱吹雪 / 星海极光 / 落日熔金 / 月白墨韵 / 星穹漫游，含背景剪影与粒子物理动效，断网可用）、深浅色切换，均内联实现不依赖外网字体或素材。

---

## 快速开始

### 方式 A：直接运行打包好的软件（不需要安装 Python）

1. 前往本仓库的 [**Releases 页面**](https://github.com/EricKalman/doubao-work-bridge/releases) 下载 `doubao-work-bridge-vX.Y.Z-windows-setup.zip`（如有提供预编译附件）；或者克隆本仓库后按下方「从源码构建」一键生成同样的安装包。
2. **完整解压 ZIP** 到任意普通文件夹（不要直接在压缩包预览里双击运行）。
3. 双击 **`一键部署到WorkBuddy.bat`**（默认覆盖升级）；如果想尽量节省 MCP 工具定义上下文，双击 **`纯Skill最省模式-部署.bat`**。
4. 弹出「部署完成」提示后，**彻底退出并重启一次 WorkBuddy**（包括右下角托盘图标），使 MCP 连接器加载本工具。
5. 双击桌面新生成的 **「豆包工作协同桥」** 图标打开仪表盘：
   - 在「设置与额度」点击 **打开登录窗口**，扫码登录一次你自己的豆包账号（之后会长期持久免登）；
   - 可选：点击 **「读取我的项目」** 绑定你自己的豆包项目（不绑定则默认发往普通主对话），设置你的**默认产出保存目录**。

> **Windows SmartScreen 提示**：开源代码未购买商业代码签名证书，若出现蓝色提示，点击「更多信息 → 仍要运行」即可。你也可以选择下方「从源码构建」在本机亲自编译。

### 方式 B：从源码构建（推荐开发者）

要求：**Windows 10/11**、系统自带 **Microsoft Edge**（或 Chrome）、**Python 3.10+**（构建机需联网安装 PyInstaller 和 `websocket-client`）。

```bash
git clone https://github.com/EricKalman/doubao-work-bridge.git
cd doubao-work-bridge

# 双击 build.bat，或命令行执行：
python build.py
```

`build.py` 会自动创建隔离的 `.venv`、安装构建依赖、把 `assets/icon_parts/*.b64` **字节级还原为 `icon.ico`**、运行 PyInstaller 打包，并在 `dist/` 下产出：

- `DoubaoWorkBridge.exe`（单文件可执行程序，内嵌图标）
- `doubao-work-bridge-v<版本号>-windows-setup.zip`（可直接发给别人使用的干净安装包 + 对应 `.sha256.txt` 校验文件）

然后在 `dist/` 下解压这个 zip，按「方式 A」双击部署脚本即可。

---

## 接入 WorkBuddy 的原理（一键部署做了什么）

`--deploy`（双击一键脚本或软件内「一键部署 / 模式切换」按钮）会在你当前电脑上自动完成：

1. 将 EXE 固定安装到 `%LOCALAPPDATA%\Programs\DoubaoWorkBridge\DoubaoWorkBridge.exe`（旧文件归档到 `_old_versions`，保留最近 2 份）并复制 `icon.ico`、创建桌面唯一中文快捷方式。
2. 在你的 `~/.workbuddy/skills/doubao-work-bridge/SKILL.md` 按你当前配置生成最新使用规范（每次部署都刷新为最新模板）。
3. **Skill + MCP 模式**：合并 `mcp.json`（先备份为 `.bak-dwb`，保留你已有的其他连接器），写入 `type: "stdio"` 条目；并在 `mcp-approvals.json` 按 WorkBuddy 本地信任哈希规则预写信任记录（免手动审批弹窗）。
4. **纯 Skill 模式**：从 `mcp.json` 移除本桥 MCP 条目，只保留 Skill（模型通过 Bash 调用 EXE `--cli-file`），实现 0 工具定义上下文常驻。

### 三种部署 / 安装模式对比

| 模式 | 应用配置与豆包登录态 | 本地历史库 `history.db` | 已下载产出文件 | 命令行参数 / 脚本 |
|---|---|---|---|---|
| ① 覆盖升级（默认） | 保留 | 保留 | 保留 | `--deploy` / `一键部署到WorkBuddy.bat` |
| ② 纯净重装 | 改名备份为 `.bak-时间戳` 后重置（需重新扫码） | 保留 | 保留 | `--deploy --clean` / `一键部署-纯净重装.bat` |
| ③ 彻底重置 | 同②重置并备份 | 改名备份重建空库 | 依然保留不动 | `--deploy --fresh` |

> **安全红线**：所有「重装」都只做**改名重命名备份**而非物理删除配置/数据库；已下载的图片、文档等产出文件在任何模式下都绝不删除。卸载入口只移除 WorkBuddy 的入口配置，不删你的数据。

---

## 使用方式与工具参考

### 1. MCP 工具（连接器挂载后）

连接器名称：`doubao-work-bridge`。共 10 个精简工具：

| 工具 | 用途 | 关键参数 |
|---|---|---|
| `doubao_dispatch` | 派发单个或批量任务（支持桥内等完） | `question` / `tasks`、`context`、`output_requirement`、`model`、`task_kind`、`files`、`task_type`、`skill`、`target`、`wait`、`wait_seconds` |
| `doubao_wait` | 监控取回任务（忘了 ID 可自动找回） | `task_ids` 或 `wait_latest: true`、`wait_seconds`（封顶 240） |
| `doubao_get_task` | 读取任务详情，支持局部切片省上下文 | `task_id`、`section`、`start_line`/`line_count`、`start_char`/`max_chars`、`force_refresh` |
| `doubao_merge` | 纯本地零模型合并产出 | `task_ids` 或 `latest_n`、`mode`（`markdown` / `json_csv`）、`title` |
| `doubao_list_models` | 拉取实时模型、倍率与能力/成本备注 | `refresh`（建议重要任务前 `true` 强刷） |
| `doubao_credits` | 查询豆包剩余额度与消耗明细 | 无 |
| `doubao_bridge_status` | 登录态、绑定项目、今日统计概况 | `check_credits` |
| `doubao_history` | 查询本地历史记录（与软件同库） | `keyword`、`status_filter`、`today_only`、`task_id` |
| `doubao_configure` | 保存项目、产出目录、默认模型等配置 | `project_name`、`deliverables_dir` 等 |
| `doubao_control` | 登录、打开主对话、列技能、列超期会话、归档等 | `action`（`login` / `list_skills` / `list_stale_sessions` / `archive_sessions` 等） |

### 2. CLI（纯 Skill 模式或脚本自动化）

标准 JSON 格式为 `{"action": "动作", "args": {业务参数}}`（也兼容顶层平铺业务字段）。写入文件后执行：

```bash
DoubaoWorkBridge.exe --cli-file "参数文件路径.json"
```

- **退出码**：`rc=0` 表示顶层 `ok: true`；`rc=1` 表示 `ok: false`（stdout 仍输出含 `error` 字段的 JSON，**失败时请勿调用 `wait`**）。
- **超时建议**：外层 Bash 超时设为 `(wait_seconds + 90) * 1000` 毫秒，给冷启动和建会话留足余量。

常用 `action` 补充（除上表外）：
- `resume_continue`：`{"action":"resume_continue","args":{"task_id":"原任务ID","wait_seconds":180}}` —— 在原会话续写并拼接。
- `export_settings` / `import_settings`：导出 / 导入配置迁移包（仅白名单字段，不含 Cookie）。
- `doctor`（通过 `control`）：跨电脑环境自检（浏览器路径、CDP、登录态、目录可写性）。

### 3. `task_kind` 自动选模型顺序（跳过即将下线与旧款 V4 Pro）

| task_kind | 适用场景 | 候选优先顺序 |
|---|---|---|
| `retrieval` | 检索摘录 / 核对 | DeepSeek V4.1 Flash → MiMo V2.6 Flash → Kimi K3.2 Flash |
| `script` | 脚本 / 验算 | DeepSeek V4.1 Flash → GLM 5.4 → Kimi K3.2 Flash |
| `draft` | 中文初稿润色 | 豆包 2.2 Turbo → Qwen 3.8 Flash → Kimi K3.2 Flash |
| `review` | 方案交叉评审 | Kimi K3.2 Flash → Qwen 4 Max → GLM 5.3 Flash |
| `math_hard` | 硬核数理 | Qwen 4 Max → DeepSeek V4.1 Flash → Kimi K3.2 Flash |
| `vision` | 读图 / 截图 | Kimi K3.2 Flash → GLM 5.3 Flash → Qwen 4 Max |
| `doc_read` | 多文档归纳 | Kimi K3.2 Flash → GLM 5.3 Flash |
| `deep_plan` | 深度规划 | Qwen 4 Max → Kimi K3.1 Pro → Kimi K3.2 Flash |

模型备注已按公开评测榜与豆包倍率更新：日常综合主力 `Kimi K3.2 Flash`（0.08x），粗活检索/验算 `DeepSeek V4.1 Flash`（0.01x，幻觉控制偏弱需交叉核对），硬核数理 `Qwen 4 Max`（0.47x），不推荐旧款 `DeepSeek V4 Pro`。

---

## 目录结构

```text
doubao-work-bridge/
├── app/                        # 全部源码（Python）
│   ├── main.py                 # 入口：GUI / --mcp / --cli-file / --deploy / --daemon
│   ├── mcp_server.py           # 超薄 MCP stdio 壳（本地秒回 ping，调用转发守护进程）
│   ├── mcp_tools.py            # 精简 MCP 工具 schema 与本地调度器
│   ├── daemon.py               # 本地常驻守护进程（令牌鉴权、空闲自动退出）
│   ├── daemon_client.py        # 守护进程发现、热重启、调用与安全回退客户端
│   ├── handlers.py             # 业务层：派发、等待、选型、迁移包、模板、合并等
│   ├── web_engine.py           # CDP 引擎：串行建会话、上传、技能挂载、监控抓取、续写
│   ├── credits.py              # 积分额度查询与单次消耗解析
│   ├── model_notes.py          # 模型能力/倍率/适用场景点评库
│   ├── skill_plugin.py         # 豆包技能与插件列表读取与挂载
│   ├── session_manager.py      # 超期会话归档/删除与本地落盘保护
│   ├── local_tools.py          # 纯本地局部切片与零模型合并
│   ├── guardrails.py           # 保守模式配额与风控冷却状态
│   ├── deploy.py               # 自部署器（覆盖升级 / 纯净重装 / 彻底重置）
│   ├── skill_template.py       # SKILL.md 生成模板
│   ├── store.py / db.py        # 配置持久化 / SQLite 历史与战绩统计
│   └── gui_web.py / web_ui.py  # 内嵌本地 HTTP 服务与现代仪表盘前端
├── assets/icon_parts/          # 软件图标 base64 分片（构建时无损还原 icon.ico）
├── packaging/                  # 一键部署批处理脚本（纯 ASCII 防中文路径乱码）
├── tests/test_local_suite.py   # 离线回归测试（不联网、不花豆包积分）
├── docs/                       # 详细部署指南与功能/省积分说明
├── build.py / build.bat        # 一键构建 EXE 与干净分发 zip
└── DoubaoWorkBridge.spec       # PyInstaller 打包配置
```

## 运行离线测试

```bash
python tests/test_local_suite.py
```

测试使用独立临时数据库与目录，覆盖局部读取、拼接去重、保守模式限额与冷却、迁移包白名单与盘符映射、本地合并、战绩统计与薄 MCP 回退逻辑，不会向豆包发送任何消息。

---

## 常见问题（FAQ）

1. **为什么豆包里的第三方大模型感觉上下文比官方原生短？**
   豆包工作的第三方模型（Kimi、DeepSeek、GLM 等）经火山方舟接入，外层由豆包统一接管系统提示、技能工具定义和历史压缩策略，并非官方 API 原始窗口直通。建议：派发时把关键背景提炼成自包含摘要放进 `context`（本软件默认要求），超长任务用 `target: "project"` 独立子会话隔离。
2. **客户端通道能用吗？**
   本工具以豆包标准网页版（`doubao.com/chat`）作为后台自动化通道（专用浏览器配置目录持久保存 Cookie）。桌面客户端与网页版登录同一豆包账号，云端对话记录互通。仅在你主动点「登录」或「打开主对话」时才打开可见窗口，其余全部后台静默。
3. **会触发豆包人机验证吗？**
   所有点击均为真实鼠标轨迹输入、带节奏停顿、串行建会话。但如果短时间大量并发触发平台风控仍可能弹滑块——本桥一旦检测到滑块会**立即停止自动重发并冻结 30 分钟冷却**，请在弹出的专用浏览器窗口手动完成一次滑块后，在设置页解除冷却。建议高频用户开启「保守模式」。
4. **卸载会删掉我的产出文件吗？**
   不会。卸载只移除 WorkBuddy 的 `mcp.json` 条目与 `SKILL.md`（原文件有 `.bak-dwb` 备份），绝不删除你的历史库或已下载的任何文件。

---

## 隐私与风险速览（详细见 [PRIVACY.md](PRIVACY.md)）

- **数据不出本机**：所有任务经你本机 Edge 直接发往豆包官方域名；不经过任何第三方中转服务器。
- **敏感数据本地存放**：登录 Cookie 仅保存在本机专用浏览器目录（`%APPDATA%\DoubaoWorkBridge\web-profile`），配置与历史库保存在 `%APPDATA%\DoubaoWorkBridge`；开源仓库绝不包含任何用户 Cookie、配置或历史数据。
- **守护进程零暴露**：只监听 `127.0.0.1`，带随机令牌与来源校验，30 分钟无调用自动退出。
- **高风险操作人工把关**：云端删除对话必须用户在软件弹窗手动确认，AI 无权自行删除；归档可随时恢复；所有重装操作改名备份而非删除。
- **账号风控风险须知**：本工具通过浏览器自动化使用豆包网页服务，频繁并发仍可能触发豆包滑块/限流。请遵守豆包用户协议、合理使用频率（建议开启「保守模式」），切勿用于违规爬取。详见下方免责声明。

---

## 许可证与免责声明

- 本项目基于 **MIT License** 开源，可自由使用、修改与分发（详见 [LICENSE](LICENSE)）。
- 本项目是**个人开发的第三方自动化工具，与字节跳动（豆包）或腾讯（WorkBuddy）无任何官方关联或背书**。
- 本工具通过浏览器自动化调用豆包网页服务，请在使用时遵守豆包平台的服务条款与使用规范，合理使用并发与频率（建议开启「保守模式」），不要用于违规批量爬取或滥用行为。
- 本项目不构成任何模型性能或积分节省的保证；豆包页面结构若发生大改版，欢迎提交 Issue 或 PR 协助适配。
