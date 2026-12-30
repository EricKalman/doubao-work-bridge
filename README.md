<p align="center">
  <img src="assets/banner.svg" width="100%" alt="豆包工作协同桥 Doubao Work Bridge">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2f9c86?style=flat-square" alt="License MIT"></a>
  <img src="https://img.shields.io/badge/version-3.3.3-0f766e?style=flat-square" alt="Version 3.3.3">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%2F%2011-0078D4?style=flat-square" alt="Platform Windows 10/11">
  <img src="https://img.shields.io/badge/MCP%20tools-10%20tools-334155?style=flat-square" alt="10 MCP Tools">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square" alt="PRs Welcome">
</p>

<p align="center">
  <b>⬇️ <a href="https://github.com/EricKalman/doubao-work-bridge/releases">下载安装包 Releases</a></b> ·
  <b>🌐 <a href="https://erickalman.github.io/doubao-work-bridge/">项目官网</a></b> ·
  <b>🚀 <a href="docs/部署指南.md">新手部署指南</a></b> ·
  <b>💰 <a href="docs/功能与省积分说明.md">省积分详解</a></b> ·
  <b>🔒 <a href="PRIVACY.md">隐私政策</a></b> ·
  <b>🤝 <a href="CONTRIBUTING.md">参与贡献</a></b> ·
  <b>👤 <a href="https://metamarker.top/">作者个人主页</a></b>
</p>

---

## 一句话价值

> 让 WorkBuddy 主模型继续当「大脑」负责拆解与核验，把可外包的子任务并行交给豆包执行，再把产物取回本地——**省积分，不损主模型智力**。

豆包工作协同桥（Doubao Work Bridge）是一个运行在 **Windows 10 / 11** 本地的双 Agent 协同工具：WorkBuddy 侧只保留一层超薄 MCP 壳，实际调度由本地常驻守护进程（Daemon）完成，通过专用持久 Edge（CDP 后台标签，与你日常浏览器隔离）静默执行。产物自动下载回你的本地目录并写入 SQLite 历史库，**不弹窗、不抢焦点、不上传任何第三方服务器**。

---

## 核心亮点

| 能力 | 做了什么 | 你得到什么 |
| :--- | :--- | :--- |
| 🧠 **薄 MCP 壳 + 本地守护进程** | MCP 侧只做轻量转发，常驻 Daemon 负责本机调度与产物回收 | 主模型上下文不被重型脚本占用，工具面干净 |
| 🔥 **热升级免重启** | 版本握手自动停旧拉新守护进程，升级不必重启 WorkBuddy | 换版本、调参数不打断手头工作流 |
| 💤 **空闲自动退出** | 守护进程空闲 30 分钟自动退出，仅监听 `127.0.0.1` + 令牌鉴权 | 不占后台性能，不留僵尸进程 |
| 🧰 **10 个精简 MCP 工具** | 派发、等待、局部读取、本地合并、状态与历史等 10 个工具 | 工具列表短，主模型不容易误选 |
| 🎯 **`task_kind` 自动选模型 + 战绩账本** | 按 8 类任务场景自动挑选模型，用本机真实战绩对高超时/前导句率模型动态降权 | 越用越准，不稳模型自动少派 |
| 🛡️ **模型选择严格核验** | 显式指定模型时自动重试点击并回读选中态校验，匹配不上宁可取消发送也不串台 | 你点名的模型就是实际跑的模型 |
| 🔁 **原会话续写 + 防前导句截停** | `resume_continue` 回原会话续写并自动拼接去重；思考链签名与计划口吻联合拦截「好的，我来…」假完成 | 不重开会话重复扣费，不被开场白骗停 |
| 🧩 **豆包技能与插件联动** | 支持指定 `skill`（HTML / PPT / 长文档 / 图片生成等）挂载技能标签，`task_type: "html"` 自动回收 `output.html` | 子任务直接交回可用的文件，而不只是聊天文本 |
| 📎 **新版 Chromium 附件上传** | 绕开已移除的拦截接口，直接对隐藏 `<input type="file">` / 原型钩子注入本地文件 | 本地 PDF、图片原件直接传给豆包读 |
| 🔢 **串行建会话防串台** | 跨进程互斥锁先拿正式 `/chat/<数字>` 地址再并发等回复，拒绝 `local_` 草稿地址入库 | 并发派发不漏拉、不串会话 |
| 🗂️ **云端会话整理有安全边界** | 归档可逆；删除仅限用户在软件弹窗手动二次确认（强制 `confirm_user=True`）且先校验本地产物落盘 | 清理云端不冒数据丢失风险，本地文件永不自动删 |
| 🛡️ **保守模式与滑块冷却** | 每小时限额、并发上限、最小间隔可调；遇滑块风控自动冻结 30 分钟并亮红灯提醒 | 长时间挂机也稳住账号安全节奏 |
| 🎨 **6 套内联主题与协同价值看板** | 青葱森屿 / 夜樱吹雪 / 星海极光等 6 套主题离线可用；近 7 天任务、低倍率占比、节省统计看板 | 界面好看断网可用，省了多少一眼可见 |
| 🖥️ **三种部署模式** | 覆盖升级 / 纯净重装 / 彻底重置；旧配置与旧库改名备份，绝不物理硬删 | 换机、升级、重装都不怕丢数据 |

---

## 架构与工作流

```mermaid
flowchart TD
    U["你提需求"] --> A["WorkBuddy 主模型（大脑）<br/>拆解任务 · 选型 · 科学核验与代码整合"]
    A -->|"10 个精简 MCP 工具 / CLI"| B["薄 MCP 壳"]
    B -->|"本机 127.0.0.1 RPC 令牌鉴权"| C["常驻守护进程 Daemon<br/>热升级 · 保守模式门控 · 串行建会话锁"]
    C --> D["专用持久 Edge 浏览器<br/>CDP 后台标签 · 持久免登"]
    D --> E1["豆包子会话 A<br/>评审 / 写作"]
    D --> E2["豆包子会话 B<br/>检索 / 验算"]
    D --> E3["豆包子会话 C<br/>HTML / 生图 / 读 PDF"]
    E1 --> F["本地产物回流<br/>回复全文.md · output.json · output.html · 媒体文件"]
    E2 --> F
    E3 --> F
    F -->|"按需局部读取 / 本地零模型合并"| A
```

- **省主模型积分**：一次 `doubao_dispatch` 批量派发多个子任务并 `wait=true` 桥内等完（单次预算封顶约 240 秒），避免主模型频繁醒来轮询。
- **省输出上下文**：用 `doubao_get_task` 只取某个小节或几十行片段，用 `doubao_merge` 在本地把多份 Markdown 拼成带目录总报告或把 JSON 合成 CSV，**全程零模型调用**。
- **纯 Skill 最省模式**：不想常驻任何 MCP 工具定义时，可在部署时选择「纯 Skill 模式」（0 工具定义常驻开销），仅靠本地 `SKILL.md` + EXE `--cli-file` 命令行驱动。

---

## 快速开始

### 方式 A：直接运行打包好的软件（不需要安装 Python）

1. 前往 [**Releases 页面**](https://github.com/EricKalman/doubao-work-bridge/releases) 下载 `doubao-work-bridge-vX.Y.Z-windows-setup.zip`（可用同页 `.sha256.txt` 校验完整性）。
2. **完整解压 ZIP** 到任意本地目录（不要直接在压缩包预览里双击运行）。
3. 双击 zip 根目录下的 **`一键部署到WorkBuddy.bat`**（默认覆盖升级）；如果想尽量节省 MCP 工具定义上下文，双击 **`纯Skill最省模式-部署.bat`**。
4. 弹出「部署完成」提示后，**彻底退出并重启一次 WorkBuddy**（包括右下角托盘图标），使 MCP 连接器加载本工具。
5. 双击桌面新生成的「豆包工作协同桥」图标打开仪表盘：
   - 在「设置与额度」点击 **打开登录窗口**，扫码登录一次你自己的豆包账号（之后长期持久免登）；
   - 可选：点击 **「读取我的项目」** 绑定你自己的豆包项目（不绑定则默认发往普通主对话），设置你的**默认产出保存目录**。

> **Windows SmartScreen 提示**：开源代码未购买商业代码签名证书，若出现蓝色提示，点击「更多信息 → 仍要运行」即可。也可以选择下方「从源码构建」在本机亲自编译。

### 方式 B：从源码构建（开发者）

环境：**Windows 10/11**、系统自带 **Microsoft Edge**（或 Chrome）、**Python 3.10+**（构建机需联网安装 PyInstaller 和 `websocket-client`）。

```bash
git clone https://github.com/EricKalman/doubao-work-bridge.git
cd doubao-work-bridge
python build.py
```

`build.py` 会自动创建隔离 `.venv`、安装依赖、还原 `icon.ico` 并用 PyInstaller 打包，在 `dist/` 下产出 `DoubaoWorkBridge.exe` 与干净的通用安装 zip（附 sha256）。然后在 `dist/` 解压 zip 按方式 A 部署即可。

离线回归测试（不联网、不消耗豆包积分）：

```bash
python tests/test_local_suite.py
```

---

## 三种部署模式（装到其他电脑或升级时）

在软件界面的「一键部署 / 模式切换」里可直接三选一。Windows 桌面路径自动识别（兼容 OneDrive 重定向桌面），所有「重装」只做**改名备份 `.bak-时间戳`**，绝不物理硬删，已下载的产出文件在任何模式下都**绝不删除**。

| 模式 | 应用配置与豆包登录态 | 本地历史库 `history.db` | 已下载产出文件 | 命令行 / 脚本 |
| :--- | :--- | :--- | :--- | :--- |
| **① 覆盖升级**（默认，`upgrade`） | 保留 | 保留 | 保留 | `--deploy` / `一键部署到WorkBuddy.bat` |
| **② 纯净重装**（`clean`） | 改名备份后重置（需重新扫码） | 保留 | 保留 | `--deploy --clean` / `一键部署-纯净重装.bat` |
| **③ 彻底重置**（`full_reset`） | 同②改名备份重置 | 改名备份后重建空库 | **依然保留不动** | `--deploy --fresh` |

---

## 使用示例

### 1. 派发一个 HTML 子任务（MCP）

```json
{
  "tool": "doubao_dispatch",
  "arguments": {
    "question": "根据给定大纲写一份单文件 HTML 报告",
    "context": "在这里粘贴你的大纲要点（自包含摘要）",
    "output_requirement": "完整自包含的单文件 HTML，内联样式，不要输出开场白",
    "task_type": "html",
    "task_kind": "draft",
    "wait": true
  }
}
```

### 2. 忘带任务 ID 找回最近一批，再局部读取需要的章节

```json
{ "tool": "doubao_wait", "arguments": { "wait_latest": true, "wait_seconds": 180 } }
```

```json
{ "tool": "doubao_get_task", "arguments": { "task_id": "<task_id>", "section": "风险应对", "max_chars": 4000 } }
```

### 3. CLI 方式（纯 Skill 模式、脚本自动化或原会话续写）

标准 JSON 为 `{"action": "动作", "args": {业务参数}}`（也兼容顶层平铺字段）。推荐把参数写入 JSON 文件后调用（避免 Windows 命令行转义问题）：

```bash
DoubaoWorkBridge.exe --cli-file "参数文件路径.json"
```

`resume_continue` 原会话续写参数示例（参数为 `task_id` 与 `instruction`）：

```json
{ "action": "resume_continue", "args": { "task_id": "原任务ID", "instruction": "继续，把第 3 节补齐并输出最终版", "wait_seconds": 180 } }
```

- **退出码**：`rc=0` 表示顶层 `ok: true`；`rc=1` 表示 `ok: false`（stdout 仍输出含 `error` 的 JSON，**失败时请勿调用 `wait`**）。
- **常用其他 `action`**：`export_settings` / `import_settings`（导出/导入配置迁移包，仅 18 项白名单字段、不含 Cookie）、`doctor`（跨电脑环境自检）。

---

## 10 个真实注册的 MCP 工具

连接器名称：`doubao-work-bridge`。

| # | 工具名 | 作用 | 关键参数 |
| :-: | :--- | :--- | :--- |
| 1 | `doubao_dispatch` | 派发单个或 `tasks` 批量任务，支持自动选型、技能联动、附件与桥内等完 | `question` / `tasks`、`context`、`output_requirement`、`model`、`task_kind`、`files`、`task_type`、`skill`、`target`、`wait` |
| 2 | `doubao_wait` | 阻塞等待任务完成；忘带 ID 可自动找回最近一批，续等传原 ID 勿重派 | `task_ids` 或 `wait_latest: true`、`wait_seconds`（封顶 240） |
| 3 | `doubao_get_task` | 局部读取任务详情，只取必要片段省上下文 | `task_id`、`section`、`start_line`/`line_count`、`start_char`/`max_chars`、`force_refresh` |
| 4 | `doubao_merge` | **纯本地零模型合并**产出，不消耗任何积分 | `task_ids` 或 `latest_n`、`mode`（`markdown` / `json_csv`）、`title` |
| 5 | `doubao_list_models` | 拉取豆包实时模型、倍率与能力/成本备注及战绩参考 | `refresh`（重要任务前建议 `true` 强刷） |
| 6 | `doubao_credits` | 查询豆包剩余额度与消耗明细 | 无 |
| 7 | `doubao_bridge_status` | 登录态、绑定项目、今日统计概况 | `check_credits` |
| 8 | `doubao_history` | 查询本地历史记录（与软件同库） | `keyword`、`status_filter`、`today_only`、`task_id` |
| 9 | `doubao_configure` | 保存项目、产出目录、默认模型等配置 | `project_name`、`deliverables_dir` 等 |
| 10 | `doubao_control` | 登录、打开主对话、列技能、超期会话整理、部署自检 | `action`（`login` / `list_skills` / `list_stale_sessions` / `archive_sessions` / `deploy` / `doctor` 等） |

### `task_kind` 自动选模型场景表

| `task_kind` | 适用场景 | 候选优先顺序（再按战绩账本动态降权） |
| :--- | :--- | :--- |
| `retrieval` | 检索摘录 / 核对 | DeepSeek V4.1 Flash → MiMo V2.6 Flash → Kimi K3.2 Flash |
| `script` | 脚本 / 验算 | DeepSeek V4.1 Flash → GLM 5.4 → Kimi K3.2 Flash |
| `draft` | 中文初稿润色 | 豆包 2.2 Turbo → Qwen 3.8 Flash → Kimi K3.2 Flash |
| `review` | 方案交叉评审 | Kimi K3.2 Flash → Qwen 4 Max → GLM 5.3 Flash |
| `math_hard` | 硬核数理 | Qwen 4 Max → DeepSeek V4.1 Flash → Kimi K3.2 Flash |
| `vision` | 读图 / 截图 | Kimi K3.2 Flash → GLM 5.3 Flash → Qwen 4 Max |
| `doc_read` | 多文档归纳 | Kimi K3.2 Flash → GLM 5.3 Flash |
| `deep_plan` | 深度规划 | Qwen 4 Max → Kimi K3.1 Pro → Kimi K3.2 Flash |

> 模型备注已按公开评测与豆包倍率更新：日常综合主力 `Kimi K3.2 Flash`（0.08x），粗活检索/验算 `DeepSeek V4.1 Flash`（0.01x，幻觉控制偏弱须交叉核对），硬核数理 `Qwen 4 Max`（0.47x），不推荐旧款 `DeepSeek V4 Pro` 常规选用。

---

## 一键部署做了什么 & 目录结构

`--deploy` 会把 EXE 固定安装到 `%LOCALAPPDATA%\Programs\DoubaoWorkBridge\DoubaoWorkBridge.exe`（旧文件归档 `_old_versions` 最多留 2 份）并创建桌面中文快捷方式；刷新 `~/.workbuddy/skills/doubao-work-bridge/SKILL.md`；Skill+MCP 模式下备份后合并 `mcp.json`（保留你已有的其他连接器）并预写本地信任记录。卸载只移除入口配置，绝不删除历史库与已下载文件。

```text
doubao-work-bridge/
├── app/                        # 全部 Python 源码（mcp_server / daemon / handlers / web_engine / gui_web 等）
├── assets/                     # 图标分片（构建时无损还原 icon.ico）与 Banner
├── packaging/                  # 一键部署批处理脚本（纯 ASCII 防中文路径乱码）
├── tests/test_local_suite.py   # 离线回归测试（独立临时库，不发消息给豆包）
├── docs/                       # 部署指南、省积分说明与 GitHub Pages 主页
├── build.py / build.bat        # 一键构建 EXE 与干净分发 zip
└── DoubaoWorkBridge.spec       # PyInstaller 打包配置
```

---

## 常见问题与隐私边界（详细见 [PRIVACY.md](PRIVACY.md)）

1. **数据不出本机**：任务经你本机 Edge 直接发往豆包官方域名，不经过任何第三方中转；Cookie 只存在本机 `%APPDATA%\DoubaoWorkBridge\web-profile`，开源仓库不含任何用户数据。
2. **为什么第三方模型上下文比官方原生短？** 豆包内第三方模型经火山方舟接入并由豆包统一接管系统提示与历史压缩；派发时把关键背景自包含提炼进 `context`，超长任务用 `target: "project"` 独立子会话隔离。
3. **会触发人机滑块吗？** 真实鼠标轨迹 + 串行建会话已大幅降低概率，但高频并发仍可能触发平台风控。遇滑块本桥立即停止重发并冻结 30 分钟，请手动滑一次后在设置页解除冷却，高频用户建议开启「保守模式」。
4. **云端删除会话安全吗？** AI 无权自行删除会话（后端强制要求用户在软件弹窗确认）；删除前强制校验本地产物落盘，云端删除后本地文件和历史库 100% 保留。
5. **卸载会删掉产出文件吗？** 不会。卸载只移除 WorkBuddy 的 `mcp.json` 条目与 `SKILL.md`（原文件有 `.bak-dwb` 备份）。

---

## 文档索引与许可证

| 文件 | 内容 |
| :--- | :--- |
| [docs/部署指南.md](docs/部署指南.md) | 新手部署、跨机兼容与排错 |
| [docs/功能与省积分说明.md](docs/功能与省积分说明.md) | 功能细节与省积分机制 |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录 |
| [SECURITY.md](SECURITY.md) | 安全说明与漏洞上报方式 |
| [PRIVACY.md](PRIVACY.md) | 隐私政策与数据边界 |
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | 第三方依赖与许可声明 |
| [LICENSE](LICENSE) | MIT 许可全文 |

- 本项目基于 **MIT License** 开源，是**个人开发的第三方自动化工具，与字节跳动（豆包）或腾讯（WorkBuddy）无任何官方关联或背书**。
- 请遵守豆包平台服务条款、合理使用并发与频率（建议开启「保守模式」），切勿用于违规批量爬取。豆包页面若大改版导致适配失效，欢迎提 Issue 或 PR。

---

<h3 align="center">关于作者与开源生态</h3>

<p align="center">
  本项目<strong>完全免费开源</strong>，采用 <strong>MIT 许可</strong>，可自由使用、修改与再分发。<br>
  如果它帮你省下了积分与时间，欢迎给仓库点一个 ⭐ <strong>Star</strong>，也欢迎提 Issue 与 PR。
</p>

<p align="center">
  作者：<a href="https://github.com/EricKalman"><strong>@EricKalman</strong></a> ·
  个人主页：<a href="https://metamarker.top/"><strong>https://metamarker.top/</strong></a><br>
  项目主页：<a href="https://erickalman.github.io/doubao-work-bridge/">https://erickalman.github.io/doubao-work-bridge/</a>
</p>

<p align="center">
  <strong>同作者开源作品：体鉴 Metamarker</strong> —— 100% 本地离线、零数据上传的个人代谢与睡眠健康档案工具（Windows / Android / HarmonyOS）<br>
  👉 <a href="https://github.com/EricKalman/metamarker">https://github.com/EricKalman/metamarker</a> ·
  <a href="https://erickalman.github.io/metamarker/">体鉴项目主页</a>
  <a href="https://metamarker.top/">作者个人主页</a>
</p>
