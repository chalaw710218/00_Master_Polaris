"""第 56 輪研究：承攬的跑腿專員受傷了，誰負責？
1. 掃描《勞工職業災害保險及保護法》（N0050031）與《職業安全衛生法》（N0060001）全文，
   一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文。
2. 自快照切出災保法 §7、§10 第 1 項、§19，與職安法 §25 第 1 項、§25 第 2 項、§26 第 1 項共 6 條
   透過 bionic_knowledge_gate.py add 寫入待簽章區，並追加 learning_ledger.jsonl 第 56 輪紀錄。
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

URL_OII = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0050031"
URL_OSH = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060001"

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
    print("=" * 72)
    print("【第 56 輪研究開始】勞工職業災害保險及保護法／職業安全衛生法全文掃描")
    print("=" * 72)

    snap_oii, arts_oii, hits_oii, text_oii = scan_law(
        URL_OII, ["自願", "承攬", "實際從事勞動", "投保", "無一定雇主"]
    )
    print(f"[勞工職業災害保險及保護法] 快照: {snap_oii} | 實際掃描: {len(arts_oii)} 條 (第{arts_oii[0]}條~第{arts_oii[-1]}條)")
    for k, v in hits_oii.items():
        print(f"  關鍵字「{k}」({len(v)} 條): {v}")

    snap_osh, arts_osh, hits_osh, text_osh = scan_law(
        URL_OSH, ["承攬", "原事業單位", "連帶"]
    )
    print(f"[職業安全衛生法] 快照: {snap_osh} | 實際掃描: {len(arts_osh)} 條 (第{arts_osh[0]}條~第{arts_osh[-1]}條)")
    for k, v in hits_osh.items():
        print(f"  關鍵字「{k}」({len(v)} 條): {v}")

    q_oii7 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_oii, "7") or "").strip()
    q_oii10_1 = split_paras(gate.extract_lawall_article(text_oii, "10") or "")[0]
    q_oii19 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_oii, "19") or "").strip()
    p_osh25 = split_paras(gate.extract_lawall_article(text_osh, "25") or "")
    p_osh26 = split_paras(gate.extract_lawall_article(text_osh, "26") or "")

    if not (q_oii7 and q_oii10_1 and q_oii19 and len(p_osh25) >= 2 and p_osh26):
        print("ERROR: 切出條文失敗", file=sys.stderr)
        return 1

    targets = [
        (
            "勞工職業災害保險及保護法 第7條 無一定雇主或自營作業者應以所屬職業工會或漁會為投保單位加保",
            "勞工職業災害保險及保護法 第7條",
            URL_OII,
            q_oii7,
        ),
        (
            "勞工職業災害保險及保護法 第10條第1項 第6至9條以外受僱員工或實際從事勞動人員得由雇主或本人加保",
            "勞工職業災害保險及保護法 第10條第1項",
            URL_OII,
            q_oii10_1,
        ),
        (
            "勞工職業災害保險及保護法 第19條 職災保險費負擔比例：第10條第1項實際從事勞動者自負、職業工會會員自負六成",
            "勞工職業災害保險及保護法 第19條",
            URL_OII,
            q_oii19,
        ),
        (
            "職業安全衛生法 第25條第1項 原事業單位招人承攬就職業災害補償仍應與承攬人負連帶責任",
            "職業安全衛生法 第25條第1項",
            URL_OSH,
            p_osh25[0],
        ),
        (
            "職業安全衛生法 第25條第2項 原事業單位違反安衛規定致承攬人所僱勞工職災與承攬人負連帶賠償責任",
            "職業安全衛生法 第25條第2項",
            URL_OSH,
            p_osh25[1],
        ),
        (
            "職業安全衛生法 第26條第1項 事業單位交付承攬前應實施風險評估並告知工作環境危害因素及安衛措施",
            "職業安全衛生法 第26條第1項",
            URL_OSH,
            p_osh26[0],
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
        "round": 56,
        "topic": "承攬跑腿專員受傷責任與職災保險查核（勞工職業災害保險及保護法、職業安全衛生法）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "oii_snapshot": snap_oii,
        "oii_scanned_count": len(arts_oii),
        "oii_keyword_hits": hits_oii,
        "osh_snapshot": snap_osh,
        "osh_scanned_count": len(arts_osh),
        "osh_keyword_hits": hits_osh,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描勞工職業災害保險及保護法 {len(arts_oii)} 條與職業安全衛生法 {len(arts_osh)} 條，"
            f"成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 56 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
