# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

for url, label in [
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030054&flno=3", "電器承裝業管理規則 第3條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=D0030006&flno=65", "戶籍法 第65條")
]:
    txt = fetch_page_text(url)
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    print(f"=== {label} 條文內容 ===")
    start = False
    for l in lines:
        if "第 3 條" in l or "第 65 條" in l:
            start = True
        if start:
            print(l)
            if "條文檢索" in l or "相關法條" in l or "::: 法規內容" in l:
                break
    print("-----------------------------------------")
