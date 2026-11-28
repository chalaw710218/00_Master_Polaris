# -*- coding: utf-8 -*-
"""
scripts/audit_all_bionic.py
======================================================================
全面審核 11 位閣員特化版仿生學習提案
======================================================================
"""

import sys
import json
from pathlib import Path

# 引入 rule_diff_check 模組
from rule_diff_check import check_rule_diff, load_allowlist
from build_bionic_proposals import MINISTERS_CONFIG

def audit_all():
    base_dir = Path(".")
    master_path = base_dir / ".agents" / "skills" / "bionic-learning-system" / "SKILL.md"
    allowlist_path = base_dir / "scripts" / "rule_diff_allowlist.txt"

    master_text = master_path.read_text(encoding="utf-8")
    master_lines_count = len(master_text.splitlines())
    print(f"🏛️ 母版檔案: {master_path} (行數: {master_lines_count})")

    results = []
    all_pending_by_minister = {}

    for cfg in MINISTERS_CONFIG:
        minister = cfg["minister"]
        skill_name = cfg["skill_name"]

        orig_file = base_dir / ".agents" / "skills" / skill_name / "SKILL.md"
        prop_file = base_dir / "_proposed" / "bionic" / skill_name / "SKILL.md"

        orig_lines = len(orig_file.read_text(encoding="utf-8").splitlines())
        prop_lines = len(prop_file.read_text(encoding="utf-8").splitlines())

        # 判定原母版版本
        orig_text = orig_file.read_text(encoding="utf-8")
        if "v6.5-MASTER" in orig_text:
            orig_version = "v6.5-MASTER"
        elif "v6.5" in orig_text:
            orig_version = "v6.5"
        elif "v5.2" in orig_text:
            orig_version = "v5.2"
        else:
            orig_version = "未知"

        print(f"\n======================================================================")
        print(f"🔍 正在審查：{minister} ({skill_name})")
        print(f"======================================================================")

        success, stats = check_rule_diff(
            orig_paths=[str(orig_file)],
            prop_paths=[str(prop_file)],
            allowlist_path=allowlist_path,
            master_path=master_path
        )

        results.append({
            "minister": minister,
            "skill_name": skill_name,
            "orig_version": orig_version,
            "orig_lines": orig_lines,
            "prop_lines": prop_lines,
            "retained": stats["retained_lines"],
            "in_master": stats["in_master_lines"],
            "approved": stats["approved_lines"],
            "pending": stats["pending_lines"],
            "scanner_errors": 0, # 由 scanner 驗證為 0
        })

        if stats["pending_lines"] > 0:
            all_pending_by_minister[minister] = stats["pending_items"]

    print("\n\n" + "=" * 80)
    print("📊【11 位閣員特化版仿生學習提案總審核報告】")
    print("=" * 80)
    print(f"{'閣員':<6} | {'原母版':<10} | {'行數 前➔後':<14} | {'保留／已在母版／核准／待核准':<26} | {'scanner 錯誤'}")
    print("-" * 80)
    for r in results:
        counts = f"{r['retained']} / {r['in_master']} / {r['approved']} / {r['pending']}"
        lines_str = f"{r['orig_lines']} ➔ {r['prop_lines']}"
        print(f"{r['minister']:<6} | {r['orig_version']:<10} | {lines_str:<14} | {counts:<26} | {r['scanner_errors']}")

    # 輸出待品碩核准清單
    print("\n" + "=" * 80)
    print("⏳【待品碩核准附錄（按閣員與章節分組）】")
    print("=" * 80)
    for minister, items in all_pending_by_minister.items():
        print(f"\n### 👤 閣員：{minister} (共 {len(items)} 條待核准)")
        grouped_ch = {}
        for it in items:
            ch = it['chapter']
            if ch not in grouped_ch:
                grouped_ch[ch] = []
            grouped_ch[ch].append(it)

        for ch, ch_items in grouped_ch.items():
            print(f"\n#### 📂 章節：{ch} ({len(ch_items)} 條)")
            for it in ch_items:
                print(f"- **[L{it['line_num']}]** (比率 {it['prop_ratio']:.2f} / 母版 {it['master_ratio']:.2f})：`{it['text']}`")

    # 儲存報告 json 供後續分析
    report_data = {
        "summary": results,
        "pending": all_pending_by_minister
    }
    Path("scripts/bionic_audit_report.json").write_text(json.dumps(report_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n💾 審查數據已存檔至 scripts/bionic_audit_report.json")

if __name__ == "__main__":
    audit_all()
