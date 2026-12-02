# -*- coding: utf-8 -*-
"""
scripts/research/compare_rule_store_patch.py
對 verifier_registry.json 內所有登記 fact_bank 的閣員：
1. 分別以原版 rule_store.py 與副本 rule_store_patch_test.py 執行 read_fact_entries
2. 驗證：除 falcon 從 0 變成 112 外，其餘每位閣員的條目數與每一條標題雜湊皆 100% 不變
3. 印出原版與副本的 unified diff
4. 以副本對 B規則草稿_001.md 的 6 條依據進行一字不差比對
"""
import difflib
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"

sys.path.insert(0, str(BIONIC_CORE))
sys.path.insert(0, str(HERE))

import rule_store as orig_rs
import rule_store_patch_test as patch_rs

REG_PATH = BIONIC_CORE / "verifier_registry.json"
ORIG_PATH = BIONIC_CORE / "rule_store.py"
PATCH_PATH = HERE / "rule_store_patch_test.py"
DRAFT_PATH = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "B規則草稿_001.md"

reg = json.loads(REG_PATH.read_text(encoding="utf-8"))["registry"]

print("=" * 72)
print("【一、全內閣事實庫 read_fact_entries 原版 vs 副本比對】")
print("=" * 72)

all_ok = True
for office, cfg in reg.items():
    fb_rel = cfg.get("fact_bank")
    if not fb_rel:
        continue
    fb = WORKSPACE / fb_rel
    if not fb.is_file():
        print(f"{office:8s} | ❌ 檔案不存在: {fb_rel}")
        all_ok = False
        continue
    orig_entries = orig_rs.read_fact_entries(fb)
    patch_entries = patch_rs.read_fact_entries(fb)
    if office == "falcon":
        ok = (len(orig_entries) == 0 and len(patch_entries) == 112)
        tag = "✅ PASS (0 -> 112)" if ok else f"❌ FAIL ({len(orig_entries)} -> {len(patch_entries)})"
    else:
        ok = (orig_entries == patch_entries)
        tag = "✅ PASS (條目數與所有雜湊完全不變)" if ok else "❌ FAIL (出現差異！)"
    if not ok:
        all_ok = False
    print(f"{office:8s} | orig={len(orig_entries):3d} | patch={len(patch_entries):3d} | {tag}")

print("-" * 72)
print(f"全內閣回歸比對總結果: {'ALL_PASS' if all_ok else 'FAILED'}")

print("\n" + "=" * 72)
print("【二、原版 rule_store.py 與副本 rule_store_patch_test.py 之 Unified Diff】")
print("=" * 72)
orig_lines = ORIG_PATH.read_text(encoding="utf-8").splitlines(keepends=True)
patch_lines = PATCH_PATH.read_text(encoding="utf-8").splitlines(keepends=True)
diff = list(difflib.unified_diff(orig_lines, patch_lines, fromfile="bionic_core/rule_store.py", tofile="scripts/research/rule_store_patch_test.py", n=2))
print("".join(diff).strip())

print("\n" + "=" * 72)
print("【三、以副本 rule_store_patch_test 驗證 B規則草稿_001.md 依據】")
print("=" * 72)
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

falcon_fb = WORKSPACE / reg["falcon"]["fact_bank"]
falcon_entries = patch_rs.read_fact_entries(falcon_fb)
basis_ok = True
for idx, t in enumerate(basis_titles, 1):
    sha = falcon_entries.get(t)
    if sha:
        print(f"[{idx}] ✅ MATCH | sha256={sha[:12]}... | {t}")
    else:
        print(f"[{idx}] ❌ NOT_FOUND | {t}")
        basis_ok = False

print("-" * 72)
print(f"副本驗證草稿 001 依據總結果: {'ALL_MATCH (' + str(len(basis_titles)) + '/6)' if basis_ok else 'MISMATCH'}")
print("=" * 72)

sys.exit(0 if (all_ok and basis_ok) else 1)
