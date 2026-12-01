# -*- coding: utf-8 -*-
"""
scripts/research/round_46_fix_research.py
第 46 輪更正研究程式：
1. 抓取全國法規資料庫「連結舊法規內容」（LawOldVer.aspx?pcode=I0050021）存成快照
2. 由程式自舊版有效條文快照精確切出：
   - 個人資料保護法（現行有效舊法）第27條第1項（非公務機關安全措施）
   - 個人資料保護法（現行有效舊法）第48條第2項（違反第27條第1項之罰則）
3. 呼叫 bionic_knowledge_gate.py add 寫入待簽章區
4. 追加更正第 46 輪紀錄至 learning_ledger.jsonl
"""
import sys, re, json, datetime, subprocess
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
SCRIPTS_DIR = HERE.parent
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
    norm = re.sub(r"\s+", " ", text).strip()
    i = norm.find(start_marker)
    if i == -1:
        raise ValueError(f"找不到起始標記: {start_marker}")
    j = norm.find(end_marker, i + len(start_marker))
    if j == -1:
        raise ValueError(f"找不到結束標記: {end_marker}")
    return norm[i:j + len(end_marker)].strip()

print("=" * 65)
print("【第 46 輪更正研究開始】抓取個資法現行有效舊法快照並切出 §27 第 1 項與 §48 第 2 項")
print("=" * 65)

url_old = "https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=I0050021"
text_old = bkg.get_page_text(url_old)
snap_old = bkg.get_snapshot_path(url_old)
print(f"個資法舊法全文快照: {snap_old.name} ({snap_old.stat().st_size} bytes)")

art_27 = bkg.extract_lawall_article(text_old, "27")
art_48 = bkg.extract_lawall_article(text_old, "48")

if not art_27 or not art_48:
    print("❌ 無法自舊法快照切出第 27 條或第 48 條", file=sys.stderr)
    sys.exit(1)

q_27_1 = extract_between(art_27, "非公務機關保有個人資料檔案者，應採行適當之安全措施，", "滅失或洩漏。")
q_48_2 = extract_between(art_48, "非公務機關違反第二十七條第一項或未依第二項訂定個人資料檔案安全維", "按次處新臺幣十五萬元以上一千五百萬元以下罰鍰 。")

entries = [
    (
        "個人資料保護法 第27條第1項 非公務機關保有個資檔案應採行適當安全措施防止竊取洩漏",
        "個人資料保護法 第27條第1項",
        url_old,
        q_27_1,
    ),
    (
        "個人資料保護法 第48條第2項 違反第27條第1項安全措施規定處2萬至200萬元罰鍰",
        "個人資料保護法 第48條第2項",
        url_old,
        q_48_2,
    ),
]

add_ok = 0
add_rej = 0
summary = []

for title, source, url, quote in entries:
    print(f"\n[{source}] 程式自舊法快照切出原文：")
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
    "round": 46,
    "sub_action": "correction",
    "topic": "更正第 46 輪：補齊未施行條文門禁、退回未施行 3 條並自舊法快照入庫現行有效 §27 第 1 項與 §48 第 2 項",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "old_pdpa_url": url_old,
    "old_pdpa_snapshot_file": snap_old.name,
    "note": "更正第 46 輪：補齊 bionic_knowledge_gate.py 尚未生效/尚未施行條文檢核（未於標題加註「（已公布未施行）」即退回）並新增 case_041~043；退回尚未施行之 §20-1、§12、§48 三條；自 LawOldVer 舊法快照（" + snap_old.name + "）切出現行有效之 §27 第 1 項與 §48 第 2 項入待簽章區（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加更正第 46 輪紀錄。")
print("=" * 65)
