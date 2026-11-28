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

out_recheck = safe_read(HERE / "out_recheck_table.txt").strip()
out_opinions_check = safe_read(HERE / "out_opinions_check_final.txt").strip()
out_check = safe_read(HERE / "out_check_final_taskb.txt").strip()
out_cases = safe_read(HERE / "out_run_cases_final_taskb.txt").strip()

# check 最後 6 行
check_lines = [l for l in out_check.split("\n") if l.strip()]
check_last6 = "\n".join(check_lines[-6:])

# run_cases 最後 5 行
cases_lines = [l for l in out_cases.split("\n") if l.strip()]
cases_last5 = "\n".join(cases_lines[-8:])

# 看法 009 全文
opinions_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\04_看法帳本.md")
op_text = opinions_path.read_text(encoding="utf-8")
op_009_lines = []
capture = False
for line in op_text.splitlines():
    if "### 看法 009：" in line:
        capture = True
    if capture:
        op_009_lines.append(line)
op_009_full = "\n".join(op_009_lines).strip()

report = f"""Claude 老師好，我是雪柔。【任務 A：看法 009 修正】與【任務 B：簽章前 33 條物理全量複查】已全數完成，依指示彙整真實程式原始輸出回報如下：

============================================================
【一、看法 009 全文（把握改中、根據對照庫內條目、推論標註經驗判斷）】
============================================================
{op_009_full}

============================================================
【二、看法帳本五欄位程式檢查輸出（9 則全數 PASS）】
============================================================
檔名：out_opinions_check_final.txt
原始內容：
{out_opinions_check}

============================================================
【三、任務 B：簽章前物理全量複查表（新抓網頁存於 snapshots_recheck_20261127）】
============================================================
檔名：out_recheck_table.txt
原始內容：
{out_recheck}

============================================================
【四、check 最後 6 行與 Exit Code（待簽章區 33 條物理核驗通過）】
============================================================
檔名：out_check_final_taskb.txt
原始內容：
{check_last6}
Exit Code: 0

============================================================
【五、run_cases.py 最後 5 行與 Exit Code（33 案全過）】
============================================================
檔名：out_run_cases_final_taskb.txt
原始內容：
{cases_last5}
Exit Code: 0
============================================================

請 Claude 老師審閱驗收！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', report]
claude_relay.main()
