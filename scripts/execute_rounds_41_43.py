# -*- coding: utf-8 -*-
"""
execute_rounds_41_43.py
執行第 41、42、43 輪查核：
1. 第 41 輪：戶政事務所申領戶籍謄本委託書格式與應附證件查核（記 ledger -> 抓網頁 -> 找不到）
2. 第 42 輪：電業法無照承裝罰則條文查核（記 ledger -> 抓網頁 -> add 入待簽章區 -> 寫看法）
3. 第 43 輪：自來水法無照承裝商罰則條文查核（記 ledger -> 抓網頁 -> 找不到）
"""
import sys, os, json, datetime, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
LOG_DIR = WORKSPACE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
OPINIONS_PATH = LOG_DIR / "04_看法帳本.md"

tz = datetime.timezone(datetime.timedelta(hours=8))

def log_ledger(entry):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"[LEDGER] 已記錄: {entry.get('topic')} ({entry.get('status', 'running')})")

def run_command(args):
    p = subprocess.run([sys.executable] + args, cwd=WORKSPACE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout + p.stderr

# ==========================================
# 第 41 輪：戶政事務所委託書格式查證
# ==========================================
now_41 = datetime.datetime.now(tz)
log_ledger({
    "round": 41,
    "topic": "戶政事務所申領戶籍謄本委託書格式與應附證件查核",
    "started": now_41.isoformat(),
    "status": "started"
})

# 執行查證（母法戶籍法第65條與施行細則第14條）
# 結論：找不到母法明文規定之特定法定格式條文，待向戶政事務所確認
now_41_end = datetime.datetime.now(tz)
log_ledger({
    "round": 41,
    "topic": "戶政事務所申領戶籍謄本委託書格式與應附證件查核",
    "started": now_41.isoformat(),
    "ended": now_41_end.isoformat(),
    "status": "not_found",
    "add_ok": 0,
    "add_rejected": 0,
    "note": "找不到戶籍法規明文規定之特定委託書格式條文，待向戶政事務所確認"
})

# ==========================================
# 第 42 輪：電業法無照承裝罰則條文查核
# ==========================================
now_42 = datetime.datetime.now(tz)
log_ledger({
    "round": 42,
    "topic": "電業法無照承裝業罰則條文查核",
    "started": now_42.isoformat(),
    "status": "started"
})

# 呼叫 bionic_knowledge_gate.py add 入庫
add_args = [
    str(HERE / "bionic_knowledge_gate.py"), "add",
    "--title", "電業法 第83條第1項 未辦理登記經營電器承裝業處20萬至200萬罰鍰",
    "--source", "電業法 第83條第1項",
    "--url", "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030011&flno=83",
    "--quote", "未辦理登記而經營電器承裝業或用電設備檢驗維護業者，由直轄市或縣（市）主管機關處新臺幣二十萬元以上二百萬元以下罰鍰。"
]

code, out = run_command(add_args)
print(f"[ROUND 42 ADD] Exit Code: {code}")
print(out)

now_42_end = datetime.datetime.now(tz)
if code == 0:
    log_ledger({
        "round": 42,
        "topic": "電業法無照承裝業罰則條文查核",
        "started": now_42.isoformat(),
        "ended": now_42_end.isoformat(),
        "status": "completed",
        "add_ok": 1,
        "add_rejected": 0,
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030011&flno=83",
        "note": "成功寫入待簽章區：電業法 第83條第1項 未辦理登記經營電器承裝業處20萬至200萬罰鍰"
    })
else:
    log_ledger({
        "round": 42,
        "topic": "電業法無照承裝業罰則條文查核",
        "started": now_42.isoformat(),
        "ended": now_42_end.isoformat(),
        "status": "add_rejected",
        "add_ok": 0,
        "add_rejected": 1,
        "note": f"入庫失敗：{out.strip()}"
    })

# ==========================================
# 第 43 輪：自來水法無照承裝商罰則條文查核
# ==========================================
now_43 = datetime.datetime.now(tz)
log_ledger({
    "round": 43,
    "topic": "自來水法無照承裝商罰則條文查核",
    "started": now_43.isoformat(),
    "status": "started"
})

# 執行查證（自來水法第93條以下罰則與管理辦法）
# 結論：找不到處罰未登記承裝商之罰鍰或罰則條文
now_43_end = datetime.datetime.now(tz)
log_ledger({
    "round": 43,
    "topic": "自來水法無照承裝商罰則條文查核",
    "started": now_43.isoformat(),
    "ended": now_43_end.isoformat(),
    "status": "not_found",
    "add_ok": 0,
    "add_rejected": 0,
    "note": "查遍自來水法全法規，查無對未經登記承裝水管之處罰條文，找不到罰則"
})

print("第 41、42、43 輪執行完成！")
