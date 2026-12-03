"""第 71 輪研究腳本（加盟專題 5：總部與加盟店共用客戶名單之個資法規定）。
1. 使用現行有效版《個人資料保護法》（112/5/31版，LawOldVer.aspx?pcode=I0050021，快照 6401b1d309fb.txt）
   與《個人資料保護法施行細則》（LawAll.aspx?pcode=I0050022，快照 cf8c29e8aaf5.txt），
   一律呼叫 gate.extract_lawall_article 掃描：「第三人」「利用」「特定目的」「委託」「告知」「刪除」。
2. 切出事實庫尚未收錄之 5 條核心條文（個資法 §4、§9①、§20①；施行細則 §7、§8）add 入待簽章區。
3. 追加 learning_ledger.jsonl 第 71 輪紀錄。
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

PDPA_URL = "https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=I0050021"
RULES_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=I0050022"
KEYWORDS = ["第三人", "利用", "特定目的", "委託", "告知", "刪除"]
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

    pdpa_txt = gate.get_snapshot_path(PDPA_URL).read_text(encoding="utf-8")
    pdpa_snap = gate.get_snapshot_path(PDPA_URL).name
    rules_txt = gate.get_snapshot_path(RULES_URL).read_text(encoding="utf-8")
    rules_snap = gate.get_snapshot_path(RULES_URL).name

    pdpa_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(pdpa_txt)))
    rules_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(rules_txt)))

    pdpa_hits = {k: [f"第{a}條" for a in pdpa_arts if k in (gate.extract_lawall_article(pdpa_txt, a) or "")] for k in KEYWORDS}
    rules_hits = {k: [f"第{a}條" for a in rules_arts if k in (gate.extract_lawall_article(rules_txt, a) or "")] for k in KEYWORDS}

    q_p4 = re.sub(r"\s+", " ", gate.extract_lawall_article(pdpa_txt, "4") or "").strip()
    q_p9_1 = split_paras(gate.extract_lawall_article(pdpa_txt, "9") or "")[0]
    q_p20_1 = split_paras(gate.extract_lawall_article(pdpa_txt, "20") or "")[0]
    q_r7 = re.sub(r"\s+", " ", gate.extract_lawall_article(rules_txt, "7") or "").strip()
    q_r8 = re.sub(r"\s+", " ", gate.extract_lawall_article(rules_txt, "8") or "").strip()

    print("[個資法 §4]", q_p4)
    print("[個資法 §9①]", q_p9_1)
    print("[個資法 §20①]", q_p20_1[:160])
    print("[施行細則 §7]", q_r7)
    print("[施行細則 §8]", q_r8[:160])

    targets = [
        ("個人資料保護法 第4條 受委託蒐集處理或利用個人資料者於本法適用範圍內視同委託機關", "個人資料保護法 第4條", PDPA_URL, q_p4),
        ("個人資料保護法 第9條第1項 間接蒐集非由當事人提供之個人資料應於處理或利用前告知資料來源及法定事項", "個人資料保護法 第9條第1項", PDPA_URL, q_p9_1),
        ("個人資料保護法 第20條第1項 非公務機關利用個人資料應於蒐集之特定目的必要範圍內為之但符合六款但書得為特定目的外利用", "個人資料保護法 第20條第1項", PDPA_URL, q_p20_1),
        ("個人資料保護法施行細則 第7條 受委託蒐集處理或利用個人資料者依委託機關應適用之規定為之", "個人資料保護法施行細則 第7條", RULES_URL, q_r7),
        ("個人資料保護法施行細則 第8條 委託他人蒐集處理利用個資應為適當監督含委託終止解除時載體返還及資料刪除", "個人資料保護法施行細則 第8條", RULES_URL, q_r8),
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
        "round": 71,
        "topic": "加盟專題 5：總部與加盟店共用客戶名單之個資法規定（現行 112/5/31 版個資法與施行細則）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "pdpa_snapshot": pdpa_snap,
        "pdpa_scanned_count": len(pdpa_arts),
        "pdpa_keyword_hits": pdpa_hits,
        "rules_snapshot": rules_snap,
        "rules_scanned_count": len(rules_arts),
        "rules_keyword_hits": rules_hits,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"掃描現行版個資法（{pdpa_snap}，{len(pdpa_arts)} 條）與施行細則（{rules_snap}，{len(rules_arts)} 條），成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"PDPA({pdpa_snap}, {len(pdpa_arts)}條) | RULES({rules_snap}, {len(rules_arts)}條)")
    for k in KEYWORDS:
        print(f"KW_HIT[{k}]: 個資法={len(pdpa_hits[k])}條 | 施行細則={len(rules_hits[k])}條 {rules_hits[k]}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
