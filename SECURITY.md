# 安全策略与漏洞报告 · Security Policy

## 支持的安全更新版本

我们仅对最新发布版本（当前 `3.3.x`）提供安全修复支持。如果你使用的是旧版，请先升级到最新 Release 版本（覆盖升级不会丢失你的配置和历史数据）。

## 如何私下报告安全漏洞（推荐）

**请不要在公开 Issue 中直接披露可被利用的安全漏洞细节（例如守护进程鉴权绕过、远程代码执行、任意文件写入路径等）。**

请优先使用本仓库的 **GitHub Private Vulnerability Reporting（私密漏洞上报）** 功能：
1. 打开仓库顶部的 **Security** 标签页；
2. 点击左侧 **Advisories** → **Report a vulnerability**（或直接访问 `https://github.com/EricKalman/doubao-work-bridge/security/advisories/new`）；
3. 按模板描述漏洞影响、复现步骤和建议修复方式。

我们会在收到报告后尽快确认（通常在 72 小时内给出初步反馈），并在修复发布前与你协商披露时间线。

## 隐私架构速览（默认本机闭环）

- 本工具不搭建任何外部中转服务器：任务通过本机 Edge/Chrome 的 CDP 后台标签直接发往 `https://www.doubao.com`。
- 本地守护进程只监听 `127.0.0.1`，需要随机令牌 `X-Bridge-Token` 鉴权，并校验 `Host` / `Origin` 头防网页跨站调用；并发上限受控，连续 30 分钟空闲自动退出。
- 所有数据（`config.json`、`history.db`、浏览器 Cookie 目录 `web-profile/`、产物文件）只保存在使用者本机：
  - 配置与数据库：`%APPDATA%\DoubaoWorkBridge\`
  - 浏览器登录态：`%APPDATA%\DoubaoWorkBridge\web-profile\`
  - 产出文件：软件设置页指定的「默认产出保存目录」
- 详见 [PRIVACY.md](PRIVACY.md)。

## 贡献者与使用者的安全红线

切勿将以下文件提交到公开仓库（`.gitignore` 已默认排除）：

- `web-profile/`（包含豆包登录 Cookie）
- `config.json`、`history.db`、`daemon-state.json`、`guard-state.json`
- 任何含真实对话 ID、账号昵称、Cookie 或 API 密钥的日志与截图

如果你在 GitHub Issue 中反馈问题，请主动脱敏截图中的个人昵称与私人项目名。
