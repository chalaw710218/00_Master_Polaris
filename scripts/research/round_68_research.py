"""第 68 輪研究腳本（加盟專題 3：營業秘密與防單幹）。
1. 抓取《營業秘密法》（pcode=J0080028）全文快照，一律呼叫 gate.extract_lawall_article 切條文，
   掃描：「營業秘密」「合理保密措施」「侵害」「損害賠償」「契約」。
2. 程式掃描事實庫、加盟處理原則快照（ce6c845d1378.txt）與公平交易法快照（0f1974228d5e.txt）確認有無競業禁止直接規定。
3. 切出營業秘密法 §2、§10、§11、§12、§13 與民法 §247-1 共 6 條 add 入待簽章區。
4. 更新加盟資訊揭露檢查表第 7 項提醒與法規依據，並追加 learning_ledger.jsonl 第 68 輪紀錄。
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

TS_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0080028"
CIVIL_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001"
FTA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"
FTC_URL = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795"
KEYWORDS = ["營業秘密", "合理保密措施", "侵害", "損害賠償", "契約"]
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
    ts_txt = gate.get_page_text(TS_URL)
    ts_snap = gate.get_snapshot_path(TS_URL).name
    ok_ts, state_ts = gate.has_regulation_content(ts_txt)
    arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(ts_txt)))

    hits = {k: [] for k in KEYWORDS}
    for a in arts:
        body = gate.extract_lawall_article(ts_txt, a) or ""
        for k in KEYWORDS:
            if k in body:
                hits[k].append(f"第{a}條")

    # 競業禁止直接規定掃描
    fb_txt = gate.FACT_BANK_PATH.read_text(encoding="utf-8")
    ftc_txt = unicodedata.normalize("NFKC", gate.get_page_text(FTC_URL))
    fta_txt = gate.get_page_text(FTA_URL)
    fta_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(fta_txt)))
    nc_scan = {}
    for kw in ["競業", "競業禁止", "同區域"]:
        nc_scan[kw] = {
            "fact_bank": fb_txt.count(kw),
            "ftc_principles": ftc_txt.count(kw),
            "fair_trade_act_articles": [f"第{a}條" for a in fta_arts if kw in (gate.extract_lawall_article(fta_txt, a) or "")],
        }

    civil_txt = gate.get_page_text(CIVIL_URL)

    q_ts2 = re.sub(r"\s+", " ", gate.extract_lawall_article(ts_txt, "2") or "").strip()
    q_ts10 = re.sub(r"\s+", " ", gate.extract_lawall_article(ts_txt, "10") or "").strip()
    q_ts11 = re.sub(r"\s+", " ", gate.extract_lawall_article(ts_txt, "11") or "").strip()
    q_ts12 = re.sub(r"\s+", " ", gate.extract_lawall_article(ts_txt, "12") or "").strip()
    q_ts13 = re.sub(r"\s+", " ", gate.extract_lawall_article(ts_txt, "13") or "").strip()
    q_c247_1 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "247-1") or "").strip()

    targets = [
        ("營業秘密法 第2條 營業秘密定義及非一般所知具經濟價值與合理保密措施三要件", "營業秘密法 第2條", TS_URL, q_ts2),
        ("營業秘密法 第10條 侵害營業秘密之五款行為態樣與不正當方法定義", "營業秘密法 第10條", TS_URL, q_ts10),
        ("營業秘密法 第11條 營業秘密受侵害之排除防止與銷燬必要處置請求權", "營業秘密法 第11條", TS_URL, q_ts11),
        ("營業秘密法 第12條 故意或過失侵害營業秘密之損害賠償連帶責任與二年十年時效", "營業秘密法 第12條", TS_URL, q_ts12),
        ("營業秘密法 第13條 侵害營業秘密損害賠償計算方式及故意侵害三倍以下酌定賠償", "營業秘密法 第13條", TS_URL, q_ts13),
        ("民法 第247-1條 定型化契約條款免責加重責任限制權利或重大不利益顯失公平無效", "民法 第247-1條", CIVIL_URL, q_c247_1),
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
        "round": 68,
        "topic": "加盟專題 3：營業秘密與防單幹（營業秘密法 J0080028 ＋ 民法 §247-1 競業禁止界線）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "ts_url": TS_URL,
        "ts_snapshot": ts_snap,
        "ts_scanned_count": len(arts),
        "ts_keyword_hits": hits,
        "non_compete_scan": nc_scan,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"使用 extract_lawall_article 掃描營業秘密法全 {len(arts)} 條（快照 {ts_snap}，{state_ts}）並掃描事實庫／加盟處理原則／公平法確認競業禁止無直接明文；成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）；同步更新加盟資訊揭露檢查表第 7 項。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"TS_URL: {TS_URL} | 快照: {ts_snap} | 狀態: {state_ts} | 掃描條數: {len(arts)}")
    for k in KEYWORDS:
        print(f"KW_HIT[{k}]={len(hits[k])}: {hits[k]}")
    print(f"NON_COMPETE_DIRECT_HITS: {nc_scan}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
