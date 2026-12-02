# -*- coding: utf-8 -*-
"""
scripts/research/test_check_rule_usage.py
成對測試 scripts/check_rule_usage.py（使用測試專用帳本與測試密鑰，不動正式帳本）：
  Case 1【應通過】：測試帳本有 1 條 active，報告有列出它（已套用 / 不適用：原因）
  Case 2【應退回】：報告漏列那條 active 規則
  Case 3【應退回】：報告列了一個不存在的 rule_id
  Case 4【應退回】：報告列了一條 candidate 規則，說它「已套用」
  Case 5【應通過】：帳本 0 條 active，報告寫「無已轉正規則」
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
SCRIPTS_DIR = HERE.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
CHECK_PY = SCRIPTS_DIR / "check_rule_usage.py"
TESTS_DIR = SCRIPTS_DIR / "tests"

sys.path.insert(0, str(BIONIC_CORE))
import founder_auth
import rule_store

TEST_META = TESTS_DIR / "test_founder_vault.meta.json"
TEST_PIN = TESTS_DIR / "test_founder_pin.txt"
TEST_PASS = "test_password_123"


def build_test_ledger(ledger_path: Path, with_active: bool) -> tuple[str | None, str]:
    """使用真實 rule_store 雜湊鏈與測試密鑰建立測試帳本，回傳 (active_rid, candidate_rid)。"""
    orig_path_fn = rule_store._path
    orig_meta = founder_auth.DEFAULT_META_PATH
    orig_pin = founder_auth.PIN_PATH
    try:
        if not TEST_META.is_file():
            founder_auth.init_meta_file(TEST_PASS, TEST_META)
        founder_auth.DEFAULT_META_PATH = TEST_META
        founder_auth.PIN_PATH = TEST_PIN
        founder_auth.pin_meta(TEST_META)
        rule_store._path = lambda _off: ledger_path

        # 永遠先提一條 candidate 規則（依據取雪柔事實庫中真實存在的條目）
        cand_rid = rule_store._propose_judgment(
            office="falcon",
            pattern="測試候選規則：僅供 candidate 攔截測試",
            applies_to="測試範圍",
            basis_titles=["藥事法 第65條 非藥商不得為藥物廣告"],
            evidence="test_check_rule_usage.py",
            confidence=0.9,
            ttl_days=90,
        )

        active_rid = None
        if with_active:
            active_rid = rule_store._propose_judgment(
                office="falcon",
                pattern="測試轉正規則：僅供 active 驗證測試",
                applies_to="測試範圍",
                basis_titles=["藥事法 第65條 非藥商不得為藥物廣告"],
                evidence="test_check_rule_usage.py",
                confidence=0.9,
                ttl_days=90,
            )
            # 以測試密鑰簽署 promote_judgment 事件並寫入帳本（使用母版 build_promote_payload）
            rules = rule_store.fold("falcon")
            r = rules[active_rid]
            payload = rule_store.build_promote_payload("falcon", r)
            sig = founder_auth.sign_founder_action(payload, meta_path=TEST_META, _test_passphrase=TEST_PASS)
            rule_store.append_event(
                "falcon",
                {
                    "type": "promote",
                    "rule_id": active_rid,
                    "founder_sig": sig,
                },
            )
        return active_rid, cand_rid
    finally:
        rule_store._path = orig_path_fn
        founder_auth.DEFAULT_META_PATH = orig_meta
        founder_auth.PIN_PATH = orig_pin


def run_check(report_file: Path, ledger_file: Path) -> tuple[int, str]:
    cmd = [
        sys.executable,
        str(CHECK_PY),
        "--report", str(report_file),
        "--office", "falcon",
        "--rules-file", str(ledger_file),
        "--meta-path", str(TEST_META),
        "--pin-path", str(TEST_PIN),
    ]
    p = subprocess.run(cmd, cwd=WORKSPACE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def main():
    print("=" * 72)
    print("test_check_rule_usage.py | 規則 B 使用檢查 5 項成對測試")
    print("=" * 72)

    passed = 0
    failed = 0

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        ledger_with_active = td_path / "ledger_1_active.jsonl"
        ledger_zero_active = td_path / "ledger_0_active.jsonl"

        active_rid, cand_rid = build_test_ledger(ledger_with_active, with_active=True)
        _, cand_only_rid = build_test_ledger(ledger_zero_active, with_active=False)

        cases = [
            (
                "Case 1【應通過】：測試帳本有 1 條 active，報告有列出它（已套用）",
                True,
                ledger_with_active,
                f"# 審查報告\n內容略。\n\n## 【規則使用】\n- {active_rid}：已套用\n",
            ),
            (
                "Case 2【應退回】：報告漏列那條 active 規則",
                False,
                ledger_with_active,
                "# 審查報告\n內容略。\n\n## 【規則使用】\n- 無已轉正規則\n",
            ),
            (
                "Case 3【應退回】：報告列了一個不存在的 rule_id",
                False,
                ledger_with_active,
                f"# 審查報告\n內容略。\n\n## 【規則使用】\n- {active_rid}：已套用\n- R-20991231-deadbe：已套用\n",
            ),
            (
                "Case 4【應退回】：報告列了一條 candidate 規則，說它「已套用」",
                False,
                ledger_with_active,
                f"# 審查報告\n內容略。\n\n## 【規則使用】\n- {active_rid}：已套用\n- {cand_rid}：已套用\n",
            ),
            (
                "Case 5【應通過】：帳本 0 條 active，報告寫「無已轉正規則」",
                True,
                ledger_zero_active,
                "# 審查報告\n內容略。\n\n## 【規則使用】\n- 無已轉正規則\n",
            ),
        ]

        for idx, (label, expect_pass, ledger_file, content) in enumerate(cases, 1):
            rf = td_path / f"report_{idx}.md"
            rf.write_text(content, encoding="utf-8")
            rc, out = run_check(rf, ledger_file)
            actual_pass = (rc == 0)
            ok = (actual_pass == expect_pass)
            if ok:
                passed += 1
                print(f"[PASS] {label}")
            else:
                failed += 1
                print(f"[FAIL] {label}")
            # 印出關鍵判定行
            for line in out.splitlines():
                if line.startswith("✅") or line.startswith("❌") or line.startswith("  - "):
                    print(f"       {line}")

    print("-" * 72)
    print(f"測試彙總: PASS={passed}, FAIL={failed} (共 {passed + failed} 案)")
    print("=" * 72)
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
