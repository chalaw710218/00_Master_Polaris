# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

def search_kw(kw):
    url = 'https://law.moj.gov.tw/Law/LawSearchResult.aspx?' + urllib.parse.urlencode({'ty': 'ONEBAR', 'kw': kw})
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
        html = r.read().decode('utf-8', errors='ignore')
        m = re.findall(r'<a[^>]+href="[^"]*pcode=([A-Z0-9]+)[^"]*flno=([0-9\-]+)[^"]*"[^>]*>([^<]+)</a>', html)
        print(f"=== 搜尋 '{kw}' ===")
        for pc, fl, name in m[:8]:
            print(f"{name.strip()} (pcode={pc}, flno={fl})")

search_kw("電器承裝 罰鍰")
search_kw("自來水管承裝 罰鍰")
search_kw("戶籍 委託書 查驗")
