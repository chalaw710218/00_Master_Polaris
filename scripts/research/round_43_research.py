# -*- coding: utf-8 -*-
"""
scripts/research/round_43_research.py
第 43 輪更正研究程式：
1. 從快照 a8a3ec83da55.txt 找出現行電業法中含「電器承裝業」「用戶用電設備」的條文，印出條號與前 60 字
2. 解析並印出第 59 條各項
3. 入庫前核對內容與目標吻合，將與承裝業直接有關的單一項（第 59 條第 2 項）用 add 入庫
4. ledger 追加「更正第 43 輪」紀錄
"""
import sys, re, hashlib, json, datetime, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))

GATE_PY = HERE.parent / "bionic_knowledge_gate.py"
SNAP_DIR = HERE.parent / "snapshots"
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
tz = datetime.timezone(datetime.timedelta(hours=8))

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
print("【第 43 輪更正研究開始】現行電業法承裝業與用戶用電設備條文精準檢驗")
print("=" * 65)

now_start = datetime.datetime.now(tz)

snap_elec_file = SNAP_DIR / "a8a3ec83da55.txt"
if not snap_elec_file.exists():
    print(f"❌ 找不到快照檔案: {snap_elec_file}", file=sys.stderr)
    sys.exit(1)

snap_text = snap_elec_file.read_text(encoding="utf-8")
print(f"快照存證檔案: {snap_elec_file.name} ({snap_elec_file.stat().st_size} bytes)")

# ----------------------------------------------------
# 1. 找出現行電業法中含「電器承裝業」「用戶用電設備」的條文
# ----------------------------------------------------
target_keywords = ["電器承裝業", "用戶用電設備"]

# 將法規全文按條號切分
articles = re.split(r'\n(?=\s*第\s*[0-9\-]+\s*條)', snap_text)
matched_articles = []

for art_block in articles:
    art_block = art_block.strip()
    if not art_block:
        continue
    m_art = re.match(r'第\s*([0-9\-]+)\s*條', art_block)
    if not m_art:
        continue
    art_no = m_art.group(1)
    if any(k in art_block for k in target_keywords):
        # 取得條文主體（去掉條號開頭）
        body = art_block[m_art.end():].strip()
        matched_articles.append((art_no, body[:60]))

print("\n" + "-" * 65)
print(f"【掃描結果】現行電業法中含「電器承裝業」或「用戶用電設備」的條文（共 {len(matched_articles)} 條）：")
print("-" * 65)
for art_no, snippet in matched_articles:
    clean_snippet = re.sub(r'\s+', ' ', snippet)
    print(f"  [第 {art_no:3s} 條] {clean_snippet}...")

# ----------------------------------------------------
# 2. 把第 59 條各項印出來
# ----------------------------------------------------
m_59 = re.search(r'第 59 條\s*(.*?)(?=\n\s*第 \d+ 條|\Z)', snap_text, re.S)
if not m_59:
    print("❌ 未在快照中找到第 59 條全文！", file=sys.stderr)
    sys.exit(1)

text_59 = m_59.group(1).strip()
# 依兩格以上空白或段落切分各項
paragraphs = [p.strip() for p in re.split(r'\s{2,}|\n+', text_59) if p.strip()]

print("\n" + "-" * 65)
print("【第 59 條各項明細】")
print("-" * 65)
for idx, p in enumerate(paragraphs, 1):
    clean_p = re.sub(r'\s+', ' ', p)
    print(f"[第 {idx} 項] {clean_p}")

# ----------------------------------------------------
# 3. 入庫前核對內容，確認為目標條文，用 add 入庫
# ----------------------------------------------------
print("\n" + "-" * 65)
print("【入庫核對與執行】選取與承裝業直接有關的單一項（第 59 條第 2 項）")
print("-" * 65)

# 第 2 項原文
target_para = paragraphs[1] if len(paragraphs) >= 2 else ""
print(f"取得原文：{target_para}")

# 事前目標關鍵詞核驗
required_kw = ["用戶用電設備工程", "電器承裝業"]
missing_kw = [k for k in required_kw if k not in target_para]
if missing_kw:
    print(f"❌ 原文缺少必要關鍵詞 {missing_kw}，拒絕入庫！", file=sys.stderr)
    sys.exit(1)

print("✅ 原文包含「用戶用電設備工程」與「電器承裝業」，核對吻合！")

title_59_2 = "電業法 第59條第2項 用戶用電設備工程應交由電器承裝業承裝"
source_59_2 = "電業法 第59條第2項"
url_59_2 = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0030011"
quote_59_2 = target_para

code_add, out_add, err_add = run_gate_add(title_59_2, source_59_2, url_59_2, quote_59_2)
print(f"add 執行結果 (Exit Code {code_add}):")
if code_add == 0:
    print(f"  ✅ 成功: {out_add}")
else:
    print(f"  ❌ 拒絕原因: {err_add or out_add}")
    sys.exit(1)

now_end = datetime.datetime.now(tz)

# ----------------------------------------------------
# 4. ledger 追加「更正第 43 輪」紀錄
# ----------------------------------------------------
entry_corr = {
    "round": 43,
    "sub_action": "correction",
    "topic": "更正第 43 輪：現行電業法§59第2項用戶用電設備由承裝業承裝入庫",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": 1,
    "add_rejected": 0,
    "elec_law_url": url_59_2,
    "elec_snapshot_file": snap_elec_file.name,
    "note": f"更正第 43 輪：從快照 {snap_elec_file.name} 掃描含電器承裝業與用戶用電設備之條號，列出第 59 條各項，核對後將第 59 條第 2 項（用戶用電設備工程應交由電器承裝業承裝）成功寫入待簽章區。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(entry_corr, ensure_ascii=False) + "\n")

print("-" * 65)
print("ledger 已追加更正第 43 輪紀錄！")
print("=" * 65)
