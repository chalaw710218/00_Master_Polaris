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
        "round": 35,
        "topic": "消費者保護法第12條第1項（定型化契約條款違反誠信原則顯失公平者無效）",
        "title": "消費者保護法 第12條第1項 定型化契約中之條款違反誠信原則對消費者顯失公平者無效",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170001&flno=12",
        "source": "消費者保護法 第12條",
        "quote": "定型化契約中之條款違反誠信原則，對消費者顯失公平者，無效。",
        "out_file": "out_round35_add.txt"
    },
    {
        "round": 36,
        "topic": "消費者保護法第7條第1項（企業經營者提供商品或服務應符合可合理期待之安全性）",
        "title": "消費者保護法 第7條第1項 提供服務之企業經營者應確保服務符合可合理期待之安全性",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170001&flno=7",
        "source": "消費者保護法 第7條",
        "quote": "從事設計、生產、製造商品或提供服務之企業經營者，於提供商品流通進入市場，或提供服務時，應確保該商品或服務，符合當時科技或專業水準可合理期待之安全性。",
        "out_file": "out_round36_add.txt"
    },
    {
        "round": 37,
        "topic": "個人資料保護法第8條第1項（向當事人蒐集個資時應明確告知事項規定）",
        "title": "個人資料保護法 第8條第1項 非公務機關向當事人蒐集個人資料時應明確告知當事人下列事項",
        "url": "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=I0050021&flno=8",
        "source": "個人資料保護法 第8條",
        "quote": "公務機關或非公務機關依第十五條或第十九條規定向當事人蒐集個人資料時，應明確告知當事人下列事項：",
        "out_file": "out_round37_add.txt"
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

    # 執行 add
    ok, msg = bkg.cmd_add(t["title"], t["url"], t["quote"], t["source"])
    status = "✅ [ADD_SUCCESS]" if ok else "❌ [ADD_REJECTED]"
    out_msg = f"{t['source']}: {status} {msg}"
    print(f"=== 執行第 {r_no} 輪 add ===")
    print(out_msg)
    (HERE / t["out_file"]).write_text(out_msg, encoding="utf-8")

    # 依 Claude 指示計算精確證據欄位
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
# 更新 04_看法帳本.md 中看法 003
# ============================================================
opinions_content = opinions_path.read_text(encoding="utf-8")

old_003 = """### 看法 003：生活服務預收包月費回歸消費者保護法一般誠信公平原則
- **【把握】**：中
- **【看法】**：生活管家推出生活庶務或家事跑腿預收包月費方案，目前中央主管機關尚未頒布專屬定型化契約應記載事項，契約條款應落實消費者保護法之平等互惠原則，並設立未履約退費清算機制，避免被認定條款顯失公平而無效。
- **【根據】**：無，經驗判斷（行政院消費者保護會公告之定型化契約應記載事項清單查無生活服務專屬公告項目）。
- **【什麼情況代表我錯了】**：行政院消費者保護會或目的事業主管機關公告「生活服務業定型化契約應記載及不得記載事項」並強制規定預收費用之履約保證。
- **【結果】**：持續追蹤中。"""

new_003 = """### 看法 003：生活服務預收包月費回歸消費者保護法一般誠信公平原則
- **【把握】**：中
- **【看法】**：生活管家推出生活庶務或家事跑腿預收包月費方案，目前中央主管機關尚未頒布專屬定型化契約應記載事項，契約條款應落實消費者保護法之平等互惠原則，並設立未履約退費清算機制，避免被認定條款顯失公平而無效。
- **【根據】**：待簽章區「消費者保護法 第12條第1項 定型化契約中之條款違反誠信原則對消費者顯失公平者無效」（生活服務專屬定型化契約應記載事項尚未公告與退費清算機制設計：無，經驗判斷）。
- **【什麼情況代表我錯了】**：行政院消費者保護會或目的事業主管機關公告「生活服務業定型化契約應記載及不得記載事項」並強制規定預收費用之履約保證。
- **【結果】**：持續追蹤中。"""

if old_003 in opinions_content:
    opinions_content = opinions_content.replace(old_003, new_003)
    opinions_path.write_text(opinions_content, encoding="utf-8")
    print("✅ 看法 003 已更新為庫內消保法 §12 第 1 項條目！")
else:
    print("⚠️ 未找到完全相符之看法 003，請檢查文字")

# ============================================================
# 看法帳本五欄位程式檢查 (out_opinions_check.txt)
# ============================================================
entries = re.split(r'\n(?=### 看法 \d+)', opinions_path.read_text(encoding="utf-8"))
report_lines = ["=== 看法帳本五欄位程式檢查報告 ==="]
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
(HERE / "out_opinions_check.txt").write_text(out_check_text, encoding="utf-8")
