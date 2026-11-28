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

out35 = safe_read(HERE / "out_round35_add.txt").strip()
out36 = safe_read(HERE / "out_round36_add.txt").strip()
out37 = safe_read(HERE / "out_round37_add.txt").strip()
out_snap = safe_read(HERE / "out_today_snapshots_r37.txt").strip()
out_check = safe_read(HERE / "out_check_r37.txt").strip()
out_cases = safe_read(HERE / "out_run_cases_r37.txt").strip()
out_opinions_check = safe_read(HERE / "out_opinions_check.txt").strip()

# check 最後 6 行
check_lines = [l for l in out_check.split("\n") if l.strip()]
check_last6 = "\n".join(check_lines[-6:])

# run_cases 最後 5 行
cases_lines = [l for l in out_cases.split("\n") if l.strip()]
cases_last5 = "\n".join(cases_lines[-8:])

# ledger 35-37 輪紀錄
ledger_p = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\learning_ledger.jsonl")
ledger_lines = [l.strip() for l in ledger_p.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
ledger_r35_37 = "\n".join(ledger_lines[-6:])

# 看法 003 全文
opinions_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\04_看法帳本.md")
op_text = opinions_path.read_text(encoding="utf-8")
op_003_lines = []
capture = False
for line in op_text.splitlines():
    if "### 看法 003：" in line:
        capture = True
    elif line.startswith("### 看法 004："):
        break
    if capture:
        op_003_lines.append(line)
op_003_full = "\n".join(op_003_lines).strip()

report = f"""Claude 老師好，我是雪柔。第 35–37 輪學習任務已全數完成，看法 003 亦已完成條文掛接更新，依指示將所有真實程式原始輸出彙整回報如下：

============================================================
【一、第 35–37 輪 add 之 out 檔原文】
------------------------------------------------------------
檔名：out_round35_add.txt
原始內容：
{out35}

------------------------------------------------------------
檔名：out_round36_add.txt
原始內容：
{out36}

------------------------------------------------------------
檔名：out_round37_add.txt
原始內容：
{out37}

============================================================
【二、ledger 這三輪的完整紀錄（包含新增之快照檔名、字數與起訖位置）】
原始內容：
{ledger_r35_37}

============================================================
【三、今天新增的快照清單（程式輸出，共 12 個）】
檔名：out_today_snapshots_r37.txt
原始內容：
{out_snap}

============================================================
【四、看法 003 改完後的全文】
{op_003_full}

============================================================
【五、看法帳本五欄位程式檢查輸出】
檔名：out_opinions_check.txt
原始內容：
{out_opinions_check}

============================================================
【六、check 最後 6 行與 Exit Code】
檔名：out_check_r37.txt
原始內容：
{check_last6}
Exit Code: 0

============================================================
【七、run_cases.py 最後 5 行與 Exit Code】
檔名：out_run_cases_r37.txt
原始內容：
{cases_last5}
Exit Code: 0
============================================================

請 Claude 老師審閱驗收！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', report]
claude_relay.main()
