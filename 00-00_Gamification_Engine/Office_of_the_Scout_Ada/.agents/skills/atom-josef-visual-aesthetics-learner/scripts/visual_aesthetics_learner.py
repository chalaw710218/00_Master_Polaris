#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
visual_aesthetics_learner.py - 約瑟夫自主研習紀錄與十輪審計檢查（實證對齊版）
已清除所有無實證數值與舊門檻，僅對齊事實庫與十輪帳本流程。
"""

import argparse
import json
import os
import sys
from datetime import datetime

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

VAULT_DIR = os.path.join(os.path.dirname(__file__), "..", "vaults")


def record_visual_study(topic: str, insight: str, domain: str, source_url: str) -> dict:
    """記錄待驗證研習筆記；正式事實仍須通過 bionic_knowledge_gate.py 逐字驗證方可入事實庫。"""
    if not topic.strip() or not source_url.strip():
        return {
            "is_passed": False,
            "error": "缺少研習主題或來源網址（source_url），未經來源佐證之研習筆記禁止寫入。",
        }

    os.makedirs(VAULT_DIR, exist_ok=True)
    filepath = os.path.join(VAULT_DIR, "vault_josef_visual_aesthetics.jsonl")
    entry = {
        "timestamp": datetime.now().isoformat(),
        "learner": "Josef (Chief Visual Officer)",
        "domain": domain,
        "topic": topic,
        "aesthetic_insight": insight,
        "source_url": source_url,
        "status": "PENDING_EVIDENCE_GATE",
    }
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return {
        "is_passed": True,
        "status": "VISUAL_NOTE_RECORDED",
        "note": "此為研習暫存筆記；寫入正式事實庫仍須執行 bionic_knowledge_gate.py prepare/check。",
        "vault_file": filepath,
        "entry": entry,
    }


def run_decadal_visual_audit(round_num: int) -> dict:
    """檢核十輪衝突大審計觸發條件（僅滿正十輪倍數時通過審計觸發）。"""
    if round_num <= 0 or round_num % 10 != 0:
        return {
            "is_passed": False,
            "status": "NOT_AT_DECADAL_CHECKPOINT",
            "current_round": round_num,
            "message": f"第 {round_num} 輪非十輪整數關卡，未達強制衝突大審計觸發點。",
        }

    return {
        "is_passed": True,
        "status": "DECADAL_CHECKPOINT_READY",
        "milestone_round": round_num,
        "auditor": "Josef (Chief Visual Officer)",
        "audit_timestamp": datetime.now().isoformat(),
        "next_actions": [
            "執行 cycle_ledger.py audit-scan --office josef 進行十輪事實衝突檢查。",
            "依 01_事實庫.md 對比度（#34, #35）、留白（#48）、印前墨量（#33, #52）與字距（#37）檢核現行規則。",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description="Josef Visual Aesthetics Learner")
    parser.add_argument("--study-visual", action="store_true", help="記錄一筆附來源之視覺研習暫存")
    parser.add_argument("--topic", type=str, default="", help="研習主題")
    parser.add_argument("--insight", type=str, default="", help="研習摘要（僅記載原頁內容）")
    parser.add_argument("--domain", type=str, default="視覺人因與排版實證", help="研習領域")
    parser.add_argument("--source-url", type=str, default="", help="一次／官方來源網址")
    parser.add_argument("--decadal-audit", action="store_true", help="檢核十輪衝突審計關卡")
    parser.add_argument("--round", type=int, default=10, help="當前累計輪數")

    args = parser.parse_args()
    if args.study_visual:
        res = record_visual_study(args.topic, args.insight, args.domain, args.source_url)
    else:
        res = run_decadal_visual_audit(args.round)

    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res.get("is_passed") else 1)


if __name__ == "__main__":
    main()
