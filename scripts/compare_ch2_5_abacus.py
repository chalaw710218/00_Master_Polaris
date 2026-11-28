# -*- coding: utf-8 -*-
import difflib
from pathlib import Path

def get_ch2_5(name):
    lines = Path(f".agents/skills/{name}/SKILL.md").read_text(encoding="utf-8").splitlines()
    res = []
    in_ch = False
    for l in lines:
        if "## 🔒 第二章" in l or "## 🛡️ 第二章" in l:
            in_ch = True
        elif "## ⚡ 第六章" in l or "## 📱 第六章" in l or "## 🎛️ 第六章" in l:
            in_ch = False
            break
        if in_ch:
            res.append(l)
    return res

abacus_ch = get_ch2_5("bionic-learning-abacus")

for m in ["bionic-learning-josef", "bionic-learning-neo", "bionic-learning-raven", "bionic-learning-taylor"]:
    m_ch = get_ch2_5(m)
    diff = list(difflib.unified_diff(abacus_ch, m_ch, fromfile="abacus", tofile=m))
    print(f"=== Diff between abacus and {m} in Ch 2-5 (diff lines: {len(diff)}) ===")
    for d in diff[:20]:
        print(d)
