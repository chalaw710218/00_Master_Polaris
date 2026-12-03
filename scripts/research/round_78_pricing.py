"""
round_78_pricing.py — 第 78 輪（加盟專題 9）：總部能不能規定加盟店的服務價格？
掃描公平交易法（0f1974228d5e.txt）與公平交易法施行細則（J0150006，cb675281c658.txt），
切出公平交易法 §19①、§19②、§40① 與公平交易法施行細則 §25 寫入待簽章區。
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
    """依 LawAll 條文雙空白或換行切分項次。"""
    parts = [p.strip() for p in re.split(r"\s{2,}|\r?\n+", body.strip()) if p.strip()]
    return parts


def main():
    tz = datetime.timezone(datetime.timedelta(hours=8))
    started = datetime.datetime.now(tz).isoformat()

    fta_text = gate.get_snapshot_path(FTA_URL).read_text(encoding="utf-8")
    rules_text = gate.get_page_text(RULES_URL)
    ok_r, st_r = gate.has_regulation_content(rules_text)

    fta_arts = re.findall(r"(?m)^[ \t]*第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})", fta_text)
    fta_kws = ["轉售價格", "價格", "限制", "正當理由", "拘束"]
    fta_hits = {k: [f"第{a}條" for a in fta_arts if k in (gate.extract_lawall_article(fta_text, a) or "")] for k in fta_kws}

    rules_arts = re.findall(r"(?m)^[ \t]*第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})", rules_text)
    rules_kws = ["十九條", "正當理由", "建議", "最高", "固定"]
    rules_hits = {k: [f"第{a}條" for a in rules_arts if k in (gate.extract_lawall_article(rules_text, a) or "")] for k in rules_kws}

    art19 = gate.extract_lawall_article(fta_text, "19") or ""
    p19 = split_lawall_paragraphs(art19)
    q19_1 = p19[0]
    q19_2 = p19[1]

    art40 = gate.extract_lawall_article(fta_text, "40") or ""
    p40 = split_lawall_paragraphs(art40)
    q40_1 = p40[0]

    art25_rules = (gate.extract_lawall_article(rules_text, "25") or "").strip()

    to_add = [
        (
            "公平交易法 第19條第1項 事業不得限制交易相對人轉售價格但有正當理由者不在此限",
            "公平交易法 第19條第1項",
            FTA_URL,
            q19_1,
        ),
        (
            "公平交易法 第19條第2項 禁止限制轉售價格規定於事業之服務準用之",
            "公平交易法 第19條第2項",
            FTA_URL,
            q19_2,
        ),
        (
            "公平交易法 第40條第1項 違反第19條限制轉售價格得限期改正並處10萬至5000萬元罰鍰按次加重",
            "公平交易法 第40條第1項",
            FTA_URL,
            q40_1,
        ),
        (
            "公平交易法施行細則 第25條 公平法第19條第1項但書正當理由應審酌五款競爭考量因素",
            "公平交易法施行細則 第25條",
            RULES_URL,
            art25_rules,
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
        "round": 78,
        "topic": "加盟專題 9：總部規定加盟店服務價格（公平交易法 §19①②、§40① 與公平交易法施行細則 §25）",
        "started": started,
        "ended": ended,
        "status": "completed",
        "fta_snapshot": gate.get_snapshot_path(FTA_URL).name,
        "fta_scanned_count": len(fta_arts),
        "fta_keyword_hits": fta_hits,
        "rules_url": RULES_URL,
        "rules_snapshot": gate.get_snapshot_path(RULES_URL).name,
        "rules_status": st_r,
        "rules_scanned_count": len(rules_arts),
        "rules_keyword_hits": rules_hits,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"掃描公平交易法（{len(fta_arts)} 條）與公平交易法施行細則（{len(rules_arts)} 條），寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條。",
    }
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"FTA_SNAP: {gate.get_snapshot_path(FTA_URL).name} | 條數: {len(fta_arts)}")
    for k, v in fta_hits.items():
        print(f"FTA_KW[{k}]={len(v)}: {v}")
    print(f"RULES_SNAP: {gate.get_snapshot_path(RULES_URL).name} | 狀態: {st_r} | 條數: {len(rules_arts)}")
    for k, v in rules_hits.items():
        print(f"RULES_KW[{k}]={len(v)}: {v}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)


if __name__ == "__main__":
    main()
