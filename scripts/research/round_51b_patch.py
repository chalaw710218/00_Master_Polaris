"""第 51 輪補件：
1. reject 原待簽章區合併之「公平交易法 第21條 服務準用不實廣告禁止規定及廣告薦證者連帶損害賠償責任」
2. 分別 add 公平交易法 第21條第2項、第21條第4項、第21條第5項、第21條第6項（標題均標明項次）
3. 追加 learning_ledger.jsonl 第 51 輪 supplement 紀錄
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
PENDING = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "00_待簽章區.md"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"
URL_FT = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()

    # 1. reject 合併條目
    old_title = "公平交易法 第21條 服務準用不實廣告禁止規定及廣告薦證者連帶損害賠償責任"
    pending_text = PENDING.read_text(encoding="utf-8")
    titles = [l[4:].strip() for l in pending_text.splitlines() if l.startswith("### ")]
    if old_title in titles:
        idx = titles.index(old_title) + 1
        r = subprocess.run(
            [
                sys.executable,
                str(GATE),
                "reject",
                "--index",
                str(idx),
                "--reason",
                "標題未標明第4項與第5項，依靠的指示退回改為第4項、第5項各 add 一條",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        print((r.stdout + "\n" + r.stderr).strip())
        if r.returncode != 0:
            return r.returncode

    # 2. 自快照切出 §21 第 2、4、5、6 項
    text_ft = gate.get_page_text(URL_FT)
    raw_21 = gate.extract_lawall_article(text_ft, "21") or ""
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\s{2,}|\n+", raw_21.strip()) if p.strip()]
    if len(paras) < 6:
        print(f"ERROR: 第21條切出項數不足 ({len(paras)})", file=sys.stderr)
        return 1

    q2 = paras[1]
    q4 = paras[3]
    q5 = paras[4]
    q6 = paras[5]

    targets = [
        (
            "公平交易法 第21條第2項 與商品相關足以影響交易決定之事項包含價格數量品質內容等",
            "公平交易法 第21條第2項",
            q2,
        ),
        (
            "公平交易法 第21條第4項 前三項不實廣告禁止規定於事業之服務準用之",
            "公平交易法 第21條第4項",
            q4,
        ),
        (
            "公平交易法 第21條第5項 廣告代理業媒體業及廣告薦證者之連帶損害賠償責任與素人十倍上限",
            "公平交易法 第21條第5項",
            q5,
        ),
        (
            "公平交易法 第21條第6項 廣告薦證者指廣告主以外於廣告中反映意見信賴發現或體驗之人或機構",
            "公平交易法 第21條第6項",
            q6,
        ),
    ]

    add_ok = 0
    add_rej = 0
    results = []
    for title, source, quote in targets:
        print(f"\n[{source}] ({len(quote)} 字)：「{quote}」")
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
                URL_FT,
                "--quote",
                quote,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        out = (r.stdout + "\n" + r.stderr).strip()
        if r.returncode == 0:
            add_ok += 1
            results.append(f"{source}: OK")
            print(f"  ✅ {out}")
        else:
            add_rej += 1
            results.append(f"{source}: REJECTED")
            print(f"  ❌ {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 51,
        "sub_action": "supplement",
        "topic": "補齊第 51 輪：退回合併之公平法 §21，分別補入 §21 第 2、4、5、6 項",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "note": f"依靠的指示退回合併之公平交易法 §21，分別切出並入庫第 2、4、5、6 項（{'；'.join(results)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 68)
    print(f"第 51 輪補件完成：add_ok={add_ok}, add_rejected={add_rej}")
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
