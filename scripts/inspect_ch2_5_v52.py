# -*- coding: utf-8 -*-
import re
from pathlib import Path

ministers = ["bionic-learning-abacus", "bionic-learning-josef", "bionic-learning-neo", "bionic-learning-raven", "bionic-learning-taylor"]

for m in ministers:
    p = Path(f".agents/skills/{m}/SKILL.md")
    lines = p.read_text(encoding="utf-8").splitlines()
    print(f"\n=======================================================")
    print(f"=== {m} Chapters 2-5 ===")
    print(f"=======================================================")
    in_ch2_5 = False
    for i, line in enumerate(lines, 1):
        if re.search(r"^##\s+.*第二章", line):
            in_ch2_5 = True
        elif re.search(r"^##\s+.*第六章", line):
            in_ch2_5 = False
            break
        if in_ch2_5:
            print(f"L{i:03d}: {line}")
