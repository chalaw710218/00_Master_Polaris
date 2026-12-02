# -*- coding: utf-8 -*-
"""
scripts/research/propose_b_draft.py
自動從 01_Cognitive_Log/<草稿檔名> 讀取：
  - 規則內容（--pattern）
  - 適用範圍（--applies-to）
  - 依據（--basis，多條）
  - 來源事件（--evidence）
組裝並執行 bionic_core/rule_store.py propose --office falcon --kind judgment ...
絕不手打任何欄位內容。
"""
import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
RULE_STORE_PY = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core" / "rule_store.py"
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"


def parse_draft(path: Path) -> dict:
    pattern = ""
    applies_to = ""
    evidence = ""
    basis = []
    in_basis = False

    for raw in path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if s.startswith("規則內容（--pattern）："):
            pattern = s.split("：", 1)[1].strip()
            in_basis = False
        elif s.startswith("適用範圍（--applies-to）："):
            applies_to = s.split("：", 1)[1].strip()
            in_basis = False
        elif s.startswith("依據（--basis"):
            in_basis = True
        elif s.startswith("來源事件（--evidence）："):
            evidence = s.split("：", 1)[1].strip()
            in_basis = False
        elif s.startswith("為什麼這條規則只約束我自己："):
            in_basis = False
        elif in_basis and s.startswith("- "):
            basis.append(s[2:].strip())

    return {
        "pattern": pattern,
        "applies_to": applies_to,
        "basis": basis,
        "evidence": evidence,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", help="01_Cognitive_Log 下的草稿檔名，例如 B規則草稿_001.md")
    args = ap.parse_args()

    draft_path = LOG_DIR / args.draft
    if not draft_path.is_file():
        print(f"❌ 找不到草稿檔案: {draft_path}", file=sys.stderr)
        sys.exit(1)

    data = parse_draft(draft_path)
    cmd = [
        sys.executable,
        str(RULE_STORE_PY),
        "propose",
        "--office", "falcon",
        "--kind", "judgment",
        "--pattern", data["pattern"],
        "--applies-to", data["applies_to"],
    ]
    for b in data["basis"]:
        cmd += ["--basis", b]
    cmd += ["--evidence", data["evidence"]]

    print("=" * 72)
    print(f"草稿來源: {draft_path.name}")
    print(f"依據筆數: {len(data['basis'])} 條")
    print("-" * 72)
    p = subprocess.run(cmd, cwd=WORKSPACE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"[rule_store.py propose] Exit Code: {p.returncode}")
    if p.stdout.strip():
        print("STDOUT:")
        print(p.stdout.strip())
    if p.stderr.strip():
        print("STDERR:")
        print(p.stderr.strip())
    print("=" * 72)
    sys.exit(p.returncode)


if __name__ == "__main__":
    main()
