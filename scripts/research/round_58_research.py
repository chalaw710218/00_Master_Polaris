"""第 58 輪研究：專員弄壞或弄丟客戶的東西，誰要賠？
1. 抓取《民法》（pcode=B0000001）全文快照，一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，
   只掃描並驗證第 224、535、544、188、189 條。
2. 自快照切出第 224、535、544、188 第 3 項、189 條共 5 條 add 進待簽章區，
   並追加 learning_ledger.jsonl 第 58 輪紀錄。
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"
URL_CC = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001"


def split_paras(raw: str) -> list[str]:
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\s{2,}|\n+", raw.strip()) if p.strip()]


def run_add(title: str, source: str, quote: str) -> tuple[bool, str]:
    r = subprocess.run(
        [
            sys.executable,
            str(GATE),
            "add",
            "--title",
            title,
            "--source",
            source,
            "--url",
            URL_CC,
            "--quote",
            quote,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return r.returncode == 0, (r.stdout + "\n" + r.stderr).strip()


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    print("=" * 72)
    print("【第 58 輪研究開始】民法第 224、535、544、188、189 條切割驗證與入庫")
    print("=" * 72)

    txt = gate.get_page_text(URL_CC)
    snap = gate.get_snapshot_path(URL_CC).name
    print(f"[民法] 快照: {snap} (len={len(txt)})")

    extracted = {}
    previews = {}
    for a in ["224", "535", "544", "188", "189"]:
        raw = gate.extract_lawall_article(txt, a)
        if not raw:
            print(f"ERROR: 無法切出民法第 {a} 條", file=sys.stderr)
            return 1
        clean = re.sub(r"\s+", " ", raw).strip()
        extracted[a] = raw
        previews[f"第{a}條"] = clean[:20]
        print(f"  第{a}條 | 長度={len(clean)} | 前20字:「{clean[:20]}」")

    p188 = split_paras(extracted["188"])
    if len(p188) < 3:
        print("ERROR: 民法第 188 條項數不足", file=sys.stderr)
        return 1

    targets = [
        (
            "民法 第224條 債務人之代理人或使用人關於債之履行有故意或過失時債務人負同一責任",
            "民法 第224條",
            re.sub(r"\s+", " ", extracted["224"]).strip(),
        ),
        (
            "民法 第535條 受任人處理有償委任事務應以善良管理人之注意為之",
            "民法 第535條",
            re.sub(r"\s+", " ", extracted["535"]).strip(),
        ),
        (
            "民法 第544條 受任人因處理委任事務有過失或逾越權限致生損害對委任人負賠償之責",
            "民法 第544條",
            re.sub(r"\s+", " ", extracted["544"]).strip(),
        ),
        (
            "民法 第188條第3項 僱用人賠償損害時對於為侵權行為之受僱人有求償權",
            "民法 第188條第3項",
            p188[2],
        ),
        (
            "民法 第189條 承攬人執行承攬事項不法侵害他人權利定作人原則不負賠償責任但定作或指示有過失者不在此限",
            "民法 第189條",
            re.sub(r"\s+", " ", extracted["189"]).strip(),
        ),
    ]

    add_ok = 0
    add_rej = 0
    added_titles = []
    results = []
    for title, src, quote in targets:
        print(f"\n[{src}] ({len(quote)} 字)：「{quote[:80]}{'...' if len(quote) > 80 else ''}」")
        ok, out = run_add(title, src, quote)
        if ok:
            add_ok += 1
            added_titles.append(title)
            results.append(f"{src}: OK")
            print(f"  ✅ {out}")
        else:
            add_rej += 1
            results.append(f"{src}: REJECTED")
            print(f"  ❌ {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 58,
        "topic": "專員弄壞或弄丟客戶東西之賠償責任（民法 §224、§535、§544、§188、§189）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "civil_code_snapshot": snap,
        "article_previews": previews,
        "added_titles": added_titles,
        "note": f"使用 extract_lawall_article 切出民法第 224、535、544、188、189 條（快照 {snap}），成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 58 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
