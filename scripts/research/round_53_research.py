"""第 53 輪修正研究：
1. 重跑第 53 輪 12 個官方網址，一律呼叫 bionic_knowledge_gate.has_regulation_content() 判定「有內容」或「未讀到內容」。
2. 針對未讀到內容、但網頁 HTML 中含有 PDF 附件的頁面（至少包含「臺東市公所一般(事業)廢棄物代清運代處理收費標準」
   與「臺東縣臺東市非自來水用戶一般廢棄物清除處理費繳納實施要點」），自動下載 PDF、轉成文字存成快照，
   並以「排出」「委託」「代為」「家戶」「清除」「代清運」6 個關鍵字重新掃描。
3. 由程式計算 N（讀到內容的來源數）與 M（未讀到內容的頁數），不手寫。
"""
import datetime
import hashlib
import io
import json
import pathlib
import re
import ssl
import sys
import urllib.parse
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

SNAP_DIR = ROOT / "scripts" / "snapshots"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def safe_url(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    safe_path = urllib.parse.quote(urllib.parse.unquote(parsed.path), safe="/:@!$&'()*+,;=-._~")
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, safe_path, parsed.query, parsed.fragment))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(safe_url(url), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        return r.read()


def fetch_raw(url: str) -> str:
    return fetch_bytes(url).decode("utf-8", errors="ignore")


def strip_html(raw: str) -> str:
    raw = re.sub(r"<script[\s\S]*?</script>", " ", raw, flags=re.I)
    raw = re.sub(r"<style[\s\S]*?</style>", " ", raw, flags=re.I)
    text = re.sub(r"<[^>]+>", "\n", raw)
    lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
    return "\n".join(l for l in lines if l)


def save_snap(url: str, text: str) -> str:
    h = hashlib.sha1(url.strip().encode("utf-8")).hexdigest()[:12]
    p = SNAP_DIR / f"{h}.txt"
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p.name


def pdf_bytes_to_text(data: bytes) -> str:
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception:
        pass
    try:
        import fitz
        doc = fitz.open(stream=data, filetype="pdf")
        return "\n".join(page.get_text("text") for page in doc)
    except Exception:
        pass
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)
    except Exception:
        pass
    raise RuntimeError("找不到可用的 PDF 解析套件 (pypdf / fitz / pdfplumber)")


def extract_pdf_links(html: str, base_url: str) -> list[str]:
    links = []
    # 找 .pdf 或 download/file 連結
    for m in re.finditer(r'href=["\']([^"\']+)["\']', html, re.I):
        href = m.group(1).replace("&amp;", "&")
        if ".pdf" in href.lower() or "download" in href.lower() or "file" in href.lower():
            full = urllib.parse.urljoin(base_url, href)
            if ".pdf" in full.lower() and "usemanual" not in full.lower() and full not in links:
                links.append(full)
    return links


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    kws_html = ["排出", "委託", "代為", "家戶", "清除"]
    kws_pdf = ["排出", "委託", "代為", "家戶", "清除", "代清運"]

    pages_12 = [
        ("臺東縣政府法規共用系統-環保類目錄", "https://law.taitung.gov.tw/LawCategoryContentList.aspx?CategoryID=024"),
        ("臺東縣各鄉(鎮、市)公所清潔人員設置參考基準", "https://law.taitung.gov.tw/LawContent.aspx?id=GL000650"),
        ("臺東縣垃圾焚化廠操作營運監督委員會設置要點", "https://law.taitung.gov.tw/LawContent.aspx?id=FL039424"),
        ("臺東縣各機關使用垃圾焚化廠焚化再生粒料作業要點", "https://law.taitung.gov.tw/LawContent.aspx?id=GL000571"),
        ("臺東縣環境教育審議會設置要點", "https://law.taitung.gov.tw/LawContent.aspx?id=GL000067"),
        ("臺東縣政府環境影響評估審查委員會專家學者委員遴選要點", "https://law.taitung.gov.tw/LawContent.aspx?id=GL000462"),
        ("臺東縣環境保護局回收廢棄物變賣所得款項保管使用要點", "https://law.taitung.gov.tw/LawContent.aspx?id=FL041542"),
        ("臺東縣環保局-廢棄物管理", "https://ttepb.taitung.gov.tw/cl.aspx?n=14744"),
        ("臺東縣環保局-垃圾自主資訊專區", "https://ttepb.taitung.gov.tw/cl.aspx?n=15580"),
        ("臺東市公所-本所法規查詢", "https://www.taitungcity.gov.tw/article/本所法規查詢"),
        ("臺東市公所一般(事業)廢棄物代清運代處理收費標準", "https://www.taitungcity.gov.tw/article/臺東市公所一般(事業)廢棄物代清運代處理收費標準2024120916"),
        ("臺東縣臺東市非自來水用戶一般廢棄物清除處理費繳納實施要點", "https://www.taitungcity.gov.tw/article/臺東縣臺東市非自來水用戶一般廢棄物清除處理費繳納實施要點2024120311"),
    ]

    print("=" * 72)
    print("【第 3 步】重跑第 53 輪 12 個網址：判定「有內容」或「未讀到內容」")
    print("=" * 72)

    page_results = []
    pdf_candidates = []
    n_html_content = 0
    m_html_no_content = 0

    for idx, (title, url) in enumerate(pages_12, 1):
        try:
            raw_html = fetch_raw(url)
            txt = strip_html(raw_html)
            snap = save_snap(url, txt)
            ok, state = gate.has_regulation_content(txt)
            if ok:
                n_html_content += 1
                counts = {k: txt.count(k) for k in kws_html}
                print(f"  {idx:02d}. [{state}] {title} | snap={snap} | counts={counts}")
            else:
                m_html_no_content += 1
                pdfs = extract_pdf_links(raw_html, url)
                print(f"  {idx:02d}. [{state}] {title} | snap={snap} | pdf_links={len(pdfs)}")
                for pu in pdfs:
                    pdf_candidates.append((title, url, pu))
            page_results.append({
                "index": idx,
                "title": title,
                "url": url,
                "snapshot": snap,
                "status": state,
                "counts": {k: txt.count(k) for k in kws_html} if ok else None,
            })
        except Exception as e:
            m_html_no_content += 1
            print(f"  {idx:02d}. [未讀到內容] {title} | ERR={e}")
            page_results.append({"index": idx, "title": title, "url": url, "status": "未讀到內容", "error": str(e)})

    print("\n" + "=" * 72)
    print("【第 4 步】下載未讀到內容頁面之 PDF 附件、轉文字存快照並重掃 6 關鍵字")
    print("=" * 72)

    pdf_results = []
    n_pdf_content = 0
    for parent_title, parent_url, pdf_url in pdf_candidates:
        try:
            data = fetch_bytes(pdf_url)
            pdf_txt = pdf_bytes_to_text(data)
            pdf_snap = save_snap(pdf_url, pdf_txt)
            ok_pdf, state_pdf = gate.has_regulation_content(pdf_txt)
            counts_pdf = {k: pdf_txt.count(k) for k in kws_pdf}
            if ok_pdf:
                n_pdf_content += 1
            print(f"  PDF [{state_pdf}] 來源={parent_title}")
            print(f"      URL={pdf_url}")
            print(f"      snap={pdf_snap} (len={len(pdf_txt)}) | counts={counts_pdf}")
            print(f"      --- PDF 正文預覽 ---")
            print(re.sub(r"\s+", " ", pdf_txt).strip()[:1200])
            pdf_results.append({
                "parent_title": parent_title,
                "parent_url": parent_url,
                "pdf_url": pdf_url,
                "snapshot": pdf_snap,
                "status": state_pdf,
                "counts": counts_pdf,
            })
        except Exception as e:
            print(f"  PDF [失敗] 來源={parent_title} | URL={pdf_url} | ERR={e}")
            pdf_results.append({
                "parent_title": parent_title,
                "parent_url": parent_url,
                "pdf_url": pdf_url,
                "status": "未讀到內容",
                "error": str(e),
            })

    total_N = n_html_content + n_pdf_content
    total_M = m_html_no_content
    print("\n" + "=" * 72)
    print(f"【程式統計】N = {total_N}（HTML 有內容 {n_html_content} 頁 + PDF 有內容 {n_pdf_content} 份） | M = {total_M}（HTML 未讀到內容頁數）")
    print("=" * 72)

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 53,
        "sub_action": "correction",
        "topic": "更正第 53 輪：加入 has_regulation_content 過濾選單空殼頁，下載並掃描臺東市公所 PDF 附件",
        "started": started,
        "ended": ended,
        "status": "completed",
        "N_with_content": total_N,
        "N_html_content": n_html_content,
        "N_pdf_content": n_pdf_content,
        "M_no_content": total_M,
        "page_results": page_results,
        "pdf_results": pdf_results,
        "note": f"重跑第 53 輪 12 頁並下載掃描 PDF 附件：讀到內容的 N={total_N} 個來源（HTML {n_html_content} + PDF {n_pdf_content}），另有 M={total_M} 頁 HTML 未讀到內容。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
