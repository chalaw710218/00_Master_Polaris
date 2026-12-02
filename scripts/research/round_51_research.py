"""第 51 輪研究：Threads 文案的廣告不實規定
1. 抓取《公平交易法》（J0150002）與《消費者保護法》（J0170001）全文快照，
   一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，掃描「虛偽不實」「引人錯誤」「廣告」「薦證」。
2. 切出不得為虛偽不實／引人錯誤表示與服務準用／薦證者責任（公平交易法 §21）、罰則（公平交易法 §42）、
   義務不得低於廣告內容（消費者保護法 §22），並抓取公平會《公平交易委員會對於薦證廣告之規範說明》官方頁面
   （https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=165&docid=13021），
   全數透過 bionic_knowledge_gate.py add 寫入待簽章區，並追加 learning_ledger.jsonl 第 51 輪紀錄。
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

URL_FT = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"
URL_CP = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0170001"
URL_FTC_END = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=165&docid=13021"

ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def scan_law(url: str, keywords: list[str]) -> tuple[str, list[str], dict[str, list[str]], str]:
    text = gate.get_page_text(url)
    snap = gate.get_snapshot_path(url)
    art_nos = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(text)))
    hits = {kw: [] for kw in keywords}
    for a in art_nos:
        body = gate.extract_lawall_article(text, a) or ""
        for kw in keywords:
            if kw in body:
                hits[kw].append(f"第{a}條")
    return snap.name, art_nos, hits, text


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
    cmd = [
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
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    out = (res.stdout + "\n" + res.stderr).strip()
    return res.returncode == 0, out


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    kws = ["虛偽不實", "引人錯誤", "廣告", "薦證"]

    print("=" * 72)
    print("【第 51 輪研究開始】公平交易法／消費者保護法全文掃描與公平會薦證廣告規範")
    print("=" * 72)

    snap_ft, arts_ft, hits_ft, text_ft = scan_law(URL_FT, kws)
    print(f"[公平交易法] 快照: {snap_ft} | 實際掃描: {len(arts_ft)} 條 (第{arts_ft[0]}條~第{arts_ft[-1]}條)")
    for kw, lst in hits_ft.items():
        print(f"  關鍵字「{kw}」({len(lst)} 條): {lst}")

    snap_cp, arts_cp, hits_cp, text_cp = scan_law(URL_CP, kws)
    print(f"[消費者保護法] 快照: {snap_cp} | 實際掃描: {len(arts_cp)} 條 (第{arts_cp[0]}條~第{arts_cp[-1]}條)")
    for kw, lst in hits_cp.items():
        print(f"  關鍵字「{kw}」({len(lst)} 條): {lst}")

    # 從快照切出目標條文
    art21 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_ft, "21") or "").strip()
    art42 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_ft, "42") or "").strip()
    art22 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_cp, "22") or "").strip()

    m21_1 = re.search(r"事業不得在商品或廣告上[^。]+。", art21)
    m21_45 = re.search(r"前三項規定，於事業之服務準用之。[\s\S]+?報酬十倍之範圍內，與廣告主負連帶損害賠償責任。", art21)
    if not (m21_1 and m21_45 and art42 and art22):
        print("ERROR: 切出公平法或消保法條文失敗", file=sys.stderr)
        return 1

    # 公平會薦證廣告規範說明官方頁面
    text_ftc = gate.get_page_text(URL_FTC_END)
    snap_ftc = gate.get_snapshot_path(URL_FTC_END).name
    clean_ftc = re.sub(r"\s+", " ", text_ftc)
    m_ftc3 = re.search(r"廣告主對於薦證廣告行為，應依下列原則處理[^。]+。[^。]+。", clean_ftc)
    m_ftc_interest = re.search(r"薦證者與廣告主間具有非一般大眾可合理預期之利益關係者[^。]+。", clean_ftc)
    print(f"[公平會薦證廣告規範說明] 快照: {snap_ftc} ({len(text_ftc)} chars)")

    targets = [
        (
            "公平交易法 第21條第1項 事業不得為虛偽不實或引人錯誤之廣告表示",
            "公平交易法 第21條第1項",
            URL_FT,
            m21_1.group(0).strip(),
        ),
        (
            "公平交易法 第21條 服務準用不實廣告禁止規定及廣告薦證者連帶損害賠償責任",
            "公平交易法 第21條",
            URL_FT,
            m21_45.group(0).strip(),
        ),
        (
            "公平交易法 第42條 違反第21條不實廣告處五萬元以上二千五百萬元以下罰鍰及按次加重處罰",
            "公平交易法 第42條",
            URL_FT,
            art42,
        ),
        (
            "消費者保護法 第22條 企業經營者應確保廣告內容真實其對消費者所負義務不得低於廣告內容",
            "消費者保護法 第22條",
            URL_CP,
            art22,
        ),
    ]
    if m_ftc3:
        targets.append((
            "公平交易委員會對於薦證廣告之規範說明 第三點 薦證廣告須忠實反映真實意見不得虛偽不實或引人錯誤",
            "公平交易委員會對於薦證廣告之規範說明 第三點",
            URL_FTC_END,
            m_ftc3.group(0).strip(),
        ))
    if m_ftc_interest:
        targets.append((
            "公平交易委員會對於薦證廣告之規範說明 第三點 薦證者與廣告主非一般大眾可合理預期之利益關係應充分揭露",
            "公平交易委員會對於薦證廣告之規範說明 第三點",
            URL_FTC_END,
            m_ftc_interest.group(0).strip(),
        ))

    add_ok = 0
    add_rejected = 0
    added_titles = []
    results = []
    for title, source, url, quote in targets:
        print(f"\n[{source}] ({len(quote)} 字)：「{quote[:80]}{'...' if len(quote) > 80 else ''}」")
        ok, out = run_add(title, source, url, quote)
        if ok:
            add_ok += 1
            added_titles.append(title)
            results.append(f"{source}: OK")
            print(f"  ✅ {out}")
        else:
            add_rejected += 1
            results.append(f"{source}: REJECTED")
            print(f"  ❌ {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 51,
        "topic": "Threads 文案的廣告不實規定（公平交易法、消費者保護法、公平會薦證廣告規範說明）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rejected == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rejected,
        "fair_trade_snapshot": snap_ft,
        "fair_trade_scanned_count": len(arts_ft),
        "fair_trade_keyword_hits": hits_ft,
        "consumer_protection_snapshot": snap_cp,
        "consumer_protection_scanned_count": len(arts_cp),
        "consumer_protection_keyword_hits": hits_cp,
        "ftc_endorsement_snapshot": snap_ftc,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描公平交易法 {len(arts_ft)} 條與消費者保護法 {len(arts_cp)} 條，"
            f"並抓取公平會薦證廣告規範說明官方頁面（{snap_ftc}）；"
            f"成功寫入待簽章區 {add_ok} 條、拒絕 {add_rejected} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rejected} 條。ledger 已追加第 51 輪紀錄。")
    print("=" * 72)
    return 0 if add_rejected == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
