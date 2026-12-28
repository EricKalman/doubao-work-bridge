# -*- coding: utf-8 -*-
"""Curated model capability, pricing, and context-window notes for model selection."""

THIRD_PARTY_CONTEXT_NOTE = (
    "第三方模型（经火山方舟接入）：官方标称上下文虽多为 1M tokens，但豆包工作统一接管了系统提示词、历史窗口与上下文压缩策略，"
    "长对话中较早消息可能被压缩或截断（体感上下文小于模型官方原生版）。规避建议：传入精炼自包含的 context 摘要；"
    "超长背景/长篇多轮任务用 new_session=true 或 project 独立子会话，避免主对话旧历史占满窗口；超大原文（>150K tokens）建议走模型官方渠道。"
)
SELF_CONTEXT_NOTE = (
    "豆包自研模型：会话仍受豆包工作统一上下文窗口与历史管理约束；主对话历史很长时，建议传入精炼自包含的 context 背景，"
    "避免旧话题干扰或挤占窗口。"
)

CONTEXT_POLICY_NOTE = (
    "上下文说明：豆包工作的第三方模型（Kimi/DeepSeek/GLM/MiniMax/Qwen/MiMo 等）由火山方舟提供，模型外层套了豆包工作的 Agent 系统提示、技能工具定义与上下文管理；"
    "平台会按窗口策略保留/压缩历史消息，因此并非模型官方原生 API 的完整原始上下文直通，长对话下体感会明显缩水。"
    "所以本协同桥在派发长背景时会自动提炼自包含摘要，并为超长任务建议独立新会话（new_session=true / target='project'）。"
)

# Keyword matching rules (ordered from most specific to general).
MODEL_RULES = [
    ("kimi k3.2 flash", {
        "vendor": "月之暗面 Kimi", "type": "third_party",
        "best_for": "日常综合首选：方案评审、复杂分析、文档归纳、图文理解",
        "notes": "12/22 新一代架构，综合分接近 K3.1 Pro 但速度快约 4 倍（约 130 tok/s），豆包倍率仅 0.08x，为当前综合性价比首选。",
        "avoid": "极致数理证明可叠加 Qwen 4 Max；大批量零成本检索用 0.01x Flash。",
    }),
    ("kimi k3.1 pro 高速", {
        "vendor": "月之暗面 Kimi", "type": "third_party",
        "best_for": "（少用）紧急赶时间的深度文献分析",
        "notes": "K3.1 Pro 的高速输出版，倍率 1.44x 极贵，仅紧急赶时间时使用。",
        "avoid": "极贵非紧急不用；多数长文需求可先用 0.08x K3.2 Flash 替代。",
    }),
    ("kimi k3.1 pro", {
        "vendor": "月之暗面 Kimi", "type": "third_party",
        "best_for": "超长难文献/PDF 精读、特定长程规划",
        "notes": "综合能力强但速度慢（约 33–37 tok/s）、0.95x 倍率贵；多数任务可被 0.08x K3.2 Flash 替代。",
        "avoid": "日常任务优先 K3.2 Flash；简单检索用 V4.1 Flash；开启长思考时易先出前导句（本桥已做防截断处理）。",
    }),
    ("kimi k3", {
        "vendor": "月之暗面 Kimi", "type": "third_party",
        "best_for": "（旧代即将下线，勿用）",
        "notes": "官方菜单已标记「即将下线」，倍率 1.48x。",
        "avoid": "即将下线且贵，自动过滤；改用 Kimi K3.2 Flash（0.08x）。",
    }),
    ("minimax m4 高速", {
        "vendor": "MiniMax", "type": "third_party",
        "best_for": "（少用）紧急 UI/视觉赶工",
        "notes": "与标准版能力接近，但倍率 0.76x 贵一倍。",
        "avoid": "同能力贵一倍，非紧急不用。",
    }),
    ("minimax m4", {
        "vendor": "MiniMax", "type": "third_party",
        "best_for": "UI/视觉与前端审美备选（非主力）",
        "notes": "界面审美、多模态视觉创意较好；倍率 0.38x 在豆包端属中档，性价比一般。",
        "avoid": "仅前端审美/视觉创意备选；日常主力任务优先 0.08x Kimi K3.2 Flash。",
    }),
    ("deepseek v4.1 flash", {
        "vendor": "DeepSeek", "type": "third_party",
        "best_for": "检索摘录、数理验算、代码脚本、大批量并行核对",
        "notes": "0.01x 极低价（常免费），数理推理强（SuperCLUE 数理 71.05，OpenCompass 70.40）、速度快（190+ tok/s）。",
        "avoid": "幻觉控制偏弱（SuperCLUE 43.89），关键事实与最终评审结论须交叉核对，勿单独拍板。",
    }),
    ("deepseek v4 pro", {
        "vendor": "DeepSeek", "type": "third_party",
        "best_for": "（不推荐常规选用）旧代旗舰",
        "notes": "8月旧款（OpenCompass 66.38），已低于 0.01x V4.1 Flash(70.40) 与 0.08x K3.2 Flash，0.46x 性价比差。",
        "avoid": "新任务改用 Qwen 4 Max（0.47x 更强）或 Kimi K3.2 Flash（0.08x 省且强）；自动选型不会选它。",
    }),
    ("glm 5.4", {
        "vendor": "智谱 GLM", "type": "third_party",
        "best_for": "（非必要不选）深度代码场景备选",
        "notes": "0.80x 倍率贵，综合分低于 0.08x 的 Kimi K3.2 Flash。",
        "avoid": "一般选 K3.2 Flash 或 Qwen 4 Max 更划算。",
    }),
    ("glm 5.3 flash", {
        "vendor": "智谱 GLM", "type": "third_party",
        "best_for": "图表/截图识别、多模态读图、K3.2 Flash 同价互备",
        "notes": "0.08x 低倍率，AA 综合约 64.2，视觉与快速推理均衡。",
        "avoid": "极难数理证明用 Qwen 4 Max。",
    }),
    ("glm 5.3", {
        "vendor": "智谱 GLM", "type": "third_party",
        "best_for": "（旧代贵款，不推荐）上一代代码旗舰",
        "notes": "上一代旗舰且倍率 0.80x，综合性价比低于新模型。",
        "avoid": "非必要不选；改用 Kimi K3.2 Flash（0.08x）或 Qwen 4 Max（0.47x）。",
    }),
    ("qwen 4 max", {
        "vendor": "阿里通义 Qwen", "type": "third_party",
        "best_for": "硬核数理推理、复杂方案攻坚评审",
        "notes": "SuperCLUE 综合与数理双第 1（数理 73.68），适合真正难题，倍率 0.47x。",
        "avoid": "精确指令遵循分偏低（31.03），格式要求需在提示词中写死。",
    }),
    ("qwen 3.8 max", {
        "vendor": "阿里通义 Qwen", "type": "third_party",
        "best_for": "（旧代贵款，不推荐）上一代 Max",
        "notes": "上一代旗舰，倍率 0.74x 反而高于更新的 Qwen 4 Max（0.47x）。",
        "avoid": "硬核数理或方案评审直接用 Qwen 4 Max（0.47x）。",
    }),
    ("qwen 3.8 flash", {
        "vendor": "阿里通义 Qwen", "type": "third_party",
        "best_for": "翻译、改写润色、资料分类、轻量文案",
        "notes": "B 级轻改写模型，倍率 0.05x，响应快。",
        "avoid": "复杂方案与硬核数理请用 K3.2 Flash 或 Qwen 4 Max。",
    }),
    ("mimo v2.6 pro", {
        "vendor": "小米 MiMo", "type": "third_party",
        "best_for": "低成本推理备选（多视角交叉参考）",
        "notes": "0.07x 便宜，但不同榜单口径分歧大、输出 token 偏多且速度偏慢。",
        "avoid": "主评审建议用 K3.2 Flash，硬核数理用 Qwen 4 Max；它只作第三视角参考。",
    }),
    ("mimo v2.6 flash", {
        "vendor": "小米 MiMo", "type": "third_party",
        "best_for": "简单轻推理、批量轻任务（B 级）",
        "notes": "小米快速轻量模型，倍率仅 0.03x，轻量推理便宜。",
        "avoid": "复杂长链推理优先 DeepSeek V4.1 Flash（0.01x）或 K3.2 Flash。",
    }),
    ("step 5", {
        "vendor": "阶跃星辰", "type": "third_party",
        "best_for": "方案策划、创意文案（新上线待观察）",
        "notes": "新上线模型，倍率 0.38x 中等，榜单定级尚待充分验证。",
        "avoid": "重要任务建议先小样本试跑或与 K3.2 Flash 交叉核对，不作默认主力。",
    }),
    ("豆包 2.2 turbo", {
        "vendor": "字节跳动自研", "type": "self",
        "best_for": "中文写作初稿、考研答疑、润色与通俗表达",
        "notes": "A 级中文初稿模型，中文表达自然、速度快，限时优惠倍率 0.05x。",
        "avoid": "硬核数理证明请用 Qwen 4 Max，或用 DeepSeek V4.1 Flash 验算复核。",
    }),
    ("豆包 2.1 lite", {
        "vendor": "字节跳动自研", "type": "self",
        "best_for": "简单摘要、文本分类、基础内容归类（B 级）",
        "notes": "豆包轻量自研模型，倍率 0.01x（小额免费活动常见）。",
        "avoid": "复杂多步推理勿用，改用 DeepSeek V4.1 Flash 或 K3.2 Flash。",
    }),
    ("豆包 2.1 pro", {
        "vendor": "字节跳动自研", "type": "self",
        "best_for": "（即将下线，勿用）",
        "notes": "官方菜单已标记「即将下线」，倍率 0.65x。",
        "avoid": "即将下线；中文任务改用豆包 2.2 Turbo（0.05x）。",
    }),
    ("自动", {
        "vendor": "豆包自动调度", "type": "self",
        "best_for": "（重要任务不用）无特定要求的随意闲聊",
        "notes": "倍率约 0.0x，由豆包自行调度模型，调度结果不可控、能力波动大。",
        "avoid": "重要任务不要选「自动」，请明确指定模型或传 task_kind 让桥自动选最优模型。",
    }),
]


def enrich_model(item):
    title = item.get("title") or ""
    tag = item.get("tag") or ""
    key = title.strip().lower()
    rule = None
    for k, val in MODEL_RULES:
        if key == k or key.startswith(k + " ") or key.startswith(k):
            rule = val
            break
    if rule is None:
        rule = {"vendor": "", "type": "unknown", "best_for": "通用问答与办公", "notes": "未录入专门备注的模型，按通用能力参考。", "avoid": ""}

    import re
    m = re.search(r"([\d.]+)\s*[xX倍]", tag)
    mult = float(m.group(1)) if m else (0.0 if "免费" in tag else None)
    price_tip = "免费/极低价" if (mult is not None and mult <= 0.02) or "免费" in tag else ("低倍率" if (mult is not None and mult <= 0.1) else ("中档倍率" if (mult is not None and mult <= 0.6) else "高倍率"))
    ctx_note = THIRD_PARTY_CONTEXT_NOTE if rule["type"] == "third_party" else SELF_CONTEXT_NOTE

    return {
        "title": title,
        "tag": tag,
        "multiplier": mult,
        "price_level": price_tip,
        "vendor": rule["vendor"],
        "model_type": rule["type"],
        "best_for": rule["best_for"],
        "notes": rule["notes"],
        "avoid": rule["avoid"],
        "context_note": ctx_note,
    }


MEDIA_CAPABILITIES = [
    {
        "task_type": "image", "name": "图片生成（海报/插图/示意图）",
        "how": "派发时设置 task_type='image'（或输出要求里明确“生成图片”）",
        "why": "WorkBuddy 内生图消耗积分明显高于豆包日常额度；豆包生图走你的豆包额度，产出图片会自动下载到本地产出目录。",
        "cost_note": "按豆包内图片生成实际倍率/规则计费（普通模型档位下常含免费或低额活动，具体以豆包内展示为准）",
    },
    {
        "task_type": "video", "name": "视频生成（短视频/过程演示）",
        "how": "派发时设置 task_type='video'",
        "why": "视频生成在 WorkBuddy 侧极费积分；交给豆包生成，适合物理现象、实验原理演示短片等。",
        "cost_note": "视频比图片贵且耗时长（可能数分钟），建议明确需要视频时再派，等待多轮 wait（每次40s）",
    },
    {
        "task_type": "ppt", "name": "PPT 生成（复习课件/汇报幻灯片）",
        "how": "派发时设置 task_type='ppt'，output_requirement 写明页数与主题风格",
        "why": "豆包工作内置 PPT 技能可直接产出在线幻灯片并导出，省去 WorkBuddy 本地做 PPT 的大量积分与步骤。",
        "cost_note": "按豆包 PPT 技能任务实际消耗计费，完成后返回在线文档链接和本地说明",
    },
]
