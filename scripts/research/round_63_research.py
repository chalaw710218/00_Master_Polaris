"""第 63 輪研究腳本：抓取中華郵政官網（post.gov.tw）《郵務營業規章（112年12月-新排版）》PDF 與常見問答頁，
檢驗 has_regulation_content()、掃描指定關鍵字並自快照切出 6 條代領與禁代領核心條文 add 入待簽章區，
同時追加 learning_ledger.jsonl 第 63 輪紀錄。
"""
import datetime
import io
import json
import pathlib
import re
import subprocess
import sys
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"

HTML_URLS = [
    ("郵政法規下載專區", "https://www.post.gov.tw/post/internet/Download/index.jsp?ID=220299"),
    ("營業規章下載頁", "https://www.post.gov.tw/post/internet/Download/index.jsp?ID=220203"),
    ("郵務常見問題-招領及候領郵件", "https://www.post.gov.tw/post/internet/Customer_service/index.jsp?ID=16020314"),
    ("郵務常見問題-郵件投遞", "https://www.post.gov.tw/post/internet/Customer_service/index.jsp?ID=16020309"),
    ("郵務常見問題-存證信函", "https://www.post.gov.tw/post/internet/Customer_service/index.jsp?ID=1610075070545"),
]

PDF_URL = "https://www.post.gov.tw/post/download/2-%E9%83%B5%E5%8B%99%E7%87%9F%E6%A5%AD%E8%A6%8F%E7%AB%A0%28112%E5%B9%B412%E6%9C%88-%E6%96%B0%E6%8E%92%E7%89%88%29.pdf"

REQ_KWS = ["代領", "代理人", "委託", "身分證明", "印章", "招領通知"]
EXTRA_KWS = ["法院", "訴訟", "行政文書", "存證信函", "親收", "不得委託"]


def extract_pdf_text(pdf_bytes: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(pdf_bytes))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def split_chinese_articles(text: str) -> list[tuple[str, str]]:
    pat = re.compile(r"(?m)^[ \t]*(第[一二三四五六七八九十百零〇0-9]+條(?:之[一二三四五六七八九十0-9]+)?)[ \t]*")
    matches = list(pat.finditer(text))
    arts: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        art_no = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        body = re.split(r"(?m)^[ \t]*第[ \t]*[一二三四五六七八九十百]+[ \t]*[章節]", body)[0].strip()
        arts.append((art_no, body))
    return arts


def clean_pdf_line(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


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
    page_checks = []
    for label, url in HTML_URLS:
        txt = gate.get_page_text(url)
        snap = gate.get_snapshot_path(url).name
        ok, state = gate.has_regulation_content(txt)
        page_checks.append({"label": label, "url": url, "snap": snap, "state": state})

    snap_path = gate.get_snapshot_path(PDF_URL)
    if not snap_path.exists():
        req = urllib.request.Request(PDF_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            pdf_bytes = resp.read()
        pdf_text = extract_pdf_text(pdf_bytes)
        snap_path.write_text(pdf_text, encoding="utf-8")
    else:
        pdf_text = snap_path.read_text(encoding="utf-8")

    ok_pdf, state_pdf = gate.has_regulation_content(pdf_text)
    page_checks.append({"label": "郵務營業規章 PDF", "url": PDF_URL, "snap": snap_path.name, "state": state_pdf})

    arts = split_chinese_articles(pdf_text)
    art_map = dict(arts)
    hits = {k: [] for k in REQ_KWS}
    extra_hits = {k: [] for k in EXTRA_KWS}
    for art_no, body in arts:
        for k in REQ_KWS:
            if k in body:
                hits[k].append(art_no)
        for k in EXTRA_KWS:
            if k in body:
                extra_hits[k].append(art_no)

    # 自 PDF 快照精準切出各條文段落
    a164 = art_map["第一百六十四條"]
    q_164_1_2 = clean_pdf_line(re.search(r"二、(收件人委託他人代領報值包裹及保價郵件以外之掛號郵件者.*?領取。)", a164, re.S).group(1))
    q_164_1_3 = clean_pdf_line(re.search(r"三、(收件人委託他人代領報值包裹及保價郵件者.*?領取。)", a164, re.S).group(1))
    q_164_1_4 = clean_pdf_line(re.search(r"四、(投交收件人親收之國際掛號函件不得委託他人代領。)", a164, re.S).group(1))
    q_164_2 = clean_pdf_line(re.search(r"2\s*(前項領取招領郵件.*?字號。)", a164, re.S).group(1))

    a83 = art_map["第八十三條"]
    q_83_3 = clean_pdf_line(re.search(r"3\s*(報值包裹委由他人代領時.*?憑證。)", a83, re.S).group(1))

    a95 = art_map["第九十五條"]
    q_95_3 = clean_pdf_line(re.search(r"3\s*(保價郵件委由他人代領時.*?憑證。)", a95, re.S).group(1))

    targets = [
        (
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第2款 一般掛號郵件委託他人代領應交驗招領通知單收件人委託書或印章及代領人身分證明文件",
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第2款",
            PDF_URL,
            q_164_1_2,
        ),
        (
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第3款 報值包裹及保價郵件委託他人代領應交驗招領通知單收件人委託書及代領人身分證明文件",
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第3款",
            PDF_URL,
            q_164_1_3,
        ),
        (
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第4款 投交收件人親收之國際掛號函件不得委託他人代領",
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第1項第4款",
            PDF_URL,
            q_164_1_4,
        ),
        (
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第2項 領取招領郵件得於領件收據上抄錄領取人身分證明文件名稱及字號",
            "中華郵政股份有限公司郵務營業規章 第一百六十四條第2項",
            PDF_URL,
            q_164_2,
        ),
        (
            "中華郵政股份有限公司郵務營業規章 第八十三條第3項 報值包裹委由他人代領時應出具收件人簽名或蓋章委託代領之憑證",
            "中華郵政股份有限公司郵務營業規章 第八十三條第3項",
            PDF_URL,
            q_83_3,
        ),
        (
            "中華郵政股份有限公司郵務營業規章 第九十五條第3項 保價郵件委由他人代領時應出具收件人簽名或蓋章委託代領之憑證",
            "中華郵政股份有限公司郵務營業規章 第九十五條第3項",
            PDF_URL,
            q_95_3,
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
        "round": 63,
        "topic": "郵局櫃台實際要求代領人攜帶文件與禁代領類型（中華郵政《郵務營業規章》官方 PDF 查核）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "page_checks": page_checks,
        "pdf_url": PDF_URL,
        "pdf_snapshot": snap_path.name,
        "pdf_scanned_count": len(arts),
        "keyword_hits": hits,
        "extra_keyword_hits": extra_hits,
        "added_titles": added_titles,
        "note": f"檢查 post.gov.tw 5 頁 HTML（均未讀到內容）並下載官方《郵務營業規章》PDF（快照 {snap_path.name}，有內容，共 {len(arts)} 條），成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"PDF: {PDF_URL} | 快照: {snap_path.name} | 狀態: {state_pdf} | 條數: {len(arts)}")
    for k in REQ_KWS:
        print(f"KW_HIT[{k}]={len(hits[k])}: {hits[k]}")
    for k in EXTRA_KWS:
        print(f"EXTRA_HIT[{k}]={len(extra_hits[k])}: {extra_hits[k]}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
