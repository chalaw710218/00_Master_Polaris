# -*- coding: utf-8 -*-
import urllib.request
import urllib.parse
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

def find_pcode(law_name):
    url = 'https://law.moj.gov.tw/Law/LawSearchResult.aspx?' + urllib.parse.urlencode({'ty': 'ONEBAR', 'kw': law_name})
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')
            m = re.findall(r'href="[^"]*pcode=([A-Z0-9]+)[^"]*"[^>]*>([^<]+)</a>', html)
            print(f"=== 搜尋 {law_name} ===")
            for pc, name in m[:5]:
                print(f"{name.strip()}: pcode={pc}")
    except Exception as e:
        print(f"Error {law_name}: {e}")

if __name__ == "__main__":
    find_pcode('電器承裝業管理規則')
    find_pcode('戶籍法')
