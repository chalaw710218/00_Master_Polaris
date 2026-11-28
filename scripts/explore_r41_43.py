# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
from evidence_gate import fetch_page_text

# 1. 戶籍法施行細則 第14條 (pcode=D0030007)
# 2. 電業法 罰則 (pcode=J0030001)
# 3. 自來水法 罰則 (pcode=J0110001)

targets = [
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=D0030007&flno=14", "戶籍法施行細則 第14條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030001&flno=81", "電業法 第81條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030001&flno=82", "電業法 第82條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030001&flno=83", "電業法 第83條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0110001&flno=93", "自來水法 第93條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0110001&flno=93-1", "自來水法 第93-1條"),
    ("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0110001&flno=102", "自來水法 第102條")
]

for url, label in targets:
    try:
        txt = fetch_page_text(url)
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        for i, l in enumerate(lines):
            if "第 " in l and " 條" in l:
                print(f"=== {label} ===")
                print("URL:", url)
                for next_l in lines[i:i+4]:
                    print("  ", next_l)
                break
    except Exception as e:
        print(f"Error {label}: {e}")
