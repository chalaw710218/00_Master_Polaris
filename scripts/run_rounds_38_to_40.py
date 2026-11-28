# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
sys.path.insert(0, str(HERE))
import bionic_knowledge_gate as bkg

LOG_DIR = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log")
ledger_path = LOG_DIR / "learning_ledger.jsonl"
opinions_path = LOG_DIR / "04_看法帳本.md"

def append_ledger(entry):
    with open(ledger_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

tasks = [
    {
        "round": 38,
        "topic": "勞動基準法第2條第6款（勞動契約定義與從屬性要件）",
        "title": "勞動基準法 第2條第6款 勞動契約指約定勞雇關係而具有從屬性之契約",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0030001&flno=2",
        "source": "勞動基準法 第2條",
        "quote": "六、勞動契約：指約定勞雇關係而具有從屬性之契約。",
        "out_file": "out_round38_add.txt"
    },
    {
        "round": 39,
        "topic": "民法第490條第1項（承攬契約定義與完成工作給付報酬要件）",
        "title": "民法 第490條第1項 稱承攬者謂當事人約定一方為他方完成一定之工作他方俟工作完成給付報酬之契約",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=B0000001&flno=490",
        "source": "民法 第490條",
        "quote": "稱承攬者，謂當事人約定，一方為他方完成一定之工作，他方俟工作完成，給付報酬之契約。",
        "out_file": "out_round39_add.txt"
    },
    {
        "round": 40,
        "topic": "長期照顧服務法第18條第1項（長照特定項目應由長照人員為之規定）",
        "title": "長期照顧服務法 第18條第1項 長照服務特定項目應由長照人員為之",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=L0070040&flno=18",
        "source": "長期照顧服務法 第18條",
        "quote": "長照服務之提供，經中央主管機關公告之長照服務特定項目，應由長照人員為之。",
        "out_file": "out_round40_add.txt"
    }
]

for t in tasks:
    r_no = t["round"]
    r_start = datetime.now().astimezone().isoformat()
    append_ledger({
        "round": r_no,
        "topic": t["topic"],
        "started": r_start,
        "status": "started"
    })

    ok, msg = bkg.cmd_add(t["title"], t["url"], t["quote"], t["source"])
    status = "✅ [ADD_SUCCESS]" if ok else "❌ [ADD_REJECTED]"
    out_msg = f"{t['source']}: {status} {msg}"
    print(f"=== 執行第 {r_no} 輪 add ===")
    print(out_msg)
    (HERE / t["out_file"]).write_text(out_msg, encoding="utf-8")

    snap_p = bkg.get_snapshot_path(t["url"])
    snap_file = snap_p.name if snap_p.exists() else "none"
    snap_text = snap_p.read_text(encoding="utf-8") if snap_p.exists() else ""
    q_len = len(t["quote"])
    q_start = snap_text.find(t["quote"])
    q_end = q_start + q_len if q_start != -1 else -1

    r_end = datetime.now().astimezone().isoformat()
    append_ledger({
        "round": r_no,
        "topic": t["topic"],
        "started": r_start,
        "ended": r_end,
        "status": "completed" if ok else "failed",
        "add_ok": 1 if ok else 0,
        "add_rejected": 0 if ok else 1,
        "url": t["url"],
        "snapshot_file": snap_file,
        "quote_length": q_len,
        "quote_start_idx": q_start,
        "quote_end_idx": q_end,
        "note": msg
    })
    time.sleep(1)

# ============================================================
# 新增看法 009 到 04_看法帳本.md
# ============================================================
view_009 = """
---

### 看法 009：生活管家專員與公司的關係，承攬與僱傭的判斷
- **【把握】**：高
- **【看法】**：生活管家專員與公司之法律關係定性，核心在於實質上是否具備從屬性。依勞基法第2條第6款，勞動契約指約定勞雇關係而具有從屬性之契約；而民法第490條第1項承攬契約，則以完成一定工作為給付報酬要件。若公司在制度設計上要求專員「須親自提供勞務、不得委託他人代班」、「排班受出勤時間限制」、「服務定價與取酬完全由公司單方標準決定」，實務上極易被認定具備從屬性而偏向僱傭關係。生活管家若採承攬合作架構，必須賦予專員自主接單拒單權、容許合格第三人代班，並自備生財器具，避免因實質從屬性過高衍生補繳勞健保與加班費之連帶賠償風險。（生活管家承攬合作架構之防禦性排班與接單設計要件：無，經驗判斷）
- **【根據】**：待簽章區「勞動基準法 第2條第6款 勞動契約指約定勞雇關係而具有從屬性之契約」、待簽章區「民法 第490條第1項 稱承攬者謂當事人約定一方為他方完成一定之工作他方俟工作完成給付報酬之契約」。
- **【什麼情況代表我錯了】**：行政法院裁判或勞動部發布新函釋，認定平台或派工派遣業務縱具備親自提供勞務及統一報酬標準，只要雙方簽訂承攬合約且未規定底薪，即全面推定為民法純粹承攬關係。
- **【結果】**：持續追蹤中。
"""

opinions_content = opinions_path.read_text(encoding="utf-8")
if "### 看法 009：" not in opinions_content:
    with open(opinions_path, "a", encoding="utf-8") as f:
        f.write(view_009)
    print("✅ 看法 009 已成功追加至 04_看法帳本.md")
else:
    print("ℹ️ 看法 009 已存在於 04_看法帳本.md")

# ============================================================
# 看法帳本五欄位程式檢查 (out_opinions_check_r40.txt)
# ============================================================
entries = re.split(r'\n(?=### 看法 \d+)', opinions_path.read_text(encoding="utf-8"))
report_lines = ["=== 看法帳本五欄位程式檢查報告（含看法 009） ==="]
all_pass = True
for e in entries:
    if not e.strip().startswith("### 看法"): continue
    lines = [l.strip() for l in e.strip().split("\n") if l.strip()]
    title = lines[0]
    has_conf = any("【把握】" in l for l in lines)
    has_view = any("【看法】" in l for l in lines)
    has_basis = any("【根據】" in l for l in lines)
    has_fals = any("【什麼情況代表我錯了】" in l for l in lines)
    has_res = any("【結果】" in l for l in lines)
    ok = has_conf and has_view and has_basis and has_fals and has_res
    if not ok: all_pass = False
    report_lines.append(f"{title}: 把握={has_conf}, 看法={has_view}, 根據={has_basis}, 證偽={has_fals}, 結果={has_res} -> {'PASS' if ok else 'FAIL'}")

status_str = "全部看法五欄位核查通過 (ALL_PASS)" if all_pass else "有部分看法欄位缺失 (FAIL)"
report_lines.append(f"總結: {status_str}")
out_check_text = "\n".join(report_lines)
print(out_check_text)
(HERE / "out_opinions_check_r40.txt").write_text(out_check_text, encoding="utf-8")
