#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Polaris Forensic Public-Record CLI (極星公開資料盡職調查套件 v3.1)
================================================================================
業務定義: 首席黑色調查官 渡鴉 (Raven)
工程架構: 技術工程長 林納斯 (Linus Torvalds)
最高授權: 極星創辦人 陳品碩 (Pinshuo)
版本: v3.1 (Public-Record Due Diligence Edition · 含商工名稱全狀態查詢與司法院實查)
規範: 遵守 bionic-learning-raven 第六章十條 / UTF-8 強制編碼 / 零腦補門禁
================================================================================
"""

import argparse
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


GCIS_COMPANY_API_BASE = (
    "https://data.gcis.nat.gov.tw/od/data/api/"
    "5F64D864-61CB-4D0D-8AD9-492047CC1EA6"
)
GCIS_COMPANY_NAME_API_BASE = (
    "https://data.gcis.nat.gov.tw/od/data/api/"
    "6BBA2268-1367-4B42-9CCA-BC17499EBE8C"
)
JUDICIAL_PORTAL_URL = "https://judgment.judicial.gov.tw/FJUD/default.aspx"


class LinusDeterministicValidator:
    """確定性格式校驗器（僅保留統編校驗）"""

    @staticmethod
    def validate_taiwan_tax_id(tax_id: str) -> bool:
        """
        台灣營利事業統一編號（8 碼）檢查碼邏輯（112 年 4 月 1 日起適用新制）。
        規則查證來源（財政部財政資訊中心《營利事業統一編號檢查碼邏輯修正說明》）：
        https://www.fia.gov.tw/singlehtml/3?cntId=c4d9cff38c8642ef8872774ee9987283 （查詢日期 2026-11-30）
        - 權數固定為 [1, 2, 1, 2, 1, 2, 4, 1]
        - 各碼乘以權數後，將乘積十位數與個位數相加並加總得 Z
        - 新制判定條件：Z 可被 5 整除（向下相容舊制可被 10 整除）
        - 特例：第 7 碼為 7 時（7*4=28 -> 2+8=10），拆解值可取 0 或 1，
          故 Z % 5 == 0 或 (Z + 1) % 5 == 0 皆屬有效。
        """
        if not re.match(r"^\d{8}$", tax_id):
            return False
        weights = [1, 2, 1, 2, 1, 2, 4, 1]
        digits = [int(c) for c in tax_id]
        total = sum((d * w) // 10 + (d * w) % 10 for d, w in zip(digits, weights))
        if total % 5 == 0:
            return True
        if digits[6] == 7 and (total + 1) % 5 == 0:
            return True
        return False


class RavenJudicialParser:
    """司法院裁判書案號解析器（民國轉西元）"""

    CASE_TYPE_MAP = {
        "司票": ("本票裁定", "票據裁定案件"),
        "司促": ("支付命令", "督促程序債務案件"),
        "重訴": ("重大民事訴訟", "重大民事第一審訴訟"),
        "訴": ("一般訴訟", "一般民事或刑事第一審訴訟"),
        "簡": ("簡易判決", "簡易程序裁判"),
        "金訴": ("金融犯罪訴訟", "金融法規相關刑事訴訟"),
        "矚訴": ("重大矚目案件", "社會矚目案件"),
        "選訴": ("選罷法訴訟", "選舉罷免法相關訴訟"),
    }

    @staticmethod
    def roc_date_to_ad(raw_date: str) -> str:
        """將民國日期（如 115.11.20 或 115/11/20）轉為西元 YYYY-MM-DD"""
        m = re.search(r"(\d{2,3})[./-](\d{1,2})[./-](\d{1,2})", raw_date)
        if not m:
            return raw_date.strip()
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 1900:
            y += 1911
        return f"{y:04d}-{mo:02d}-{d:02d}"

    @staticmethod
    def extract_party_snippet(body_text: str, keyword: str) -> str:
        """從裁判書全文擷取命中關鍵字之當事人／法定代理人上下文摘要（供同名排除）"""
        lines = [ln.strip() for ln in body_text.splitlines() if ln.strip()]
        kw_tokens = [tok for tok in re.split(r"\s+", keyword.strip()) if tok]
        primary = kw_tokens[0] if kw_tokens else keyword.strip()
        snippets: List[str] = []
        for idx, ln in enumerate(lines):
            if primary and primary in ln:
                prev_ln = lines[idx - 1] if idx > 0 else ""
                if any(role in prev_ln for role in ("原告", "被告", "聲請人", "相對人", "上訴人", "被上訴人")):
                    snippets.append(f"{prev_ln} / {ln}"[:110])
                else:
                    snippets.append(ln[:110])
                if len(snippets) >= 2:
                    break
        return "；".join(snippets) if snippets else "內文未擷取到當事人摘要"

    @classmethod
    def parse_case_number(cls, raw_case_str: str) -> Dict[str, Any]:
        """解析台灣法院案號字別（例如虛構測試資料 '臺灣台北地方法院 113年度司促字第99999號'）"""
        pattern = (
            r"(?:臺灣)?(\S+?地方法院)?\s*(\d{2,3})\s*年度\s*"
            r"([a-zA-Z\u4e00-\u9fa5]+?)\s*字第\s*(\d+)\s*號"
        )
        match = re.search(pattern, raw_case_str)
        if not match:
            return {
                "raw": raw_case_str,
                "valid": False,
                "error": "無法識別之台灣裁判書案號格式",
            }
        court = match.group(1) or "未知地方法院"
        year = int(match.group(2))
        case_type = match.group(3)
        case_num = match.group(4)
        type_desc, risk_eval = cls.CASE_TYPE_MAP.get(case_type, ("一般裁判", "常態性法律程序"))
        return {
            "raw": raw_case_str,
            "valid": True,
            "court": court,
            "republic_year": year,
            "ad_year": year + 1911,
            "case_type": case_type,
            "case_type_name": type_desc,
            "case_number": case_num,
            "risk_assessment": risk_eval,
            "normalized_case_number": f"{year}年度{case_type}字第{case_num}號",
        }


def _http_get_text(url: str, timeout: int = 15, retries: int = 1) -> Tuple[bool, str]:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "PolarisForensicCLI/3.1",
            "Accept": "application/json",
        },
    )
    last_err = ""
    for _ in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return True, resp.read().decode("utf-8", errors="replace").strip()
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
    return False, last_err


def query_company_opendata(tax_id: str, timeout: int = 15) -> Tuple[bool, str]:
    """
    查詢經濟部商工登記官方 OpenData API（逾時 15 秒，失敗重試 1 次）。
    成功回傳 (True, A 級 Markdown 表格列)；失敗回傳 (False, 缺口訊息)。
    """
    if not LinusDeterministicValidator.validate_taiwan_tax_id(tax_id):
        return False, f"統編校驗失敗：{tax_id} 不符合財政部現行統編檢查碼規則"

    query_str = urllib.parse.urlencode(
        {"$format": "json", "$filter": f"Business_Accounting_NO eq {tax_id}"}
    )
    api_url = f"{GCIS_COMPANY_API_BASE}?{query_str}"
    today = datetime.now().strftime("%Y-%m-%d")

    ok, raw_body = _http_get_text(api_url, timeout=timeout, retries=1)
    if not ok:
        return False, f"缺口：商工 API 查無／連線失敗（{raw_body}）"
    if not raw_body:
        return False, f"缺口：商工 API 查無／連線失敗（統編 {tax_id} 查無登記紀錄）"

    try:
        data = json.loads(raw_body)
    except Exception as e:
        return False, f"缺口：商工 API 查無／連線失敗（JSON 解析失敗: {e}）"

    if not isinstance(data, list) or len(data) == 0:
        return False, f"缺口：商工 API 查無／連線失敗（統編 {tax_id} 查無登記紀錄）"

    row = data[0]
    name = row.get("Company_Name", "查無")
    ban = row.get("Business_Accounting_NO", tax_id)
    rep = row.get("Responsible_Name", "查無")
    cap = row.get("Capital_Stock_Amount", "查無")
    addr = row.get("Company_Location", "查無")
    status = row.get("Company_Status_Desc", "查無")

    md_row = (
        f"| A 級 | {name} | {ban} | {rep} | {cap} | {addr} | {status} | {api_url} | {today} |"
    )
    return True, md_row


def query_company_by_name(
    company_name: str, limit: int = 5, timeout: int = 15
) -> Tuple[bool, List[str], str]:
    """
    以公司名稱查詢經濟部商工 OpenData API（逐一查詢主要公司狀態 01~06，涵蓋設立、解散、撤銷、廢止）。
    註：實測 6BBA2268 端點若省略 Company_Status 會回傳空字串，故逐碼查詢合併結果。
    回傳 (ok, markdown_rows, info_or_error)。
    """
    today = datetime.now().strftime("%Y-%m-%d")
    status_codes = ["01", "02", "03", "04", "05", "06"]
    merged: List[Tuple[Dict[str, Any], str]] = []
    seen_ban = set()
    last_err = ""

    for code in status_codes:
        query_str = urllib.parse.urlencode(
            {"$format": "json", "$filter": f"Company_Name like {company_name} and Company_Status eq {code}"}
        )
        api_url = f"{GCIS_COMPANY_NAME_API_BASE}?{query_str}"
        ok, raw_body = _http_get_text(api_url, timeout=timeout, retries=1)
        if not ok:
            last_err = raw_body
            continue
        if not raw_body:
            continue
        try:
            data = json.loads(raw_body)
        except Exception:
            continue
        if isinstance(data, list):
            for row in data:
                ban = row.get("Business_Accounting_NO", "")
                key = (ban, row.get("Company_Name", ""))
                if key not in seen_ban:
                    seen_ban.add(key)
                    merged.append((row, api_url))

    if not merged:
        err_suffix = f"（最後連線錯誤：{last_err}）" if last_err else ""
        return False, [], f"缺口：商工名稱 API 查詢全部狀態(01~06)查無「{company_name}」{err_suffix}（查詢日期：{today}）"

    merged.sort(key=lambda item: (0 if item[0].get("Company_Name") == company_name else 1))
    rows: List[str] = []
    for row, src_url in merged[:limit]:
        name = row.get("Company_Name", "查無")
        ban = row.get("Business_Accounting_NO", "查無")
        rep = row.get("Responsible_Name", "查無")
        cap = row.get("Capital_Stock_Amount", "查無")
        addr = row.get("Company_Location", "查無")
        status = row.get("Company_Status_Desc", "查無")
        rows.append(
            f"| A 級 | {name} | {ban} | {rep} | {cap} | {addr} | {status} | {src_url} | {today} |"
        )
    return True, rows, f"共查詢狀態 01~06，命中 {len(merged)} 筆（顯示前 {len(rows)} 筆）"


def query_judicial_playwright(keyword: str, limit: int = 5) -> Tuple[bool, List[str], str]:
    """
    以 Playwright Chromium 實查司法院裁判書系統，抓取最近 N 筆並自動擷取當事人摘要。
    遇驗證碼立即停止並回報，絕不繞過。
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False, [], "缺口：本機未安裝 playwright 套件，無法自動查詢司法院裁判書"

    today = datetime.now().strftime("%Y-%m-%d")
    rows: List[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                locale="zh-TW",
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            )
            page = context.new_page()
            page.goto(JUDICIAL_PORTAL_URL, wait_until="domcontentloaded", timeout=30000)
            if re.search(r"驗證碼|captcha|turnstile|recaptcha", page.inner_text("body"), re.I):
                browser.close()
                return False, [], f"缺口：司法院裁判書系統出現驗證碼，依規定停止查詢（查詢日期：{today}）"

            page.fill("#txtKW", keyword)
            page.click("#btnSimpleQry")
            page.wait_for_load_state("networkidle", timeout=30000)

            frame = page.frame(name="iframe-data")
            if not frame:
                for fr in page.frames:
                    if "qryresultlst" in fr.url.lower():
                        frame = fr
                        break
            if not frame:
                browser.close()
                return False, [], f"缺口：司法院裁判書系統以「{keyword}」查無結果（查詢日期：{today}）"

            frame.wait_for_load_state("domcontentloaded", timeout=20000)
            tr_loc = frame.locator("table#jud tr")
            cnt = tr_loc.count()
            parsed: List[Tuple[str, str, str, str]] = []
            for i in range(1, cnt):
                tds = tr_loc.nth(i).locator("td")
                if tds.count() < 4:
                    continue
                link = tds.nth(1).locator("a").first
                case_title = link.inner_text().strip() if link.count() else tds.nth(1).inner_text().strip()
                href = link.get_attribute("href") if link.count() else ""
                full_url = (
                    "https://judgment.judicial.gov.tw/FJUD/" + href.lstrip("/")
                    if href and not href.startswith("http")
                    else href
                )
                date_ad = RavenJudicialParser.roc_date_to_ad(tds.nth(2).inner_text().strip())
                cause = tds.nth(3).inner_text().strip()
                parsed.append((case_title, date_ad, cause, full_url))
                if len(parsed) >= limit:
                    break

            for ct, dt, ca, u in parsed:
                snippet = "未開啟內文"
                if u:
                    p2 = context.new_page()
                    try:
                        p2.goto(u, wait_until="domcontentloaded", timeout=20000)
                        el = p2.locator(".htmlcontent, #jud, .text-pre").first
                        body = el.inner_text() if el.count() else p2.inner_text("body")
                        snippet = RavenJudicialParser.extract_party_snippet(body, keyword).replace("|", "／")
                    except Exception as e:
                        snippet = f"內文讀取失敗({type(e).__name__})"
                    finally:
                        p2.close()
                rows.append(f"| 待核對同一性 | {ct} | {dt} | {ca} | {snippet} | {u} | {today} |")

            browser.close()
    except Exception as e:
        return False, [], f"缺口：司法院裁判書瀏覽器實查失敗（{type(e).__name__}: {e}，查詢日期：{today}）"

    if not rows:
        return False, [], f"缺口：司法院裁判書系統以「{keyword}」查無相符裁判（查詢日期：{today}）"
    return True, rows, f"共擷取最近 {len(rows)} 筆（註：須確認至少 2 項公開登記欄位吻合始可列 A 級，否則標示「疑似同名」列 C 級）"


def generate_playbook_dossier_template(
    target_name: str, target_type: str, threat_tier: int
) -> str:
    """輸出與 Taiwan_Public_Records_Playbook.md 第三節一致之卷宗範本"""
    today = datetime.now().strftime("%Y-%m-%d")
    type_map = {"person": "個人", "company": "公司", "org": "法人"}
    t_label = type_map.get(target_type, target_type)
    return f"""# 公開資料盡職調查卷宗

- **調查標的**：{target_name}
- **標的類型**：{t_label}
- **威脅分流**：Tier {threat_tier}
- **查詢日期**：{today}
- **同一性確認結果**：未成立（疑似同名）

---

## 一、 30 秒決策摘要
- **證據等級總覽**：A 級 0 筆 ｜ B 級 0 筆 ｜ C 級 0 筆
- **核心缺口摘要**：尚未填入實查紀錄
- **防禦與處置建議**：完成公開資料五步查核後更新

---

## 二、 A／B／C 分級證據表（事實與推論分欄）

### 【A 級｜已查證事實（法定公開文件）】
| 項目 | 具體內容（含案號／統編／期別） | 來源名稱 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |

### 【B 級｜具名新聞報導與官方公開粉專（僅供佐證，非已查證事實）】
| 媒體與記者 | 報導日期 | 報導摘要 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |

### 【C 級｜待查假設與推論（與事實嚴格分欄）】
| 假設／待查事項 | 觸發依據（對應哪筆 A/B 紀錄） | 尚缺何種法定公開文件 |
| :--- | :--- | :--- |

---

## 三、 缺口清單（必填）
- 缺口：尚未執行公開資料查詢（查詢日期：{today}）
"""


def _extract_section(text: str, start_pattern: str, end_pattern: str) -> str:
    m_start = re.search(start_pattern, text, re.MULTILINE)
    if not m_start:
        return ""
    rest = text[m_start.end():]
    m_end = re.search(end_pattern, rest, re.MULTILINE)
    return rest[: m_end.start()] if m_end else rest


def _parse_md_table_rows(section_text: str) -> List[List[str]]:
    rows: List[List[str]] = []
    for raw_line in section_text.splitlines():
        line = raw_line.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
            continue
        if cells and cells[0] in ("項目", "媒體與記者", "假設／待查事項"):
            continue
        if all(c == "" for c in cells):
            continue
        rows.append(cells)
    return rows


def check_dossier_text(text: str) -> Tuple[bool, List[str]]:
    """
    零腦補門禁（6 項檢查）：
    1. 必須有 A 級、B 級、C 級、缺口清單 四個區塊。
    2. A 級每一列都要有 http 開頭的來源網址和 YYYY-MM-DD 格式的查詢日期。
    3. B 級每一列都要有 http 開頭的來源網址和 YYYY-MM-DD 格式的查詢日期。
    4. 「同一性確認結果」須為「已成立（至少 2 個吻合欄位）」、「疑似同名」或「查無標的」。
    5. 摘要中的 A／B／C 筆數，要和表格實際列數一致。
    6. 缺口清單不可以空白；若無缺口須寫「缺口：無（已逐項查核）」。
    """
    errors: List[str] = []

    sec_a = _extract_section(text, r"^###\s*.*A\s*級.*$", r"^###\s|^##\s")
    sec_b = _extract_section(text, r"^###\s*.*B\s*級.*$", r"^###\s|^##\s")
    sec_c = _extract_section(text, r"^###\s*.*C\s*級.*$", r"^###\s|^##\s")
    sec_gap = _extract_section(text, r"^##\s*.*缺口清單.*$", r"^##\s")

    has_a = bool(re.search(r"^###\s*.*A\s*級", text, re.MULTILINE))
    has_b = bool(re.search(r"^###\s*.*B\s*級", text, re.MULTILINE))
    has_c = bool(re.search(r"^###\s*.*C\s*級", text, re.MULTILINE))
    has_gap = bool(re.search(r"^##\s*.*缺口清單", text, re.MULTILINE))
    if not (has_a and has_b and has_c and has_gap):
        missing = [
            name
            for name, ok in [("A 級", has_a), ("B 級", has_b), ("C 級", has_c), ("缺口清單", has_gap)]
            if not ok
        ]
        errors.append(f"[項目 1 不通過] 缺少必填區塊：{', '.join(missing)}")

    rows_a = _parse_md_table_rows(sec_a)
    for idx, cells in enumerate(rows_a, 1):
        row_joined = " | ".join(cells)
        has_url = bool(re.search(r"https?://\S+", row_joined))
        has_date = bool(re.search(r"\b\d{4}-\d{2}-\d{2}\b", row_joined))
        if not has_url or not has_date:
            errors.append(
                f"[項目 2 不通過] A 級第 {idx} 列缺少 http 來源網址或 YYYY-MM-DD 查詢日期"
            )

    rows_b = _parse_md_table_rows(sec_b)
    for idx, cells in enumerate(rows_b, 1):
        row_joined = " | ".join(cells)
        has_url = bool(re.search(r"https?://\S+", row_joined))
        has_date = bool(re.search(r"\b\d{4}-\d{2}-\d{2}\b", row_joined))
        if not has_url or not has_date:
            errors.append(
                f"[項目 3 不通過] B 級第 {idx} 列缺少 http 來源網址或 YYYY-MM-DD 查詢日期"
            )

    rows_c = _parse_md_table_rows(sec_c)

    m_id = re.search(r"同一性確認結果[：:\*]*\s*(.+)", text)
    if not m_id:
        errors.append("[項目 4 不通過] 缺少「同一性確認結果」欄位")
    else:
        val = m_id.group(1).strip()
        if "疑似同名" not in val and "查無標的" not in val:
            m_fields = re.search(r"吻合欄位[：:]\s*([^）\)]+)", val)
            fields = []
            if m_fields:
                raw_f = m_fields.group(1)
                fields = [
                    x.strip()
                    for x in re.split(r"[、,，/＋+]", raw_f)
                    if x.strip() and not re.match(r"^[＿_]+$", x.strip())
                ]
            if len(fields) < 2:
                errors.append(
                    "[項目 4 不通過] 「同一性確認結果」須為「已成立（至少 2 個吻合欄位）」、「疑似同名」或「查無標的」"
                )

    m_sum = re.search(
        r"A\s*級\s*(\d+)\s*筆\s*[｜|]\s*B\s*級\s*(\d+)\s*筆\s*[｜|]\s*C\s*級\s*(\d+)\s*筆",
        text,
    )
    if not m_sum:
        errors.append("[項目 5 不通過] 摘要缺少「A 級 X 筆 ｜ B 級 Y 筆 ｜ C 級 Z 筆」格式")
    else:
        sa, sb, sc = int(m_sum.group(1)), int(m_sum.group(2)), int(m_sum.group(3))
        if (sa, sb, sc) != (len(rows_a), len(rows_b), len(rows_c)):
            errors.append(
                f"[項目 5 不通過] 摘要筆數 (A={sa}, B={sb}, C={sc}) 與表格實際列數 "
                f"(A={len(rows_a)}, B={len(rows_b)}, C={len(rows_c)}) 不一致"
            )

    gap_items = [
        ln.strip()
        for ln in sec_gap.splitlines()
        if ln.strip().startswith("-") and "缺口：" in ln and not re.search(r"缺口：[＿_\s]*查無", ln)
    ]
    if not gap_items:
        errors.append(
            "[項目 6 不通過] 缺口清單為空白或未填寫實際缺口（無缺口請寫「缺口：無（已逐項查核）」）"
        )

    return len(errors) == 0, errors


def run_self_test() -> int:
    """離線確定性單元測試（不需要連網，共 9 項）"""
    print("=" * 60)
    print("執行 polaris_forensic_cli.py v3.1 離線單元測試（9 項）...")
    print("=" * 60)

    # 1. 統編校驗
    assert LinusDeterministicValidator.validate_taiwan_tax_id("03795904") is True
    assert LinusDeterministicValidator.validate_taiwan_tax_id("03795905") is False
    assert LinusDeterministicValidator.validate_taiwan_tax_id("04595252") is True
    print("  [PASS] 1. 統編校驗：03795904 通過、03795905 失敗、新制 04595252 通過")

    # 2. 案號解析（虛構測試資料）
    res_case = RavenJudicialParser.parse_case_number("臺灣台北地方法院 113年度司促字第99999號")  # 虛構測試資料
    assert res_case["valid"] is True and res_case["ad_year"] == 2024 and res_case["case_type"] == "司促"
    print(f"  [PASS] 2. 案號解析（虛構測試資料）：{res_case['normalized_case_number']} -> 西元 {res_case['ad_year']} 年 ({res_case['case_type_name']})")

    # 3. 合格範例卷宗 -> check-dossier 通過
    valid_dossier = """# 公開資料盡職調查卷宗
- **調查標的**：台灣電力股份有限公司
- **同一性確認結果**：已成立（吻合欄位：統一編號、登記地址）
## 一、 30 秒決策摘要
- **證據等級總覽**：A 級 1 筆 ｜ B 級 1 筆 ｜ C 級 0 筆
## 二、 A／B／C 分級證據表
### 【A 級｜已查證事實（法定公開文件）】
| 項目 | 具體內容（含案號／統編／期別） | 來源名稱 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |
| 商工登記 | 統編 03795904 台灣電力股份有限公司 | 經濟部 API | https://data.gcis.nat.gov.tw/od/data/api/5F64D864-61CB-4D0D-8AD9-492047CC1EA6 | 2026-11-30 |
### 【B 級｜具名新聞報導與官方公開粉專（僅供佐證，非已查證事實）】
| 媒體與記者 | 報導日期 | 報導摘要 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |
| 中央社 | 2026-11-30 | 測試新聞摘要 | https://www.cna.com.tw/ | 2026-11-30 |
### 【C 級｜待查假設與推論（與事實嚴格分欄）】
| 假設／待查事項 | 觸發依據（對應哪筆 A/B 紀錄） | 尚缺何種法定公開文件 |
| :--- | :--- | :--- |
## 三、 缺口清單（必填）
- 缺口：政府電子採購網本輪未實測（查詢日期：2026-11-30）
"""
    ok_valid, errs_valid = check_dossier_text(valid_dossier)
    assert ok_valid is True, f"合格卷宗不應失敗: {errs_valid}"
    print("  [PASS] 3. 合格範例卷宗 -> check-dossier 通過")

    # 4. A 級缺來源網址
    missing_url_dossier = valid_dossier.replace(
        "https://data.gcis.nat.gov.tw/od/data/api/5F64D864-61CB-4D0D-8AD9-492047CC1EA6",
        "經濟部網站",
    )
    ok_url, errs_url = check_dossier_text(missing_url_dossier)
    assert ok_url is False and any("項目 2" in e for e in errs_url)
    print(f"  [PASS] 4. A 級缺來源網址卷宗 -> check-dossier 成功攔截 ({errs_url[0]})")

    # 5. 缺口清單空白
    empty_gap_dossier = valid_dossier.replace(
        "- 缺口：政府電子採購網本輪未實測（查詢日期：2026-11-30）",
        "",
    )
    ok_gap, errs_gap = check_dossier_text(empty_gap_dossier)
    assert ok_gap is False and any("項目 6" in e for e in errs_gap)
    print(f"  [PASS] 5. 缺口清單空白卷宗 -> check-dossier 成功攔截 ({errs_gap[0]})")

    # 6. 同一性只寫 1 個欄位且未寫「疑似同名」
    weak_id_dossier = valid_dossier.replace(
        "已成立（吻合欄位：統一編號、登記地址）",
        "已成立（吻合欄位：統一編號）",
    )
    ok_id, errs_id = check_dossier_text(weak_id_dossier)
    assert ok_id is False and any("項目 4" in e for e in errs_id)
    print(f"  [PASS] 6. 同一性僅 1 欄位且未標疑似同名 -> check-dossier 成功攔截 ({errs_id[0]})")

    # 7. 摘要與表格筆數不一致
    mismatch_cnt_dossier = valid_dossier.replace(
        "A 級 1 筆 ｜ B 級 1 筆 ｜ C 級 0 筆",
        "A 級 2 筆 ｜ B 級 1 筆 ｜ C 級 0 筆",
    )
    ok_cnt, errs_cnt = check_dossier_text(mismatch_cnt_dossier)
    assert ok_cnt is False and any("項目 5" in e for e in errs_cnt)
    print(f"  [PASS] 7. 摘要與表格筆數不一致 -> check-dossier 成功攔截 ({errs_cnt[0]})")

    # 8. 查無標的之卷宗 -> 通過
    not_found_dossier = """# 公開資料盡職調查卷宗
- **調查標的**：虛構不存在測試股份有限公司
- **同一性確認結果**：查無標的（商工 API 全部狀態皆查無紀錄）
## 一、 30 秒決策摘要
- **證據等級總覽**：A 級 0 筆 ｜ B 級 0 筆 ｜ C 級 0 筆
## 二、 A／B／C 分級證據表
### 【A 級｜已查證事實（法定公開文件）】
| 項目 | 具體內容（含案號／統編／期別） | 來源名稱 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |
### 【B 級｜具名新聞報導與官方公開粉專（僅供佐證，非已查證事實）】
| 媒體與記者 | 報導日期 | 報導摘要 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |
### 【C 級｜待查假設與推論（與事實嚴格分欄）】
| 假設／待查事項 | 觸發依據（對應哪筆 A/B 紀錄） | 尚缺何種法定公開文件 |
| :--- | :--- | :--- |
## 三、 缺口清單（必填）
- 缺口：經濟部商工 OpenData API 查詢全部狀態回傳 0 筆（查詢日期：2026-11-30）
"""
    ok_nf, errs_nf = check_dossier_text(not_found_dossier)
    assert ok_nf is True, f"查無標的卷宗應通過: {errs_nf}"
    print("  [PASS] 8. 查無標的卷宗 -> check-dossier 通過")

    # 9. 民國日期轉換與當事人摘要萃取（虛構測試資料）
    assert RavenJudicialParser.roc_date_to_ad("115.11.20") == "2026-11-20"
    sample_body = "被告 虛構測試機關\n法定代理人 王小明\n上列當事人間請求測試事件"
    snip = RavenJudicialParser.extract_party_snippet(sample_body, "王小明")
    assert "虛構測試機關" in snip and "王小明" in snip
    print(f"  [PASS] 9. 民國轉西元與當事人欄萃取（虛構測試資料）：{snip}")

    print("=" * 60)
    print("離線單元測試 9/9 全部通過 (Exit Code 0)")
    print("=" * 60)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Polaris Forensic Public-Record CLI v3.1 (公開資料盡職調查套件)"
    )
    parser.add_argument("--self-test", action="store_true", help="執行離線單元測試（不連網，9 項）")
    parser.add_argument("--company", type=str, help="以 8 碼統編查詢經濟部商工 OpenData API")
    parser.add_argument("--company-name", type=str, help="以公司名稱查詢經濟部商工 OpenData API（不限公司狀態）")
    parser.add_argument("--judicial", type=str, help="以 Playwright Chromium 實查司法院裁判書並萃取當事人摘要")
    parser.add_argument("--limit", type=int, default=5, help="查詢結果最大回傳筆數（預設 5）")
    parser.add_argument("--check-dossier", type=str, help="對指定卷宗 .md 執行 6 項零腦補門禁檢查")
    parser.add_argument("--case-no", type=str, help="解析台灣法院裁判書案號（民國轉西元）")
    parser.add_argument("--target", type=str, help="搭配 --output-dossier 使用：調查標的名稱")
    parser.add_argument("--type", choices=["person", "company", "org"], default="person", help="標的類型")
    parser.add_argument("--tier", type=int, choices=[1, 2, 3], default=2, help="威脅分流 (1/2/3)")
    parser.add_argument("--output-dossier", action="store_true", help="輸出 Playbook 第三節空白卷宗範本")

    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if args.company:
        ok, output = query_company_opendata(args.company.strip())
        if ok:
            print("| 證據等級 | 公司名稱 | 統一編號 | 代表人 | 資本額 | 登記地址 | 公司狀態 | 來源網址 | 查詢日期 |")
            print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            print(output)
            return 0
        print(output)
        return 1

    if args.company_name:
        ok, rows, info = query_company_by_name(args.company_name.strip(), limit=args.limit)
        if ok:
            print("| 證據等級 | 公司名稱 | 統一編號 | 代表人 | 資本額 | 登記地址 | 公司狀態 | 來源網址 | 查詢日期 |")
            print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for r in rows:
                print(r)
            return 0
        print(info)
        return 1

    if args.judicial:
        ok, rows, note = query_judicial_playwright(args.judicial.strip(), limit=args.limit)
        if ok:
            print(f"# {note}")
            print("| 同一性狀態 | 承辦法院與案號 | 裁判日期 | 案由 | 當事人／內文命中摘要 | 來源網址 | 查詢日期 |")
            print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for r in rows:
                print(r)
            return 0
        print(note)
        return 1

    if args.check_dossier:
        p = Path(args.check_dossier)
        if not p.exists():
            print(f"[ERROR] 找不到卷宗檔案：{p}")
            return 1
        ok, errs = check_dossier_text(p.read_text(encoding="utf-8"))
        if ok:
            print(f"[PASS] 卷宗零腦補門禁 6 項全數通過：{p}")
            return 0
        print(f"[FAIL] 卷宗門禁未通過：{p}")
        for e in errs:
            print(f"  - {e}")
        return 1

    if args.case_no:
        info = RavenJudicialParser.parse_case_number(args.case_no)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if info.get("valid") else 1

    if args.output_dossier:
        if not args.target:
            print("[ERROR] 使用 --output-dossier 時必須提供 --target")
            return 1
        dossiers_dir = Path(__file__).resolve().parent.parent / "05_Case_Dossiers"
        dossiers_dir.mkdir(parents=True, exist_ok=True)
        file_date = datetime.now().strftime("%Y%m%d")
        safe_name = re.sub(r'[\\/*?:"<>| ]', "_", args.target)
        out_path = dossiers_dir / f"DOSSIER_{file_date}_{safe_name}.md"
        out_path.write_text(
            generate_playbook_dossier_template(args.target, args.type, args.tier),
            encoding="utf-8",
        )
        print(f"已產生 Playbook 第三節卷宗範本：{out_path}")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
