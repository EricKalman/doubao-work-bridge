# 第三方许可与署名说明 · Third-Party Notices

本项目自身代码以 [MIT License](LICENSE) 发布。项目中部分组件、依赖或灵感来源于以下第三方开源项目与作品，在此一并注明并致谢：

## 1. 开源依赖（运行 / 构建时引用）

### `websocket-client`
- 用途：与本地浏览器 Chrome DevTools Protocol (CDP) 建立 WebSocket 通信。
- 项目主页：https://github.com/websocket-client/websocket-client
- 许可证：遵循其所发布版本附带的开源许可证（本项目通过 PyPI 安装官方包，仓库内未内嵌其完整源码）。

### `PyInstaller`
- 用途：开发构建期将 Python 源码打包为独立 Windows 可执行文件（`DoubaoWorkBridge.exe`）。
- 项目主页：https://pyinstaller.org
- 许可证：GNU GPL v2+（附特殊的「Bootloader Exception / 引导程序例外条款」，允许将打包产物按任意许可证分发，包括 MIT 协议）。打包后的可执行文件遵循该例外条款。

## 2. 内嵌前端交互动效组件（MIT 许可）

本软件的仪表盘界面（`app/web_ui.py`）中移植了来自 **Lucian UX/UI Prompt**（https://lucianlabs.dev/uxui-prompt）的部分交互组件结构与运动参数，原作者已在源码对应位置保留版权声明：

- **#039 Sliding pill tabs**（滑块胶囊选项卡）
- **#426 Stats**（里程表数字滚动统计）
- **#435 Toast notifications**（流体堆叠消息提示）
- **#434 Input states**（输入聚焦光环与错误抖动反馈）

原始版权归属（源码内联注释同样保留）：

> MIT License — Copyright (c) 2026 Seokwoooo
> https://lucianlabs.dev/uxui-prompt

以上 MIT 许可组件的使用遵循 MIT 协议（保留版权与许可声明）。

## 3. 设计理念与应用素材

- **设计理念参考**：软件界面的视觉层级、间距刻度、字体字重与阴影规则参考了 Adam Wathan 与 Steve Schoger 的著作 **《Refactoring UI》** 的通用设计原则。本项目未复制该书任何受版权保护的插图、模板页面或代码，所有界面代码均为原创编写。书名仅作方法论来源说明。
- **应用图标**：∞ 莫比乌斯环图标（`assets/logo.png` 与打包用 `icon.ico`）为本项目专属绘制并做透明圆角处理，随本项目提供使用（二次分发若作为独立商标使用建议自行替换标识）。
- **主题场景与粒子**：界面内的场景剪影（松林、樱花、极光、落日、水墨、星环）与粒子效果均为项目内原创内联 SVG / Canvas 代码绘制，不引用任何第三方插画素材。

## 4. 商标声明

- **豆包 / Doubao**、**WorkBuddy** 分别为其各自权利人的商标。本项目为第三方社区工具，仅出于功能描述目的提及这些名称，不代表官方出品或背书。
