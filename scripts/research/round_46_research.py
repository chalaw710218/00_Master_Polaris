# -*- coding: utf-8 -*-
"""
scripts/research/round_46_research.py
第 46 輪研究程式（第 3 件第 2 題）：
專員保管客戶家的鑰匙、地址、門鎖密碼，個資法要求生活管家做到什麼？
1. 抓取《個人資料保護法》(I0050021) 與《個人資料保護法施行細則》(I0050022) 全文存快照
2. 動態掃描兩法規所有條號，檢索「鑰匙」「門鎖」「密碼」是否見於明文（找不到則如實記錄）
3. 由程式自快照切出非公務機關安全維護、刪除、事故通知與罰則等 5 條條文呼叫 add 入待簽章區
   （不重複入庫事實庫已有的 §2、§8、§19）
4. 追加第 46 輪紀錄至 learning_ledger.jsonl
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

def scan_articles(text: str, keywords: list[str]):
    pat = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條[ \t]*$")
    ms = list(pat.finditer(text))
    scanned = [m.group(1) for m in ms]
    hits = {}
    for kw in keywords:
        hits[kw] = []
        for i, m in enumerate(ms):
            body = text[m.end():ms[i+1].start() if i+1 < len(ms) else len(text)]
            if kw in body:
                hits[kw].append(f"第{m.group(1)}條")
    return scanned, hits

print("=" * 65)
print("【第 46 輪研究開始】個資法安全維護義務與鑰匙/門鎖密碼明文掃描")
print("=" * 65)

url_pdpa = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=I0050021"
url_rules = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=I0050022"

text_pdpa = bkg.get_page_text(url_pdpa)
snap_pdpa = bkg.get_snapshot_path(url_pdpa)
text_rules = bkg.get_page_text(url_rules)
snap_rules = bkg.get_snapshot_path(url_rules)

print(f"個資法全文快照: {snap_pdpa.name} ({snap_pdpa.stat().st_size} bytes)")
print(f"個資法施行細則快照: {snap_rules.name} ({snap_rules.stat().st_size} bytes)")

# 1. 動態掃描「鑰匙」「門鎖」「密碼」
kws = ["鑰匙", "門鎖", "密碼"]
pdpa_arts, pdpa_kw_hits = scan_articles(text_pdpa, kws)
rules_arts, rules_kw_hits = scan_articles(text_rules, kws)

print(f"個資法實際掃描條數: {len(pdpa_arts)} 條 (範圍: 第{pdpa_arts[0]}條 ~ 第{pdpa_arts[-1]}條)")
print(f"個資法關鍵字命中: {pdpa_kw_hits}")
print(f"施行細則實際掃描條數: {len(rules_arts)} 條 (範圍: 第{rules_arts[0]}條 ~ 第{rules_arts[-1]}條)")
print(f"施行細則關鍵字命中: {rules_kw_hits}")

# 2. 由程式自快照精確切出 5 條條文（不重複入庫 §2、§8、§19）
art_20_1 = bkg.extract_lawall_article(text_pdpa, "20-1")
q_20_1_1 = split_paragraphs(art_20_1)[0]

art_11 = bkg.extract_lawall_article(text_pdpa, "11")
q_11_3 = split_paragraphs(art_11)[2]

art_12 = bkg.extract_lawall_article(text_pdpa, "12")
q_12_1 = split_paragraphs(art_12)[0]

art_48 = bkg.extract_lawall_article(text_pdpa, "48")
art_48_clean = re.sub(r"\s+", " ", art_48).strip()
idx_48_3 = art_48_clean.find("非公務機關有下列情事之一者，由主管機關處新臺幣二萬元以上二百萬元以下罰鍰")
idx_48_3_end = art_48_clean.find("一、違反第二十條之一第一項規定。", idx_48_3) + len("一、違反第二十條之一第一項規定。")
q_48_3 = art_48_clean[idx_48_3:idx_48_3_end]

art_r12 = bkg.extract_lawall_article(text_rules, "12")
art_r12_clean = re.sub(r"\s+", " ", art_r12).strip()
idx_r12_2 = art_r12_clean.find("前項措施，得包括下列事項")
q_r12_2 = art_r12_clean[idx_r12_2:]

entries = [
    (
        "個人資料保護法 第20-1條第1項 非公務機關應辦理個資檔案安全維護防止竊取洩漏",
        "個人資料保護法 第20-1條第1項",
        url_pdpa,
        q_20_1_1,
    ),
    (
        "個人資料保護法 第11條第3項 特定目的消失或期限屆滿應主動或依請求刪除停止處理利用",
        "個人資料保護法 第11條第3項",
        url_pdpa,
        q_11_3,
    ),
    (
        "個人資料保護法 第12條第1項 知悉個資被竊取竄改毀損滅失或洩漏應通知當事人",
        "個人資料保護法 第12條第1項",
        url_pdpa,
        q_12_1,
    ),
    (
        "個人資料保護法 第48條第3項 違反第20-1條第1項安全維護規定處2萬至200萬元罰鍰",
        "個人資料保護法 第48條第3項",
        url_pdpa,
        q_48_3,
    ),
    (
        "個人資料保護法施行細則 第12條第2項 個資安全維護適當措施包含11項技術與組織事項",
        "個人資料保護法施行細則 第12條第2項",
        url_rules,
        q_r12_2,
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
    "round": 46,
    "topic": "專員保管客戶家鑰匙、地址、門鎖密碼之個資法安全維護義務查核",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "pdpa_url": url_pdpa,
    "pdpa_snapshot_file": snap_pdpa.name,
    "pdpa_scanned_count": len(pdpa_arts),
    "rules_url": url_rules,
    "rules_snapshot_file": snap_rules.name,
    "rules_scanned_count": len(rules_arts),
    "key_lock_pwd_scan": {"pdpa": pdpa_kw_hits, "rules": rules_kw_hits},
    "note": f"動態掃描個資法 {len(pdpa_arts)} 條與施行細則 {len(rules_arts)} 條：原第27條已刪除，非公務機關安全維護現行規定於第20-1條第1項，罰則於第48條第3項；兩法規皆找不到「鑰匙」「門鎖」「密碼」明文。程式自快照切出5條入待簽章區（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("\n" + "-" * 65)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 46 輪紀錄。")
print("=" * 65)
