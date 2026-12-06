"""下載食藥署《含維生素或礦物質之口服藥品基準表》PDF 並以 fitz 抽字存為快照（保持 SSL 憑證驗證）。"""

import sys
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

PDF_URL = "https://www.fda.gov.tw/tc/includes/GetFile.ashx?id=f638490540947704042"
NEWS_URL = "https://www.fda.gov.tw/TC/newsContent.aspx?cid=3&id=30515"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def main() -> int:
    print("fitz 版本:", getattr(fitz, "__version__", getattr(fitz, "version", "unknown")))

    # 1. 下載 PDF（保持預設 SSL 憑證驗證，不使用 CERT_NONE）
    req_pdf = urllib.request.Request(PDF_URL, headers=HEADERS)
    with urllib.request.urlopen(req_pdf, timeout=30) as resp:
        pdf_bytes = resp.read()
    print("下載位元組數:", len(pdf_bytes))

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    extracted = "\n".join(page.get_text() for page in doc)

    snap_path = gate.get_snapshot_path(PDF_URL)
    snap_path.parent.mkdir(parents=True, exist_ok=True)
    snap_path.write_text(extracted, encoding="utf-8")
    print("快照路徑:", snap_path)
    print("快照字數(總字元數):", len(extracted))

    idx = extracted.find("維生素C")
    print("\n=== 維生素 C 那一列周圍原文 ===")
    print(extracted[max(0, idx - 60):idx + 620])

    # 2. 重新讀取公告頁確認生效日原文（保持預設 SSL 憑證驗證）
    req_news = urllib.request.Request(NEWS_URL, headers=HEADERS)
    with urllib.request.urlopen(req_news, timeout=20) as resp_n:
        news_html = resp_n.read().decode("utf-8", errors="replace")
    soup = BeautifulSoup(news_html, "html.parser")
    news_txt = soup.get_text("\n", strip=True)
    n_idx = news_txt.find("公告修正「含維生素產品認定基準表」")
    if n_idx != -1:
        print("\n=== 公告頁生效日相關原文 ===")
        print(news_txt[n_idx:n_idx + 220])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
