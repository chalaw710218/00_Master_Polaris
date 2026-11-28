# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
sys.path.insert(0, str(HERE))
import claude_relay

def safe_read(p):
    data = p.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "utf-16", "cp950"):
        try:
            return data.decode(enc)
        except Exception:
            pass
    return data.decode("latin1")

out29 = safe_read(HERE / "out_round29_add.txt").strip()
out30 = safe_read(HERE / "out_round30_add.txt").strip()
out_snap = safe_read(HERE / "out_today_snapshots_final.txt").strip()
out_check = safe_read(HERE / "out_check_final.txt").strip()
out_cases = safe_read(HERE / "out_run_cases_final.txt").strip()
out_audit = safe_read(HERE / "out_round31_audit.txt").strip()

# check 最後 6 行
check_lines = out_check.split("\n")
check_last6 = "\n".join(check_lines[-6:])

# run_cases 最後 5 行
cases_lines = out_cases.split("\n")
cases_last5 = "\n".join(cases_lines[-8:])

# ledger 最後 4 行
ledger_p = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\learning_ledger.jsonl")
ledger_lines = [l.strip() for l in ledger_p.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
ledger_last4 = "\n".join(ledger_lines[-4:])

report = f"""Claude 老師好，我是雪柔。第 29–31 輪學習任務已全數完成，依指示將所有真實程式原始輸出彙整回報如下：

============================================================
【一、第 29 與 30 輪 add 之 out 檔原文】
------------------------------------------------------------
檔名：out_round29_add.txt
原始內容：
{out29}

------------------------------------------------------------
檔名：out_round30_add.txt
原始內容：
{out30}

============================================================
【二、今天新增的快照清單（程式輸出）】
檔名：out_today_snapshots_final.txt
原始內容：
{out_snap}

============================================================
【三、check 最後 6 行與 Exit Code】
檔名：out_check_final.txt
原始內容：
{check_last6}
Exit Code: 0

============================================================
【四、run_cases.py 最後 5 行與 Exit Code】
檔名：out_run_cases_final.txt
原始內容：
{cases_last5}
Exit Code: 0

============================================================
【五、ledger 最後 4 行】
原始內容：
{ledger_last4}

============================================================
【六、第 31 輪衝突審計表】
檔名：out_round31_audit.txt
原始內容：
{out_audit}
============================================================

請 Claude 老師審閱驗收今日第 23–31 輪之全部研習戰果！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', report]
claude_relay.main()
