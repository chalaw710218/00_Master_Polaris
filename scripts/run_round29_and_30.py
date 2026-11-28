# -*- coding: utf-8 -*-
import json
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
sys.path.insert(0, str(HERE))
import bionic_knowledge_gate as bkg

ledger_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\learning_ledger.jsonl")

def append_ledger(entry):
    with open(ledger_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

# ============================================================
# 第 29 輪：電器承裝業管理規則 第3條
# ============================================================
r29_start = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 29,
    "topic": "電器承裝業管理規則（承裝業登記與公會加入營業要件）",
    "started": r29_start,
    "status": "started"
})

r29_title = "電器承裝業管理規則 第3條 承裝業應向所在直轄市或縣市主管機關登記始得營業"
r29_url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0030054&flno=3"
r29_source = "電器承裝業管理規則 第3條"
r29_quote = "承裝業應向所在直轄市或縣（市）主管機關登記，並於一個月內加入登記所在地之相關電氣工程工業同業公會，始得營業；相關電氣工程工業同業公會不得拒絕其加入。"

print("=== 執行第 29 輪 add ===")
ok29, msg29 = bkg.cmd_add(r29_title, r29_url, r29_quote, r29_source)
status29 = "✅ [ADD_SUCCESS]" if ok29 else "❌ [ADD_REJECTED]"
out29 = f"電器承裝業管理規則第3條: {status29} {msg29}"
print(out29)

(HERE / "out_round29_add.txt").write_text(out29, encoding="utf-8")

r29_end = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 29,
    "topic": "電器承裝業管理規則（承裝業登記與公會加入營業要件）",
    "started": r29_start,
    "ended": r29_end,
    "status": "completed" if ok29 else "failed",
    "add_ok": 1 if ok29 else 0,
    "add_rejected": 0 if ok29 else 1,
    "note": msg29
})

time.sleep(1)

# ============================================================
# 第 30 輪：戶籍法 第65條第1項
# ============================================================
r30_start = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 30,
    "topic": "戶籍法第65條第1項（申請戶籍謄本與書面委託他人申請規定）",
    "started": r30_start,
    "status": "started"
})

r30_title = "戶籍法 第65條第1項 本人或利害關係人得申請戶籍謄本不能親自申請時得以書面委託他人為之"
r30_url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=D0030006&flno=65"
r30_source = "戶籍法 第65條"
r30_quote = "本人或利害關係人得向戶政事務所申請閱覽戶籍資料或交付戶籍謄本；申請人不能親自申請時，得以書面委託他人為之。"

print("=== 執行第 30 輪 add ===")
ok30, msg30 = bkg.cmd_add(r30_title, r30_url, r30_quote, r30_source)
status30 = "✅ [ADD_SUCCESS]" if ok30 else "❌ [ADD_REJECTED]"
out30 = f"戶籍法第65條第1項: {status30} {msg30}"
print(out30)

(HERE / "out_round30_add.txt").write_text(out30, encoding="utf-8")

r30_end = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 30,
    "topic": "戶籍法第65條第1項（申請戶籍謄本與書面委託他人申請規定）",
    "started": r30_start,
    "ended": r30_end,
    "status": "completed" if ok30 else "failed",
    "add_ok": 1 if ok30 else 0,
    "add_rejected": 0 if ok30 else 1,
    "note": msg30
})
