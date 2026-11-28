# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

# 測試這三部法規
targets = [
    # 個資法 第19條第1項導入句 或 第8條第1項
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=I0050021&flno=19", "個資法 第19條"),
    # 食安法 第8條第3項
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=L0040001&flno=8", "食安法 第8條"),
    # 民法 第528條
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=B0000001&flno=528", "民法 第528條")
]

for url, label in targets:
    txt = fetch_page_text(url)
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    print(f"=== {label} ===")
    print("URL:", url)
    print("總行數:", len(lines))
    # 印出包含條文內容的前幾行
    found = False
    for i, l in enumerate(lines):
        if "第 19 條" in l or "第 8 條" in l or "第 528 條" in l:
            found = True
        if found:
            print(f"[{i}] {l}")
            if "::: 法規內容" in l or "條文檢索" in l or "相關法條" in l:
                break
    print("-----------------------------------------")
