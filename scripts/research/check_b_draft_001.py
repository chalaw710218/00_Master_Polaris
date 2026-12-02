# -*- coding: utf-8 -*-
"""
scripts/research/check_b_draft_001.py
自動讀取 01_Cognitive_Log/B規則草稿_001.md 中的依據標題清單，
1. 以 bionic_knowledge_gate.parse_entries_from_markdown 比對是否一字不差存在於雪柔事實庫（112 條）
2. 同步呼叫母版 rule_store.read_fact_entries 實測相容性並印出結果
"""
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
SCRIPTS_DIR = HERE.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"

sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(BIONIC_CORE))

import bionic_knowledge_gate as bkg
import rule_store

LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
DRAFT_PATH = LOG_DIR / "B規則草稿_001.md"
FACT_BANK_PATH = LOG_DIR / "01_事實庫.md"

draft_lines = DRAFT_PATH.read_text(encoding="utf-8").splitlines()
basis_titles = []
in_basis = False
for line in draft_lines:
    s = line.strip()
    if s.startswith("依據（--basis"):
        in_basis = True
        continue
    if in_basis:
        if s.startswith("- "):
            basis_titles.append(s[2:].strip())
        elif s and not s.startswith("- "):
            in_basis = False

fb_entries = bkg.parse_entries_from_markdown(FACT_BANK_PATH.read_text(encoding="utf-8"))
fb_title_set = {e["title"] for e in fb_entries}

print("=" * 65)
print(f"草稿檔案: {DRAFT_PATH.name}")
print(f"事實庫總條目數 (bionic_knowledge_gate 解析): {len(fb_entries)} 條")
print(f"草稿依據條目數: {len(basis_titles)} 條")
print("-" * 65)

all_match = True
for idx, t in enumerate(basis_titles, 1):
    hit = t in fb_title_set
    status = "✅ EXACT_MATCH" if hit else "❌ NOT_FOUND"
    print(f"[{idx}] {status} | {t}")
    if not hit:
        all_match = False

print("-" * 65)
print(f"雪柔事實庫一字不差比對結果: {'ALL_MATCH' if all_match else 'MISMATCH'}")

# 同步實測母版 rule_store.read_fact_entries 相容性
fb_from_registry = rule_store.resolve_fact_bank("falcon")
rs_entries = rule_store.read_fact_entries(fb_from_registry) if fb_from_registry else {}
print("-" * 65)
print(f"[母版相容性實測] rule_store.resolve_fact_bank('falcon'): {fb_from_registry}")
print(f"[母版相容性實測] rule_store.read_fact_entries 解析條目數: {len(rs_entries)} 條")
print("  原因：rule_store.py 第 98 行 _ENTRY_HEAD 只比對 '^\\s*\\d+\\.\\s+\\*\\*(.+?)\\*\\*'，")
print("  而雪柔事實庫採用 bionic_knowledge_gate.py 的 '### 標題' 格式，導致 propose 前將讀不到任何條目。")
print("=" * 65)

sys.exit(0 if all_match else 1)
