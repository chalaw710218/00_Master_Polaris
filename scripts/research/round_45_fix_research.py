# -*- coding: utf-8 -*-
"""
scripts/research/round_45_fix_research.py
第 45 輪更正研究程式：
使用修補後的問答編號區塊核驗門禁，直接由程式從快照 ba61fda896c7.txt
切出 A1-7（物流業規模）、A6-15（代購應登錄販售業）、A6-3 第 1 點（僅送自家貨物不算物流業），
呼叫 add 寫入待簽章區，並追加更正第 45 輪紀錄至 learning_ledger.jsonl。
"""
import sys, re, json, datetime, subprocess
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
SCRIPTS_DIR = HERE.parent
SNAP_DIR = SCRIPTS_DIR / "snapshots"
GATE_PY = SCRIPTS_DIR / "bionic_knowledge_gate.py"
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"

sys.path.insert(0, str(SCRIPTS_DIR))
import bionic_knowledge_gate as bkg

tz = datetime.timezone(datetime.timedelta(hours=8))
now_start = datetime.datetime.now(tz)

def run_gate_add(title, source, url, quote):
    cmd = [
        sys.executable, str(GATE_PY), "add",
        "--title", title,
        "--source", source,
        "--url", url,
        "--quote", quote
    ]
    p = subprocess.run(cmd, cwd=WORKSPACE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout.strip(), p.stderr.strip()

def extract_between(text: str, start_marker: str, end_marker: str) -> str:
    i = text.find(start_marker)
    if i == -1:
        raise ValueError(f"找不到起始標記: {start_marker}")
    j = text.find(end_marker, i + len(start_marker))
    if j == -1:
        raise ValueError(f"找不到結束標記: {end_marker}")
    return re.sub(r"\s+", " ", text[i:j + len(end_marker)]).strip()

print("=" * 65)
print("【第 45 輪更正研究開始】由程式自快照切出 A1-7、A6-15、A6-3 第1點重新入庫")
print("=" * 65)

qa_url = "https://www.fda.gov.tw/tc/includes/GetFile.ashx?id=f639148068152572079&type=1"
qa_snap_path = SNAP_DIR / "ba61fda896c7.txt"
qa_text = qa_snap_path.read_text(encoding="utf-8")

block_a1_7 = bkg.extract_qa_item(qa_text, "A1-7")
block_a6_15 = bkg.extract_qa_item(qa_text, "A6-15")
block_a6_3 = bkg.extract_qa_item(qa_text, "A6-3")

q_a1_7 = extract_between(block_a1_7, "具有工廠登記、商業登記或公司登記之物流業者，", "自108年7月1日起實施。")
q_a6_15 = extract_between(block_a6_15, "所示例之代購業者，", "登錄即可。")
q_a6_3_1 = extract_between(block_a6_3, "1. 如業者行為僅係管理自家公司之貨物，", "應登錄「物流業」相關資訊。")

entries = [
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-7 具工廠商業或公司登記之物流業者須登錄",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-7",
        qa_url,
        q_a1_7,
    ),
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-15 代購業者應登錄販售業",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-15",
        qa_url,
        q_a6_15,
    ),
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-3 僅送自家貨物不算物流業代其他公司配送須登錄物流業",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-3",
        qa_url,
        q_a6_3_1,
    ),
]

add_ok = 0
add_rej = 0
summary = []

for title, source, url, quote in entries:
    print(f"\n[{source}] 程式自問答區塊切出原文：")
    print(f"  「{quote}」 ({len(quote)} 字)")
    code, out, err = run_gate_add(title, source, url, quote)
    if code == 0:
        print(f"  ✅ 入庫成功: {out}")
        add_ok += 1
        summary.append(f"{source}: OK")
    else:
        print(f"  ❌ 入庫拒絕: {err or out}")
        add_rej += 1
        summary.append(f"{source}: REJECTED ({err or out})")

now_end = datetime.datetime.now(tz)

ledger_entry = {
    "round": 45,
    "sub_action": "correction",
    "topic": "更正第 45 輪：補齊問答編號門禁並重新入庫 A1-7、A6-15、A6-3 第 1 點",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "qa_url": qa_url,
    "qa_snapshot_file": qa_snap_path.name,
    "note": "更正第 45 輪：修補 bionic_knowledge_gate.py 問答編號區塊切分門禁並新增 case_039/040；退回誤標之 A1-2，並由程式自快照 ba61fda896c7.txt 切出 A1-7、A6-15、A6-3 第 1 點重新入待簽章區（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加更正第 45 輪紀錄。")
print("=" * 65)
