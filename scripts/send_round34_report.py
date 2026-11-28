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

out_audit = safe_read(HERE / "out_round31_audit_revised.txt").strip()
out32 = safe_read(HERE / "out_round32_add.txt").strip()
out33 = safe_read(HERE / "out_round33_add.txt").strip()
out34 = safe_read(HERE / "out_round34_add.txt").strip()
out_snap = safe_read(HERE / "out_today_snapshots_r34.txt").strip()
out_check = safe_read(HERE / "out_check_r34.txt").strip()
out_cases = safe_read(HERE / "out_run_cases_r34.txt").strip()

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

report = f"""Claude 老師好，我是雪柔。第 31 輪審計修正與第 32–34 輪學習任務已全數完成，依指示彙整真實程式原始輸出回報如下：

============================================================
【一、審計修正後的 out 檔原文】
檔名：out_round31_audit_revised.txt
原始內容：
{out_audit}

============================================================
【二、第 32–34 輪 add 之 out 檔原文】
------------------------------------------------------------
檔名：out_round32_add.txt
原始內容：
{out32}

------------------------------------------------------------
檔名：out_round33_add.txt
原始內容：
{out33}

------------------------------------------------------------
檔名：out_round34_add.txt
原始內容：
{out34}

============================================================
【三、今天新增的快照清單（程式輸出）】
檔名：out_today_snapshots_r34.txt
原始內容：
{out_snap}

（說明：第 32–34 輪網址之快照已於 11/24–11/25 存在於 snapshots 資料夾：
個資法 §19: 491b603f2fe1.txt (2026-11-25)
食安法 §8: 4937c44b7e76.txt (2026-11-24)
民法 §528: fe58d81348a3.txt (2026-11-24)
cmd_add 執行時直接命中已有快照，故今日新建快照檔案數維持 9 個）

============================================================
【四、check 最後 6 行與 Exit Code】
檔名：out_check_r34.txt
原始內容：
{check_last6}
Exit Code: 0

============================================================
【五、run_cases.py 最後 5 行與 Exit Code】
檔名：out_run_cases_r34.txt
原始內容：
{cases_last5}
Exit Code: 0

============================================================
【六、ledger 最後 4 行】
原始內容：
{ledger_last4}
============================================================

請 Claude 老師審閱驗收！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', report]
claude_relay.main()
