"""第 69 輪研究腳本（加盟專題 4：加盟店出事，總部要不要負責？）。
1. 從民法快照（2a547148a1b9.txt）切出 §169（表見代理）、§103（代理效力）add 入待簽章區（§188 已在事實庫，不重複 add）。
2. 程式掃描事實庫、加盟處理原則快照（ce6c845d1378.txt）與消保法快照（f052ff34ba62.txt），
   查核「加盟」「連帶」「表見」之直接規定。
3. 更新加盟資訊揭露檢查表（新增「加盟店對外標示獨立經營」第 12 項），並追加 learning_ledger.jsonl 第 69 輪紀錄。
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import bionic_knowledge_gate as gate  # noqa: E402
import round_66_fix  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"

CIVIL_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001"
CPA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0170001"
FTC_URL = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795"
ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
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
            url,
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

    # 1. 掃描三來源找「加盟」「連帶」「表見」
    fb_txt = gate.FACT_BANK_PATH.read_text(encoding="utf-8")
    ftc_txt = unicodedata.normalize("NFKC", gate.get_page_text(FTC_URL))
    cpa_txt = gate.get_page_text(CPA_URL)
    cpa_snap = gate.get_snapshot_path(CPA_URL).name
    cpa_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(cpa_txt)))

    scan_res = {}
    for kw in ["加盟", "連帶", "表見"]:
        cpa_hits = [f"第{a}條" for a in cpa_arts if kw in (gate.extract_lawall_article(cpa_txt, a) or "")]
        scan_res[kw] = {
            "fact_bank_count": fb_txt.count(kw),
            "ftc_principles_count": ftc_txt.count(kw),
            "cpa_articles": cpa_hits,
        }

    # 2. 切出民法 §169、§103（§188 已在事實庫不重複 add）
    civil_txt = gate.get_page_text(CIVIL_URL)
    civil_snap = gate.get_snapshot_path(CIVIL_URL).name
    q_169 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "169") or "").strip()
    q_103 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "103") or "").strip()
    print("[民法 第169條]", q_169)
    print("[民法 第103條]", q_103)

    targets = [
        ("民法 第169條 表見代理：表示授與代理權或知他人表示為代理人而不反對對第三人負授權人責任但第三人明知或可得而知者除外", "民法 第169條", CIVIL_URL, q_169),
        ("民法 第103條 代理人於代理權限內以本人名義所為之意思表示直接對本人發生效力", "民法 第103條", CIVIL_URL, q_103),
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
            print(f"[ADD OK] {title}")
        else:
            rej_cnt += 1
            details.append(f"{source}: REJECTED")
            print(f"[ADD REJECT] {title} -> {out}")

    round_66_fix.generate_checklist()

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 69,
        "topic": "加盟專題 4：加盟店出事總部責任（民法 §169 表見代理、§103、§188 與三來源掃描）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "civil_snapshot": civil_snap,
        "cpa_snapshot": cpa_snap,
        "scan_results": scan_res,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"掃描事實庫、加盟處理原則（ce6c845d1378.txt）與消保法（{cpa_snap}）查核「加盟」「連帶」「表見」；切出民法 §169、§103 寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（§188 已在事實庫未重複 add）；更新加盟資訊揭露檢查表新增「加盟店對外標示獨立經營」項。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"SCAN_SOURCES: fact_bank + ce6c845d1378.txt + {cpa_snap} ({len(cpa_arts)} 條)")
    for kw, info in scan_res.items():
        print(f"KW_SCAN[{kw}]: 事實庫={info['fact_bank_count']}處 | 加盟處理原則={info['ftc_principles_count']}處 | 消保法={len(info['cpa_articles'])}條 {info['cpa_articles']}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
