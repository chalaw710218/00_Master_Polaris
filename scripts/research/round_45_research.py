# -*- coding: utf-8 -*-
"""
scripts/research/round_45_research.py
第 45 輪研究程式（第 3 件第 1 題）：
生活管家代購食品，規模到哪裡需要辦食品業者登錄？
1. 檢視並讀取食藥署官方《食品業者登錄問答集》(112/08/17) 快照 ba61fda896c7.txt
2. 嘗試抓取食藥署「食品業者登錄」專區網頁存證
3. 由程式自快照 ba61fda896c7.txt 精確切出販售業與物流業之法定規模門檻原文並呼叫 add 入待簽章區：
   - A1-63：販售業應申請登錄之規模門檻（工廠/商業/公司/稅籍登記、農產初級加工場、許可攤販）
   - A1-62：達公告類別及規模無論有無實體店鋪都需辦理登錄
   - A1-2：具有工廠登記、商業登記或公司登記之物流業者實施登錄
4. 追加第 45 輪紀錄至 learning_ledger.jsonl
"""
import sys, re, hashlib, json, datetime, subprocess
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

BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

tz = datetime.timezone(datetime.timedelta(hours=8))
now_start = datetime.datetime.now(tz)

def save_snapshot(url: str, text: str):
    h = hashlib.sha1(url.strip().encode("utf-8")).hexdigest()[:12]
    p = SNAP_DIR / f"{h}.txt"
    p.write_text(text, encoding="utf-8")
    return p, f"{h}.txt"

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
    chunk = text[i:j + len(end_marker)]
    return re.sub(r"\s+", " ", chunk).strip()

print("=" * 65)
print("【第 45 輪研究開始】食品業者登錄類別與規模門檻查核")
print("=" * 65)

# 1. 抓取食藥署食品業者登錄專區頁面存證
fda_zone_url = "https://www.fda.gov.tw/TC/siteList.aspx?sid=3867"
zone_snap = ""
try:
    zone_txt = fetch_page_text(fda_zone_url)
    _, zone_snap = save_snapshot(fda_zone_url, zone_txt)
    print(f"食藥署食品業者登錄專區快照: {zone_snap} ({len(zone_txt)} chars)")
except Exception as e:
    print(f"食藥署專區抓取失敗: {e}")

# 2. 讀取食藥署官方《食品業者登錄問答集》(112/08/17) 快照 ba61fda896c7.txt
qa_url = "https://www.fda.gov.tw/tc/includes/GetFile.ashx?id=f639148068152572079&type=1"
qa_snap_path = SNAP_DIR / "ba61fda896c7.txt"
if not qa_snap_path.exists():
    print(f"❌ 找不到快照 {qa_snap_path}", file=sys.stderr)
    sys.exit(1)

qa_text = qa_snap_path.read_text(encoding="utf-8")
print(f"食藥署 Q&A 快照: {qa_snap_path.name} ({qa_snap_path.stat().st_size} bytes)")

# 由程式自快照精確切出原文（不手動打字）
q_a1_63 = extract_between(qa_text, "2. 販售業：具工廠、商業、公司或稅籍登記之業者", "許可營業之攤(鋪)位使用人及攤販。")
q_a1_62 = extract_between(qa_text, "經公告類別及規模須登錄之食品業者，", "都需辦理登錄。")
q_a1_2_log = extract_between(qa_text, "具有工廠登記、商業登記或公司登記之物流業者，", "自108年7月1日起實施。")

entries = [
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-63 販售業應申請登錄之規模門檻",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-63",
        qa_url,
        q_a1_63,
    ),
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-62 達公告規模無論有無實體店鋪均須登錄",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-62",
        qa_url,
        q_a1_62,
    ),
    (
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-2 具工廠商業或公司登記之物流業者須登錄",
        "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-2",
        qa_url,
        q_a1_2_log,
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
    "round": 45,
    "topic": "生活管家代購食品之食品業者登錄類別與規模門檻查核",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "qa_url": qa_url,
    "qa_snapshot_file": qa_snap_path.name,
    "fda_zone_url": fda_zone_url,
    "fda_zone_snapshot_file": zone_snap,
    "note": "依食安法§8第3項授權公告及食藥署食品業者登錄問答集（快照 ba61fda896c7.txt），販售業規模門檻為具工廠/商業/公司/稅籍登記、農產初級加工場或經許可攤販（無論有無實體店鋪皆須登錄）；物流業規模門檻為具工廠/商業/公司登記。程式自快照切出 A1-63、A1-62、A1-2 共 3 條入待簽章區（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 45 輪紀錄。")
print("=" * 65)
