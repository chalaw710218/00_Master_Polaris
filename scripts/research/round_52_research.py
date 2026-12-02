"""第 52 輪研究：代倒垃圾需不需要清除許可（《廢棄物清理法》pcode=O0050001）
1. 一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，
   掃描「一般廢棄物」「清除」「許可」「委託」「公民營」，列出命中條號。
2. 自快照切出 §5 第 1 項、§14 第 1 項、§14 第 2 項、§41 第 1 項、§46 第 1 項、§57 共 6 條
   透過 bionic_knowledge_gate.py add 寫入待簽章區，並追加 learning_ledger.jsonl 第 52 輪紀錄。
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
URL_W = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0050001"

ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def split_paras(raw: str) -> list[str]:
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\s{2,}|\n+", raw.strip()) if p.strip()]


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
            URL_W,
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
    print("【第 52 輪研究開始】廢棄物清理法全文掃描（一般廢棄物／清除／許可／委託／公民營）")
    print("=" * 72)

    text_w = gate.get_page_text(URL_W)
    snap_w = gate.get_snapshot_path(URL_W).name
    art_nos = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(text_w)))
    print(f"[廢棄物清理法] 快照: {snap_w} | 實際掃描: {len(art_nos)} 條 (第{art_nos[0]}條~第{art_nos[-1]}條)")

    kws = ["一般廢棄物", "清除", "許可", "委託", "公民營"]
    hits = {kw: [] for kw in kws}
    for a in art_nos:
        body = gate.extract_lawall_article(text_w, a) or ""
        for kw in kws:
            if kw in body:
                hits[kw].append(f"第{a}條")
    for kw, lst in hits.items():
        print(f"  關鍵字「{kw}」({len(lst)} 條): {lst}")

    p5 = split_paras(gate.extract_lawall_article(text_w, "5") or "")
    p14 = split_paras(gate.extract_lawall_article(text_w, "14") or "")
    art41 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_w, "41") or "").strip()
    art46 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_w, "46") or "").strip()
    art57 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_w, "57") or "").strip()

    m41_1 = re.search(r"從事廢棄物清除、處理業務者[^。]+。", art41)
    m46_1 = re.search(r"有下列情形之一者，處一年以上七年以下有期徒刑[\s\S]+?從事廢棄物清除、處理或再利用。", art46)
    if not (p5 and len(p14) >= 2 and m41_1 and m46_1 and art57):
        print("ERROR: 切出廢棄物清理法條文失敗", file=sys.stderr)
        return 1

    targets = [
        (
            "廢棄物清理法 第5條第1項 本法所稱執行機關為直轄市縣市環保局及鄉鎮市公所",
            "廢棄物清理法 第5條第1項",
            p5[0],
        ),
        (
            "廢棄物清理法 第14條第1項 一般廢棄物應由執行機關負責清除並作適當衛生處理",
            "廢棄物清理法 第14條第1項",
            p14[0],
        ),
        (
            "廢棄物清理法 第14條第2項 執行機關得報經上級核准委託公民營廢棄物清除處理機構辦理",
            "廢棄物清理法 第14條第2項",
            p14[1],
        ),
        (
            "廢棄物清理法 第41條第1項 從事廢棄物清除處理業務者應申請核發公民營許可文件後始得受託",
            "廢棄物清理法 第41條第1項",
            m41_1.group(0).strip(),
        ),
        (
            "廢棄物清理法 第46條第1項 未依第41條第1項取得許可文件從事廢棄物清除處理處一年以上七年以下徒刑",
            "廢棄物清理法 第46條第1項",
            m46_1.group(0).strip(),
        ),
        (
            "廢棄物清理法 第57條 違反第41條第1項從事廢棄物貯存清除或處理業務處六萬至三十萬元罰鍰並命停業",
            "廢棄物清理法 第57條",
            art57,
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
        "round": 52,
        "topic": "代倒垃圾需不需要清除許可（廢棄物清理法全文掃描與情境判斷）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "waste_law_snapshot": snap_w,
        "waste_law_scanned_count": len(art_nos),
        "waste_law_keyword_hits": hits,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描廢棄物清理法全 {len(art_nos)} 條（快照 {snap_w}），"
            f"成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 52 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
