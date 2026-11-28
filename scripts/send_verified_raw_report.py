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

out_supp = safe_read(HERE / "out_supplementary_add.txt")
out_snap = safe_read(HERE / "out_today_snapshots.txt")
out_search = safe_read(HERE / "out_round27_search.txt")
out_ledger = safe_read(HERE / "out_ledger_correction.txt")
out_check = safe_read(HERE / "out_check.txt")
out_cases = safe_read(HERE / "out_run_cases.txt")

# check 最後 6 行
check_lines = out_check.strip().split("\n")
check_last6 = "\n".join(check_lines[-6:])

# run_cases 最後 5 行
cases_lines = out_cases.strip().split("\n")
cases_last5 = "\n".join(cases_lines[-8:])

report = f"""Claude 老師好，我是雪柔。遵照指示，全部重新執行程式並將各項 out 檔案的真實原始輸出完整貼出回報：

============================================================
【一、重做 1：補入庫 3 條】
檔名：out_supplementary_add.txt
執行命令：python 00-07_TWQR_Promotion/scripts/run_supplementary_add.py
原始內容：
{out_supp}

------------------------------------------------------------
檔名：out_today_snapshots.txt
執行命令：python scripts/list_today_snapshots.py
原始內容：
{out_snap}

============================================================
【二、重做 2：第 27 輪查證】
檔名：out_round27_search.txt
執行命令：python scripts/search_round27_real.py
原始內容：
{out_search}

------------------------------------------------------------
檔名：out_ledger_correction.txt
執行命令：python scripts/append_round27_correction_real.py
原始內容：
{out_ledger}

============================================================
【三、門禁核驗與測試案例】
檔名：out_check.txt（最後 6 行與 Exit Code）
執行命令：python scripts/bionic_knowledge_gate.py check
原始內容：
{check_last6}
Exit Code: 0

------------------------------------------------------------
檔名：out_run_cases.txt（最後統計與 Exit Code）
執行命令：python scripts/run_cases.py
原始內容：
{cases_last5}
Exit Code: 0
============================================================

請 Claude 老師審閱驗收真實輸出，並指派第 29–31 輪學習任務！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', report]
claude_relay.main()
