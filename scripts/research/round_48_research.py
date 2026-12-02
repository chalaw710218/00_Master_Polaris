# -*- coding: utf-8 -*-
"""
scripts/research/round_48_research.py
第 48 輪研究程式：
補齊《藥事法》藥物廣告定義條文（§24、§70），直接從既有快照 10235c93e91b.txt 切出原文
並呼叫 bionic_knowledge_gate.py add 寫入待簽章區，追加第 48 輪紀錄至 learning_ledger.jsonl。
"""
import datetime
import json
import re
import subprocess
import sys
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
        "--quote", quote,
    ]
    p = subprocess.run(cmd, cwd=WORKSPACE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout.strip(), p.stderr.strip()


print("=" * 68)
print("【第 48 輪研究開始】自藥事法快照切出 §24 與 §70 藥物廣告定義條文入庫")
print("=" * 68)

url_pharma = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030001"
snap_pharma = SNAP_DIR / "10235c93e91b.txt"
text_pharma = snap_pharma.read_text(encoding="utf-8")

q_24 = re.sub(r"\s+", " ", bkg.extract_lawall_article(text_pharma, "24")).strip()
q_70 = re.sub(r"\s+", " ", bkg.extract_lawall_article(text_pharma, "70")).strip()

entries = [
    (
        "藥事法 第24條 藥物廣告指利用傳播方法宣傳醫療效能以達招徠銷售為目的之行為",
        "藥事法 第24條",
        url_pharma,
        q_24,
    ),
    (
        "藥事法 第70條 採訪報導或宣傳內容暗示或影射醫療效能者視為藥物廣告",
        "藥事法 第70條",
        url_pharma,
        q_70,
    ),
]

add_ok = 0
add_rej = 0
summary = []
for title, source, url, quote in entries:
    print(f"\n[{source}] 程式自快照切出原文：")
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
    "round": 48,
    "topic": "補齊藥事法藥物廣告定義條文（§24、§70），修正綠油精審查與規則 002b",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "pharma_law_url": url_pharma,
    "pharma_snapshot_file": snap_pharma.name,
    "note": "於真實審查綠油精代買與 Threads 貼文時，發現原審查與規則 002 漏列藥物廣告定義條文；已自既有快照 10235c93e91b.txt 切出藥事法 §24、§70 寫入待簽章區（" + "；".join(summary) + "），並同步修訂審查報告與撰寫 B規則草稿_002b.md。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("-" * 68)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 48 輪紀錄。")
print("=" * 68)
