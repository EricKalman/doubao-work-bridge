# -*- coding: utf-8 -*-
"""Standalone MCP tool schemas + local dispatcher (zero heavy imports at module top).

Thin MCP shell imports ONLY this module + store + daemon_client, so startup is instant
and never blocks on browser or web engine imports.
"""

TOOLS = [
    {
        "name": "doubao_dispatch",
        "description": "派任务给豆包协同（后台不弹窗、串行建会话并行等回复）。多任务打包tasks数组+wait=true一次等完。结果项ok=已完成，submitted_ok=已提交，timeout_running=仍在跑非失败，suspicious_short_reply=仅前导句需续等。用法见技能。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "任务目标"},
                "tasks": {"type": "array", "items": {"type": "object"}, "description": "并行任务[{question,context,output_requirement,model?,task_kind?,files?}]"},
                "context": {"type": "string", "description": "自包含背景摘要"},
                "output_requirement": {"type": "string", "description": "交付格式要求"},
                "model": {"type": "string", "description": "豆包模型名，或 auto:<task_kind> 自动选型；留空跟随当前"},
                "task_kind": {"type": "string", "description": "自动选模型场景: retrieval/script/draft/review/math_hard/vision/doc_read/deep_plan"},
                "files": {"type": "array", "items": {"type": "string"}, "description": "本地文件绝对路径(自动上传PDF/图片/Office原件给豆包)"},
                "task_type": {"type": "string", "enum": ["chat", "image", "video", "ppt", "html"]},
                "skill": {"type": "string", "description": "可选：要挂载的豆包技能或插件名(如PPT、图片生成、长文档写作、HTML、即梦等)"},
                "plugin": {"type": "string", "description": "可选：指定调用的豆包插件名称(同skill)"},
                "target": {"type": "string", "enum": ["main", "project"]},
                "new_session": {"type": "boolean"},
                "parallel": {"type": "boolean"},
                "wait": {"type": "boolean", "description": "true则内部等完再返回（单次预算封顶240秒）"},
                "wait_seconds": {"type": "number", "description": "总等待预算秒数(单次封顶240)"},
                "verbose": {"type": "boolean", "description": "默认false精简返回(长文自动落盘)"},
                "dry_run": {"type": "boolean"},
                "output_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "doubao_wait",
        "description": "监控豆包任务完成后返回精简产物与本地路径。支持wait_latest=true自动找回最近一批任务（忘带task_ids时用）。all_settled=false时继续传相同task_ids等，勿重派。单次预算封顶240秒。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_ids": {"type": "array", "items": {"type": "string"}},
                "wait_latest": {"type": "boolean", "description": "true时自动取最近一批未完成/刚完成任务"},
                "wait_seconds": {"type": "number", "description": "单次等待预算秒数(封顶240)"},
                "settle_seconds": {"type": "number"},
                "output_dir": {"type": "string"},
                "verbose": {"type": "boolean"},
            },
        },
    },
    {
        "name": "doubao_get_task",
        "description": "读取已拉回任务详情，支持按标题section/行区间/字数区间局部读取以省上下文；force_refresh=true去豆包实时重拉。",
        "inputSchema": {
            "type": "object",
            "required": ["task_id"],
            "properties": {
                "task_id": {"type": "string"},
                "section": {"type": "string", "description": "按标题关键词只读对应小节"},
                "start_line": {"type": "number"}, "line_count": {"type": "number"},
                "start_char": {"type": "number"}, "max_chars": {"type": "number"},
                "force_refresh": {"type": "boolean"},
            },
        },
    },
    {
        "name": "doubao_merge",
        "description": "纯本地零模型合并已拉回产出（不消耗任何积分）：多份Markdown拼成带目录总文档，或把多份JSON合并成CSV表格。返回文件路径与简短摘要。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_ids": {"type": "array", "items": {"type": "string"}, "description": "要合并的任务ID列表（与latest_n二选一）"},
                "latest_n": {"type": "number", "description": "不传task_ids时取最近N条已完成任务合并"},
                "mode": {"type": "string", "enum": ["markdown", "json_csv"], "description": "markdown=拼接报告；json_csv=JSON合并为CSV"},
                "title": {"type": "string", "description": "汇总文档标题"},
                "out_dir": {"type": "string", "description": "输出目录（默认在产出目录下的本地合并子文件夹）"},
            },
        },
    },
    {
        "name": "doubao_list_models",
        "description": "后台读取豆包当前可用模型及倍率、能力备注与战绩参考（refresh=false用缓存）。",
        "inputSchema": {"type": "object", "properties": {"refresh": {"type": "boolean"}}},
    },
    {
        "name": "doubao_credits",
        "description": "查询当前豆包账号剩余积分与额度明细。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "doubao_bridge_status",
        "description": "检查协同桥登录状态、当前绑定项目与额度概况。",
        "inputSchema": {"type": "object", "properties": {"check_credits": {"type": "boolean"}}},
    },
    {
        "name": "doubao_history",
        "description": "查询本地协同历史记录；返回count(筛选后)、total_count(库内总数)、today_count(今日数)。",
        "inputSchema": {
            "type": "object",
            "properties": {"task_id": {"type": "string"}, "keyword": {"type": "string"}, "status_filter": {"type": "string"}, "limit": {"type": "number"}, "today_only": {"type": "boolean"}},
        },
    },
    {
        "name": "doubao_configure",
        "description": "读取或保存协同桥默认配置（项目名、产出目录、默认模型等）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"}, "project_main_url": {"type": "string"},
                "default_model": {"type": "string"}, "deliverables_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "doubao_control",
        "description": "辅助控制：login/open_main_chat/open_folder/list_projects/list_skills/list_stale_sessions(超期候选)/archive_sessions(归档)。删除仅限用户在软件界面确认，AI不得自行删会话。",
        "inputSchema": {
            "type": "object",
            "required": ["action"],
            "properties": {
                "action": {"type": "string", "enum": ["login", "open_main_chat", "open_session", "open_folder", "list_projects", "list_skills", "list_stale_sessions", "archive_sessions"]},
                "url": {"type": "string"}, "task_id": {"type": "string"},
                "days": {"type": "number", "description": "超期天数阈值(默认30)"},
                "task_ids": {"type": "array", "items": {"type": "string"}},
                "refresh": {"type": "boolean"},
            },
        },
    },
]


def wrap_mcp_result(obj, is_error=False):
    return {
        "content": [{"type": "text", "text": __import__("json").dumps(obj, ensure_ascii=False, indent=2 if is_error else None)}],
        "isError": bool(is_error),
    }


def call_tool_local(name, args):
    """Direct in-process execution (used by daemon worker and MCP fallback)."""
    import handlers
    args = dict(args or {})
    if name != "doubao_control" and "action" in args:
        args.pop("action", None)
    try:
        if name == "doubao_bridge_status":
            r = handlers.status(check_credits=args.get("check_credits", True))
        elif name == "doubao_credits":
            r = handlers.get_credits()
        elif name == "doubao_dispatch":
            r = handlers.dispatch(**args)
        elif name == "doubao_wait":
            r = handlers.wait(**args)
        elif name == "doubao_get_task":
            r = handlers.get_task(**args)
        elif name == "doubao_merge":
            r = handlers.merge_outputs(**args)
        elif name == "doubao_history":
            r = handlers.history(**args)
        elif name == "doubao_list_models":
            r = handlers.list_models(**args)
        elif name == "doubao_configure":
            r = handlers.configure(**args)
        elif name == "doubao_control":
            r = handlers.control(**args)
        else:
            r = {"ok": False, "error": f"未知工具：{name}"}
        return wrap_mcp_result(r, isinstance(r, dict) and r.get("ok") is False)
    except Exception as e:
        return wrap_mcp_result({"ok": False, "error": str(e)}, True)
