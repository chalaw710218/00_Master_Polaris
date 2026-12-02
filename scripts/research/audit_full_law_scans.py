"""全法掃描回歸稽核程式（修補 extract_lawall_article 遇章名與頁尾 ::: 截斷後）：
一律呼叫 bionic_knowledge_gate.extract_lawall_article 切條文，
重跑先前全部 8 部全法掃描（郵政法、藥事法、個資法、個資法施行細則、全民健康保險醫療辦法、
公平交易法、消費者保護法、廢棄物清理法），並與 learning_ledger.jsonl 舊紀錄比對差異。
"""
import json
import pathlib
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

SNAP_DIR = ROOT / "scripts" / "snapshots"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"

ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def scan_with_gate(snap_file: str, keywords: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    text = (SNAP_DIR / snap_file).read_text(encoding="utf-8")
    art_nos = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(text)))
    hits = {kw: [] for kw in keywords}
    for art_no in art_nos:
        body = gate.extract_lawall_article(text, art_no) or ""
        for kw in keywords:
            if kw in body:
                hits[kw].append(f"第{art_no}條")
    return art_nos, hits


def load_ledger_records() -> list[dict]:
    return [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]


def diff_dict(old_map: dict[str, list[str]], new_map: dict[str, list[str]]) -> list[str]:
    diffs = []
    for kw, new_list in new_map.items():
        old_list = old_map.get(kw, [])
        rem = [x for x in old_list if x not in set(new_list)]
        add = [x for x in new_list if x not in set(old_list)]
        if rem or add:
            diffs.append(f"{kw}(拿掉={rem}, 加入={add})")
    return diffs


def main() -> int:
    recs = load_ledger_records()
    r46 = next(r for r in recs if r.get("round") == 46 and not r.get("sub_action"))
    r47 = next(r for r in recs if r.get("round") == 47 and not r.get("sub_action"))
    r49 = next(r for r in recs if r.get("round") == 49 and not r.get("sub_action"))
    r50c = next(r for r in recs if r.get("round") == 50 and r.get("sub_action") == "correction")
    r51 = next(r for r in recs if r.get("round") == 51 and not r.get("sub_action"))
    r52 = next(r for r in recs if r.get("round") == 52 and not r.get("sub_action"))
    r54 = next(r for r in recs if r.get("round") == 54 and not r.get("sub_action"))

    checks = [
        ("個資法", r46["pdpa_snapshot_file"], r46["key_lock_pwd_scan"]["pdpa"]),
        ("個資法施行細則", r46["rules_snapshot_file"], r46["key_lock_pwd_scan"]["rules"]),
        ("藥事法", r47["pharma_snapshot_file"], {"指示藥": r47["indication_drug_hits"]}),
        ("全民健康保險醫療辦法", r49["nhi_snapshot_file"], r49["keyword_hits"]),
        ("郵政法", r50c["postal_snapshot_file"], r50c["keyword_hits_corrected"]),
        ("公平交易法", r51["fair_trade_snapshot"], r51["fair_trade_keyword_hits"]),
        ("消費者保護法(第51輪)", r51["consumer_protection_snapshot"], r51["consumer_protection_keyword_hits"]),
        ("廢棄物清理法", r52["waste_law_snapshot"], r52["waste_law_keyword_hits"]),
        ("消費者保護法(第54輪)", r54["consumer_protection_snapshot"], r54["consumer_protection_keyword_hits"]),
    ]

    print("=" * 72)
    print("【全法掃描回歸稽核】修補 extract_lawall_article 遇 ::: 截斷頁尾後新舊比對")
    print("=" * 72)
    for label, snap, old_map in checks:
        arts, new_map = scan_with_gate(snap, list(old_map.keys()))
        diffs = diff_dict(old_map, new_map)
        status = "無差異" if not diffs else "; ".join(diffs)
        print(f"[{label} | {snap} | {len(arts)}條] 比對結果: {status}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
