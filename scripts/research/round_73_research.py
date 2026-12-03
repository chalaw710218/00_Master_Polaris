"""第 73 輪研究腳本（加盟專題 7：加盟店退場時包月客戶善後——民法 §294、§300、§301）。"""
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
CIVIL_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001"


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, str(GATE), "add", "--title", title, "--source", source, "--url", url, "--quote", quote],
        capture_output=True, text=True, encoding="utf-8",
    )
    return r.returncode == 0, (r.stdout + "\n" + r.stderr).strip()


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    civil_txt = gate.get_page_text(CIVIL_URL)
    civil_snap = gate.get_snapshot_path(CIVIL_URL).name

    q_294 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "294") or "").strip()
    q_300 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "300") or "").strip()
    q_301 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "301") or "").strip()

    targets = [
        ("民法 第294條 債權人得將債權讓與第三人但性質或特約不得讓與或禁止扣押者除外", "民法 第294條", CIVIL_URL, q_294),
        ("民法 第300條 第三人與債權人訂立契約承擔債務人之債務於契約成立時移轉於承擔人", "民法 第300條", CIVIL_URL, q_300),
        ("民法 第301條 第三人與債務人訂立契約承擔其債務非經債權人承認對債權人不生效力", "民法 第301條", CIVIL_URL, q_301),
    ]

    ok_cnt = 0
    rej_cnt = 0
    added_titles: list[str] = []
    details: list[str] = []
    for title, source, url, quote in targets:
        ok, out = run_add(title, source, url, quote)
        if ok:
            ok_cnt += 1
            added_titles.append(title)
            details.append(f"{source}: OK")
            print(f"[ADD OK] {title} | 前20字: {quote[:20]}")
        else:
            rej_cnt += 1
            details.append(f"{source}: REJECTED")
            print(f"[ADD REJECT] {title} -> {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 73,
        "topic": "修第 72 輪（過度斷言程式攔截 case_071/072）＋加盟專題 7：加盟店退場包月客戶善後（民法 §294、§300、§301）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "civil_snapshot": civil_snap,
        "overclaim_fixed_count": 2,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"建立 verify_opinions_fields.py 攔截過度斷言字詞（新增 case_071/072，消除 2 處「高度可能」）；切出民法 §294、§300、§301（快照 {civil_snap}）寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
