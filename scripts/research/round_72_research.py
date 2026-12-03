"""第 72 輪研究腳本（加盟專題 6：多層次傳銷管理法 J0150017 掃描與入庫）。
註：Part 1（LawOldVer 換行接合修補、事實庫 2 條含多餘空格條目盤點、待簽區個資法 §4/§9①/§20① 退回並無空格重 add）已於前次執行完成。
本腳本執行 Part 2：掃描《多層次傳銷管理法》（pcode=J0150017）全 41 條、切出 6 條 add 入待簽章區並追加 ledger 第 72 輪紀錄。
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

MLM_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150017"
MLM_KWS = ["多層次傳銷", "參加人", "介紹", "佣金", "獎金", "報備"]
ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def split_paras(raw: str) -> list[str]:
    chunks = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\s{2,}|\n+", raw.strip()) if p.strip()]
    paras: list[str] = []
    for ch in chunks:
        if paras and re.match(r"^(?:[一二三四五六七八九十百]+、|[（(][一二三四五六七八九十百]+[)）])", ch):
            paras[-1] = paras[-1] + " " + ch
        else:
            paras.append(ch)
    return paras


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, str(GATE), "add", "--title", title, "--source", source, "--url", url, "--quote", quote],
        capture_output=True, text=True, encoding="utf-8",
    )
    return r.returncode == 0, (r.stdout + "\n" + r.stderr).strip()


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()

    mlm_txt = gate.get_page_text(MLM_URL)
    mlm_snap = gate.get_snapshot_path(MLM_URL).name
    ok_m, state_m = gate.has_regulation_content(mlm_txt)
    mlm_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(mlm_txt)))
    mlm_hits = {k: [f"第{a}條" for a in mlm_arts if k in (gate.extract_lawall_article(mlm_txt, a) or "")] for k in MLM_KWS}

    q_3 = re.sub(r"\s+", " ", gate.extract_lawall_article(mlm_txt, "3") or "").strip()
    q_4_1 = split_paras(gate.extract_lawall_article(mlm_txt, "4") or "")[0]
    q_6_1 = split_paras(gate.extract_lawall_article(mlm_txt, "6") or "")[0]
    q_18 = re.sub(r"\s+", " ", gate.extract_lawall_article(mlm_txt, "18") or "").strip()
    q_29_1 = split_paras(gate.extract_lawall_article(mlm_txt, "29") or "")[0]
    q_32_1 = split_paras(gate.extract_lawall_article(mlm_txt, "32") or "")[0]

    targets = [
        ("多層次傳銷管理法 第3條 多層次傳銷指透過傳銷商介紹他人參加建立多層級組織以推廣銷售商品或服務之行銷方式", "多層次傳銷管理法 第3條", MLM_URL, q_3),
        ("多層次傳銷管理法 第4條第1項 多層次傳銷事業指統籌規劃或實施前條傳銷行為之公司工商行號團體或個人", "多層次傳銷管理法 第4條第1項", MLM_URL, q_4_1),
        ("多層次傳銷管理法 第6條第1項 多層次傳銷事業於開始實施前應檢具七款文件資料向主管機關報備", "多層次傳銷管理法 第6條第1項", MLM_URL, q_6_1),
        ("多層次傳銷管理法 第18條 傳銷商收入來源應以合理市價推廣銷售商品或服務為主不得以介紹他人參加為主要收入來源", "多層次傳銷管理法 第18條", MLM_URL, q_18),
        ("多層次傳銷管理法 第29條第1項 違反第18條變質多層次傳銷處行為人七年以下有期徒刑得併科一億元以下罰金", "多層次傳銷管理法 第29條第1項", MLM_URL, q_29_1),
        ("多層次傳銷管理法 第32條第1項 違反第6條第1項未報備處十萬至五百萬元罰鍰按次處二十萬至一千萬元並得勒令歇業", "多層次傳銷管理法 第32條第1項", MLM_URL, q_32_1),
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

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 72,
        "topic": "修 LawOldVer 換行接合（case_069/070＋待簽三條重 add）與加盟專題 6：多層次傳銷管理法界線",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "lawoldver_fact_bank_spaced_count": 2,
        "mlm_url": MLM_URL,
        "mlm_snapshot": mlm_snap,
        "mlm_scanned_count": len(mlm_arts),
        "mlm_keyword_hits": mlm_hits,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"修補 LawOldVer 硬換行接合（新增 case_069/070，重做待簽區個資法 §4/§9①/§20① 無空格摘句，盤點事實庫 LawOldVer 含多餘空格 2 條不動）；掃描多層次傳銷管理法全 {len(mlm_arts)} 條（快照 {mlm_snap}，{state_m}），成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"MLM_URL: {MLM_URL} | 快照: {mlm_snap} | 狀態: {state_m} | 掃描條數: {len(mlm_arts)}")
    for k in MLM_KWS:
        print(f"KW_HIT[{k}]={len(mlm_hits[k])}: {mlm_hits[k]}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
