# -*- coding: utf-8 -*-
import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

def check_url(url, label):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            title_m = re.search(r'<title>([^<]+)</title>', html)
            print(f"=== {label} ===")
            print("網址:", url)
            print("標題:", title_m.group(1) if title_m else "無")
            # 抓單一條
            single_m = re.findall(r'<div class="col-no[^"]*">\s*第\s*(\d+)\s*條\s*</div>\s*<div class="col-data text-pre">([^<]+)</div>', html)
            if not single_m:
                # 抓 LawSingle
                content_m = re.search(r'<div class="law-article">.*?<div class="text-pre">([^<]+)</div>', html, re.DOTALL)
                if content_m:
                    print("內容:", content_m.group(1).strip())
            else:
                for no, txt in single_m[:5]:
                    print(f"第 {no} 條: {txt.strip()[:100]}")
    except Exception as e:
        print(f"Error {label}: {e}")

if __name__ == "__main__":
    check_url("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030013&flno=3", "電器承裝業管理規則 第3條")
    check_url("https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=D0060001&flno=65", "戶籍法 第65條")
