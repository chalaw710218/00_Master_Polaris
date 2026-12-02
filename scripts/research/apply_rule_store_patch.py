# -*- coding: utf-8 -*-
"""
scripts/research/apply_rule_store_patch.py
【待品碩核可「可以改」後方得執行之母版安全替換腳本】
執行步驟與三重保護：
  保護 1（防覆蓋他人修改）：比對現行母版 SHA-256 是否等於複製副本當時寫死之 EXPECTED_BEFORE_SHA256，不符即停止。
  保護 2（selftest 前後對照）：替換前與替換後各跑一次母版 selftest.py，存檔並逐字比對兩次輸出與退出碼。
  保護 3（失敗自動還原）：任何一項驗證（SHA-256、全內閣回歸、成對單元測試、selftest 前後比對）失敗，
          立即自動從 rule_store.py.bak_20261202 還原母版並驗證還原後 SHA-256 與替換前一致。
"""
import hashlib
import importlib.machinery
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"

MASTER_FILE = BIONIC_CORE / "rule_store.py"
BACKUP_FILE = BIONIC_CORE / "rule_store.py.bak_20261202"
PATCH_FILE = HERE / "rule_store_patch_test.py"
REG_PATH = BIONIC_CORE / "verifier_registry.json"
SELFTEST_PY = BIONIC_CORE / "selftest.py"
SELFTEST_BEFORE_LOG = HERE / "selftest_before_20261202.txt"
SELFTEST_AFTER_LOG = HERE / "selftest_after_20261202.txt"

# 複製副本當時之母版 rule_store.py SHA-256（防止蓋掉這段期間他人對母版的修改）
EXPECTED_BEFORE_SHA256 = "b9ade7e83ab9b3b6946ef7f010fc978d0e23190136ceba771440f98b0e20839f"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_selftest(out_path: Path) -> tuple[int, str]:
    p = subprocess.run(
        [sys.executable, str(SELFTEST_PY)],
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    combined = f"[EXIT_CODE]={p.returncode}\n--- STDOUT ---\n{p.stdout}\n--- STDERR ---\n{p.stderr}"
    out_path.write_text(combined, encoding="utf-8")
    return p.returncode, combined


def rollback(before_sha: str, reason: str) -> None:
    print(f"\n❌ 驗證失敗（{reason}），立即觸發自動還原！", file=sys.stderr)
    shutil.copy2(BACKUP_FILE, MASTER_FILE)
    restored_sha = sha256_file(MASTER_FILE)
    print(f"🔄 已由 {BACKUP_FILE.name} 還原母版。", file=sys.stderr)
    print(f"   還原後 SHA-256: {restored_sha}", file=sys.stderr)
    print(f"   替換前 SHA-256: {before_sha}", file=sys.stderr)
    print(f"   還原一致核對  : {'✅ 一致' if restored_sha == before_sha else '❌ 不一致！'}", file=sys.stderr)
    sys.exit(1)


def main():
    if not MASTER_FILE.is_file() or not PATCH_FILE.is_file():
        print("❌ 找不到原版或副本檔案，終止替換。", file=sys.stderr)
        sys.exit(1)

    print("=" * 72)
    print("【母版 rule_store.py 安全替換作業】")
    print("=" * 72)

    # 保護 1：防止蓋掉別人的修改
    before_sha = sha256_file(MASTER_FILE)
    if before_sha != EXPECTED_BEFORE_SHA256:
        print(f"❌ 母版已被修改，請重新製作副本", file=sys.stderr)
        print(f"   預期 SHA-256: {EXPECTED_BEFORE_SHA256}", file=sys.stderr)
        print(f"   實際 SHA-256: {before_sha}", file=sys.stderr)
        sys.exit(1)
    print(f"0. 母版指紋鎖定通過: {before_sha}")

    # 替換前先跑一次母版 selftest 並存檔
    rc_before, out_before = run_selftest(SELFTEST_BEFORE_LOG)
    print(f"   替換前 selftest 已執行（Exit Code={rc_before}），存檔: {SELFTEST_BEFORE_LOG.name}")

    # 1. 備份原版
    if not BACKUP_FILE.exists():
        shutil.copy2(MASTER_FILE, BACKUP_FILE)
        print(f"1. 已備份原版至: {BACKUP_FILE}")
    else:
        print(f"1. 備份檔已存在（保留不覆寫）: {BACKUP_FILE}")

    backup_sha = sha256_file(BACKUP_FILE)
    patch_sha = sha256_file(PATCH_FILE)
    print(f"2. 替換前原版 SHA-256: {before_sha}")
    print(f"   備份檔案   SHA-256: {backup_sha}")
    print(f"   副本檔案   SHA-256: {patch_sha}")

    # 3. 執行替換
    shutil.copy2(PATCH_FILE, MASTER_FILE)
    after_sha = sha256_file(MASTER_FILE)
    print(f"3. 已完成替換！")
    print(f"4. 替換後母版 SHA-256: {after_sha}")
    if after_sha != patch_sha:
        rollback(before_sha, "替換後 SHA-256 與副本不符")

    # 4a. 重跑全內閣回歸比對（備份原版 vs 替換後母版）
    print("\n" + "-" * 72)
    print("【重跑全內閣回歸比對（備份原版 vs 替換後母版）】")
    print("-" * 72)

    def load_mod(name: str, path: Path):
        loader = importlib.machinery.SourceFileLoader(name, str(path))
        spec = importlib.util.spec_from_loader(name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        return mod

    sys.path.insert(0, str(BIONIC_CORE))
    orig_mod = load_mod("rule_store_bak", BACKUP_FILE)
    new_mod = load_mod("rule_store_new", MASTER_FILE)

    reg = json.loads(REG_PATH.read_text(encoding="utf-8"))["registry"]
    all_ok = True
    for office, cfg in reg.items():
        fb_rel = cfg.get("fact_bank")
        if not fb_rel:
            continue
        fb = WORKSPACE / fb_rel
        e_old = orig_mod.read_fact_entries(fb)
        e_new = new_mod.read_fact_entries(fb)
        if office == "falcon":
            ok = (len(e_old) == 0 and len(e_new) == 112)
            tag = "✅ PASS (0 -> 112)" if ok else f"❌ FAIL ({len(e_old)} -> {len(e_new)})"
        else:
            ok = (e_old == e_new)
            tag = "✅ PASS (完全不變)" if ok else "❌ FAIL (出現差異)"
        if not ok:
            all_ok = False
        print(f"  {office:8s} | old={len(e_old):3d} | new={len(e_new):3d} | {tag}")

    if not all_ok:
        rollback(before_sha, "全內閣事實庫回歸比對未通過")

    # 4b. 執行成對解析單元測試（針對正式母版）
    print("\n" + "-" * 72)
    print("【執行成對解析單元測試（針對正式母版）】")
    print("-" * 72)
    p = subprocess.run(
        [sys.executable, str(HERE / "test_rule_store_h3_parser.py"), "--master"],
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(p.stdout.strip())
    if p.stderr.strip():
        print(p.stderr.strip(), file=sys.stderr)
    if p.returncode != 0:
        rollback(before_sha, "成對解析單元測試未通過")

    # 4c. 替換後跑一次母版 selftest 並逐字比對前後輸出
    print("\n" + "-" * 72)
    print("【比對母版 selftest.py 替換前後輸出】")
    print("-" * 72)
    rc_after, out_after = run_selftest(SELFTEST_AFTER_LOG)
    print(f"  替換前 selftest: Exit Code={rc_before} ({SELFTEST_BEFORE_LOG.name})")
    print(f"  替換後 selftest: Exit Code={rc_after} ({SELFTEST_AFTER_LOG.name})")
    if rc_before != rc_after or out_before != out_after:
        rollback(before_sha, "母版 selftest.py 替換前後輸出不一致")
    print("  ✅ selftest.py 替換前後退出碼與輸出內容 100% 完全相同！")

    print("=" * 72)
    print("✅ 替換、SHA-256 核對、全內閣回歸、成對測試與 selftest 前後比對全部通過！")
    sys.exit(0)


if __name__ == "__main__":
    main()
