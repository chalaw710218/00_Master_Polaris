"""第 62 輪研究腳本：代客戶領掛號信、包裹（郵件處理規則 K0050021 ＋ 郵政法 §25）。
1. 抓取《郵件處理規則》（pcode=K0050021）全文快照，一律呼叫
   bionic_knowledge_gate.extract_lawall_article 切出全 73 條，掃描關鍵字：
   「代領」「委託」「招領」「領取」「身分」。
2. 對照《郵政法》（pcode=K0050001）第 25 條。
3. 程式自快照切出相關條文（共 8 條）透過門禁 add 寫入待簽章區，並追加
   learning_ledger.jsonl 第 62 輪紀錄。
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

MAIL_RULES_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=K0050021"
POSTAL_ACT_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=K0050001"
KEYWORDS = ["代領", "委託", "招領", "領取", "身分"]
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
    mr_text = gate.get_page_text(MAIL_RULES_URL)
    mr_snap = gate.get_snapshot_path(MAIL_RULES_URL).name
    ok_mr, state_mr = gate.has_regulation_content(mr_text)

    arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(mr_text)))
    hits: dict[str, list[str]] = {kw: [] for kw in KEYWORDS}
    for art in arts:
        body = gate.extract_lawall_article(mr_text, art) or ""
        for kw in KEYWORDS:
            if kw in body:
                hits[kw].append(f"第{art}條")

    pa_text = gate.get_page_text(POSTAL_ACT_URL)
    pa_snap = gate.get_snapshot_path(POSTAL_ACT_URL).name

    q_pa25 = re.sub(r"\s+", " ", gate.extract_lawall_article(pa_text, "25") or "").strip()
    q_mr28_1 = split_paras(gate.extract_lawall_article(mr_text, "28") or "")[0]
    q_mr48_1 = split_paras(gate.extract_lawall_article(mr_text, "48") or "")[0]
    q_mr50_1 = split_paras(gate.extract_lawall_article(mr_text, "50") or "")[0]
    q_mr50_3 = split_paras(gate.extract_lawall_article(mr_text, "50") or "")[2]
    q_mr51 = re.sub(r"\s+", " ", gate.extract_lawall_article(mr_text, "51") or "").strip()
    q_mr61 = re.sub(r"\s+", " ", gate.extract_lawall_article(mr_text, "61") or "").strip()
    q_mr62 = re.sub(r"\s+", " ", gate.extract_lawall_article(mr_text, "62") or "").strip()

    targets = [
        (
            "郵政法 第25條 中華郵政公司為確認收件人之真偽得請其出示必要之證明",
            "郵政法 第25條",
            POSTAL_ACT_URL,
            q_pa25,
        ),
        (
            "郵件處理規則 第28條第1項 包裹快捷及代收貨款等郵件亦屬掛號郵件",
            "郵件處理規則 第28條第1項",
            MAIL_RULES_URL,
            q_mr28_1,
        ),
        (
            "郵件處理規則 第48條第1項 掛號郵件應由收件人代收人代理人同居家屬或收發管理人員收領",
            "郵件處理規則 第48條第1項",
            MAIL_RULES_URL,
            q_mr48_1,
        ),
        (
            "郵件處理規則 第50條第1項 無法投交或通知領取之掛號郵件送指定郵局招領十五日屆期退回",
            "郵件處理規則 第50條第1項",
            MAIL_RULES_URL,
            q_mr50_1,
        ),
        (
            "郵件處理規則 第50條第3項 非掛號郵件招領應持招領通知單領取必要時得請出示身分證明文件",
            "郵件處理規則 第50條第3項",
            MAIL_RULES_URL,
            q_mr50_3,
        ),
        (
            "郵件處理規則 第51條 包裹破損須當面開驗報值保價達一定數額或重三公斤以上等情形得通知至郵局領取",
            "郵件處理規則 第51條",
            MAIL_RULES_URL,
            q_mr51,
        ),
        (
            "郵件處理規則 第61條 郵件依郵政法規及中華郵政公司郵務營業規章完成投遞或領取責任即告完成",
            "郵件處理規則 第61條",
            MAIL_RULES_URL,
            q_mr61,
        ),
        (
            "郵件處理規則 第62條 收件人接收郵件未當場聲明有瑕疵並已出據領取者不得請求補償",
            "郵件處理規則 第62條",
            MAIL_RULES_URL,
            q_mr62,
        ),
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
        "round": 62,
        "topic": "代客戶領掛號信、包裹（郵件處理規則 K0050021 與郵政法 §25 查核）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "mail_rules_url": MAIL_RULES_URL,
        "mail_rules_snapshot": mr_snap,
        "mail_rules_scanned_count": len(arts),
        "mail_rules_keyword_hits": hits,
        "postal_act_snapshot": pa_snap,
        "added_titles": added_titles,
        "note": f"使用 extract_lawall_article 掃描郵件處理規則全 {len(arts)} 條（快照 {mr_snap}，has_regulation_content={ok_mr}/{state_mr}）並對照郵政法 §25；成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"規則名稱: 郵件處理規則 | 網址: {MAIL_RULES_URL} | 快照: {mr_snap} | 掃描條數: {len(arts)}")
    for kw in KEYWORDS:
        print(f"KW_HIT[{kw}]={len(hits[kw])}: {hits[kw]}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
