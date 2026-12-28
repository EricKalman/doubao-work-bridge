# 贡献指南 · Contributing to Doubao Work Bridge

感谢你考虑为「豆包工作协同桥」做贡献！无论是修 Bug、适配豆包页面改版、补充模型备注、完善文档还是提新想法，都非常欢迎。

## 目录

- [行为准则](#行为准则)
- [开发环境搭建](#开发环境搭建)
- [运行测试（提交前必过）](#运行测试提交前必过)
- [提交 Pull Request 规范](#提交-pull-request-规范)
- [提交 Issue 规范](#提交-issue-规范)
- [安全与隐私红线（最重要）](#安全与隐私红线最重要)
- [项目架构导览](#项目架构导览)

---

## 行为准则

参与本项目即表示你同意遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。请友善交流、对事不对人。

## 开发环境搭建

1. 系统要求：**Windows 10 / 11**，安装有 Microsoft Edge（或 Chrome），安装 **Python 3.10+**（建议 3.12）并确保 `python` 在 PATH 中。
2. 克隆并进入目录：

   ```bash
   git clone https://github.com/EricKalman/doubao-work-bridge.git
   cd doubao-work-bridge
   ```

3. 创建独立虚拟环境并安装开发依赖：

   ```bash
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   ```

4. 从源码直接启动软件界面进行调试（无需打包即可改 UI）：

   ```bash
   .venv\Scripts\python.exe app\main.py
   ```

5. 测试薄 MCP stdio 或守护进程：

   ```bash
   .venv\Scripts\python.exe app\main.py --mcp
   .venv\Scripts\python.exe app\main.py --daemon
   ```

6. 完整打包构建：`python build.py`（自动还原图标并产出 `dist/` 下的 EXE 与干净 zip）。

## 运行测试（提交前必过）

项目提供**纯离线单元回归测试套件**（使用独立临时目录，不向豆包发送任何请求、不消耗任何积分）：

```bash
python tests/test_local_suite.py
```

如果新增了纯逻辑能力（如参数解析、合并规则、安全护栏判断），请同步在 `tests/test_local_suite.py` 补充对应的断言用例。涉及浏览器 DOM 改动时，请说明人工真机验证步骤。

## 提交 Pull Request 规范

1. **从 `main` 拉分支**：命名建议 `feat/xxx`、`fix/xxx`、`docs/xxx`。
2. **提交信息遵循 Conventional Commits（约定式提交）**：
   - `fix(engine): 修复 xxx 导致的会话误判完成`
   - `feat(skill): 支持 xxx 技能参数`
   - `docs(readme): 补充 xxx 安装说明`
3. **一个 PR 只做一件事**：避免把重构、样式改动和 Bug 修复揉在一个巨大 PR 里。
4. **保护用户配置兼容**：修改 `store.DEFAULT_CONFIG` 或 SQLite 表结构时，必须保持**向后兼容**（旧配置合并默认值、数据库用 `ALTER TABLE ... try/except` 增量加列），绝不破坏已有用户的本地数据。
5. **打包体积与启动速度意识**：保持依赖轻量（当前仅强依赖 `websocket-client`），不要在 `mcp_server.py` 顶部引入重型模块。

## 提交 Issue 规范

请使用我们提供的 Issue 模板：

- **Bug 报告**：请写清楚软件版本号（界面右上角或 `--selftest` 输出）、Windows 版本、触发步骤、期望行为与实际行为、关键报错片段。
- **功能建议**：说明你想解决什么痛点、期望的使用流程。

> 提醒：贴日志或截图时请先遮掉自己的**豆包昵称、豆包号、私人项目名、对话 URL 数字 ID**。

## 安全与隐私红线（最重要）

- **严禁**把 `%APPDATA%\DoubaoWorkBridge` 下的 `config.json`、`history.db`、`web-profile/`、`daemon-state.json` 提交到仓库（`.gitignore` 已默认拦截，请勿强制 `git add -f`）。
- 修改 `session_manager.py` 时，**绝不允许绕过用户确认自动删除云端会话**（后端 `confirm_user` 校验与「不动主对话/手动聊天」白名单是产品底线）。
- 修改 `daemon.py` 时，必须保留 `127.0.0.1` 绑定、`X-Bridge-Token` 令牌校验与 `Origin` 检查，不得开放到 `0.0.0.0` 外网网卡。

## 项目架构导览

| 模块 | 职责 |
|---|---|
| `main.py` | 程序总入口（GUI / MCP / CLI / 部署 / 守护进程） |
| `mcp_server.py` + `mcp_tools.py` | 薄 MCP stdio 壳与工具 schema |
| `daemon.py` + `daemon_client.py` | 常驻守护进程服务与客户端（版本握手、断线自动拉起、本地兜底） |
| `handlers.py` | 业务编排层（参数归一、自动选型、战绩账本、合并、迁移包、模板） |
| `web_engine.py` | 浏览器 CDP 自动化核心（串行建会话、上传、技能挂载、完成判定、续写） |
| `session_manager.py` | 云端会话归档/删除保护与本地落盘备份 |
| `guardrails.py` | 保守模式配额与滑块冷却保护 |
| `deploy.py` / `skill_template.py` | 安装器与 SKILL 生成器 |
| `gui_web.py` / `web_ui.py` | 内嵌本地 Web 仪表盘与主题粒子前端 |
