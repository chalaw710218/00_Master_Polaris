# -*- coding: utf-8 -*-
"""
分析 5 個 v5.2 技能（abacus, josef, neo, raven, taylor）在第 2-5 章的差異
找出哪些內容是專屬於該閣員的（C 類）
"""
import re
from pathlib import Path

ministers = ["bionic-learning-abacus", "bionic-learning-josef", "bionic-learning-neo", "bionic-learning-raven", "bionic-learning-taylor"]
texts = {}

for m in ministers:
    p = Path(f".agents/skills/{m}/SKILL.md")
    lines = p.read_text(encoding="utf-8").splitlines()
    ch2_5_lines = []
    in_ch2_5 = False
    for line in lines:
        if re.search(r"^##\s+.*第二章", line):
            in_ch2_5 = True
        elif re.search(r"^##\s+.*第六章", line):
            in_ch2_5 = False
            break
        if in_ch2_5:
            ch2_5_lines.append(line)
    texts[m] = ch2_5_lines

print("=== 差異比對 ===")
for m in ministers:
    print(f"\n👤 {m} (總行數: {len(texts[m])})")
    # 檢查 PRM 流程
    prm_steps = [l for l in texts[m] if "S1[" in l or "S2[" in l or "S3[" in l or "V1[" in l or "V2[" in l or "V3[" in l or "Gen[" in l or "Disc[" in l]
    print("  • 流程圖節點:")
    for s in prm_steps:
        print(f"    {s.strip()}")
    # 檢查 SPIN 表格
    print("  • SPIN 表格/判別者視角:")
    in_spin = False
    for l in texts[m]:
        if "判別者" in l:
            print(f"    {l.strip()}")
        if "情境特化" in l or "時空解耦" in l:
            print(f"    {l.strip()}")
        if "突觸權重" in l or "活動合格跡" in l or "物理驗證誤差" in l:
            print(f"    {l.strip()}")
