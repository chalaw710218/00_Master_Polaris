# -*- coding: utf-8 -*-
import json
from pathlib import Path

data = json.loads(Path("scripts/bionic_audit_report.json").read_text(encoding="utf-8"))
pending = data["pending"]

# 統計每位閣員的 A, B, C 行數
# 注意：B 類與 C 類已在提案中完整保留，因此在 rule_diff_check 中比對率 >= 0.6，被計入「保留」！
# 這裡我們精確統計：
# 原檔總評估行數中：
# - B 類行數（閣員身分、使命、座右銘、特殊關卡）
# - C 類行數（母版流程中的專屬檢查點）
# - A 類行數（可刪除的舊 Frontmatter、宣告句、通用流程骨架）

# 我們直接讀取 rebuild_bionic_perfect.py 裡的 B 和 C 定義
from rebuild_bionic_perfect import MINISTERS_PERFECT

print("=========================================================================================")
print("📊【11 位閣員仿生學習特化版 A / B / C 類精確行數核算】")
print("=========================================================================================")

final_table = []

for r in data["summary"]:
    minister = r["minister"]
    skill_name = r["skill_name"]
    cfg = MINISTERS_PERFECT[skill_name]

    # 計算 B 類與 C 類實際行數
    b_count = len(cfg["b_block"])
    c_raw_lines = cfg["c_block"]
    # 去除空行與標題後的實質 C 類行數
    c_count = len([l for l in c_raw_lines if l.strip() and not l.startswith("#") and not l.startswith("```")])
    
    # 目前在 pending 清單中的行數，皆為 A 類
    a_items = pending.get(minister, [])
    a_count = len(a_items)

    final_table.append({
        "minister": minister,
        "skill_name": skill_name,
        "orig_master": r["orig_version"],
        "orig_lines": r["orig_lines"],
        "prop_lines": r["prop_lines"],
        "a_count": a_count,
        "b_count": b_count,
        "c_count": c_count,
        "retained": r["retained"],
        "in_master": r["in_master"],
        "pending": r["pending"]
    })

print(f"{'閣員':<6} | {'原母版':<10} | {'行數 前➔後':<14} | {'A 類 (可刪)':<12} | {'B 類 (身分)':<12} | {'C 類 (檢查點)':<12} | {'A 類待審行'}")
print("-" * 95)
for t in final_table:
    lines_str = f"{t['orig_lines']} ➔ {t['prop_lines']}"
    print(f"{t['minister']:<6} | {t['orig_master']:<10} | {lines_str:<14} | {t['a_count']:<12} | {t['b_count']:<12} | {t['c_count']:<12} | {t['pending']}")
