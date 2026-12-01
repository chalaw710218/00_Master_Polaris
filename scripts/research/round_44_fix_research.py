# -*- coding: utf-8 -*-
"""
scripts/research/round_44_fix_research.py
第 44 輪更正研究程式：
使用修補後的 LawAll 條號切分門禁，全部摘句皆由程式直接從既有快照
（865beede9ff8.txt、10235c93e91b.txt）精確切出，絕不手動打字，再呼叫 add 入待簽章區：
1. 成藥及固有成方製劑管理辦法 第12條（第一句）
2. 藥事法 第8條第2項（僅取第二項）
3. 藥事法 第50條第1項（僅取第一句）
4. 藥事法 第65條（全文）
5. 藥事法 第91條第1項（第65條罰則，僅取第一項）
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
    return [re.sub(r"\s+", "", p) for p in re.split(r"\s{2,}|\n+", article_text.strip()) if p.strip()]

def first_sentence(para: str) -> str:
    idx = para.find("。")
    return para[:idx + 1] if idx != -1 else para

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
print("【第 44 輪更正研究開始】由程式自快照精確切出單條原文並重新入庫")
print("=" * 65)

url_prep = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030021"
url_pharma = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030001"

snap_prep_path = SNAP_DIR / "865beede9ff8.txt"
snap_pharma_path = SNAP_DIR / "10235c93e91b.txt"

text_prep = snap_prep_path.read_text(encoding="utf-8")
text_pharma = snap_pharma_path.read_text(encoding="utf-8")

# 1. 成藥及固有成方製劑管理辦法 第12條（只取第一句）
art_prep_12 = bkg.extract_lawall_article(text_prep, "12")
q_prep_12 = first_sentence(split_paragraphs(art_prep_12)[0])

# 2. 藥事法 第8條第2項（只取第2項）
art_pharma_8 = bkg.extract_lawall_article(text_pharma, "8")
q_pharma_8_2 = split_paragraphs(art_pharma_8)[1]

# 3. 藥事法 第50條第1項（只取第一句）
art_pharma_50 = bkg.extract_lawall_article(text_pharma, "50")
q_pharma_50_1 = first_sentence(split_paragraphs(art_pharma_50)[0])

# 4. 藥事法 第65條（全文）
art_pharma_65 = bkg.extract_lawall_article(text_pharma, "65")
q_pharma_65 = split_paragraphs(art_pharma_65)[0]

# 5. 藥事法 第91條第1項（第65條罰則，只取第1項）
art_pharma_91 = bkg.extract_lawall_article(text_pharma, "91")
q_pharma_91_1 = split_paragraphs(art_pharma_91)[0]

entries = [
    (
        "成藥及固有成方製劑管理辦法 第12條 成藥標籤仿單或包裝應標明甲類或乙類成藥",
        "成藥及固有成方製劑管理辦法 第12條",
        url_prep,
        q_prep_12,
    ),
    (
        "藥事法 第8條第2項 製劑分為醫師處方藥品指示藥品成藥及固有成方製劑",
        "藥事法 第8條第2項",
        url_pharma,
        q_pharma_8_2,
    ),
    (
        "藥事法 第50條第1項 須由醫師處方之藥品非經醫師處方不得調劑供應",
        "藥事法 第50條第1項",
        url_pharma,
        q_pharma_50_1,
    ),
    (
        "藥事法 第65條 非藥商不得為藥物廣告",
        "藥事法 第65條",
        url_pharma,
        q_pharma_65,
    ),
    (
        "藥事法 第91條第1項 違反第65條非藥商為藥物廣告處20萬至500萬罰鍰",
        "藥事法 第91條第1項",
        url_pharma,
        q_pharma_91_1,
    ),
]

add_ok = 0
add_rej = 0
results_summary = []

for title, source, url, quote in entries:
    print(f"\n[{source}] 程式自快照切出原文：")
    print(f"  「{quote}」 (長度: {len(quote)} 字)")
    code, out, err = run_gate_add(title, source, url, quote)
    if code == 0:
        print(f"  ✅ 入庫成功: {out}")
        add_ok += 1
        results_summary.append(f"{source}: OK")
    else:
        print(f"  ❌ 入庫拒絕: {err or out}")
        add_rej += 1
        results_summary.append(f"{source}: REJECTED ({err or out})")

now_end = datetime.datetime.now(tz)

ledger_entry = {
    "round": 44,
    "sub_action": "correction",
    "topic": "更正第 44 輪：修補 LawAll 條號切分門禁並重新自快照切出 5 條藥事法規入待簽章區",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "prep_law_url": url_prep,
    "prep_snapshot_file": snap_prep_path.name,
    "pharma_law_url": url_pharma,
    "pharma_snapshot_file": snap_pharma_path.name,
    "note": "更正第 44 輪：修補 bionic_knowledge_gate.py LawAll 全文頁條號切分漏洞並新增 case_035/036；退回誤植之 3 條並由程式直接從快照 865beede9ff8.txt 與 10235c93e91b.txt 切出成藥辦法§12、藥事法§8第2項、§50第1項、§65、§91第1項重新入待簽章區（" + "；".join(results_summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加更正第 44 輪紀錄。")
print("=" * 65)
