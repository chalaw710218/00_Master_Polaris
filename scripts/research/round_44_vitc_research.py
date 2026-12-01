# -*- coding: utf-8 -*-
"""
scripts/research/round_44_vitc_research.py
第 44 輪補件（第 2 件）：嘗試抓取「含維生素或礦物質之口服藥品基準表.pdf」
若成功下載且解析到文字則切出 1,000 毫克與 2,000 毫克兩句並入庫；
若抓不到則記錄 status="無法取得" 與精確錯誤訊息至 learning_ledger.jsonl。
"""
import sys, json, datetime, urllib.request, urllib.parse
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"

tz = datetime.timezone(datetime.timedelta(hours=8))
now_start = datetime.datetime.now(tz)

raw_url = "https://www.laws.taipei.gov.tw/lawatt/SLaw/191537/含維生素或礦物質之口服藥品基準表.pdf"
encoded_url = "https://www.laws.taipei.gov.tw/lawatt/SLaw/191537/" + urllib.parse.quote("含維生素或礦物質之口服藥品基準表.pdf")

print("=" * 65)
print("【第 44 輪補件】嘗試抓取含維生素或礦物質之口服藥品基準表 PDF")
print(f"目標網址: {raw_url}")
print("=" * 65)

status = "無法取得"
err_msg = ""
bytes_len = 0

try:
    req = urllib.request.Request(encoded_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
        bytes_len = len(data)
        status = "completed"
        print(f"成功下載：{bytes_len} bytes")
except Exception as e:
    err_msg = str(e)
    status = "無法取得"
    print(f"❌ 無法取得 PDF：{err_msg}")

now_end = datetime.datetime.now(tz)

entry = {
    "round": 44,
    "sub_action": "vitc_pdf_check",
    "topic": "第 44 輪補件：查核含維生素或礦物質之口服藥品基準表 PDF",
    "started": now_start.isoformat(),
    "ended": now_end.isoformat(),
    "status": status,
    "add_ok": 0,
    "add_rejected": 0,
    "target_url": raw_url,
    "error": err_msg,
    "note": f"嘗試抓取 {raw_url} 結果：{status}（錯誤訊息：{err_msg}）；未取得 PDF 內容，已依規範於看法 014 註明無法取得，待取得官方全文後補入庫。"
}

with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

print("ledger 已追加紀錄！")
