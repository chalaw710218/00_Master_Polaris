"""第 59 輪研究：補查承攬內部求償依據——民法 §227（不完全給付）與 §495（承攬人瑕疵損害賠償）。
一律自民法快照 2a547148a1b9.txt 呼叫 bionic_knowledge_gate.extract_lawall_article 切出原文並 add 入待簽章區，
追加 learning_ledger.jsonl 第 59 輪紀錄。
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


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    txt = gate.get_page_text(URL_CC)
    snap = gate.get_snapshot_path(URL_CC).name

    q227 = re.sub(r"\s+", " ", gate.extract_lawall_article(txt, "227") or "").strip()
    q495 = re.sub(r"\s+", " ", gate.extract_lawall_article(txt, "495") or "").strip()
    if not (q227 and q495):
        print("ERROR: 無法切出民法 §227 或 §495", file=sys.stderr)
        return 1

    targets = [
        (
            "民法 第227條 因可歸責於債務人之事由致不完全給付而生損害債權人得請求賠償",
            "民法 第227條",
            q227,
        ),
        (
            "民法 第495條 因可歸責於承攬人之事由致工作發生瑕疵定作人得請求損害賠償",
            "民法 第495條",
            q495,
        ),
    ]

    add_ok = 0
    add_rej = 0
    results = []
    for title, src, quote in targets:
        print(f"[{src}] ({len(quote)} 字)：「{quote}」")
        r = subprocess.run(
            [sys.executable, str(GATE), "add", "--title", title, "--source", src, "--url", URL_CC, "--quote", quote],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        out = (r.stdout + "\n" + r.stderr).strip()
        if r.returncode == 0:
            add_ok += 1
            results.append(f"{src}: OK")
            print(f"  ✅ {out}")
        else:
            add_rej += 1
            results.append(f"{src}: REJECTED")
            print(f"  ❌ {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 59,
        "topic": "門禁防同條重複入庫升級（case_055/056）與補查民法 §227、§495 承攬內部求償依據",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "civil_code_snapshot": snap,
        "note": f"升級門禁以（法規名稱, 條號, 項號）阻擋同條重複入庫並於 check 輸出重複／重疊警告；退回待簽區重複之民法 §224；切出並入庫民法 §227、§495（{'；'.join(results)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
