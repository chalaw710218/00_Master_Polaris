# -*- coding: utf-8 -*-
import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

def fetch_article(pcode, flno, label):
    url = f"https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode={pcode}&flno={flno}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
        html = r.read().decode('utf-8', errors='ignore')
        title_m = re.search(r'<title>([^<]+)</title>', html)
        content_m = re.search(r'<div class="law-article">.*?<div class="text-pre">([^<]+)</div>', html, re.DOTALL)
        print(f"=== {label} ===")
        print("URL:", url)
        print("Title:", title_m.group(1).strip() if title_m else "無")
        if content_m:
            lines = content_m.group(1).strip().split('\n')
            for i, l in enumerate(lines):
                print(f"[{i+1}] {l}")
        print()

if __name__ == "__main__":
    # 電器承裝業管理規則 第3條
    fetch_article("J0030054", 3, "電器承裝業管理規則 第3條")
    # 戶籍法 第65條
    fetch_article("D0030006", 65, "戶籍法 第65條")
