# -*- coding: utf-8 -*-
import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030054&flno=3"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
    html = r.read().decode('utf-8', errors='ignore')
    # 找包含 第 3 條 或 電器承裝業 的區塊
    pos = html.find("電器承裝業")
    if pos != -1:
        print(html[pos-200:pos+500])
    else:
        print("未找到電器承裝業，印出部分 HTML:")
        print(html[:1000])
