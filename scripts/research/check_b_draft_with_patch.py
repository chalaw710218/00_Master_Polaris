# -*- coding: utf-8 -*-
"""
scripts/research/check_b_draft_with_patch.py
使用副本 rule_store_patch_test.py 的 read_fact_entries，
自動驗證指定規則 B 草稿（預設 B規則草稿_002.md）中的所有依據標題是否一字不差存在於雪柔事實庫。
"""
import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"

sys.path.insert(0, str(BIONIC_CORE))
sys.path.insert(0, str(HERE))

import rule_store_patch_test as patch_rs

LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
FACT_BANK = LOG_DIR / "01_事實庫.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", nargs="?", default="B規則草稿_002.md", help="01_Cognitive_Log 下的草稿檔名")
    args = ap.parse_args()

    draft_path = LOG_DIR / args.draft
    if not draft_path.is_file():
        print(f"❌ 找不到草稿檔案: {draft_path}", file=sys.stderr)
        sys.exit(1)

    basis_titles = []
    in_basis = False
    for line in draft_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("依據（--basis"):
            in_basis = True
            continue
        if in_basis:
            if s.startswith("- "):
                basis_titles.append(s[2:].strip())
            elif s:
                in_basis = False

    entries = patch_rs.read_fact_entries(FACT_BANK)
    print("=" * 72)
    print(f"草稿檔案: {draft_path.name}")
    print(f"副本 rule_store_patch_test 解析事實庫條目數: {len(entries)} 條")
    print(f"草稿依據條目數: {len(basis_titles)} 條")
    print("-" * 72)

    all_match = True
    for idx, t in enumerate(basis_titles, 1):
        sha = entries.get(t)
        if sha:
            print(f"[{idx}] ✅ MATCH | sha256={sha[:12]}... | {t}")
        else:
            print(f"[{idx}] ❌ NOT_FOUND | {t}")
            all_match = False

    print("-" * 72)
    print(f"比對結果: {'ALL_MATCH (' + str(len(basis_titles)) + '/' + str(len(basis_titles)) + ')' if all_match else 'MISMATCH'}")
    print("=" * 72)
    sys.exit(0 if all_match else 1)


if __name__ == "__main__":
    main()
