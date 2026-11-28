# -*- coding: utf-8 -*-
import sys
import difflib
from pathlib import Path

# 1. 檢查艾達兩份檔案差異
ada_office = Path(r"00-00_Gamification_Engine/Office_of_the_Scout_Ada/bionic-learning-ada.md")
ada_skill = Path(r".agents/skills/bionic-learning-ada/SKILL.md")

lines_office = ada_office.read_text(encoding="utf-8").splitlines()
lines_skill = ada_skill.read_text(encoding="utf-8").splitlines()

diff = list(difflib.unified_diff(lines_office, lines_skill, fromfile="Office_Ada", tofile="Skills_Ada"))
print("=== Ada Diff ===")
for d in diff[:30]:
    print(d)

# 2. 檢查 11 位閣員檔案的章節結構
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
    ("雪", "bionic-learning-yuki")
]

print("\n=== 11 位閣員章節結構 ===")
for title, skill_name in ministers:
    p = Path(f".agents/skills/{skill_name}/SKILL.md")
    lines = p.read_text(encoding="utf-8").splitlines()
    print(f"\n[{title} - {skill_name}] (總行數: {len(lines)})")
    for i, line in enumerate(lines, 1):
        if line.startswith("#"):
            print(f"  L{i:03d}: {line}")
