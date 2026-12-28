# 第三方许可与署名说明 · Third-Party Notices

本仓库代码以 [MIT License](LICENSE) 发布。

## 开源依赖
- **websocket-client**：用于连接本机 Chromium DevTools Protocol (CDP)。遵循其自带开源许可证（通过 PyPI 安装，未内嵌源码）。
- **PyInstaller**：用于构建单文件 Windows 可执行文件。遵循 GNU GPL v2+ 及其 Bootloader Exception 例外条款（允许按 MIT 等协议分发打包产物）。

## 内嵌前端组件（MIT License）
`app/web_ui.py` 中使用了来自 **Lucian UX/UI Prompt**（https://lucianlabs.dev/uxui-prompt）的组件结构与运动参数，已在源码对应位置保留原版权注释：
- #039 Sliding pill tabs
- #426 Stats（里程表数字滚动）
- #435 Toast notifications
- #434 Input states

> 原始版权：MIT License — Copyright (c) 2026 Seokwoooo (https://lucianlabs.dev/uxui-prompt)

## 图标与商标声明
- 应用 ∞ 环图标（`assets/logo.png`）为本项目专属标识。
- 本工具为第三方社区软件，与豆包（字节跳动）或 WorkBuddy（腾讯）无官方隶属或背书关系；相关商标归各自权利人所有。
