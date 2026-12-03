"""第 67 輪研究腳本（加盟專題 2：商標授權與智財局商標檢索）。
1. 抓取《商標法》（pcode=J0070001）全文快照，一律呼叫 gate.extract_lawall_article 切條文，
   掃描：「授權」「登記」「對抗」「再授權」「使用」「註冊」。
2. 程式切出 11 條商標權取得、授權、登記對抗、再授權與廢止登記條文 add 入待簽章區。
3. 更新 01_Cognitive_Log/加盟資訊揭露檢查表.md 第 3 項法規依據（補入《商標法》§2、§35、§39、§40、§41）。
4. 追加 learning_ledger.jsonl 第 67 輪紀錄。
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
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import bionic_knowledge_gate as gate  # noqa: E402
import round_66_fix  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"

TM_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0070001"
TIPO_URL = "https://cloud.tipo.gov.tw/S282/S282WV1/"
KEYWORDS = ["授權", "登記", "對抗", "再授權", "使用", "註冊"]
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
    tm_txt = gate.get_page_text(TM_URL)
    tm_snap = gate.get_snapshot_path(TM_URL).name
    ok_tm, state_tm = gate.has_regulation_content(tm_txt)

    arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(tm_txt)))
    hits = {k: [] for k in KEYWORDS}
    for a in arts:
        body = gate.extract_lawall_article(tm_txt, a) or ""
        for k in KEYWORDS:
            if k in body:
                hits[k].append(f"第{a}條")

    q_2 = re.sub(r"\s+", " ", gate.extract_lawall_article(tm_txt, "2") or "").strip()
    p35 = split_paras(gate.extract_lawall_article(tm_txt, "35") or "")
    p39 = split_paras(gate.extract_lawall_article(tm_txt, "39") or "")
    p40 = split_paras(gate.extract_lawall_article(tm_txt, "40") or "")
    q_41 = re.sub(r"\s+", " ", gate.extract_lawall_article(tm_txt, "41") or "").strip()

    targets = [
        ("商標法 第2條 欲取得商標權者應依本法申請註冊", "商標法 第2條", TM_URL, q_2),
        ("商標法 第35條第1項 商標權人於經註冊指定之商品或服務取得商標權", "商標法 第35條第1項", TM_URL, p35[0]),
        ("商標法 第35條第2項 於同一或類似商品服務使用相同或近似註冊商標應經商標權人同意", "商標法 第35條第2項", TM_URL, p35[1]),
        ("商標法 第39條第1項 商標權人得就註冊商標指定商品或服務之全部或一部指定地區為專屬或非專屬授權", "商標法 第39條第1項", TM_URL, p39[0]),
        ("商標法 第39條第2項 商標授權非經商標專責機關登記者不得對抗第三人", "商標法 第39條第2項", TM_URL, p39[1]),
        ("商標法 第39條第3項 授權登記後商標權移轉者其授權契約對受讓人仍繼續存在", "商標法 第39條第3項", TM_URL, p39[2]),
        ("商標法 第39條第5項 專屬被授權人在被授權範圍內排除商標權人及第三人使用註冊商標", "商標法 第39條第5項", TM_URL, p39[4]),
        ("商標法 第40條第1項 專屬被授權人得於被授權範圍內再授權他人使用但契約另有約定者從其約定", "商標法 第40條第1項", TM_URL, p40[0]),
        ("商標法 第40條第2項 非專屬被授權人非經商標權人或專屬被授權人同意不得再授權他人使用", "商標法 第40條第2項", TM_URL, p40[1]),
        ("商標法 第40條第3項 再授權非經商標專責機關登記者不得對抗第三人", "商標法 第40條第3項", TM_URL, p40[2]),
        ("商標法 第41條 商標授權期間屆滿前得檢附證據申請廢止商標授權登記之四款情形", "商標法 第41條", TM_URL, q_41),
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

    # 同步更新加盟資訊揭露檢查表第 3 項法規依據
    round_66_fix.generate_checklist(extra_item3_basis="商標法 第2條、第35條、第39條、第40條、第41條")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 67,
        "topic": "加盟專題 2：商標授權、註冊保護、授權登記對抗效力與再授權（商標法 J0070001 ＋ 智財局檢索）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "tm_url": TM_URL,
        "tm_snapshot": tm_snap,
        "tm_scanned_count": len(arts),
        "tm_keyword_hits": hits,
        "tipo_url": TIPO_URL,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"使用 extract_lawall_article 掃描商標法全 {len(arts)} 條（快照 {tm_snap}，{state_tm}）；成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）；同步更新加盟資訊揭露檢查表第 3 項法規依據。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"TM_URL: {TM_URL} | 快照: {tm_snap} | 狀態: {state_tm} | 掃描條數: {len(arts)}")
    for k in KEYWORDS:
        print(f"KW_HIT[{k}]={len(hits[k])}: {hits[k][:10]}{' ...' if len(hits[k]) > 10 else ''}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
