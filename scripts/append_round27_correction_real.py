# -*- coding: utf-8 -*-
import json
from datetime import datetime
from pathlib import Path

ledger_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\learning_ledger.jsonl")

now_iso = datetime.now().astimezone().isoformat()

entry = {
    "round": 27,
    "sub_action": "correction_v2",
    "topic": "臺東縣主管法規系統與全國法規資料庫查詢查核",
    "started": now_iso,
    "ended": now_iso,
    "status": "not_found",
    "add_ok": 0,
    "add_rejected": 0,
    "note": "程式實際查詢臺東縣主管法規系統與全國法規資料庫地方法規，關鍵字『環境清潔維護自治條例』回傳筆數 0 筆，找不到此法規名稱，存入補查清單"
}

with open(ledger_path, "a", encoding="utf-8") as f:
    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

print(f"✅ 已成功追加更正紀錄至 learning_ledger.jsonl：")
print(json.dumps(entry, ensure_ascii=False, indent=2))
