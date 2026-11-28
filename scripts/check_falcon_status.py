import json
from pathlib import Path
import sys

HERE = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris")
LOG_DIR = HERE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
FACTS_PATH = LOG_DIR / "01_事實庫.md"
SIGS_PATH = LOG_DIR / "01_事實庫.sigs.jsonl"
PENDING_PATH = LOG_DIR / "00_待簽章區.md"
CURIOSITY_PATH = LOG_DIR / "03_Curiosities_and_Questions.md"

facts = [l for l in FACTS_PATH.read_text(encoding="utf-8").splitlines() if l.startswith("### ")]
sigs = [json.loads(l) for l in SIGS_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
pending = [l for l in PENDING_PATH.read_text(encoding="utf-8").splitlines() if l.startswith("### ")]

curiosity_txt = CURIOSITY_PATH.read_text(encoding="utf-8")
curiosity_questions = [l for l in curiosity_txt.splitlines() if l.strip().startswith("- [ ]") or l.strip().startswith("- [x]") or l.strip().startswith("### ")]

sys.path.insert(0, str(HERE / "scripts"))
import bionic_knowledge_gate as bkg
check_ok, total_entries, illegal_lines = bkg.cmd_check()

print("=== 雪柔認知資產盤點 ===")
print(f"1. 事實庫條目數: {len(facts)} (check 計數: {total_entries})")
print(f"   簽章批次數: {len(sigs)}")
print(f"   事實庫門禁核驗 (check): 合規={check_ok}, 異常行數={len(illegal_lines)}")
if illegal_lines:
    for line_no, reason in illegal_lines[:5]:
        print(f"   - 行 {line_no}: {reason}")
print(f"2. 好奇心存摺大小: {len(curiosity_txt)} 字元, 條目/問題數: {len(curiosity_questions)}")
print(f"3. 待簽章區條目數: {len(pending)}")
for i, item in enumerate(pending, 1):
    print(f"   [{i:02d}] {item[4:].strip()}")
