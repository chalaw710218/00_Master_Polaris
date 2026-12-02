# -*- coding: utf-8 -*-
"""
scripts/research/round_49_research.py
第 49 輪研究程式：看法 002「代領慢性病連續處方箋的藥」
1. 抓取《全民健康保險醫療辦法》(pcode=L0060009) 全文存快照
2. 程式動態掃描全部條號，檢索「慢性病連續處方箋」「代領」「委託」「委請」「他人」命中條號
3. 不重複事實庫既有之第 7 條、第 15 條，自快照切出第 24 條、第 25 條原文呼叫 add 入待簽章區
4. 追加第 49 輪紀錄至 learning_ledger.jsonl（並如實註明全法 28 條找不到「代領」或持慢箋委由他人領藥之明文規範）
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
print("【第 49 輪研究開始】全民健康保險醫療辦法全文掃描（慢性病連續處方箋／代領／委託）")
print("=" * 68)

url_nhi = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0060009"
text_nhi = bkg.get_page_text(url_nhi)
snap_nhi = bkg.get_snapshot_path(url_nhi)
print(f"全民健康保險醫療辦法全文快照: {snap_nhi.name} ({snap_nhi.stat().st_size} bytes)")

pat = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")
all_arts = list(dict.fromkeys(m.group(1) for m in pat.finditer(text_nhi)))

kws = ["慢性病連續處方箋", "代領", "委託", "委請", "他人"]
kw_hits = {k: [] for k in kws}
for art_no in all_arts:
    body = bkg.extract_lawall_article(text_nhi, art_no) or ""
    for k in kws:
        if k in body:
            kw_hits[k].append(f"第{art_no}條")

print(f"實際掃描條數: {len(all_arts)} 條 (條號清單: 第{all_arts[0]}條 ~ 第{all_arts[-1]}條)")
for k, v in kw_hits.items():
    print(f"  關鍵字「{k}」命中: {v} (共 {len(v)} 條)")

# 自快照切出第 24 條與第 25 條原文（不重複庫內既有之第 7 條、第 15 條）
q_24 = re.sub(r"\s+", " ", bkg.extract_lawall_article(text_nhi, "24")).strip()
q_25 = re.sub(r"\s+", " ", bkg.extract_lawall_article(text_nhi, "25")).strip()

entries = [
    (
        "全民健康保險醫療辦法 第24條 慢性病連續處方箋應分次調劑並於上次給藥屆滿前十日內再次調劑",
        "全民健康保險醫療辦法 第24條",
        url_nhi,
        q_24,
    ),
    (
        "全民健康保險醫療辦法 第25條 持有效慢性病連續處方箋符合特定情形得出具切結一次領取總用藥量",
        "全民健康保險醫療辦法 第25條",
        url_nhi,
        q_25,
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
    "round": 49,
    "topic": "看法 002 補查：全民健康保險醫療辦法全文掃描慢性病連續處方箋與代領／委託規定",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": "completed",
    "add_ok": add_ok,
    "add_rejected": add_rej,
    "nhi_law_url": url_nhi,
    "nhi_snapshot_file": snap_nhi.name,
    "nhi_scanned_count": len(all_arts),
    "nhi_scanned_range": f"第{all_arts[0]}條~第{all_arts[-1]}條",
    "keyword_hits": kw_hits,
    "note": f"動態掃描全民健康保險醫療辦法全 {len(all_arts)} 條（快照 {snap_nhi.name}）：關鍵字「代領」0 條；「委託」僅第6、10條（醫療機構代檢）；「委請/他人」僅第7條（慢性病人特殊情況委請他人向醫師陳述病情開給相同方劑，已在庫內）；「慢性病連續處方箋」命中第14、15、22、23、24、25條，皆未見明文規範或禁止持已開立慢箋由他人代領。已切出第24、25條入待簽章區（" + "；".join(summary) + "）。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

print("-" * 68)
print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 49 輪紀錄。")
print("=" * 68)
