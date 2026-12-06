"""
bionic_knowledge_gate.py
雪柔仿生學習系統知識入庫與出處檢驗程式 (Bionic Knowledge Ingestion Gatekeeper) v4.0

規格升級（創辦人主權簽章接軌版）：
1. add 改為寫入 01_Cognitive_Log/00_待簽章區.md，不再直接寫入事實庫；validate_entry 物理核驗全部照舊。
2. sign 指令（由創辦人品碩親自執行）：
   a. 列出待簽章區所有條目明細（反盲簽展示）
   b. payload = {"action":"fact_ingest","office":"falcon","entries_sha256":<每條條目文字的sha256清單>}
   c. 呼叫 founder_auth.sign_founder_action(payload)
   d. 簽章成功後將條目搬進 01_事實庫.md，簽章存到 01_事實庫.sigs.jsonl，清空待簽章區
3. check 加上創辦人簽章驗證：
   事實庫中每一條的 sha256，都必須出現在某一行已通過 verify_founder_action 的簽章批次中；找不到或驗簽失敗印出行號並 Exit Code 1。
   （若事實庫為空，條目數為 0，則直接 Exit Code 0）。
"""

import argparse
import datetime
import hashlib
import html
import json
import re
import sys
from pathlib import Path

# 強制 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SNAP_DIR = HERE / "snapshots"
BIONIC_CORE = WORKSPACE / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))

from evidence_gate import quote_in_page, fetch_page_text, _normalize
import founder_auth

LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
PENDING_BANK_PATH = LOG_DIR / "00_待簽章區.md"
REJECTED_BANK_PATH = LOG_DIR / "00_退回區.md"
FACT_BANK_PATH = LOG_DIR / "01_事實庫.md"
SIGS_PATH = LOG_DIR / "01_事實庫.sigs.jsonl"
ARCHIVE_BANK_PATH = LOG_DIR / "_舊條目封存.md"

LAST_CHECK_WARNINGS: list[tuple[int, str]] = []


def canon_entry_text(title: str, source: str, url: str, quote: str) -> str:
    """條目標準化字串格式（用於精確計算 sha256）"""
    return f"### {title.strip()}\n出處：{source.strip()} {url.strip()}\n原文：「{quote.strip()}」"


def compute_entry_sha256(title: str, source: str, url: str, quote: str) -> str:
    return hashlib.sha256(canon_entry_text(title, source, url, quote).encode("utf-8")).hexdigest()


def get_snapshot_path(url: str) -> Path:
    norm_url = url.strip()
    h = hashlib.sha1(norm_url.encode("utf-8")).hexdigest()[:12]
    return SNAP_DIR / f"{h}.txt"


def get_page_text(url: str) -> str:
    snap = get_snapshot_path(url)
    if snap.exists():
        return snap.read_text(encoding="utf-8")
    text = fetch_page_text(url)
    if text and text.strip():
        SNAP_DIR.mkdir(parents=True, exist_ok=True)
        snap.write_text(text, encoding="utf-8")
    return text


def extract_page_title(page_text: str) -> str:
    m = re.search(r"<title>(.*?)</title>", page_text, re.IGNORECASE | re.DOTALL)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    for line in page_text.splitlines():
        line = line.strip()
        if line and not line.startswith("<!--") and not re.fullmatch(r"\d+", line):
            return line
    return ""


def join_lawoldver_wraps(text: str) -> str:
    """將 LawOldVer 舊版法規頁單條內的硬換行直接接合（不補空格），避免中文字中間夾雜多餘空格。"""
    return re.sub(r"[ \t]*\r?\n[ \t]*", "", text).strip()


def extract_lawall_article(page_text: str, art_no: str) -> str | None:
    """從 LawAll / LawOldVer 全文頁切出指定條號（第 N 條）到下一個「第 X 條」之前的文字"""
    pat = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")
    matches = list(pat.finditer(page_text))
    if not matches:
        return None
    target_no = re.sub(r"\s+", "", art_no)
    for i, m in enumerate(matches):
        if m.group(1) == target_no:
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(page_text)
            body = page_text[start:end]
            body = re.split(r"(?m)^[ \t]*第[ \t]*[一二三四五六七八九十百]+[ \t]*章", body)[0]
            body = re.split(r"(?m)^[ \t]*:::", body)[0]
            return body.strip()
    return None


def has_regulation_content(page_text: str) -> tuple[bool, str]:
    """判斷抓取頁面是否包含法規條文內容（避免只有網站選單卻被誤算成「掃過、0 筆」）。
    規則：頁面內至少出現一次條文編號（「第 N 條」、行首「一、/二、…」或「（一）/（二）…」）才算「有內容」，
    否則一律判「未讀到內容」，不可作為「找不到」的依據。
    """
    if not page_text or not page_text.strip():
        return False, "未讀到內容"
    has_art = re.search(r"第[ \t]*[0-9一二三四五六七八九十百]+(?:-[0-9]+)?[ \t]*條", page_text) is not None
    has_cn_num = re.search(r"(?m)^[ \t]*[一二三四五六七八九十百]+、", page_text) is not None
    has_paren_num = re.search(r"[（(][一二三四五六七八九十百]+[)）]", page_text) is not None
    if has_art or has_cn_num or has_paren_num:
        return True, "有內容"
    return False, "未讀到內容"


def _expand_article_tokens(raw_list: str) -> set[str]:
    """展開條號列舉與範圍（如 39～39-5、22～26、27-2、27-3、96-1）"""
    result: set[str] = set()
    cleaned = re.sub(r"\s+", "", raw_list)
    for token in re.split(r"[、，,]", cleaned):
        if not token:
            continue
        m_range = re.match(r"^(\d+)(?:-(\d+))?[～~至](\d+)(?:-(\d+))?$", token)
        if m_range:
            s_main, s_sub, e_main, e_sub = m_range.groups()
            if s_sub is None and e_sub is None:
                for n in range(int(s_main), int(e_main) + 1):
                    result.add(str(n))
            elif s_main == e_main and e_sub is not None:
                if s_sub is None:
                    result.add(s_main)
                    start_sub = 1
                else:
                    start_sub = int(s_sub)
                for n in range(start_sub, int(e_sub) + 1):
                    result.add(f"{s_main}-{n}")
            else:
                result.add(f"{s_main}-{s_sub}" if s_sub else s_main)
                result.add(f"{e_main}-{e_sub}" if e_sub else e_main)
        elif re.match(r"^\d+(?:-\d+)?$", token):
            result.add(token)
    return result


def extract_not_yet_effective_articles(page_text: str) -> set[str]:
    """若快照包含「尚未生效」或「尚未施行」，自生效狀態段解析尚未生效之條號集合"""
    m_flag = re.search(r"尚未生效|尚未施行", page_text)
    if not m_flag:
        return set()
    # 截取生效狀態區塊（至「法規類別：」或「第 1 條」前，最多 3000 字元）
    tail = page_text[m_flag.start():m_flag.start() + 3000]
    m_end = re.search(r"法規類別：|第\s*1\s*條", tail)
    block = tail[:m_end.start()] if m_end else tail
    block = html.unescape(block)

    result: set[str] = set()
    # 僅收集「整條」尚未生效/施行之條號；若條號後緊接「第X項/第X款」（僅部分項款特定情形未生效）則不誤判整條未生效
    for m in re.finditer(r"第\s*([0-9\-、，,～~至\s]+?)\s*條(?!\s*第\s*[0-9一二三四五六七八九十]+\s*[項款])", block):
        result.update(_expand_article_tokens(m.group(1)))
    return result


def extract_qa_item(page_text: str, qa_code: str) -> str | None:
    """從問答集文件切出指定問答編號（如 A1-2、Q6-15）到下一個問答編號之前的文字"""
    pat = re.compile(r"(?m)^[ \t]*([AQ]\d+(?:-\d+)+)[ \t]*[：:︰]")
    matches = list(pat.finditer(page_text))
    if not matches:
        return None
    target = qa_code.strip().upper()
    for i, m in enumerate(matches):
        if m.group(1).upper() == target:
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(page_text)
            return page_text[start:end].strip()
    return None


def extract_header_mentioned_pending_articles(header_snippet: str) -> set[str]:
    """自頁首生效狀態文字中解析所有被提及（含整條與部分項款）尚未施行之條號集合。"""
    text = html.unescape(header_snippet)
    m_eff = re.search(r"生效狀態[：:]", text)
    block = text[m_eff.start():] if m_eff else text
    m_hist = re.search(r"沿革", block)
    if m_hist:
        block = block[:m_hist.start()]
    result: set[str] = set()
    for m in re.finditer(r"第\s*([0-9\-、，,～~至\s]+?)\s*條", block):
        result.update(_expand_article_tokens(m.group(1)))
    return result


def extract_article_pending_segment(header_snippet: str, art_no: str) -> str:
    """從頁首生效狀態文字中，切出與指定條號相關的那一段（至下一個 '、第M條'、'；' 或 '。' 前）。"""
    text = html.unescape(header_snippet)
    m_eff = re.search(r"生效狀態[：:]", text)
    block = text[m_eff.start():] if m_eff else text
    m_hist = re.search(r"沿革", block)
    if m_hist:
        block = block[:m_hist.start()]
    for m in re.finditer(r"第\s*([0-9\-、，,～~至\s]+?)\s*條", block):
        if art_no in _expand_article_tokens(m.group(1)):
            tail = block[m.start():]
            m_end = re.search(r"、\s*第\s*[0-9\-]|；|。", tail)
            seg = tail[:m_end.start()] if m_end else tail
            return seg.strip()
    return ""


def extract_header_effective_status(page_text: str) -> tuple[bool, bool, str]:
    """檢查法規頁首區是否可讀及是否含「尚未生效／尚未施行／暫不施行／另定施行日期」字樣。
    回傳 (has_header, has_pending, header_snippet)
    """
    if not page_text or not page_text.strip():
        return False, False, ""
    norm = re.sub(r"\s+", " ", html.unescape(page_text[:6000]))
    m_start = re.search(r"法規名稱[：:]", norm)
    if not m_start:
        return False, False, ""
    tail = norm[m_start.start():]
    if not re.search(r"修正日期[：:]|發布日期[：:]|公布日期[：:]|生效狀態[：:]", tail[:1200]):
        return False, False, ""
    m_end = re.search(r"法規類別[：:]|所有條文|第\s*1\s*條", tail[10:])
    header_snippet = tail[: (10 + m_end.start())] if m_end else tail[:1500]
    header_snippet = header_snippet.strip()
    compact = re.sub(r"\s+", "", header_snippet)
    has_pending = bool(re.search(r"尚未生效|尚未施行|暫不施行|另定施行日期", compact))
    return True, has_pending, header_snippet


def get_header_status_with_fallback(
    url: str,
    page_text: str,
    allow_network: bool = True,
) -> tuple[bool, bool, str, str]:
    """取得頁首施行狀態；若單條頁無頁首且為 law.moj pcode 網址，以同 pcode 之 LawAll 頁首為備援。
    回傳 (has_header, has_pending, header_snippet, source_tag)
    source_tag: 'direct' | 'fallback' | 'lawmoj_unreadable' | 'non_lawmoj'
    """
    has_header, has_pending, header_snippet = extract_header_effective_status(page_text)
    if has_header:
        return True, has_pending, header_snippet, "direct"

    m_pcode = re.search(r"pcode=([^&\s]+)", url or "")
    if "law.moj.gov.tw" in (url or "") and m_pcode:
        lawall_url = f"https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode={m_pcode.group(1)}"
        fb_text = None
        fb_snap = get_snapshot_path(lawall_url)
        if fb_snap.exists():
            fb_text = fb_snap.read_text(encoding="utf-8")
        elif allow_network:
            try:
                fb_text = get_page_text(lawall_url)
            except Exception:
                fb_text = None
        if fb_text:
            fb_has, fb_pending, fb_snippet = extract_header_effective_status(fb_text)
            if fb_has:
                return True, fb_pending, fb_snippet, "fallback"
        return False, False, "", "lawmoj_unreadable"

    return False, False, "", "non_lawmoj"


def validate_effective_note(
    page_text: str,
    effective_note: str | None,
    source: str = "",
    title: str = "",
    url: str = "",
) -> tuple[bool, str, str | None]:
    """依網頁頁首施行狀態（含 LawAll 備援）驗證 --effective-note 參數。"""
    note = effective_note.strip() if effective_note and effective_note.strip() else None
    has_header, has_pending, header_snippet, tag = get_header_status_with_fallback(
        url, page_text, allow_network=True
    )
    if not has_header:
        if tag == "non_lawmoj":
            if not note or "人工核對" not in note:
                return (
                    False,
                    "非全國法規資料庫來源無機器可讀頁首，必須填寫 --effective-note 並包含「人工核對」四字",
                    None,
                )
            return True, "", note
        return False, "無法檢查施行狀態，請改用整部法規頁或人工核對", None
    if has_pending:
        if not note:
            return (
                False,
                f"證據網頁頁首含「尚未生效／尚未施行」（{header_snippet}），必須填寫 --effective-note 說明施行狀態",
                None,
            )
        if "已施行" not in note and "尚未施行" not in note:
            return (
                False,
                "--effective-note 內容必須包含「已施行」或「尚未施行」其中一詞（不可僅填無、N/A 或待補）",
                None,
            )
        ref = parse_law_ref(source) or parse_law_ref(title)
        if not ref:
            return (
                False,
                f"讀不出條號，請改用『第N條』格式（出處：{source}；註記：{note}）",
                None,
            )
        art_no = ref[1]
        mentioned = extract_header_mentioned_pending_articles(header_snippet)
        if art_no in mentioned:
            if "尚未施行" not in note:
                return (
                    False,
                    f"出處條號（第{art_no}條）被頁首生效狀態列為部分或全部尚未施行，--effective-note 必須包含「尚未施行」（註記：{note}；頁首原文：{header_snippet}）",
                    None,
                )
            for m in re.finditer(r"尚未施行", note):
                prefix = re.sub(r"\s+", "", note[max(0, m.start() - 6):m.start()])[-3:]
                if re.search(r"(?:不屬|不是|並非|沒有|非|無|不)$|不屬|不是|並非|沒有|非|無|不", prefix):
                    return (
                        False,
                        f"註記不可於「尚未施行」前使用否定詞（註記原文：{note}；規則：條號在頁首尚未施行清單內時，「尚未施行」前 3 字內不可含不屬/不是/非/並非/無/沒有/不）",
                        None,
                    )
            if "第" not in note or not any(ch in note for ch in ("款", "項", "條")):
                return (
                    False,
                    f"註記必須具體說明哪一條／項／款尚未施行（註記原文：{note}；規則：不可僅填「尚未施行」，必須含「第」與「條／項／款」）",
                    None,
                )
            if "已施行" in note and ("第" not in note or ("款" not in note and "項" not in note)):
                return (
                    False,
                    f"註記同時含「已施行」與「尚未施行」時，必須明確說明是哪一款或哪一項（註記原文：{note}；規則：必須含「第」與「款」或「項」）",
                    None,
                )
            seg = extract_article_pending_segment(header_snippet, art_no)
            compact_seg = re.sub(r"\s+", "", seg)
            compact_note = re.sub(r"\s+", "", note)
            if len(compact_seg) < 12:
                if compact_seg and compact_seg not in compact_note:
                    return (
                        False,
                        f"註記必須逐字包含頁首該條原文整段（不足12字）（頁首原文：{seg}）",
                        None,
                    )
            else:
                matched_12 = any(
                    compact_seg[i:i + 12] in compact_note
                    for i in range(len(compact_seg) - 11)
                )
                if not matched_12:
                    return (
                        False,
                        f"註記去空白後必須逐字包含頁首該條原文至少連續 12 個字（頁首該條原文：{seg}）",
                        None,
                    )
    return True, "", note


def validate_entry(source: str, url: str, quote: str, page_text: str, title: str = "") -> (bool, str):
    """
    統一驗證知識條目（add 與 check 共用）：
    1. 參數完整性
    2. 黑名單部分比對（網路、待補、N/A、無、-、空白）
    3. 法規名稱檢查：比對網頁標題行（防範導覽列熱門詞彙滲漏與不完整簡稱）
    4. 條號連續性檢查；若為 LawAll 全文頁，限定切出該條號區間再核驗摘句
    5. quote_in_page 原文摘句物理核驗
    """
    if not source or not source.strip():
        return False, "出處名稱不得為空"
    if not url or not url.strip() or not re.match(r"^https?://", url.strip()):
        return False, "網址無效或不得為空"
    if not quote or not quote.strip():
        return False, "原文摘句不得為空"
    if not page_text or not page_text.strip():
        return False, "網頁內容為空，拒絕入庫"

    s = source.strip()
    u = url.strip()
    q = quote.strip()

    # 1. 黑名單部分比對
    s_clean = re.sub(r"\s+", "", s)
    s_lower = s_clean.lower()
    if any(k in s_lower for k in ["網路", "待補", "n/a"]):
        return False, f"出處名稱 '{s}' 包含禁用關鍵字（網路/待補/N/A）"
    if s_clean in ["無", "-", "空白", "none", "null"]:
        return False, f"出處名稱 '{s}' 屬於禁用出處"

    # 2. 網頁標題與法規名稱完全比對
    page_title = extract_page_title(page_text)
    if not page_title:
        return False, "快照/網頁中找不到有效的標題行，拒絕入庫"

    clean_title = re.sub(r"\s+", "", page_title)
    clean_page = re.sub(r"\s+", "", page_text)

    extracted_art_no = None

    # 出處包含「法規名稱 第 N 條」（採貪婪匹配，避免法規名稱本身含「第十條」如《...第十條規定參加保險辦法》時誤截）
    m_law_art = re.search(r"^(.+)\s+第\s*([0-9\-一二三四五六七八九十百零〇]+)\s*條", s) or re.search(r"^(.+)第\s*([0-9\-一二三四五六七八九十百零〇]+)\s*條", s)
    if m_law_art:
        law_name = m_law_art.group(1).strip()
        art_no = m_law_art.group(2).strip()
        extracted_art_no = art_no
        clean_law = re.sub(r"\s+", "", law_name)
        target_art = f"第{art_no}條"

        # 嘗試從標題行中提取完整法定法規名稱（以 &#167; 或 § 分隔）
        m_full_law = re.split(r"&#167;|§", clean_title)
        if len(m_full_law) >= 2 and m_full_law[0]:
            expected_full_law = m_full_law[0].strip()
            # 必須完全等於法定完整法規名稱（徹底阻斷 B10「條例」、B11「觀光」等不完整縮寫）
            if clean_law != expected_full_law:
                return False, f"出處法規名稱 '{clean_law}' 不完整或不符，法定完整名稱為 '{expected_full_law}'"
        else:
            # 標題行無 &#167; 或 § 時，回退至標題行包含比對
            if clean_law and clean_law not in clean_title:
                return False, f"出處所載法規名稱 '{clean_law}' 未在網頁標題（{page_title}）中出現"

        # 條號必須出現在網頁文字上
        if target_art not in clean_page:
            return False, f"出處所載條號 '{target_art}' 去除空白後未在網頁文字中連續出現"
    else:
        m_article = re.search(r"第\s*([0-9\-一二三四五六七八九十]+)\s*條", s)
        if m_article:
            extracted_art_no = m_article.group(1).strip()
            target_art = f"第{extracted_art_no}條"
            if target_art not in clean_page:
                return False, f"出處所載條號 '{target_art}' 去除空白後未在網頁文字中連續出現"

    # 3. 檢查「尚未生效 / 尚未施行」條文標記要求
    if extracted_art_no:
        not_eff_set = extract_not_yet_effective_articles(page_text)
        norm_art_no = re.sub(r"\s+", "", extracted_art_no)
        if norm_art_no in not_eff_set:
            if "（已公布未施行）" not in (title or "") and "(已公布未施行)" not in (title or ""):
                return False, f"條文「第{norm_art_no}條」屬於已公布尚未生效/施行之條文，標題必須加上「（已公布未施行）」"

    # 4. LawAll / LawOldVer 全文頁強制切出該條號文字區間，防止跨條錯位；
    #    多條文 PDF／全文規章亦依條號切出單條區間；問答編號強制切出該編號區間
    is_lawall = "lawall" in u.lower() or "lawoldver" in u.lower()
    search_text = page_text
    qa_code = None
    if is_lawall and extracted_art_no:
        article_text = extract_lawall_article(page_text, extracted_art_no)
        if article_text is None:
            return False, f"LawAll 全文頁中無法切出出處所載「第{extracted_art_no}條」之條文區塊"
        if "lawoldver" in u.lower():
            article_text = join_lawoldver_wraps(article_text)
        search_text = article_text
    elif extracted_art_no:
        # 針對含多條獨立條號標題之全文文件（如 PDF 營業規章），同樣切出該條區間防止跨條錯位
        multi_pat = re.compile(
            r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9\-一二三四五六七八九十百零〇]+)[ \t]*條(?:[ \t]*$|[ \t]+)"
        )
        multi_matches = list(multi_pat.finditer(page_text))
        if len(multi_matches) >= 2:
            norm_target = re.sub(r"\s+", "", extracted_art_no)
            found_block = None
            for i, mm in enumerate(multi_matches):
                if re.sub(r"\s+", "", mm.group(1)) == norm_target:
                    b_start = mm.end()
                    b_end = multi_matches[i + 1].start() if i + 1 < len(multi_matches) else len(page_text)
                    cand = page_text[b_start:b_end]
                    cand = re.split(r"(?m)^[ \t]*第[ \t]*[一二三四五六七八九十百]+[ \t]*[章節]", cand)[0]
                    found_block = cand.strip()
                    break
            if found_block is not None:
                search_text = found_block
    else:
        m_qa = re.search(r"(?<![A-Za-z0-9])([AQ]\d+(?:-\d+)+)(?![A-Za-z0-9\-])", s)
        if m_qa:
            qa_code = m_qa.group(1)
            qa_block = extract_qa_item(page_text, qa_code)
            if qa_block is None:
                return False, f"問答集文件中無法切出出處所載編號「{qa_code}」之區塊"
            search_text = qa_block

    # 5. quote_in_page 物理摘句核驗
    ok, why = quote_in_page(q, search_text)
    if not ok and "摘句太短" in why and is_lawall and extracted_art_no:
        # 若該單條條文全文即短於 20 字（如藥事法第65條僅11字），且摘句完全等於該條全文（≥5字）則放行
        norm_q = _normalize(q)
        norm_art = _normalize(search_text)
        if len(norm_art) < 20 and len(norm_q) >= 5 and norm_q == norm_art:
            ok, why = quote_in_page(q, search_text, min_fragment=len(norm_q))
        else:
            # 若出處明確載明「第 N 項」，且該第 N 項全文即短於 20 字（如公平交易法第21條第4項僅16字），
            # 摘句完全等於該項全文（≥5字）才放行；缺字或改字一律維持退回
            m_para = re.search(r"第([0-9一二三四五六七八九十]+)項", s)
            if m_para:
                cn_map = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
                p_raw = m_para.group(1)
                p_idx = int(p_raw) if p_raw.isdigit() else cn_map.get(p_raw, 0)
                raw_chunks = [p.strip() for p in re.split(r"\s{2,}|\n+", search_text.strip()) if p.strip()]
                paras = []
                for ch in raw_chunks:
                    if paras and re.match(r"^(?:[一二三四五六七八九十百]+、|[（(][一二三四五六七八九十百]+[)）])", ch):
                        paras[-1] = paras[-1] + " " + ch
                    else:
                        paras.append(ch)
                if 1 <= p_idx <= len(paras):
                    norm_para = _normalize(paras[p_idx - 1])
                    if len(norm_para) < 20 and len(norm_q) >= 5 and norm_q == norm_para:
                        ok, why = quote_in_page(q, search_text, min_fragment=len(norm_q))

    if not ok:
        if is_lawall and extracted_art_no:
            return False, f"摘句比對失敗（LawAll 已限定於第{extracted_art_no}條內核驗）：{why}"
        if qa_code:
            return False, f"摘句比對失敗（已限定於問答編號 {qa_code} 內核驗）：{why}"
        return False, f"摘句比對失敗：{why}"

    return True, "驗證合格"


def init_buffers():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if not PENDING_BANK_PATH.exists():
        header_pending = """# ⏳ 雪柔·法務認知待簽章區 (Sheryl Pending Ingestion Buffer)

> 本區條目已通過物理證據核驗，等待創辦人（品碩）親自審批並簽章入庫。
> 未經創辦人 Schnorr 密碼學簽章，嚴禁直接併入事實庫。

---
"""
        PENDING_BANK_PATH.write_text(header_pending, encoding="utf-8")

    if not FACT_BANK_PATH.exists():
        header_fact = """# 🏛️ 雪柔·法務認知事實庫 (Sheryl Legal Ground-Truth Fact Bank)

> 本事實庫為雪柔特化版仿生學習系統唯一法定事實來源。
> 嚴禁手動編輯，所有條目必須透過 `bionic_knowledge_gate.py sign` 經創辦人親自審批簽章後始得寫入。

---
"""
        FACT_BANK_PATH.write_text(header_fact, encoding="utf-8")


def parse_entries_from_markdown(content: str) -> list[dict]:
    """解析 Markdown 內容中的所有合規條目"""
    entries = []
    lines = content.splitlines()
    
    current_title = None
    current_source = None
    current_url = None
    current_quote = None
    title_line = 0
    url_line = 0
    quote_line = 0

    just_appended = False
    for idx, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        if not line:
            continue
        if line == "---":
            just_appended = False
            continue
        if line.startswith("取代：") and just_appended and entries:
            entries[-1]["replaces"] = line[3:].strip()
            continue
        if line.startswith("施行註記：") and just_appended and entries:
            entries[-1]["effective_note"] = line[5:].strip()
            continue
        if line.startswith("### "):
            just_appended = False
            current_title = line[4:].strip()
            title_line = idx
            current_source = None
            current_url = None
            current_quote = None
            continue
        if line.startswith("出處："):
            parts = line[3:].strip().split()
            if len(parts) >= 2 and re.match(r"^https?://", parts[-1]):
                current_url = parts[-1].strip()
                current_source = " ".join(parts[:-1]).strip()
                url_line = idx
            continue
        if line.startswith("原文：「") and line.endswith("」"):
            current_quote = line[4:-1].strip()
            quote_line = idx
            if current_title and current_source and current_url and current_quote:
                sha256 = compute_entry_sha256(current_title, current_source, current_url, current_quote)
                entries.append({
                    "title": current_title,
                    "source": current_source,
                    "url": current_url,
                    "quote": current_quote,
                    "title_line": title_line,
                    "url_line": url_line,
                    "quote_line": quote_line,
                    "sha256": sha256,
                    "replaces": None,
                    "effective_note": None,
                })
                just_appended = True
                current_title = None
                current_source = None
                current_url = None
                current_quote = None
            continue
    return entries


def _cn_to_digits(s: str) -> str:
    """將簡易中文數字（一～九十九）或阿拉伯數字統一為阿拉伯數字字串"""
    s = re.sub(r"\s+", "", s)
    if re.fullmatch(r"[0-9]+(?:-[0-9]+)?", s):
        return s
    cn_d = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
    if s == "十":
        return "10"
    if "十" in s:
        parts = s.split("十", 1)
        tens = cn_d.get(parts[0], 1) if parts[0] else 1
        ones = cn_d.get(parts[1], 0) if parts[1] else 0
        return str(tens * 10 + ones)
    if s in cn_d:
        return str(cn_d[s])
    return s


def parse_law_ref(source_or_title: str) -> tuple[str, str, str] | None:
    """從出處或條目標題（含舊格式『... - 民法 第224條』）解析 (法規名稱, 條號, 項號)。
    項號為空字串 '' 表示整條；有寫「第N項」時回傳數字字串（如 '3'）。
    """
    if not source_or_title or not source_or_title.strip():
        return None
    s = source_or_title.strip()
    # 舊格式常為 "24. xxx (English) - 民法 第224條"
    if " - " in s:
        tail = s.rsplit(" - ", 1)[-1].strip()
        if "第" in tail and "條" in tail:
            s = tail
    m = re.search(
        r"^(.+?)\s+第\s*([0-9]+(?:-[0-9]+)?|[一二三四五六七八九十]+)\s*條(?:\s*第\s*([0-9]+|[一二三四五六七八九十]+)\s*項)?(?:\s*第\s*([0-9]+|[一二三四五六七八九十]+)\s*款)?",
        s,
    )
    if not m:
        m = re.search(
            r"^(.+)第\s*([0-9]+(?:-[0-9]+)?|[一二三四五六七八九十]+)\s*條(?:\s*第\s*([0-9]+|[一二三四五六七八九十]+)\s*項)?(?:\s*第\s*([0-9]+|[一二三四五六七八九十]+)\s*款)?",
            s,
        )
    if not m:
        return None
    law = re.sub(r"\s+", "", m.group(1))
    art = _cn_to_digits(m.group(2))
    para = _cn_to_digits(m.group(3)) if m.group(3) else ""
    sub = _cn_to_digits(m.group(4)) if m.group(4) else ""
    sub_key = f"{para}k{sub}" if sub else para
    if not law or not art:
        return None
    return (law, art, sub_key)


def _entry_law_ref(entry: dict) -> tuple[str, str, str] | None:
    """同時解析出處與標題，若同法規同條且其中一方有更細的項／款次，採用較精細者"""
    r_src = parse_law_ref(entry.get("source", ""))
    r_ttl = parse_law_ref(entry.get("title", ""))
    if r_src and r_ttl and r_src[0] == r_ttl[0] and r_src[1] == r_ttl[1]:
        return r_ttl if (not r_src[2] and r_ttl[2]) else r_src
    return r_src or r_ttl


def _quotes_overlap_contain(q1: str, q2: str) -> bool:
    """判斷兩段摘句正規化後是否其中一段包含另一段（用於區分真正內容重複 vs 同項本文與但書）"""
    n1 = _normalize(q1 or "")
    n2 = _normalize(q2 or "")
    return bool(n1 and n2 and (n1 in n2 or n2 in n1))


def find_overlaps_and_duplicates(
    fb_path: Path | None = None,
    pb_path: Path | None = None,
) -> tuple[list[str], list[str]]:
    """掃描事實庫與待簽章區全部條目，回傳 (完全重複清單, 重疊警告清單)。
    完全重複：法規、條、項相同，且正規化後其中一段原文包含另一段。
    重疊警告：同法規同條但項不同，或同條同項但原文互不包含（如本文與但書、舊標題未標項次之不同項）。
    """
    fb = fb_path or FACT_BANK_PATH
    pb = pb_path or PENDING_BANK_PATH
    all_items = []
    if fb.exists():
        for e in parse_entries_from_markdown(fb.read_text(encoding="utf-8")):
            all_items.append(("事實庫", e))
    if pb.exists():
        for e in parse_entries_from_markdown(pb.read_text(encoding="utf-8")):
            all_items.append(("待簽章區", e))

    by_exact: dict[tuple[str, str, str], list[tuple[str, dict]]] = {}
    by_art: dict[tuple[str, str], list[tuple[str, str, dict]]] = {}
    for loc, e in all_items:
        ref = _entry_law_ref(e)
        if not ref:
            continue
        law, art, para = ref
        by_exact.setdefault((law, art, para), []).append((loc, e))
        by_art.setdefault((law, art), []).append((para, loc, e))

    duplicates = []
    dup_art_keys: set[tuple[str, str]] = set()
    same_para_diff_quote_arts: set[tuple[str, str]] = set()

    for (law, art, para), grp in sorted(by_exact.items()):
        if len(grp) <= 1:
            continue
        # 檢查組內是否有任兩筆原文互相包含（排除「待簽章區取代案 vs 事實庫被取代舊條目」之合法取代關係）
        has_contain = False
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                loc_i, e_i = grp[i]
                loc_j, e_j = grp[j]
                if (loc_i == "待簽章區" and loc_j == "事實庫" and e_i.get("replaces") == e_j["title"]) or (
                    loc_j == "待簽章區" and loc_i == "事實庫" and e_j.get("replaces") == e_i["title"]
                ):
                    continue
                if _quotes_overlap_contain(e_i["quote"], e_j["quote"]):
                    has_contain = True
                    break
            if has_contain:
                break
        p_str = f"第{para}項" if para else "（整條）"
        desc = " / ".join(f"[{loc}] {e['title']}" for loc, e in grp)
        if has_contain:
            duplicates.append(f"[重複] {law} 第{art}條{p_str} ({len(grp)} 筆): {desc}")
            dup_art_keys.add((law, art))
        else:
            # 若整組只有「被取代舊條目＋取代案」，不列為同項不同段重疊
            non_replaced = [
                (loc, e) for loc, e in grp
                if not (loc == "事實庫" and any(l2 == "待簽章區" and e2.get("replaces") == e["title"] for l2, e2 in grp))
            ]
            if len(non_replaced) > 1:
                same_para_diff_quote_arts.add((law, art))

    overlaps = []
    for (law, art), grp in sorted(by_art.items()):
        distinct_paras = sorted(set(p for p, _, _ in grp))
        if len(distinct_paras) > 1 or (law, art) in same_para_diff_quote_arts:
            desc = " / ".join(f"[{loc}|{'第'+p+'項' if p else '整條'}] {e['title']}" for p, loc, e in grp)
            reason = "含不同項次或同項不同段" if (law, art) in same_para_diff_quote_arts else "含不同項次"
            overlaps.append(f"[重疊] {law} 第{art}條 ({reason}): {desc}")

    return duplicates, overlaps


def cmd_add(
    title: str,
    url: str,
    quote: str,
    source: str,
    replaces: str | None = None,
    effective_note: str | None = None,
) -> (bool, str):
    init_buffers()

    if not title or not title.strip():
        return False, "標題不得為空"
    t = title.strip()
    replaces_title = replaces.strip() if replaces and replaces.strip() else None

    # 1. 標題重複檢查（待簽章區與事實庫都不准重複；帶 --replaces 時對被取代之舊條目豁免）
    target_header = f"### {t}"
    pb_entries = parse_entries_from_markdown(PENDING_BANK_PATH.read_text(encoding="utf-8")) if PENDING_BANK_PATH.exists() else []
    fb_entries = parse_entries_from_markdown(FACT_BANK_PATH.read_text(encoding="utf-8")) if FACT_BANK_PATH.exists() else []

    if replaces_title is not None:
        fb_titles = {e["title"] for e in fb_entries}
        if replaces_title not in fb_titles:
            return False, f"取代目標不存在於事實庫：{replaces_title}"
        for pe in pb_entries:
            if pe.get("replaces") == replaces_title:
                return False, f"待簽章區已有條目（{pe['title']}）宣告取代：{replaces_title}"

    if PENDING_BANK_PATH.exists():
        for line in PENDING_BANK_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip() == target_header:
                return False, f"標題重複：'{t}' 已存在於待簽章區中"

    if FACT_BANK_PATH.exists():
        for line in FACT_BANK_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip() == target_header:
                if replaces_title is not None and t == replaces_title:
                    continue
                return False, f"標題重複：'{t}' 已存在於事實庫中"

    # 2. （法規名稱, 條號, 項號）＋ 原文包含比對（涵蓋事實庫舊格式標題與待簽章區；帶 --replaces 時豁免被取代舊條目）
    new_ref = parse_law_ref(source) or parse_law_ref(t)
    overlap_notes: list[str] = []
    if new_ref:
        n_law, n_art, n_para = new_ref
        for loc, entries in [("事實庫", fb_entries), ("待簽章區", pb_entries)]:
            for e in entries:
                if replaces_title is not None and loc == "事實庫" and e["title"] == replaces_title:
                    continue
                e_ref = _entry_law_ref(e)
                if not e_ref:
                    continue
                e_law, e_art, e_para = e_ref
                if e_law == n_law and e_art == n_art:
                    if e_para == n_para and _quotes_overlap_contain(quote, e["quote"]):
                        p_str = f"第{n_para}項" if n_para else ""
                        return False, f"同條重複入庫：{n_law} 第{n_art}條{p_str} 已存在於{loc}（{e['title']}）"
                    else:
                        overlap_notes.append(f"{loc}：{e['title']}")

    # 取得網頁 / 快照
    try:
        page_text = get_page_text(url.strip())
    except Exception as e:
        return False, f"抓不到網頁（{e}），拒絕入庫"

    # 呼叫統一驗證函式
    ok, msg = validate_entry(source, url, quote, page_text, title=t)
    if not ok:
        return False, msg

    # 施行狀態檢查（頁首含尚未生效/尚未施行時必填 --effective-note；無頁首時以 LawAll 備援）
    eff_ok, eff_msg, norm_eff = validate_effective_note(page_text, effective_note, source=source, title=t, url=url)
    if not eff_ok:
        return False, eff_msg

    # 寫入待簽章區
    eff_line = f"施行註記：{norm_eff}\n" if norm_eff else ""
    replaces_line = f"取代：{replaces_title}\n" if replaces_title else ""
    entry_text = f"\n### {t}\n出處：{source.strip()} {url.strip()}\n原文：「{quote.strip()}」\n{eff_line}{replaces_line}\n---\n"
    with open(PENDING_BANK_PATH, "a", encoding="utf-8") as f:
        f.write(entry_text)

    extra_parts = []
    if replaces_title:
        extra_parts.append(f"取代：{replaces_title}")
    if eff_msg:
        extra_parts.append(eff_msg)
    extra = f"（{'；'.join(extra_parts)}）" if extra_parts else ""
    if overlap_notes:
        return True, f"成功寫入待簽章區：{t}{extra}（重疊警告：同條不同項，已存在 {'；'.join(overlap_notes)}）"
    return True, f"成功寫入待簽章區：{t}{extra}"


def cmd_reject(
    index: int,
    reason: str,
    pending_path: Path | None = None,
    rejected_path: Path | None = None
) -> (bool, str):
    """退回待簽章區指定索引條目至 00_退回區.md，並記錄原因與時間"""
    init_buffers()
    p_path = pending_path or PENDING_BANK_PATH
    r_path = rejected_path or REJECTED_BANK_PATH

    if not reason or not reason.strip():
        return False, "退回原因不得為空"
    if index < 1:
        return False, f"索引必須大於等於 1（傳入: {index}）"

    if not p_path.exists():
        return False, "待簽章區不存在"

    content = p_path.read_text(encoding="utf-8")
    entries = parse_entries_from_markdown(content)
    if not entries:
        return False, "待簽章區為空，無任何條目可退回"

    if index > len(entries):
        return False, f"索引超出範圍（目前待簽章區共有 {len(entries)} 條，要求退回第 {index} 條）"

    target = entries[index - 1]

    # 確保退回區存在
    r_path.parent.mkdir(parents=True, exist_ok=True)
    if not r_path.exists():
        header_rejected = """# 🛑 雪柔·法務認知退回區 (Sheryl Rejected Ingestion Buffer)

> 本區條目為待簽章區經審查退回之條目，記錄退回原因與時間。

---
"""
        r_path.write_text(header_rejected, encoding="utf-8")

    tz = datetime.timezone(datetime.timedelta(hours=8))
    now_str = datetime.datetime.now(tz).isoformat()
    reject_entry = (
        f"\n### {target['title']}\n"
        f"出處：{target['source']} {target['url']}\n"
        f"原文：「{target['quote']}」\n"
        f"退回原因：{reason.strip()}\n"
        f"退回時間：{now_str}\n\n---\n"
    )
    with open(r_path, "a", encoding="utf-8") as f:
        f.write(reject_entry)

    # 重寫待簽章區，移除被退回的條目
    remaining_entries = [e for i, e in enumerate(entries) if i != (index - 1)]
    header_pending = """# ⏳ 雪柔·法務認知待簽章區 (Sheryl Pending Ingestion Buffer)

> 本區條目已通過物理證據核驗，等待創辦人（品碩）親自審批並簽章入庫。
> 未經創辦人 Schnorr 密碼學簽章，嚴禁直接併入事實庫。

---
"""
    remaining_text = "".join([
        f"\n### {e['title']}\n出處：{e['source']} {e['url']}\n原文：「{e['quote']}」\n"
        + (f"施行註記：{e['effective_note']}\n" if e.get("effective_note") else "")
        + (f"取代：{e['replaces']}\n" if e.get("replaces") else "")
        + "\n---\n"
        for e in remaining_entries
    ])
    p_path.write_text(header_pending + remaining_text, encoding="utf-8")

    return True, f"成功將第 {index} 條「{target['title']}」退回至 {r_path.name}"


def _extract_and_remove_fact_block(content: str, target_title: str) -> tuple[str, str | None]:
    """從事實庫內容中精準切出指定完整標題之單筆條目區塊，回傳 (移除後內容, 被切出的條目文字)。"""
    pat = re.compile(
        r"(?m)(?:\r?\n)*^### " + re.escape(target_title) + r"[ \t]*\r?\n"
        r"出處：[^\r\n]+\r?\n"
        r"原文：「[^\r\n]+」[ \t]*\r?\n"
        r"(?:[ \t]*\r?\n)*---[ \t]*(?:\r?\n)*"
    )
    matches = list(pat.finditer(content))
    if len(matches) != 1:
        return content, None
    m = matches[0]
    block = m.group(0).strip()
    new_content = content[:m.start()] + "\n" + content[m.end():]
    return new_content, block


def cmd_sign(
    meta_path: Path | None = None,
    _test_passphrase: str | None = None,
    pending_path: Path | None = None,
    fact_path: Path | None = None,
    sigs_path: Path | None = None,
    archive_path: Path | None = None,
) -> (bool, str):
    """創辦人親自審批待簽章區條目並產生密碼學簽章入庫（支援 --replaces 原子性移舊入新）"""
    init_buffers()
    p_path = pending_path or PENDING_BANK_PATH
    f_path = fact_path or FACT_BANK_PATH
    s_path = sigs_path or SIGS_PATH
    a_path = archive_path or ARCHIVE_BANK_PATH

    if not p_path.exists():
        return False, "待簽章區不存在"
    content = p_path.read_text(encoding="utf-8")
    entries = parse_entries_from_markdown(content)
    
    if not entries:
        return False, "待簽章區為空，無任何條目需簽章"

    # 1. 簽章前先對每一條執行物理快照核驗（嚴禁手動假條目混入待簽章區），並驗證 --replaces 舊條目均存在
    orig_fact_text = f_path.read_text(encoding="utf-8") if f_path.exists() else ""
    working_fact_text = orig_fact_text
    archived_blocks: list[tuple[str, str, str]] = []  # (old_title, new_title, block_text)

    for idx, e in enumerate(entries, 1):
        snap = get_snapshot_path(e["url"])
        if not snap.exists():
            msg = f"簽章前驗證失敗（第 {idx} 條「{e['title']}」找不到對應快照：{snap.name}），整批拒絕簽章！"
            print(f"❌ [SIGN_PRE_CHECK_FAIL] {msg}", file=sys.stderr)
            return False, msg
        snap_text = snap.read_text(encoding="utf-8")
        ok, why = validate_entry(e["source"], e["url"], e["quote"], snap_text, title=e["title"])
        if not ok:
            msg = f"簽章前驗證失敗（第 {idx} 條「{e['title']}」不合規：{why}），整批拒絕簽章！"
            print(f"❌ [SIGN_PRE_CHECK_FAIL] {msg}", file=sys.stderr)
            return False, msg
        eff_ok, eff_why, _ = validate_effective_note(
            snap_text, e.get("effective_note"), source=e["source"], title=e["title"], url=e["url"]
        )
        if not eff_ok:
            msg = f"簽章前驗證失敗（第 {idx} 條「{e['title']}」施行註記不合規：{eff_why}），整批拒絕簽章！"
            print(f"❌ [SIGN_PRE_CHECK_FAIL] {msg}", file=sys.stderr)
            return False, msg
        if e.get("replaces"):
            working_fact_text, removed_block = _extract_and_remove_fact_block(working_fact_text, e["replaces"])
            if removed_block is None:
                msg = f"簽章前驗證失敗（第 {idx} 條「{e['title']}」宣告取代之舊條目「{e['replaces']}」不存在於事實庫或結構不符），整批拒絕簽章！"
                print(f"❌ [SIGN_PRE_CHECK_FAIL] {msg}", file=sys.stderr)
                return False, msg
            archived_blocks.append((e["replaces"], e["title"], removed_block))

    print("\n" + "=" * 65)
    print("📜 雪柔待簽章法規條目清單 (反盲簽核對明細)")
    print("=" * 65)
    sha_list = []
    for idx, e in enumerate(entries, 1):
        print(f"[{idx:02d}] 標題：{e['title']}")
        print(f"     出處：{e['source']} ({e['url']})")
        print(f"     原文：{e['quote'][:60]}...")
        if e.get("replaces"):
            print(f"     取代：{e['replaces']}")
        print(f"     雜湊：{e['sha256']}")
        print("-" * 65)
        sha_list.append(e["sha256"])

    payload = {
        "action": "fact_ingest",
        "office": "falcon",
        "entries_sha256": sha_list
    }

    try:
        sig_bundle = founder_auth.sign_founder_action(
            payload,
            meta_path=meta_path,
            _test_passphrase=_test_passphrase,
            prompt_label="創辦人（品碩）授權口令："
        )
    except Exception as e:
        return False, f"簽章失敗或取消：{e}"

    # 2. 準備所有寫入內容，並於任何一步失敗時完整回滾（原子性：任一步失敗就全部不做）
    fact_append_lines = [
        (
            f"\n### {e['title']}\n出處：{e['source']} {e['url']}\n原文：「{e['quote']}」\n"
            + (f"施行註記：{e['effective_note']}\n" if e.get("effective_note") else "")
            + "\n---\n"
        )
        for e in entries
    ]
    new_fact_text = working_fact_text + "".join(fact_append_lines)

    sig_record = {
        "payload": payload,
        "sig_bundle": sig_bundle
    }
    orig_sigs_text = s_path.read_text(encoding="utf-8") if s_path.exists() else None
    new_sigs_text = (orig_sigs_text or "") + json.dumps(sig_record, ensure_ascii=False) + "\n"

    orig_archive_text = a_path.read_text(encoding="utf-8") if a_path.exists() else None
    new_archive_text = None
    if archived_blocks:
        tz = datetime.timezone(datetime.timedelta(hours=8))
        now_str = datetime.datetime.now(tz).isoformat()
        base_archive = orig_archive_text
        if base_archive is None:
            base_archive = (
                "# 事實庫舊格式重複條目封存檔（封存後不可再引用）\n\n"
                f"> 建立時間：{now_str}\n\n---\n"
            )
        append_parts = []
        for old_t, new_t, blk in archived_blocks:
            append_parts.append(
                f"\n> 封存說明（{now_str}）：由創辦人簽章以新版條目「{new_t}」取代舊條目「{old_t}」，依留新移舊移出封存；封存後不可再引用。\n\n"
                f"{blk}\n\n---\n"
            )
        new_archive_text = base_archive + "".join(append_parts)

    header_pending = """# ⏳ 雪柔·法務認知待簽章區 (Sheryl Pending Ingestion Buffer)

> 本區條目已通過物理證據核驗，等待創辦人（品碩）親自審批並簽章入庫。
> 未經創辦人 Schnorr 密碼學簽章，嚴禁直接併入事實庫。

---
"""

    try:
        if new_archive_text is not None:
            a_path.parent.mkdir(parents=True, exist_ok=True)
            a_path.write_text(new_archive_text, encoding="utf-8")
        f_path.write_text(new_fact_text, encoding="utf-8")
        s_path.write_text(new_sigs_text, encoding="utf-8")
        p_path.write_text(header_pending, encoding="utf-8")
    except Exception as exc:
        # 任一步寫入失敗，全部回滾
        try:
            if new_archive_text is not None:
                if orig_archive_text is None and a_path.exists():
                    a_path.unlink()
                elif orig_archive_text is not None:
                    a_path.write_text(orig_archive_text, encoding="utf-8")
            f_path.write_text(orig_fact_text, encoding="utf-8")
            if orig_sigs_text is None and s_path.exists():
                s_path.unlink()
            elif orig_sigs_text is not None:
                s_path.write_text(orig_sigs_text, encoding="utf-8")
            p_path.write_text(content, encoding="utf-8")
        except Exception:
            pass
        return False, f"簽章寫入過程發生錯誤，已全部回滾：{exc}"

    replaced_note = f"（同步封存被取代舊條目 {len(archived_blocks)} 筆至 {a_path.name}）" if archived_blocks else ""
    return True, f"成功完成 {len(entries)} 筆條目之創辦人簽章入庫！{replaced_note}"


def cmd_check(
    fact_bank_path: Path | None = None,
    sigs_path: Path | None = None,
    meta_path: Path | None = None,
    pending_bank_path: Path | None = None
) -> (bool, int, list):
    fb_path = fact_bank_path or FACT_BANK_PATH
    sig_path = sigs_path or SIGS_PATH
    pb_path = pending_bank_path or PENDING_BANK_PATH

    if not fb_path.exists():
        print(f"❌ 錯誤：事實庫檔案不存在：{fb_path}")
        sys.exit(1)

    content = fb_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    illegal_lines = []
    replace_warnings: list[tuple[int, str]] = []
    LAST_CHECK_WARNINGS.clear()

    # 0. 先執行待簽章區物理核驗，收集已通過物理核驗之取代案對照（old_title -> new_title）
    pending_replaces_map: dict[str, str] = {}
    if pb_path and pb_path.exists():
        pb_content = pb_path.read_text(encoding="utf-8")
        pb_entries = parse_entries_from_markdown(pb_content)
        for pe in pb_entries:
            snap = get_snapshot_path(pe["url"])
            if not snap.exists():
                illegal_lines.append((pe["url_line"], f"待簽章區條目找不到出處對應的快照檔案（標題: {pe['title']}，URL: {pe['url']}）"))
            else:
                snap_text = snap.read_text(encoding="utf-8")
                ok, why = validate_entry(pe["source"], pe["url"], pe["quote"], snap_text, title=pe["title"])
                if not ok:
                    illegal_lines.append((pe["quote_line"], f"待簽章區條目核驗失敗（標題: {pe['title']}）：{why}"))
                else:
                    eff_ok, eff_why, _ = validate_effective_note(
                        snap_text, pe.get("effective_note"), source=pe["source"], title=pe["title"], url=pe["url"]
                    )
                    if not eff_ok:
                        illegal_lines.append((pe["quote_line"], f"待簽章區條目施行註記不合規（標題: {pe['title']}）：{eff_why}"))
                    elif pe.get("replaces"):
                        pending_replaces_map[pe["replaces"]] = pe["title"]
    
    total_entries = 0
    state = "IDLE"

    current_title = ""
    current_source = ""
    current_url = ""
    current_quote = ""
    url_line_no = 0
    quote_line_no = 0

    parsed_entries = []

    # 1. 白名單格式檢查與條目物理核驗
    for idx, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("# ") or line.startswith("## "):
            if state != "IDLE":
                illegal_lines.append((idx, f"條目結構中斷（出現章節標題）：{raw_line}"))
                state = "IDLE"
            continue

        if line.startswith(">"):
            if state != "IDLE":
                illegal_lines.append((idx, f"條目結構中斷（出現引言）：{raw_line}"))
                state = "IDLE"
            continue

        if line == "---":
            if state == "EXPECT_SEPARATOR":
                # 執行快照物理核驗（找不到快照就 FAIL）
                snap = get_snapshot_path(current_url)
                if not snap.exists():
                    if current_title in pending_replaces_map:
                        replace_warnings.append((url_line_no, f"待品碩簽章取代：舊條目「{current_title}」找不到快照，已有合法取代案「{pending_replaces_map[current_title]}」在待簽章區"))
                    else:
                        illegal_lines.append((url_line_no, f"找不到出處對應的快照檔案（URL: {current_url}，預期快照: {snap.name}）"))
                else:
                    snap_text = snap.read_text(encoding="utf-8")
                    ok, why = validate_entry(current_source, current_url, current_quote, snap_text, title=current_title)
                    if not ok:
                        if current_title in pending_replaces_map:
                            replace_warnings.append((quote_line_no, f"待品碩簽章取代：舊條目「{current_title}」核驗失敗（{why}），已有合法取代案「{pending_replaces_map[current_title]}」在待簽章區"))
                        else:
                            illegal_lines.append((quote_line_no, f"條目核驗失敗（法規名稱/條號/摘句不符）：{why}"))

                sha = compute_entry_sha256(current_title, current_source, current_url, current_quote)
                parsed_entries.append({
                    "title": current_title,
                    "sha256": sha,
                    "line_no": quote_line_no
                })
                total_entries += 1
                state = "IDLE"
                current_title = ""
                current_source = ""
                current_url = ""
                current_quote = ""
            elif state == "IDLE":
                pass
            else:
                illegal_lines.append((idx, f"條目未完成即出現分隔線：{raw_line}"))
                state = "IDLE"
            continue

        if line.startswith("### "):
            if state != "IDLE":
                illegal_lines.append((idx, f"前一條目未完成即出現新條目標題：{raw_line}"))
            current_title = line[4:].strip()
            state = "EXPECT_SOURCE"
            continue

        if line.startswith("出處："):
            parts = line[3:].strip().split()
            if len(parts) >= 2 and re.match(r"^https?://", parts[-1]):
                current_url = parts[-1].strip()
                current_source = " ".join(parts[:-1]).strip()
                url_line_no = idx
                state = "EXPECT_QUOTE"
                continue
            else:
                illegal_lines.append((idx, f"出處行格式不合法（需包含出處名稱與網址）：{raw_line}"))
                state = "IDLE"
                continue

        if line.startswith("原文：「") and line.endswith("」"):
            if state == "EXPECT_QUOTE":
                current_quote = line[4:-1].strip()
                quote_line_no = idx
                state = "EXPECT_SEPARATOR"
                continue
            else:
                illegal_lines.append((idx, f"非預期位置出現原文行：{raw_line}"))
                state = "IDLE"
                continue

        if line.startswith("施行註記："):
            if state == "EXPECT_SEPARATOR" and line[5:].strip():
                continue
            illegal_lines.append((idx, f"非預期位置出現施行註記或內容為空：{raw_line}"))
            state = "IDLE"
            continue

        illegal_lines.append((idx, f"非法行（非白名單格式）：{raw_line}"))

    if state == "EXPECT_SEPARATOR":
        snap = get_snapshot_path(current_url)
        if not snap.exists():
            if current_title in pending_replaces_map:
                replace_warnings.append((url_line_no, f"待品碩簽章取代：舊條目「{current_title}」找不到快照，已有合法取代案「{pending_replaces_map[current_title]}」在待簽章區"))
            else:
                illegal_lines.append((url_line_no, f"找不到出處對應的快照檔案（URL: {current_url}）"))
        else:
            snap_text = snap.read_text(encoding="utf-8")
            ok, why = validate_entry(current_source, current_url, current_quote, snap_text, title=current_title)
            if not ok:
                if current_title in pending_replaces_map:
                    replace_warnings.append((quote_line_no, f"待品碩簽章取代：舊條目「{current_title}」核驗失敗（{why}），已有合法取代案「{pending_replaces_map[current_title]}」在待簽章區"))
                else:
                    illegal_lines.append((quote_line_no, f"條目核驗失敗（法規名稱/條號/摘句不符）：{why}"))
        sha = compute_entry_sha256(current_title, current_source, current_url, current_quote)
        parsed_entries.append({
            "title": current_title,
            "sha256": sha,
            "line_no": quote_line_no
        })
        total_entries += 1
        state = "IDLE"

    LAST_CHECK_WARNINGS.extend(replace_warnings)

    # 3. 創辦人密碼學簽章驗證
    if total_entries > 0:
        # 事實庫非空，必須存在簽章檔且每條條目的 sha256 都在已驗簽的批次中
        if not sig_path.exists():
            illegal_lines.append((1, f"事實庫包含 {total_entries} 筆條目，但找不到創辦人簽章檔案 ({sig_path.name})，全庫未授權！"))
            return False, total_entries, illegal_lines

        verified_sha256_set = set()
        sig_lines = sig_path.read_text(encoding="utf-8").splitlines()
        target_meta_path = meta_path or founder_auth.DEFAULT_META_PATH

        for sig_idx, s_line in enumerate(sig_lines, 1):
            s_line = s_line.strip()
            if not s_line:
                continue
            try:
                record = json.loads(s_line)
                payload = record.get("payload", {})
                sig_bundle = record.get("sig_bundle", {})

                # 門禁安全檢查：負載必須為雪柔法規入庫 (action=fact_ingest, office=falcon)
                act = payload.get("action")
                off = payload.get("office")
                if act != "fact_ingest" or off != "falcon":
                    illegal_lines.append((1, f"簽章紀錄第 {sig_idx} 行負載不符（預期 action=fact_ingest, office=falcon，實際 action={act}, office={off}），判定為無效簽章！"))
                    continue

                ok_sig, why_sig = founder_auth.verify_founder_action(payload, sig_bundle, meta_path=target_meta_path)
                if not ok_sig:
                    illegal_lines.append((1, f"簽章紀錄第 {sig_idx} 行驗簽失敗：{why_sig}"))
                else:
                    for sha in payload.get("entries_sha256", []):
                        verified_sha256_set.add(sha)
            except Exception as e:
                illegal_lines.append((1, f"簽章紀錄第 {sig_idx} 行解析異常：{e}"))

        # 逐條檢查事實庫條目是否在合法簽章中
        for item in parsed_entries:
            if item["sha256"] not in verified_sha256_set:
                illegal_lines.append((item["line_no"], f"條目未經創辦人有效簽章授權入庫（標題: {item['title']}，SHA256: {item['sha256'][:16]}...）"))

    return (len(illegal_lines) == 0), total_entries, illegal_lines


def main():
    parser = argparse.ArgumentParser(description="雪柔仿生學習知識入庫與創辦人簽章門禁 v4.0")
    subparsers = parser.add_subparsers(dest="command")

    # add
    p_add = subparsers.add_parser("add", help="將驗證過的知識條目寫入待簽章區")
    p_add.add_argument("--title", required=True, help="條目標題")
    p_add.add_argument("--url", required=True, help="來源網址")
    p_add.add_argument("--quote", required=True, help="網頁逐字原文摘句")
    p_add.add_argument("--source", required=True, help="出處名稱")
    p_add.add_argument("--replaces", default=None, help="欲取代之事實庫舊條目完整標題")
    p_add.add_argument("--effective-note", default=None, help="頁首含尚未生效/尚未施行時必填之施行狀態說明")

    # reject
    p_reject = subparsers.add_parser("reject", help="退回待簽章區指定索引條目至00_退回區.md")
    p_reject.add_argument("--index", type=int, required=True, help="待簽章區條目索引 (1-based)")
    p_reject.add_argument("--reason", required=True, help="退回原因")

    # sign
    p_sign = subparsers.add_parser("sign", help="創辦人親自審批待簽章區並簽章入庫")

    # check
    p_check = subparsers.add_parser("check", help="檢查事實庫白名單、物理快照與創辦人密碼學簽章")

    args = parser.parse_args()

    if args.command == "add":
        ok, msg = cmd_add(
            args.title,
            args.url,
            args.quote,
            args.source,
            replaces=args.replaces,
            effective_note=args.effective_note,
        )
        if ok:
            print(f"✅ [ADD_SUCCESS] {msg}")
            sys.exit(0)
        else:
            print(f"❌ [ADD_REJECTED] {msg}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "reject":
        ok, msg = cmd_reject(args.index, args.reason)
        if ok:
            print(f"✅ [REJECT_SUCCESS] {msg}")
            sys.exit(0)
        else:
            print(f"❌ [REJECT_FAILED] {msg}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "sign":
        ok, msg = cmd_sign()
        if ok:
            print(f"✅ [SIGN_SUCCESS] {msg}")
            sys.exit(0)
        else:
            print(f"❌ [SIGN_FAILED] {msg}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "check":
        ok, count, illegals = cmd_check()
        pending_count = len(parse_entries_from_markdown(PENDING_BANK_PATH.read_text(encoding="utf-8"))) if PENDING_BANK_PATH.exists() else 0
        print("=" * 60)
        print("bionic_knowledge_gate check 白名單、物理核驗與創辦人簽章報告")
        print("=" * 60)
        print(f"事實庫路徑: {FACT_BANK_PATH}")
        print(f"合格條目總數: {count} 條（由程式計算）")
        print(f"待簽章區條目數: {pending_count} 條（由程式計算）")
        print(f"違規行總數: {len(illegals)} 行")
        dups, overlaps = find_overlaps_and_duplicates()
        if dups or overlaps:
            print("-" * 60)
            print(f"⚠️ 重複／重疊警告（重複 {len(dups)} 組、同條不同項重疊 {len(overlaps)} 組）：")
            for d in dups:
                print(f"  {d}")
            for ov in overlaps:
                print(f"  {ov}")
        if LAST_CHECK_WARNINGS:
            print("-" * 60)
            print(f"⚠️ 待品碩簽章取代警告（{len(LAST_CHECK_WARNINGS)} 筆）：")
            for line_no, wmsg in LAST_CHECK_WARNINGS:
                print(f"  [第 {line_no:4d} 行] {wmsg}")
        if illegals:
            print("-" * 60)
            print("違規明細：")
            for line_no, reason in illegals:
                print(f"  [第 {line_no:4d} 行] {reason}")
            print("-" * 60)
            print("❌ 檢驗未通過，Exit Code: 1")
            sys.exit(1)
        else:
            print("=" * 60)
            print("✅ 白名單、物理核驗與創辦人簽章全部驗證通過！")
            print("Exit Code: 0")
            sys.exit(0)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
