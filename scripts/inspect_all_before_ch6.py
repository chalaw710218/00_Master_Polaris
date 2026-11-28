# -*- coding: utf-8 -*-
"""
全面檢視 11 位閣員在第 6 章之前的所有行（含 Frontmatter、引言、第一章、第二～五章）
並精確劃分 A、B、C 類
"""
import re
from pathlib import Path

ministers = [
    ("算盤", "bionic-learning-abacus"),
    ("艾達", "bionic-learning-ada"),
    ("戴明", "bionic-learning-deming"),
    ("雪柔", "bionic-learning-falcon"),
    ("約瑟夫", "bionic-learning-josef"),
    ("影", "bionic-learning-kage"),
    ("林納斯", "bionic-learning-linus"),
    ("尼奧", "bionic-learning-neo"),
    ("渡鴉", "bionic-learning-raven"),
    ("泰勒絲", "bionic-learning-taylor"),
    ("雪", "bionic-learning-yuki"),
]

for minister, skill_name in ministers:
    p = Path(f".agents/skills/{skill_name}/SKILL.md")
    lines = p.read_text(encoding="utf-8").splitlines()
    ch6_idx = -1
    for i, l in enumerate(lines):
        if re.search(r"^##\s+.*第六章", l):
            ch6_idx = i
            break
    print(f"\n=======================================================")
    print(f"👤 {minister} ({skill_name}) - 第 6 章前共有 {ch6_idx} 行")
    print(f"=======================================================")
    for i in range(ch6_idx):
        print(f"L{i+1:03d}: {lines[i]}")
