# -*- coding: utf-8 -*-
"""
scripts/research/test_rule_store_h3_parser.py
成對單元測試（針對 rule_store.read_fact_entries 支援「### 標題」格式）：
  Case 1：只有「### 標題」的事實庫（雪柔真實格式片段）→ 應正確讀出條目與雜湊
  Case 2：同時有「### 章節」和「1. **標題**」的事實庫（戴明真實格式片段）→ 只讀編號格式，與原版結果完全相同
  Case 3：修改「### 標題」條文內的一個字 → 雜湊必須改變（確保 sweep 退場防線有效）
用法：
  python scripts/research/test_rule_store_h3_parser.py           # 測試副本 rule_store_patch_test.py
  python scripts/research/test_rule_store_h3_parser.py --master  # 測試正式母版 bionic_core/rule_store.py
"""
import argparse
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"

sys.path.insert(0, str(BIONIC_CORE))
sys.path.insert(0, str(HERE))

SAMPLE_H3_ONLY = """# 🏛️ 雪柔·法務認知事實庫

---

### 藥事法 第65條 非藥商不得為藥物廣告
出處：藥事法 第65條 https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030001
原文：「非藥商不得為藥物廣告。」

---

### 成藥及固有成方製劑管理辦法 第16條 乙類成藥得由百貨店雜貨店及餐旅服務商兼營零售之
出處：成藥及固有成方製劑管理辦法 第16條 https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030021
原文：「乙類成藥得由百貨店、雜貨店及餐旅服務商兼營零售之。」

---
"""

SAMPLE_MIXED_NUM_AND_H3 = """# 品質長戴明·事實與證據庫

### 第一章：既有證據紀錄

1. **安燈門禁零缺陷基準**
   出處：內部實測紀錄
   內容：所有腳本語法編譯須 Exit Code 0。

2. **統計變異區分原則**
   出處：戴明深層知識體系
   內容：區分常態變異與特殊變異。
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", action="store_true", help="測試正式母版 bionic_core/rule_store.py")
    args = ap.parse_args()

    import rule_store as orig_rs
    if args.master:
        target_rs = orig_rs
        label = "bionic_core/rule_store.py (正式母版)"
    else:
        import rule_store_patch_test as patch_rs
        target_rs = patch_rs
        label = "scripts/research/rule_store_patch_test.py (副本)"

    print("=" * 68)
    print(f"test_rule_store_h3_parser.py | 測試標的: {label}")
    print("=" * 68)

    passed = 0
    failed = 0

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)

        # Case 1: 只有「### 標題」的事實庫 -> 應讀出 2 條
        f1 = td_path / "h3_only.md"
        f1.write_text(SAMPLE_H3_ONLY, encoding="utf-8")
        e1 = target_rs.read_fact_entries(f1)
        expected_keys = {
            "藥事法 第65條 非藥商不得為藥物廣告",
            "成藥及固有成方製劑管理辦法 第16條 乙類成藥得由百貨店雜貨店及餐旅服務商兼營零售之",
        }
        if set(e1.keys()) == expected_keys:
            print(f"[PASS] Case 1: 只有「### 標題」的事實庫 -> 正確讀出 {len(e1)} 條")
            passed += 1
        else:
            print(f"[FAIL] Case 1: 預期 {expected_keys}，實際 {set(e1.keys())}")
            failed += 1

        # Case 2: 同時有「### 章節」和「1. **標題**」-> 只讀編號格式，與原版結果完全相同
        f2 = td_path / "mixed.md"
        f2.write_text(SAMPLE_MIXED_NUM_AND_H3, encoding="utf-8")
        e2_orig = orig_rs.read_fact_entries(f2)
        e2_target = target_rs.read_fact_entries(f2)
        if e2_target == e2_orig and len(e2_target) == 2 and "第一章：既有證據紀錄" not in e2_target:
            print(f"[PASS] Case 2: 同時有「### 章節」與「1. **標題**」-> 只讀編號格式 ({len(e2_target)} 條)，與原版完全相同")
            passed += 1
        else:
            print(f"[FAIL] Case 2: orig={e2_orig}, target={e2_target}")
            failed += 1

        # Case 3: 修改「### 標題」條文內一個字（標題不變，僅改原文一字）-> 雜湊必須改變
        f3 = td_path / "h3_modified.md"
        f3.write_text(SAMPLE_H3_ONLY.replace("「非藥商不得為藥物廣告。」", "「非藥商不得為藥品廣告。」"), encoding="utf-8")
        e3 = target_rs.read_fact_entries(f3)
        k = "藥事法 第65條 非藥商不得為藥物廣告"
        if k in e1 and k in e3 and e1[k] != e3[k]:
            print(f"[PASS] Case 3: 修改條文一字後雜湊改變 ({e1[k][:12]}... -> {e3[k][:12]}...)")
            passed += 1
        else:
            print(f"[FAIL] Case 3: 雜湊未改變或讀不到條目")
            failed += 1

    print("-" * 68)
    print(f"結果彙總: PASS={passed}, FAIL={failed}")
    print("=" * 68)
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
