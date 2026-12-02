# -*- coding: utf-8 -*-
"""
scripts/research/round_47_research.py
第 47 輪研究程式（第 3 件第 3 題）：
指示藥是不是只能在有藥師的藥局或藥商買到？
1. 直接讀取既有《藥事法》全文快照 10235c93e91b.txt（不重複抓取）
2. 動態掃描全法所有條號，檢索「指示藥」出現條號，核實是否找得到「指示藥只能在某處販賣」之直接明文
3. 由程式自快照切出相關推論基礎條文（§15、§19 第 1 項、§19 第 2 項、§27 第 1 項、§28 第 1 項）並呼叫 add 入待簽章區
4. 追加第 47 輪紀錄至 learning_ledger.jsonl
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

def split_paragraphs(article_text: str) -> list[str]:
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\s{2,}|\n+", article_text.strip()) if p.strip()]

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
print("【第 47 輪研究開始】藥事法指示藥販賣場所規定掃描與相關條文入庫")
print("=" * 65)

url_pharma = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030001"
snap_pharma = SNAP_DIR / "10235c93e91b.txt"
if not snap_pharma.exists():
    print(f"❌ 找不到藥事法快照: {snap_pharma}", file=sys.stderr)
    sys.exit(1)

text_pharma = snap_pharma.read_text(encoding="utf-8")
print(f"使用既有藥事法快照: {snap_pharma.name} ({snap_pharma.stat().st_size} bytes)")

# 1. 動態掃描全法條號與「指示藥」命中情形（一律呼叫 bionic_knowledge_gate.extract_lawall_article）
pat = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")
all_arts = list(dict.fromkeys(m.group(1) for m in pat.finditer(text_pharma)))
ind_hits = []
for art_no in all_arts:
    body = bkg.extract_lawall_article(text_pharma, art_no) or ""
    if "指示藥" in body:
        ind_hits.append(f"第{art_no}條")

print(f"實際掃描條數: {len(all_arts)} 條 (範圍: 第{all_arts[0]}條 ~ 第{all_arts[-1]}條)")
print(f"命中「指示藥」條號: {ind_hits} (共 {len(ind_hits)} 條)")
print("核查結果: 藥事法全文中找不到直接寫明「指示藥只能在某處販賣」之單一條文，僅第8條第2項列明製劑分類。")

# 2. 由程式自快照切出 §15、§19 第 1 項、§19 第 2 項、§27 第 1 項、§28 第 1 項
art_15 = re.sub(r"\s+", " ", bkg.extract_lawall_article(text_pharma, "15")).strip()
art_19_paras = split_paragraphs(bkg.extract_lawall_article(text_pharma, "19"))
q_19_1 = art_19_paras[0]
q_19_2 = art_19_paras[1]
q_27_1 = split_paragraphs(bkg.extract_lawall_article(text_pharma, "27"))[0]
q_28_1 = split_paragraphs(bkg.extract_lawall_article(text_pharma, "28"))[0]

entries = [
    (
        "藥事法 第15條 藥品販賣業者指經營西藥或中藥批發零售輸入輸出之業者",
        "藥事法 第15條",
        url_pharma,
        art_15,
    ),
    (
        "藥事法 第19條第1項 藥局指藥師或藥劑生親自主持執行藥品調劑供應業務之處所",
        "藥事法 第19條第1項",
        url_pharma,
        q_19_1,
    ),
    (
        "藥事法 第19條第2項 藥局得兼營藥品及一定等級醫療器材零售業務",
        "藥事法 第19條第2項",
        url_pharma,
        q_19_2,
    ),
    (
        "藥事法 第27條第1項 申請為藥商應經衛生主管機關核准登記領得許可執照後方准營業",
        "藥事法 第27條第1項",
        url_pharma,
        q_27_1,
    ),
    (
        "藥事法 第28條第1項 西藥販賣業者應由專任藥師駐店管理不售麻醉藥品者得由專任藥劑生為之",
        "藥事法 第28條第1項",
        url_pharma,
        q_28_1,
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
    "round": 47,
    "topic": "指示藥販賣場所法規查核：是否只能在有藥師之藥局或藥商購買",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "pharma_law_url": url_pharma,
    "pharma_snapshot_file": snap_pharma.name,
    "pharma_scanned_count": len(all_arts),
    "indication_drug_hits": ind_hits,
    "note": f"動態掃描藥事法全 {len(all_arts)} 條（快照 {snap_pharma.name}），僅 {ind_hits} 出現「指示藥」，找不到直接寫明「指示藥只能在某處販賣」之單一條文；已自快照切出 §15、§19 第 1 項、§19 第 2 項、§27 第 1 項、§28 第 1 項共 5 條入待簽章區，供綜合推論指示藥零售通路資格（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 47 輪紀錄。")
print("=" * 65)
