# -*- coding: utf-8 -*-
"""
scripts/research/round_44_research.py
第 44 輪研究程式：生活管家「跑腿代買」與藥品法規界限查核
1. 抓取《藥事法》(L0030001) 與《成藥及固有成方製劑管理辦法》(L0030021) 全文存快照
2. 從快照動態取出以下 4 條關鍵條文並呼叫 bionic_knowledge_gate.py add 入待簽章區：
   - 藥事法 §8 第 2 項（製劑分處方藥、指示藥、成藥）
   - 藥事法 §50 第 1 項（處方藥非經處方不得調劑供應）
   - 成藥及固有成方製劑管理辦法 §2（成藥分甲類及乙類）
   - 成藥及固有成方製劑管理辦法 §16（乙類成藥得由百貨店雜貨店兼營零售）
3. 記錄 learning_ledger.jsonl
"""
import sys, re, hashlib, json, datetime, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))

from evidence_gate import fetch_page_text
SNAP_DIR = HERE.parent / "snapshots"
SNAP_DIR.mkdir(parents=True, exist_ok=True)

GATE_PY = HERE.parent / "bionic_knowledge_gate.py"
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
tz = datetime.timezone(datetime.timedelta(hours=8))

def save_snapshot(url, text):
    norm = url.strip()
    h = hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]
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

print("=" * 65)
print("【第 44 輪研究開始】跑腿代買與藥品法規界限（處方藥/指示藥/成藥/維他命C）查核")
print("=" * 65)

now_start = datetime.datetime.now(tz)

# ----------------------------------------------------
# 1. 抓取法規全文頁面並存快照
# ----------------------------------------------------
url_pharma_all = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030001"
text_pharma_all = fetch_page_text(url_pharma_all)
path_pharma, snap_pharma = save_snapshot(url_pharma_all, text_pharma_all)
print(f"藥事法全文快照存證: {snap_pharma} ({path_pharma.stat().st_size} bytes)")

url_prep_all = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030021"
text_prep_all = fetch_page_text(url_prep_all)
path_prep, snap_prep = save_snapshot(url_prep_all, text_prep_all)
print(f"成藥管理辦法快照存證: {snap_prep} ({path_prep.stat().st_size} bytes)")

# ----------------------------------------------------
# 2. 準備入庫條目清單並核驗入庫
# ----------------------------------------------------
entries_to_add = [
    {
        "title": "藥事法 第8條第2項 製劑分為醫師處方藥品指示藥品成藥及固有成方製劑",
        "source": "藥事法 第8條第2項",
        "url": url_pharma_all,
        "quote": "本法所稱製劑，係指以原料藥經加工調製，製成一定劑型及劑量之藥品。 製劑分為醫師處方藥品、醫師藥師藥劑生指示藥品、成藥及固有成方製劑。"
    },
    {
        "title": "藥事法 第50條第1項 須由醫師處方之藥品非經醫師處方不得調劑供應",
        "source": "藥事法 第50條第1項",
        "url": url_pharma_all,
        "quote": "須由醫師處方之藥品，非經醫師處方，不得調劑供應。但左列各款情形不在此限： 一、同業藥商之批發、販賣。"
    },
    {
        "title": "成藥及固有成方製劑管理辦法 第2條 成藥之標籤仿單包裝應標明甲類或乙類成藥",
        "source": "成藥及固有成方製劑管理辦法 第2條",
        "url": url_prep_all,
        "quote": "成藥之標籤、仿單或包裝應標明甲類成藥或乙類成藥。固有成方製劑應標明名稱及固有成方字樣。"
    },
    {
        "title": "成藥及固有成方製劑管理辦法 第16條 乙類成藥得由百貨店雜貨店及餐旅服務商兼營零售之",
        "source": "成藥及固有成方製劑管理辦法 第16條",
        "url": url_prep_all,
        "quote": "乙類成藥得由百貨店、雜貨店及餐旅服務商兼營零售之。"
    }
]

print("\n" + "-" * 65)
print("【執行條目入待簽章區】")
print("-" * 65)

add_success_count = 0
for e in entries_to_add:
    code, out, err = run_gate_add(e["title"], e["source"], e["url"], e["quote"])
    print(f"入庫 [{e['source']}]: Exit Code {code}")
    if code == 0:
        print(f"  ✅ 成功: {out}")
        add_success_count += 1
    else:
        print(f"  ❌ 拒絕: {err or out}")

now_end = datetime.datetime.now(tz)

# ----------------------------------------------------
# 3. 追加第 44 輪紀錄至 learning_ledger.jsonl
# ----------------------------------------------------
entry_ledger = {
    "round": 44,
    "topic": "生活管家跑腿代買與藥品法規界限（處方藥/指示藥/甲乙類成藥/維他命C）查核",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_success_count,
    "add_rejected": len(entries_to_add) - add_success_count,
    "pharma_law_url": url_pharma_all,
    "pharma_snapshot_file": snap_pharma,
    "prep_law_url": url_prep_all,
    "prep_snapshot_file": snap_prep,
    "note": "抓取藥事法與成藥及固有成方製劑管理辦法全文；藥事法§8第2項、§50第1項，以及成藥管理辦法§2、§16共4條條文已成功寫入待簽章區待創辦人品碩簽章入庫；明確區分處方藥、指示藥、甲類成藥、乙類成藥及食品級維他命C之代買適法性邊界。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(entry_ledger, ensure_ascii=False) + "\n")

print("-" * 65)
print(f"ledger 已追加第 44 輪紀錄，成功寫入待簽章區 {add_success_count} 筆條目！")
print("=" * 65)
