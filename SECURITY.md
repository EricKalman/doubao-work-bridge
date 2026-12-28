# Security Policy / 安全说明

## 隐私架构（默认本机闭环）

- 本工具不搭建任何外部中转服务器：任务通过本机 Edge/Chrome 的 CDP 后台标签直接发往 `https://www.doubao.com`。
- 本地守护进程只监听 `127.0.0.1`，需要随机令牌 `X-Bridge-Token` 鉴权，并校验 `Host` / `Origin` 头防网页跨站调用；连续 30 分钟空闲自动退出。
- 所有数据（`config.json`、`history.db`、浏览器 Cookie 目录 `web-profile/`、产物文件）只保存在使用者本机：
  - 配置与数据库：`%APPDATA%\DoubaoWorkBridge\`
  - 浏览器登录态：`%APPDATA%\DoubaoWorkBridge\web-profile\`
  - 产出文件：软件设置页指定的「默认产出保存目录」

## 提交代码前请注意

切勿把以下文件提交到公开仓库（`.gitignore` 已默认排除）：

- `web-profile/`（包含豆包登录 Cookie）
- `config.json`、`history.db`、`daemon-state.json`
- 任何含真实对话 ID、账号昵称、Cookie 或 API 密钥的日志与截图

## 报告安全问题

如发现漏洞，请通过 GitHub Issues 提交可复现的最小描述（请勿附带真实 Cookie 或密钥）。
