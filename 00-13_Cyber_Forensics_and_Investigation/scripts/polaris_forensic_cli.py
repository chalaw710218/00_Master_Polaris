#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Polaris Forensic Public-Record CLI (極星公開資料盡職調查套件 v3.0)
================================================================================
業務定義: 首席黑色調查官 渡鴉 (Raven)
工程架構: 技術工程長 林納斯 (Linus Torvalds)
最高授權: 極星創辦人 陳品碩 (Pinshuo)
版本: v3.0 (Public-Record Due Diligence Edition)
status: draft
規範: 遵守 bionic-learning-raven 第六章十條 / UTF-8 強制編碼 / 零腦補門禁
================================================================================
"""

import argparse
import json
import os
import re
import ssl
import sys
import urllib.error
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

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "PolarisForensicCLI/3.0",
            "Accept": "application/json",
        },
    )

    last_err = ""
    raw_body = ""
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw_body = resp.read().decode("utf-8", errors="replace")
                last_err = ""
                break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"

    if last_err:
        return False, f"缺口：商工 API 查無／連線失敗（{last_err}）"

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

### 【B 級｜具名新聞報導（僅供佐證，非已查證事實）】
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
        # 略過表頭列
        if cells and cells[0] in ("項目", "媒體與記者", "假設／待查事項"):
            continue
        # 略過完全空白列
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
    4. 「同一性確認結果」要寫出至少 2 個吻合欄位，否則必須寫「疑似同名」。
    5. 摘要中的 A／B／C 筆數，要和表格實際列數一致。
    6. 缺口清單不可以空白；若無缺口須寫「缺口：無（已逐項查核）」。
    """
    errors: List[str] = []

    # 1. 四個區塊檢查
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

    # 2. A 級每列網址與日期檢查
    rows_a = _parse_md_table_rows(sec_a)
    for idx, cells in enumerate(rows_a, 1):
        row_joined = " | ".join(cells)
        has_url = bool(re.search(r"https?://\S+", row_joined))
        has_date = bool(re.search(r"\b\d{4}-\d{2}-\d{2}\b", row_joined))
        if not has_url or not has_date:
            errors.append(
                f"[項目 2 不通過] A 級第 {idx} 列缺少 http 來源網址或 YYYY-MM-DD 查詢日期"
            )

    # 3. B 級每列網址與日期檢查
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

    # 4. 同一性確認結果檢查（接受：已成立含至少2吻合欄位 / 疑似同名 / 查無標的）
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

    # 5. 摘要筆數與實際列數一致性檢查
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

    # 6. 缺口清單不可空白檢查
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
    """離線確定性單元測試（不需要連網，共 8 項）"""
    print("=" * 60)
    print("執行 polaris_forensic_cli.py v3.0 離線單元測試（8 項）...")
    print("=" * 60)

    # 1. 統編校驗：03795904 通過，03795905 失敗，新制 04595252 通過
    assert LinusDeterministicValidator.validate_taiwan_tax_id("03795904") is True, "03795904 應通過"
    assert LinusDeterministicValidator.validate_taiwan_tax_id("03795905") is False, "03795905 應失敗"
    assert LinusDeterministicValidator.validate_taiwan_tax_id("04595252") is True, "新制 04595252 應通過"
    print("  [PASS] 1. 統編校驗：03795904 通過、03795905 失敗、新制 04595252 通過")

    # 2. 案號解析一例（虛構測試資料）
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
### 【B 級｜具名新聞報導（僅供佐證，非已查證事實）】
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

    # 4. A 級缺來源網址 -> check-dossier 不通過
    missing_url_dossier = valid_dossier.replace(
        "https://data.gcis.nat.gov.tw/od/data/api/5F64D864-61CB-4D0D-8AD9-492047CC1EA6",
        "經濟部網站",
    )
    ok_url, errs_url = check_dossier_text(missing_url_dossier)
    assert ok_url is False and any("項目 2" in e for e in errs_url), "應攔截 A 級缺網址"
    print(f"  [PASS] 4. A 級缺來源網址卷宗 -> check-dossier 成功攔截 ({errs_url[0]})")

    # 5. 缺口清單空白 -> check-dossier 不通過
    empty_gap_dossier = valid_dossier.replace(
        "- 缺口：政府電子採購網本輪未實測（查詢日期：2026-11-30）",
        "",
    )
    ok_gap, errs_gap = check_dossier_text(empty_gap_dossier)
    assert ok_gap is False and any("項目 6" in e for e in errs_gap), "應攔截缺口清單空白"
    print(f"  [PASS] 5. 缺口清單空白卷宗 -> check-dossier 成功攔截 ({errs_gap[0]})")

    # 6. 同一性只寫 1 個欄位且未寫「疑似同名」 -> check-dossier 不通過
    weak_id_dossier = valid_dossier.replace(
        "已成立（吻合欄位：統一編號、登記地址）",
        "已成立（吻合欄位：統一編號）",
    )
    ok_id, errs_id = check_dossier_text(weak_id_dossier)
    assert ok_id is False and any("項目 4" in e for e in errs_id), "應攔截同一性僅 1 欄位"
    print(f"  [PASS] 6. 同一性僅 1 欄位且未標疑似同名 -> check-dossier 成功攔截 ({errs_id[0]})")

    # 7. 摘要寫 A 級 2 筆，但表格只有 1 列 -> check-dossier 不通過
    mismatch_cnt_dossier = valid_dossier.replace(
        "A 級 1 筆 ｜ B 級 1 筆 ｜ C 級 0 筆",
        "A 級 2 筆 ｜ B 級 1 筆 ｜ C 級 0 筆",
    )
    ok_cnt, errs_cnt = check_dossier_text(mismatch_cnt_dossier)
    assert ok_cnt is False and any("項目 5" in e for e in errs_cnt), "應攔截筆數不一致"
    print(f"  [PASS] 7. 摘要與表格筆數不一致 -> check-dossier 成功攔截 ({errs_cnt[0]})")

    # 8. 查無標的之卷宗 -> check-dossier 通過
    not_found_dossier = """# 公開資料盡職調查卷宗
- **調查標的**：虛構不存在測試股份有限公司
- **同一性確認結果**：查無標的（商工 API 全部狀態皆查無紀錄）
## 一、 30 秒決策摘要
- **證據等級總覽**：A 級 0 筆 ｜ B 級 0 筆 ｜ C 級 0 筆
## 二、 A／B／C 分級證據表
### 【A 級｜已查證事實（法定公開文件）】
| 項目 | 具體內容（含案號／統編／期別） | 來源名稱 | 來源網址 | 查詢日期 |
| :--- | :--- | :--- | :--- | :--- |
### 【B 級｜具名新聞報導（僅供佐證，非已查證事實）】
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

    print("=" * 60)
    print("離線單元測試 8/8 全部通過 (Exit Code 0)")
    print("=" * 60)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Polaris Forensic Public-Record CLI v3.0 (公開資料盡職調查套件)"
    )
    parser.add_argument("--self-test", action="store_true", help="執行離線單元測試（不連網）")
    parser.add_argument("--company", type=str, help="以 8 碼統編查詢經濟部商工 OpenData API")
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
