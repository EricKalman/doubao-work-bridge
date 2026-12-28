# -*- coding: utf-8 -*-
"""Offline regression test suite for Doubao Work Bridge (zero network / zero Doubao points).

Usage (source):
    python tests/test_local_suite.py
Tests run against an isolated temp database & config directory and clean up after themselves.
"""
import json
import os
import sqlite3
import sys
import tempfile
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "app"))


def run_all():
    tmp = tempfile.mkdtemp(prefix="dwb_offline_tests_")
    os.environ["DOUBAO_BRIDGE_DATA_DIR"] = tmp
    try:
        import store, db, handlers, local_tools, guardrails, web_engine, mcp_tools
        import importlib

        # 1. Partial reading
        txt = "前言介绍\n\n# 一、背景\n背景内容 12345\n\n## 细节\n细节文字\n\n# 二、风险分析\n风险甲和风险乙核心。\n\n## 风险应对\n应对办法 ABC\n\n# 三、结论\n最终结论在这里"
        r_sec = local_tools.partial_read_text(txt, section="风险")
        assert r_sec["ok"] and "风险甲" in r_sec["text"] and "应对办法 ABC" in r_sec["text"] and "背景内容" not in r_sec["text"]
        assert not local_tools.partial_read_text(txt, section="不存在xyz")["ok"]
        long_txt = txt * 10
        r_c = local_tools.partial_read_text(long_txt, start_char=10, max_chars=120)
        assert r_c["returned_chars"] == 120 and r_c["next_start_char"] == 130 and r_c["has_more"]
        print("PASS 1. partial_read_text")

        # 2. Seam dedup merge
        seg = "仪器校准参数系数为零点零三七"
        assert web_engine._merge_texts("前文" + seg, seg + "后文") == "前文" + seg + "后文"
        print("PASS 2. _merge_texts")

        # 3. Guardrails
        guardrails.clear_cooldown()
        guardrails.trigger_cooldown(minutes=0.5, reason="测试冷却")
        assert guardrails.check_dispatch_gate(1)[1]["cooldown_active"]
        guardrails.clear_cooldown()
        store.save_config({"conservative_mode": True, "cons_max_per_hour": 2})
        guardrails.record_session_created(); guardrails.record_session_created()
        assert guardrails.check_dispatch_gate(1)[1].get("conservative_limit")
        guardrails_f = os.path.join(tmp, "guard-state.json")
        if os.path.exists(guardrails_f):
            os.remove(guardrails_f)
        store.save_config({"conservative_mode": False, "cooldown_until": 0.0})
        print("PASS 3. guardrails cooldown & hourly cap")

        # 4. Settings pack whitelist
        store.save_config({"project_name": "测试项目X", "ui_theme": "sakura"})
        exp = handlers.export_settings_pack(os.path.join(tmp, "exp.json"))
        assert exp["ok"]
        imp = handlers.import_settings_pack(path=exp["file_path"])
        assert imp["ok"] and imp["config"]["ui_theme"] == "sakura"
        # Drive mapping
        bad_pack = {"settings": {"deliverables_dir": "Z:" + chr(92) + "nonexist_test_xyz"}}
        imp2 = handlers.import_settings_pack(pack=bad_pack)
        assert imp2["ok"] and not imp2["config"]["deliverables_dir"].startswith("Z:") and imp2["warnings"]
        print("PASS 4. settings pack export/import & drive mapping")

        # 5. Fixtures & local merge & ledger
        for tid, mdl, st, setl, rt in [
            ("m-a1", "Model A", "completed", 1, "# 第一节\n内容甲" + "字" * 60 + "\n# 风险节\n风险细节内容。"),
            ("m-a2", "Model A", "completed", 1, "第二篇完整内容，足够长度超过十二字的测试文本内容" * 3),
            ("m-b1", "Bad Model B", "timeout_running", 0, ""),
            ("m-b2", "Bad Model B", "suspicious_short_reply", 0, "我会先核对数据"),
            ("m-b3", "Bad Model B", "timeout_running", 0, ""),
        ]:
            db.insert_task({"id": tid, "question": "长度超过十二个字的真实业务任务问题 " + tid, "title": "任务" + tid, "model_used": mdl, "reply_text": rt, "status": st, "settled": setl})
        sl_t = handlers.get_task("m-a1", section="风险节")["text"]
        assert "风险细节内容。" in sl_t and "内容甲" not in sl_t
        assert handlers.merge_outputs(task_ids=["m-a1", "m-a2"], mode="markdown")["ok"]

        lr = db.model_track_record()
        assert lr["Bad Model B"]["bad_count"] == 3
        print("PASS 5. get_task slice, markdown merge & model ledger")

        # 6. Thin MCP must not import heavy modules at top
        sys.modules.pop("web_engine", None); sys.modules.pop("handlers", None)
        mcp_srv = importlib.import_module("mcp_server")
        assert "web_engine" not in sys.modules and "handlers" not in sys.modules
        orig_rpc = mcp_srv.daemon_client.rpc
        mcp_srv.daemon_client.rpc = lambda *a, **k: (None, False, "offline")
        try:
            assert mcp_srv.call_tool("doubao_history", {"limit": 2})["content"]
        finally:
            mcp_srv.daemon_client.rpc = orig_rpc
        print("PASS 6. thin MCP heavy-import-free & local fallback")
        print("ALL OFFLINE REGRESSION TESTS PASSED")
        return True
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    ok = run_all()
    sys.exit(0 if ok else 1)
