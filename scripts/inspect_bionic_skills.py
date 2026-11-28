# -*- coding: utf-8 -*-
"""
scripts/inspect_bionic_skills.py
1. 盤點 11 位閣員特化版母版版本與第 2–5 章行數
2. 比對 Office_of_the_Scout_Ada/bionic-learning-ada.md 與 .agents/skills/bionic-learning-ada/SKILL.md
"""

import os
import re
from pathlib import Path

SKILLS_DIR = Path(".agents/skills")
MASTER_FILE = SKILLS_DIR / "bionic-learning-system" / "SKILL.md"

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

print("=" * 80)
print("🔍【11 位閣員特化版仿生學習系統現況盤點】")
print("=" * 80)

for minister, skill_folder in ministers:
    p = SKILLS_DIR / skill_folder / "SKILL.md"
    if not p.exists():
        print(f"❌ 找不到 {skill_folder}")
        continue
    
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines()
    total_lines = len(lines)
    
    # 尋找繼承母版版本字樣 (例如: v5.2, v6.5, v6.5-MASTER 等)
    master_version = "未知"
    m_v = re.search(r"(?:繼承|依據|基於).*?母版.*?(v[\d\.]+(?:-[A-Z]+)?)", text, re.IGNORECASE)
    if m_v:
        master_version = m_v.group(1)
    else:
        # 尋找標題或第一行出現的 vX.X
        m_v2 = re.search(r"bionic-learning-system\s*(?:母版)?\s*(v[\d\.]+(?:-[A-Z]+)?)", text, re.IGNORECASE)
        if m_v2:
            master_version = m_v2.group(1)
        else:
            m_v3 = re.search(r"(v\d+\.\d+(?:-[A-Z]+)?)", text[:500])
            if m_v3:
                master_version = m_v3.group(1)

    # 尋找各章節位置
    # 常見標題如: ## 第二章, ## 第 2 章, ## 2. , # 二、 等
    ch_indices = {}
    for i, l in enumerate(lines):
        # 匹配第 X 章
        m_ch = re.search(r"^(?:##?\s*(?:第\s*([一二三四五六七八九十\d]+)\s*章|([1-9])[\.、]))", l.strip())
        if m_ch:
            ch_num_raw = m_ch.group(1) or m_ch.group(2)
            # 轉換為整數
            zh_map = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
            try:
                ch_num = int(ch_num_raw)
            except ValueError:
                ch_num = zh_map.get(ch_num_raw, 0)
            if ch_num and ch_num not in ch_indices:
                ch_indices[ch_num] = (i, l.strip())

    # 檢查是否有「第 2–5 章依母版」的文字
    has_delegate = bool(re.search(r"第\s*[2-5\s–-]+章依母版", text))

    print(f"\n👤 閣員：{minister} ({skill_folder}) | 總行數: {total_lines}")
    print(f"   標註母版版本: {master_version} | 委託母版標記: {has_delegate}")
    print(f"   偵測章節節點: {list(ch_indices.keys())}")
    for ch, (idx, line_title) in sorted(ch_indices.items()):
        print(f"     第 {ch} 章 (L{idx+1}): {line_title[:50]}")

print("\n" + "=" * 80)
print("🔍【艾達檔案關係調查：Office_of_the_Scout_Ada vs .agents/skills】")
print("=" * 80)

ada_office_file = Path("00-00_Gamification_Engine/Office_of_the_Scout_Ada/bionic-learning-ada.md")
ada_skill_file = Path(".agents/skills/bionic-learning-ada/SKILL.md")

print(f"1. 艾達辦公室檔案: {ada_office_file} (存在: {ada_office_file.exists()})")
print(f"2. 全域技能庫檔案: {ada_skill_file} (存在: {ada_skill_file.exists()})")

if ada_office_file.exists() and ada_skill_file.exists():
    c_office = ada_office_file.read_text(encoding="utf-8")
    c_skill = ada_skill_file.read_text(encoding="utf-8")
    print(f"   辦公室行數: {len(c_office.splitlines())} 行")
    print(f"   技能庫行數: {len(c_skill.splitlines())} 行")
    print(f"   內容是否完全一致: {c_office == c_skill}")
    
    # 檢查開頭前 20 行差異
    import difflib
    diff = list(difflib.unified_diff(c_office.splitlines()[:30], c_skill.splitlines()[:30], lineterm=""))
    if diff:
        print("   前 30 行差異 (office -> skill):")
        for d in diff[:15]:
            print("    ", d)
    else:
        print("   前 30 行完全一致")

    # 檢查艾達辦公室的腳本或提示詞如何調用
    ada_scripts = list(Path("00-00_Gamification_Engine/Office_of_the_Scout_Ada").rglob("*.py"))
    print(f"   艾達辦公室 Python 腳本數: {len(ada_scripts)}")
    for s in ada_scripts:
        try:
            content = s.read_text(encoding="utf-8")
            if "bionic-learning-ada" in content:
                print(f"     腳本 {s.name} 引用了 bionic-learning-ada")
        except Exception:
            pass
