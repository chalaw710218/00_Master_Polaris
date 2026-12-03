"""
round_75_replaces.py — 第 75 輪：從 LawOldVer 快照重新切出無空格之個資法 §27①、§48②，
並以 --replaces 寫入待簽章區取代事實庫含空格之舊條目。
"""

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate

PDPA_URL = "https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=I0050021"
LEDGER_PATH = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"


def split_paragraphs_lawoldver(raw_art_body: str) -> list[str]:
    """依 LawOldVer 條文項次切分並以 join_lawoldver_wraps 接合每項內硬換行。
    含款次（一、二、三、…）之項次保留在同一項，不誤切為獨立項。
    """
    lines = [ln.strip() for ln in raw_art_body.splitlines() if ln.strip()]
    paras: list[str] = []
    buf: list[str] = []
    in_items = False
    item_pat = re.compile(r"^[一二三四五六七八九十]+、")

    for s in lines:
        if item_pat.match(s):
            in_items = True
            buf.append(s)
            continue
        if in_items and not item_pat.match(s):
            # 款次結束，若上一段已以句號結尾且本行非接續字，代表新的一項開始
            if buf and buf[-1].endswith("。"):
                paras.append(gate.join_lawoldver_wraps("\n".join(buf)))
                buf = [s]
                in_items = False
                continue
        buf.append(s)
        if not in_items and s.endswith("。") and not s.endswith("："):
            # 若本行僅為獨立句號或收尾句號，代表本項結束
            paras.append(gate.join_lawoldver_wraps("\n".join(buf)))
            buf = []
    if buf:
        paras.append(gate.join_lawoldver_wraps("\n".join(buf)))
    return [p for p in paras if p]


def main():
    tz = datetime.timezone(datetime.timedelta(hours=8))
    started = datetime.datetime.now(tz).isoformat()

    snap_path = gate.get_snapshot_path(PDPA_URL)
    if not snap_path.exists():
        print(f"ERROR: 找不到快照 {snap_path}")
        sys.exit(1)
    page_text = snap_path.read_text(encoding="utf-8")

    art27_raw = gate.extract_lawall_article(page_text, "27")
    art48_raw = gate.extract_lawall_article(page_text, "48")
    if not art27_raw or not art48_raw:
        print("ERROR: 無法切出第27條或第48條")
        sys.exit(1)

    p27 = split_paragraphs_lawoldver(art27_raw)
    p48 = split_paragraphs_lawoldver(art48_raw)
    quote_27_1 = p27[0]
    quote_48_2 = p48[1]

    # 確保中文字間無多餘空格
    assert " " not in quote_27_1, f"§27① 仍含空格: {quote_27_1}"
    assert " " not in quote_48_2, f"§48② 仍含空格: {quote_48_2}"

    targets = [
        (
            "個人資料保護法 第27條第1項 非公務機關保有個資檔案應採行適當安全措施防止竊取洩漏（無空格修正版）",
            "個人資料保護法 第27條第1項",
            quote_27_1,
            "個人資料保護法 第27條第1項 非公務機關保有個資檔案應採行適當安全措施防止竊取洩漏",
        ),
        (
            "個人資料保護法 第48條第2項 違反第27條第1項安全措施規定處2萬至200萬元罰鍰（無空格修正版）",
            "個人資料保護法 第48條第2項",
            quote_48_2,
            "個人資料保護法 第48條第2項 違反第27條第1項安全措施規定處2萬至200萬元罰鍰",
        ),
    ]

    ok_cnt = 0
    rej_cnt = 0
    added = []
    for new_title, src, qt, old_title in targets:
        cmd = [
            sys.executable,
            str(ROOT / "scripts" / "bionic_knowledge_gate.py"),
            "add",
            "--title", new_title,
            "--url", PDPA_URL,
            "--source", src,
            "--quote", qt,
            "--replaces", old_title,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            ok_cnt += 1
            added.append({"title": new_title, "replaces": old_title, "quote_head30": qt[:30]})
            print(f"[ADD OK] {new_title}")
            print(f"         前30字: {qt[:30]}")
        else:
            rej_cnt += 1
            print(f"[ADD REJECTED] {new_title} -> {res.stderr.strip()}")

    ended = datetime.datetime.now(tz).isoformat()
    rec = {
        "round": 75,
        "topic": "門禁升級：add --replaces 合法取代已簽章舊條目＋check 轉警告 Exit 0＋個資法 §27①/§48② 取代案入待簽區",
        "started": started,
        "ended": ended,
        "status": "completed",
        "pdpa_snapshot": snap_path.name,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_replaces": added,
        "note": "於 bionic_knowledge_gate.py 新增 add --replaces、sign 原子移舊至 _舊條目封存.md 與 check 待品碩簽章取代警告（Exit 0）；新增 case_073/074/075 成對測試；對個資法 §27①、§48② 執行 --replaces add 入待簽章區。",
    }
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)


if __name__ == "__main__":
    main()
