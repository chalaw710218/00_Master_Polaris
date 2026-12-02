"""第 66 輪研究腳本（加盟專題 1：加盟業主簽約前法定資訊揭露義務）。
1. 抓取公平會官網《公平交易委員會對於加盟業主經營行為案件之處理原則》全文快照
   (https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795)，
   先用 has_regulation_content() 判定，逐點切出並掃描關鍵字：
   「揭露」「資訊」「審閱」「日」「契約」「加盟金」「違反」「第二十五條」。
2. 自公平交易法快照 0f1974228d5e.txt 以 extract_lawall_article 核對第 25 條與第 42 條原文。
"""
import pathlib
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

FTC_URL = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795"
FTA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"
KEYWORDS = ["揭露", "資訊", "審閱", "日", "契約", "加盟金", "違反", "第二十五條"]


def split_points(page_text: str) -> list[tuple[str, str]]:
    """從公平會規範說明／處理原則全文切出「一、」「二、」... 各點。"""
    # 找出正文中「一、」開頭的點次（避免抓到頁首導覽列）
    m_start = re.search(r"(?m)^[ \t]*一、", page_text)
    if not m_start:
        return []
    body = page_text[m_start.start():]
    # 遇到頁尾常見字樣截斷
    body = re.split(r"(?m)^[ \t]*(?:最後更新日期|瀏覽人次|:::|回上一頁|相關檔案)", body)[0]
    pat = re.compile(r"(?m)^[ \t]*([一二三四五六七八九十]+)、")
    matches = list(pat.finditer(body))
    pts: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        pno = m.group(1)
        s = m.start()
        e = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        pts.append((f"第{pno}點", body[s:e].strip()))
    return pts


def main() -> int:
    txt = gate.get_page_text(FTC_URL)
    snap = gate.get_snapshot_path(FTC_URL).name
    ok, state = gate.has_regulation_content(txt)
    print(f"FTC_URL: {FTC_URL}")
    print(f"snap={snap} | len={len(txt)} | has_regulation_content={ok} ({state})")

    pts = split_points(txt)
    print(f"共切出點數: {len(pts)} 點 ({[p[0] for p in pts]})")

    hits = {k: [] for k in KEYWORDS}
    for pno, pbody in pts:
        for k in KEYWORDS:
            if k in pbody:
                hits[k].append(pno)

    print("\n=== 關鍵字掃描結果 ===")
    for k in KEYWORDS:
        print(f"KW_HIT[{k}]={len(hits[k])}: {hits[k]}")

    print("\n=== 各點全文 ===")
    for pno, pbody in pts:
        print(f"\n--- {pno} ---")
        print(pbody)

    print("\n=== 公平交易法快照 0f1974228d5e.txt 第 25 條、第 42 條 ===")
    fta_txt = gate.get_page_text(FTA_URL)
    fta_snap = gate.get_snapshot_path(FTA_URL).name
    print(f"公平交易法快照: {fta_snap}")
    print("[第25條]", re.sub(r"\s+", " ", gate.extract_lawall_article(fta_txt, "25") or "").strip())
    print("[第42條]", re.sub(r"\s+", " ", gate.extract_lawall_article(fta_txt, "42") or "").strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
