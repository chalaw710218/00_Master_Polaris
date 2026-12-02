"""第 57 輪研究：查《勞工職業災害保險及保護法》第 10 條第 3 項授權子法
《勞工職業災害保險及保護法第十條規定參加保險辦法》（pcode=N0050035）
1. 一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，
   掃描「實際從事勞動」「承攬」「自營」「本人」「加保資格」「公告」。
2. 自快照切出母法 §10 第 3 項與辦法 §2、§4、§6 第 1 項、§11 共 5 條 add 入待簽章區，
   並追加 learning_ledger.jsonl 第 57 輪紀錄。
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
URL_SUB = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0050035"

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


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    print("=" * 72)
    print("【第 57 輪研究開始】勞工職業災害保險及保護法第十條規定參加保險辦法掃描")
    print("=" * 72)

    text_oii = gate.get_page_text(URL_OII)
    text_sub = gate.get_page_text(URL_SUB)
    snap_sub = gate.get_snapshot_path(URL_SUB).name

    arts_sub = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(text_sub)))
    print(f"[勞工職業災害保險及保護法第十條規定參加保險辦法] 快照: {snap_sub} | 實際掃描: {len(arts_sub)} 條 (第{arts_sub[0]}條~第{arts_sub[-1]}條)")

    kws = ["實際從事勞動", "承攬", "自營", "本人", "加保資格", "公告"]
    hits_sub = {k: [] for k in kws}
    for a in arts_sub:
        body = gate.extract_lawall_article(text_sub, a) or ""
        for k in kws:
            if k in body:
                hits_sub[k].append(f"第{a}條")
    for k, v in hits_sub.items():
        print(f"  關鍵字「{k}」({len(v)} 條): {v}")

    q_oii10_3 = split_paras(gate.extract_lawall_article(text_oii, "10") or "")[2]
    q_sub2 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_sub, "2") or "").strip()
    q_sub4 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_sub, "4") or "").strip()
    q_sub6_1 = split_paras(gate.extract_lawall_article(text_sub, "6") or "")[0]
    q_sub11 = re.sub(r"\s+", " ", gate.extract_lawall_article(text_sub, "11") or "").strip()

    if not (q_oii10_3 and q_sub2 and q_sub4 and q_sub6_1 and q_sub11):
        print("ERROR: 切出條文失敗", file=sys.stderr)
        return 1

    targets = [
        (
            "勞工職業災害保險及保護法 第10條第3項 第10條加保資格手續費率與繳納方式辦法由中央主管機關定之",
            "勞工職業災害保險及保護法 第10條第3項",
            URL_OII,
            q_oii10_3,
        ),
        (
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第2條 非屬本法第6至9條之實際從事勞動人員得參加職災保險",
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第2條",
            URL_SUB,
            q_sub2,
        ),
        (
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第4條 實際從事勞動人員得透過保險人官網超商事務機或職業工會加保",
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第4條",
            URL_SUB,
            q_sub4,
        ),
        (
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第6條第1項 依本辦法辦理加保每次加保期間最長為六個月",
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第6條第1項",
            URL_SUB,
            q_sub6_1,
        ),
        (
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第11條 依本辦法加保者應全額繳費不適用免繳或補助規定",
            "勞工職業災害保險及保護法第十條規定參加保險辦法 第11條",
            URL_SUB,
            q_sub11,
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
        "round": 57,
        "topic": "查證災保法第 10 條第 3 項授權子法（勞工職業災害保險及保護法第十條規定參加保險辦法）",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rej == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rej,
        "sub_law_url": URL_SUB,
        "sub_law_snapshot": snap_sub,
        "sub_law_scanned_count": len(arts_sub),
        "sub_law_keyword_hits": hits_sub,
        "added_titles": added_titles,
        "note": (
            f"使用 extract_lawall_article 掃描勞工職業災害保險及保護法第十條規定參加保險辦法全 {len(arts_sub)} 條（快照 {snap_sub}），"
            f"成功寫入待簽章區 {add_ok} 條、拒絕 {add_rej} 條（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 72)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rej} 條。ledger 已追加第 57 輪紀錄。")
    print("=" * 72)
    return 0 if add_rej == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
