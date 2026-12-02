"""第 55 輪研究：個人經營生活管家（勞務）要不要辦稅籍登記？
1. 使用 extract_lawall_article 掃描《加值型及非加值型營業稅法》（G0340080）與《稅籍登記規則》（G0340087）全文：
   關鍵字「稅籍登記」「小規模營業人」「起徵點」「勞務」「未依規定申請」。
2. 抓取財政部官方《小規模營業人營業稅起徵點》（https://law-out.mof.gov.tw/LawContent.aspx?id=FL006090）。
3. 自快照切出誰要辦登記（營業稅法 §28、稅籍登記規則 §3 第 1 項、§4-1）、勞務起徵點（營業稅法 §26、起徵點第三點）、
   沒辦登記罰則（營業稅法 §45、§51 第 1 項）共 7 條 add 進待簽章區，並追加 learning_ledger.jsonl 第 55 輪。
"""
import datetime
import html as html_lib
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

URL_VAT = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340080"
URL_REG = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340087"
URL_THR = "https://law-out.mof.gov.tw/LawContent.aspx?id=FL006090"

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


def scan_law(url: str, kws: list[str]) -> tuple[str, list[str], dict[str, list[str]], str]:
    txt = gate.get_page_text(url)
    snap = gate.get_snapshot_path(url).name
    arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(txt)))
    hits = {k: [] for k in kws}
    for a in arts:
        body = gate.extract_lawall_article(txt, a) or ""
        for k in kws:
            if k in body:
                hits[k].append(f"第{a}條")
    return snap, arts, hits, txt


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    kws = ["稅籍登記", "小規模營業人", "起徵點", "勞務", "未依規定申請"]

    print("=" * 72)
    print("【第 55 輪研究開始】營業稅法、稅籍登記規則與小規模營業人營業稅起徵點")
    print("=" * 72)

    snap_vat, arts_vat, hits_vat, text_vat = scan_law(URL_VAT, kws)
    print(f"[加值型及非加值型營業稅法] 快照: {snap_vat} | 實際掃描: {len(arts_vat)} 條 (第{arts_vat[0]}條~第{arts_vat[-1]}條)")
    for k, v in hits_vat.items():
        print(f"  關鍵字「{k}」({len(v)} 條): {v}")

    snap_reg, arts_reg, hits_reg, text_reg = scan_law(URL_REG, kws)
    print(f"[稅籍登記規則] 快照: {snap_reg} | 實際掃描: {len(arts_reg)} 條 (第{arts_reg[0]}條~第{arts_reg[-1]}條)")
    for k, v in hits_reg.items():
        print(f"  關鍵字「{k}」({len(v)} 條): {v}")

    text_thr = gate.get_page_text(URL_THR)
    snap_thr = gate.get_snapshot_path(URL_THR).name
    clean_thr = re.sub(r"\s+", "", html_lib.unescape(text_thr))
    m_thr3 = re.search(r"三、裝潢業[^。]+五萬元。", clean_thr)
    print(f"[小規模營業人營業稅起徵點] 快照: {snap_thr} (len={len(text_thr)})")

    q_vat26 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_vat, "26") or "").strip()
    q_vat28 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_vat, "28") or "").strip()
    q_vat45 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_vat, "45") or "").strip()
    q_vat51_1 = split_paras(gate.extract_lawall_article(text_vat, "51") or "")[0]
    q_reg3_1 = split_paras(gate.extract_lawall_article(text_reg, "3") or "")[0]
    q_reg4_1 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_reg, "4-1") or "").strip()

    if not (q_vat26 and q_vat28 and q_vat45 and q_vat51_1 and q_reg3_1 and q_reg4_1 and m_thr3):
        print("ERROR: 切出條文失敗", file=sys.stderr)
        return 1

    targets = [
        (
            "加值型及非加值型營業稅法 第26條 小規模營業人營業稅起徵點由財政部定之",
            "加值型及非加值型營業稅法 第26條",
            URL_VAT,
            q_vat26,
        ),
        (
            "加值型及非加值型營業稅法 第28條 營業人之總機構及其他固定營業場所應於開始營業前申請稅籍登記",
            "加值型及非加值型營業稅法 第28條",
            URL_VAT,
            q_vat28,
        ),
        (
            "加值型及非加值型營業稅法 第45條 未依規定申請稅籍登記限期補辦並得處三千至三萬元罰鍰按次處罰",
            "加值型及非加值型營業稅法 第45條",
            URL_VAT,
            q_vat45,
        ),
        (
            "加值型及非加值型營業稅法 第51條第1項 未依規定申請稅籍登記而營業追繳稅款並按所漏稅額處五倍以下罰鍰及停業",
            "加值型及非加值型營業稅法 第51條第1項",
            URL_VAT,
            q_vat51_1,
        ),
        (
            "稅籍登記規則 第3條第1項 新設立營業人應於開始營業前填具設立登記申請書申請稅籍登記",
            "稅籍登記規則 第3條第1項",
            URL_REG,
            q_reg3_1,
        ),
        (
            "稅籍登記規則 第4-1條 網路平臺或應用程式銷售貨物或勞務應於明顯位置揭露統一編號及名稱",
            "稅籍登記規則 第4-1條",
            URL_REG,
            q_reg4_1,
        ),
        (
            "小規模營業人營業稅起徵點 第三點 勞務承攬業代辦業等銷售勞務業別起徵點為每月銷售額新臺幣五萬元",
            "小規模營業人營業稅起徵點 第三點",
            URL_THR,
            m_thr3.group(0).strip(),
        ),
    ]

    add_ok = 0
    add_rej = 0
    added_titles = []
    results = []
    for title, src, url, quote in targets:
        print(f"\n[{src}] ({len(quote)} 字)：「{quote[:80]}{'...' if len(quote) > 80 else ''}」")
        ok, out = run_add(title, src, url, quote)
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
        "round": 55,
        "topic": "個人經營生活管家（勞務）稅籍登記門檻與罰則查核",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "vat_snapshot": snap_vat,
        "vat_scanned_count": len(arts_vat),
        "vat_keyword_hits": hits_vat,
        "reg_snapshot": snap_reg,
        "reg_scanned_count": len(arts_reg),
        "reg_keyword_hits": hits_reg,
        "threshold_snapshot": snap_thr,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描營業稅法 {len(arts_vat)} 條與稅籍登記規則 {len(arts_reg)} 條，"
            f"並抓取財政部小規模營業人營業稅起徵點（{snap_thr}）；成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 55 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
