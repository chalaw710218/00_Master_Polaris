# -*- coding: utf-8 -*-
import urllib.request
import urllib.parse
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def search_taitung_law(keyword):
    base_url = "https://law.taitung.gov.tw/glrsnewsout/LawSearchKeyword.aspx"
    params = urllib.parse.urlencode({"kw": keyword})
    full_url = f"{base_url}?{params}"
    
    req = urllib.request.Request(full_url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            status = resp.status
            html = resp.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"網址: {full_url}")
        print(f"關鍵字: {keyword}")
        print(f"HTTP 狀態: 連線錯誤 ({e})")
        print(f"回傳筆數: 0")
        print(f"回傳的法規名稱清單: []\n")
        return

    # 解析法規名稱列表
    # law.taitung.gov.tw 搜尋結果通常在 <a> 標籤內或特定 class
    matches = re.findall(r'<a[^>]+href="[^"]*LawContent\.aspx\?id=[^"]*"[^>]*>([^<]+)</a>', html)
    # 過濾空白或非名稱
    law_names = [m.strip() for m in matches if m.strip() and not m.strip().startswith("回上一頁")]
    
    print(f"網址: {full_url}")
    print(f"關鍵字: {keyword}")
    print(f"HTTP 狀態: {status}")
    print(f"回傳筆數: {len(law_names)}")
    print(f"回傳的法規名稱清單: {law_names}")
    print()

def search_moj_local(keyword):
    # 全國法規資料庫地方法規查詢
    # 臺東縣代碼通常需要特定參數，先查詢一般搜尋
    base_url = "https://law.moj.gov.tw/Law/LawSearchLocalResult.aspx"
    params = urllib.parse.urlencode({"ty": "ONEBAR", "kw": keyword})
    full_url = f"{base_url}?{params}"
    
    req = urllib.request.Request(full_url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            status = resp.status
            html = resp.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"網址: {full_url}")
        print(f"關鍵字: {keyword}")
        print(f"HTTP 狀態: 連線錯誤 ({e})")
        print(f"回傳筆數: 0")
        print(f"回傳的法規名稱清單: []\n")
        return

    # 全國法規資料庫搜尋結果
    matches = re.findall(r'<a[^>]+href="[^"]*LawClass/LawAll\.aspx\?pcode=[^"]*"[^>]*>([^<]+)</a>', html)
    # 或地方法規連結
    if not matches:
        matches = re.findall(r'<a[^>]+href="[^"]*LawSearchLocalContent\.aspx\?id=[^"]*"[^>]*>([^<]+)</a>', html)
    
    law_names = [m.strip() for m in matches if m.strip()]
    # 去重
    seen = set()
    uniq_names = []
    for n in law_names:
        if n not in seen:
            seen.add(n)
            uniq_names.append(n)

    print(f"網址: {full_url}")
    print(f"關鍵字: {keyword}")
    print(f"HTTP 狀態: {status}")
    print(f"回傳筆數: {len(uniq_names)}")
    print(f"回傳的法規名稱清單: {uniq_names}")
    print()

if __name__ == "__main__":
    print("=== 第 27 輪：臺東縣法規系統與全國法規資料庫真實查詢報告 ===\n")
    print("--- [查詢 1] 臺東縣主管法規查詢系統 ---")
    search_taitung_law("環境清潔維護自治條例")
    search_taitung_law("環境清潔")
    search_taitung_law("廢棄物")
    search_taitung_law("代清除處理")

    print("--- [查詢 2] 全國法規資料庫地方法規查詢 ---")
    search_moj_local("臺東縣環境清潔維護自治條例")
    search_moj_local("臺東縣 環境清潔")
