"""第 54 輪研究：到府服務當場收費、簽約，算不算消保法的「訪問交易」？
1. 使用既有《消費者保護法》快照 f052ff34ba62.txt，一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，
   掃描「訪問交易」「解除」「七日」「書面」「告知」，列出命中條號。
2. 自快照切出 §2 第 10 款、§2 第 11 款、§18 第 1 項、§18 第 2 項、§19 第 1 項、§19 第 3 項、§19-2 第 2 項
   共 7 條 add 進待簽章區，並追加 learning_ledger.jsonl 第 54 輪紀錄。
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
URL_CP = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0170001"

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
            URL_CP,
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
    print("【第 54 輪研究開始】消費者保護法全文掃描（訪問交易／解除／七日／書面／告知）")
    print("=" * 72)

    text_cp = gate.get_page_text(URL_CP)
    snap_cp = gate.get_snapshot_path(URL_CP).name
    art_nos = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(text_cp)))
    print(f"[消費者保護法] 快照: {snap_cp} | 實際掃描: {len(art_nos)} 條 (第{art_nos[0]}條~第{art_nos[-1]}條)")

    kws = ["訪問交易", "解除", "七日", "書面", "告知"]
    hits = {kw: [] for kw in kws}
    for a in art_nos:
        body = gate.extract_lawall_article(text_cp, a) or ""
        for kw in kws:
            if kw in body:
                hits[kw].append(f"第{a}條")
    for kw, lst in hits.items():
        print(f"  關鍵字「{kw}」({len(lst)} 條): {lst}")

    art2 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_cp, "2") or "").strip()
    p18 = split_paras(gate.extract_lawall_article(text_cp, "18") or "")
    p19 = split_paras(gate.extract_lawall_article(text_cp, "19") or "")
    p19_2 = split_paras(gate.extract_lawall_article(text_cp, "19-2") or "")

    m2_10 = re.search(r"十、通訊交易：[^。]+。", art2)
    m2_11 = re.search(r"十一、訪問交易：[^。]+。", art2)
    if not (m2_10 and m2_11 and len(p18) >= 2 and len(p19) >= 3 and len(p19_2) >= 2):
        print("ERROR: 切出消費者保護法條文失敗", file=sys.stderr)
        return 1

    targets = [
        (
            "消費者保護法 第2條第10款 通訊交易指以網際網路電話等方法未檢視商品或服務下訂立之契約",
            "消費者保護法 第2條第10款",
            m2_10.group(0).strip(),
        ),
        (
            "消費者保護法 第2條第11款 訪問交易指企業經營者未經邀約於住居所等場所與消費者訂立之契約",
            "消費者保護法 第2條第11款",
            m2_11.group(0).strip(),
        ),
        (
            "消費者保護法 第18條第1項 通訊或訪問交易締約時企業經營者應以書面提供六款法定資訊",
            "消費者保護法 第18條第1項",
            p18[0],
        ),
        (
            "消費者保護法 第18條第2項 網際網路通訊交易應提供資訊得以可供完整查閱儲存之電子方式為之",
            "消費者保護法 第18條第2項",
            p18[1],
        ),
        (
            "消費者保護法 第19條第1項 通訊或訪問交易消費者得於收受商品或接受服務後七日內無條件解除契約",
            "消費者保護法 第19條第1項",
            p19[0],
        ),
        (
            "消費者保護法 第19條第3項 業者未提供解除契約資訊時七日期間自提供次日起算逾四個月消滅",
            "消費者保護法 第19條第3項",
            p19[2],
        ),
        (
            "消費者保護法 第19-2條第2項 企業經營者應於收到解除服務契約通知次日起十五日內返還對價",
            "消費者保護法 第19-2條第2項",
            p19_2[1],
        ),
    ]

    add_ok = 0
    add_rej = 0
    added_titles = []
    results = []
    for title, source, quote in targets:
        print(f"\n[{source}] ({len(quote)} 字)：「{quote[:80]}{'...' if len(quote) > 80 else ''}」")
        ok, out = run_add(title, source, quote)
        if ok:
            add_ok += 1
            added_titles.append(title)
            results.append(f"{source}: OK")
            print(f"  ✅ {out}")
        else:
            add_rej += 1
            results.append(f"{source}: REJECTED")
            print(f"  ❌ {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 54,
        "topic": "到府服務當場收費簽約是否屬消保法訪問交易（含解除權、書面告知與未告知四個月後果）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "consumer_protection_snapshot": snap_cp,
        "consumer_protection_scanned_count": len(art_nos),
        "consumer_protection_keyword_hits": hits,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描消費者保護法全 {len(art_nos)} 條（快照 {snap_cp}），"
            f"成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 54 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
