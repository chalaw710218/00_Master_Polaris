# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

targets = [
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170001&flno=12", "消保法 第12條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170001&flno=7", "消保法 第7條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=I0050021&flno=8", "個資法 第8條")
]

for url, label in targets:
    txt = fetch_page_text(url)
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    print(f"=== {label} ===")
    print("URL:", url)
    found = False
    for i, l in enumerate(lines):
        if "第 12 條" in l or "第 7 條" in l or "第 8 條" in l:
            found = True
        if found:
            print(f"[{i}] {l}")
            if "::: 法規內容" in l or "條文檢索" in l or "相關法條" in l:
                break
    print("-----------------------------------------")
