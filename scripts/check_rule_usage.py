# -*- coding: utf-8 -*-
"""
scripts/check_rule_usage.py
雪柔規則 B（自我判斷規則）使用檢查程式：
檢查審查報告結尾是否依規列出所有已轉正（active）規則之套用情況。

用法：
  python scripts/check_rule_usage.py --report <審查報告檔>
  python scripts/check_rule_usage.py --report <審查報告檔> --rules-file <測試帳本> [--meta-path <測試meta>] [--pin-path <測試pin>]
"""
import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))

import founder_auth
import rule_store

RULE_ID_RE = re.compile(r"R-\d{8}-[A-Za-z0-9]+")


def load_rules(
    office: str,
    rules_file: Path | None = None,
    meta_path: Path | None = None,
    pin_path: Path | None = None,
) -> dict[str, dict]:
    """透過母版 rule_store.fold() 載入並驗簽規則狀態；支援傳入測試專用帳本路徑。"""
    orig_path_fn = rule_store._path
    orig_meta = founder_auth.DEFAULT_META_PATH
    orig_pin = founder_auth.PIN_PATH
    try:
        if rules_file is not None:
            rf = Path(rules_file)
            rule_store._path = lambda _off: rf
        if meta_path is not None:
            founder_auth.DEFAULT_META_PATH = Path(meta_path)
        if pin_path is not None:
            founder_auth.PIN_PATH = Path(pin_path)
        return rule_store.fold(office)
    finally:
        rule_store._path = orig_path_fn
        founder_auth.DEFAULT_META_PATH = orig_meta
        founder_auth.PIN_PATH = orig_pin


def extract_usage_section(report_text: str) -> str | None:
    """擷取報告中的「【規則使用】」段落（至檔尾或下一個 ## 標題前）。"""
    m = re.search(r"(?m)^[^\n]*【規則使用】[^\n]*$", report_text)
    if not m:
        return None
    tail = report_text[m.end():]
    m_next = re.search(r"(?m)^#{1,3}\s+", tail)
    return tail[:m_next.start()].strip() if m_next else tail.strip()


def check_report(
    report_path: Path,
    office: str = "falcon",
    rules_file: Path | None = None,
    meta_path: Path | None = None,
    pin_path: Path | None = None,
) -> tuple[bool, list[str], dict]:
    errors: list[str] = []
    if not report_path.is_file():
        return False, [f"找不到審查報告檔案：{report_path}"], {}

    report_text = report_path.read_text(encoding="utf-8")
    section = extract_usage_section(report_text)
    if section is None:
        return False, ["報告中缺少「【規則使用】」段落"], {}

    rules = load_rules(office, rules_file=rules_file, meta_path=meta_path, pin_path=pin_path)
    active_ids = {rid for rid, r in rules.items() if r.get("status") == "active"}

    mentioned_ids: set[str] = set()
    for raw_line in section.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        rids = RULE_ID_RE.findall(line)
        for rid in rids:
            mentioned_ids.add(rid)
            if rid not in rules:
                errors.append(f"列出的規則「{rid}」不存在於規則帳本中")
                continue
            st = rules[rid].get("status", "unknown")
            if st != "active":
                errors.append(f"列出的規則「{rid}」目前狀態為「{st}」，非 active 規則，不得列入套用")
                continue
            # 必須標示「已套用」或「不適用：原因」
            has_applied = "已套用" in line
            m_na = re.search(r"不適用[：:]\s*(\S+)", line)
            if not has_applied and not m_na:
                errors.append(f"規則「{rid}」缺少有效標註（須標「已套用」或「不適用：<原因>」）")

    if len(active_ids) == 0:
        if "無已轉正規則" not in section:
            errors.append("目前 active 規則為 0 條，【規則使用】段落必須明確寫明「無已轉正規則」")
    else:
        missing = sorted(active_ids - mentioned_ids)
        for rid in missing:
            errors.append(f"漏列 active 規則「{rid}」（所有 active 規則均須逐條標註「已套用」或「不適用：原因」）")

    summary = {
        "total_rules": len(rules),
        "active_count": len(active_ids),
        "active_ids": sorted(active_ids),
        "mentioned_ids": sorted(mentioned_ids),
    }
    return (len(errors) == 0), errors, summary


def main():
    ap = argparse.ArgumentParser(description="檢查審查報告結尾的【規則使用】是否完整覆蓋所有 active 規則")
    ap.add_argument("--report", required=True, help="審查報告檔案路徑")
    ap.add_argument("--office", default="falcon", help="閣員辦公室代號（預設 falcon）")
    ap.add_argument("--rules-file", default=None, help="測試專用規則帳本路徑（選填）")
    ap.add_argument("--meta-path", default=None, help="測試專用 founder_vault.meta.json（選填）")
    ap.add_argument("--pin-path", default=None, help="測試專用 founder_pin.txt（選填）")
    args = ap.parse_args()

    ok, errors, info = check_report(
        Path(args.report),
        office=args.office,
        rules_file=Path(args.rules_file) if args.rules_file else None,
        meta_path=Path(args.meta_path) if args.meta_path else None,
        pin_path=Path(args.pin_path) if args.pin_path else None,
    )

    print("=" * 68)
    print(f"check_rule_usage.py | 報告: {args.report}")
    print(f"帳本規則總數: {info.get('total_rules', 0)} | active 規則數: {info.get('active_count', 0)}")
    if ok:
        print("✅ [PASS] 【規則使用】檢查通過！")
        print("=" * 68)
        sys.exit(0)
    else:
        print("❌ [FAIL] 【規則使用】檢查未通過：")
        for e in errors:
            print(f"  - {e}")
        print("=" * 68)
        sys.exit(1)


if __name__ == "__main__":
    main()
