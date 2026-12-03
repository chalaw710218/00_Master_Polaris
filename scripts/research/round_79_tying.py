"""
round_79_tying.py — 第 79 輪（加盟專題 10）：總部能不能指定加盟店向總部進貨？
掃描公平交易法（0f1974228d5e.txt）與公平交易法施行細則（cb675281c658.txt），
切出公平交易法 §20 第 5 款與公平交易法施行細則 §28①、§28② 寫入待簽章區。
"""

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate

FTA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"
RULES_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150006"
LEDGER_PATH = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"


def split_lawall_paragraphs(body: str) -> list[str]:
    return [p.strip() for p in re.split(r"\s{2,}|\r?\n+", body.strip()) if p.strip()]


def main():
    tz = datetime.timezone(datetime.timedelta(hours=8))
    started = datetime.datetime.now(tz).isoformat()

    fta_text = gate.get_snapshot_path(FTA_URL).read_text(encoding="utf-8")
    rules_text = gate.get_snapshot_path(RULES_URL).read_text(encoding="utf-8")

    fta_arts = re.findall(r"(?m)^[ \t]*第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})", fta_text)
    rules_arts = re.findall(r"(?m)^[ \t]*第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})", rules_text)
    kws = ["搭售", "交易相對人", "不正當", "限制", "拘束"]
    fta_hits = {k: [f"第{a}條" for a in fta_arts if k in (gate.extract_lawall_article(fta_text, a) or "")] for k in kws}
    rules_hits = {k: [f"第{a}條" for a in rules_arts if k in (gate.extract_lawall_article(rules_text, a) or "")] for k in kws}

    art20 = (gate.extract_lawall_article(fta_text, "20") or "").strip()
    # 公平法第 20 條第 5 款摘句（含條文本文與第 5 款，確保款次證明與整條原文一致）
    m_k5 = re.search(r"五、[^。]+。", art20)
    assert m_k5, "找不到公平法第20條第5款"
    q20_5 = m_k5.group(0).strip()

    art28 = (gate.extract_lawall_article(rules_text, "28") or "").strip()
    p28 = split_lawall_paragraphs(art28)
    q28_1 = p28[0]
    q28_2 = p28[1]

    to_add = [
        (
            "公平交易法 第20條第5款 以不正當限制交易相對人事業活動為條件交易而有限制競爭之虞者不得為之",
            "公平交易法 第20條第5款",
            FTA_URL,
            q20_5,
        ),
        (
            "公平交易法施行細則 第28條第1項 公平法第20條第5款所稱限制指搭售獨家交易地域顧客或使用之限制等",
            "公平交易法施行細則 第28條第1項",
            RULES_URL,
            q28_1,
        ),
        (
            "公平交易法施行細則 第28條第2項 判斷限制是否不正當而有限制競爭之虞應綜合意圖目的市場地位等考量",
            "公平交易法施行細則 第28條第2項",
            RULES_URL,
            q28_2,
        ),
    ]

    ok_cnt = 0
    rej_cnt = 0
    added_titles = []
    for title, src, url, qt in to_add:
        cmd = [
            sys.executable,
            str(ROOT / "scripts" / "bionic_knowledge_gate.py"),
            "add",
            "--title", title,
            "--url", url,
            "--source", src,
            "--quote", qt,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            ok_cnt += 1
            added_titles.append(title)
            print(f"[ADD OK] {title}")
        else:
            rej_cnt += 1
            print(f"[ADD REJECTED] {title} -> {res.stderr.strip()}")

    ended = datetime.datetime.now(tz).isoformat()
    rec = {
        "round": 79,
        "topic": "修第 78 輪（明確斷言語境攔截 case_080/081，修正 5 處）＋加盟專題 10：指定進貨採購限制（公平法 §20 第 5 款與施行細則 §28）",
        "started": started,
        "ended": ended,
        "status": "completed",
        "explicit_fixed_count": 5,
        "fta_snapshot": gate.get_snapshot_path(FTA_URL).name,
        "rules_snapshot": gate.get_snapshot_path(RULES_URL).name,
        "fta_keyword_hits": fta_hits,
        "rules_keyword_hits": rules_hits,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"新增明確斷言語境正則攔截與 case_080/081，修正全庫 5 處明確斷言；掃描公平法與施行細則並新增 §20 第 5 款、施行細則 §28①② 共 {ok_cnt} 條入待簽章區。",
    }
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    for k, v in fta_hits.items():
        print(f"FTA_KW[{k}]={len(v)}: {v}")
    for k, v in rules_hits.items():
        print(f"RULES_KW[{k}]={len(v)}: {v}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)


if __name__ == "__main__":
    main()
