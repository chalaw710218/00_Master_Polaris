# -*- coding: utf-8 -*-
import sys
from pathlib import Path
import re

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

# 抓取 LawAll 頁面全文檢索
def scan_law_all(pcode, law_name, kw_list):
    url = f"https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode={pcode}"
    txt = fetch_page_text(url)
    print(f"=== {law_name} (pcode={pcode}) 全文掃描 ===")
    lines = txt.splitlines()
    for i, line in enumerate(lines):
        for kw in kw_list:
            if kw in line:
                print(f"[命中 '{kw}'] 行 {i}: {line[:120]}")

scan_law_all("D0030007", "戶籍法施行細則", ["委託", "謄本", "身分證明"])
scan_law_all("J0030001", "電業法", ["承裝", "未經登記", "處罰"])
scan_law_all("J0110001", "自來水法", ["承裝", "管線", "處罰"])
scan_law_all("J0030054", "電器承裝業管理規則", ["廢止", "撤銷", "處分", "罰"])
scan_law_all("J0110059", "自來水管承裝商管理辦法", ["廢止", "撤銷", "處分", "罰"])
