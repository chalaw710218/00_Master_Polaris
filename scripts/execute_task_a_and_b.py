# -*- coding: utf-8 -*-
import json
import re
import sys
import urllib.request
import ssl
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BIONIC_CORE))

import bionic_knowledge_gate as bkg
from evidence_gate import quote_in_page

LOG_DIR = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log")
pending_path = LOG_DIR / "00_待簽章區.md"
opinions_path = LOG_DIR / "04_看法帳本.md"

# ============================================================
# 任務 A：更新看法 009
# ============================================================
print("=== 執行任務 A：更新看法 009 ===")
new_009_block = """### 看法 009：生活管家專員與公司的關係，承攬與僱傭的判斷
- **【把握】**：中
- **【看法】**：生活管家專員與公司之法律關係定性，核心在於實質上是否具備從屬性。依勞動契約採實質認定原則，不受契約名稱拘束。若公司在制度上要求專員「須親自從事工作」（對應檢核表項目 7.1）、「只能按公司訂立標準獲取報酬」（對應檢核表項目 4.1）、「僅得透過公司提供勞務不得私下交易」（對應檢核表項目 5.1）、「必須以公司名義提供勞務」（對應檢核表項目 8.1），依檢核表符合項目越多者越趨近勞動契約，實務上極易被認定具備從屬性而偏向僱傭關係（無，經驗判斷）。生活管家若採承攬合作架構，必須賦予專員自主接單拒單權、容許合格第三人代班，並自備生財器具，避免因實質從屬性過高衍生補繳勞健保與加班費之連帶賠償風險（無，經驗判斷）。
- **【根據】**：待簽章區「勞動基準法 第2條第6款 勞動契約指約定勞雇關係而具有從屬性之契約」、待簽章區「民法 第490條第1項 稱承攬者謂當事人約定一方為他方完成一定之工作他方俟工作完成給付報酬之契約」、待簽章區「勞動部 勞動契約採實質認定不受契約形式或名稱拘束」、待簽章區「勞動部 勞動契約從屬性判斷檢核表 項目7.1 事業單位要求勞務提供者親自從事工作」、待簽章區「勞動部 勞動契約從屬性判斷檢核表 項目4.1 勞務提供者只能按事業單位所訂立標準獲取報酬」、待簽章區「勞動部 勞動契約從屬性判斷檢核表 項目5.1 勞務提供者僅得透過事業單位提供勞務不得私下交易」、待簽章區「勞動部 勞動契約從屬性判斷檢核表 項目8.1 勞務提供者必須以事業單位名義提供勞務」。
- **【什麼情況代表我錯了】**：行政法院裁判或勞動部發布新函釋，認定平台或派工派遣業務縱具備親自提供勞務及統一報酬標準，只要雙方簽訂承攬合約且未規定底薪，即全面推定為民法純粹承攬關係。
- **【結果】**：持續追蹤中。"""

op_text = opinions_path.read_text(encoding="utf-8")
parts = re.split(r'\n(?=### 看法 009：)', op_text)
if len(parts) >= 2:
    op_text = parts[0].rstrip() + "\n\n---\n\n" + new_009_block + "\n"
else:
    op_text = op_text.rstrip() + "\n\n---\n\n" + new_009_block + "\n"
opinions_path.write_text(op_text, encoding="utf-8")
print("✅ 看法 009 已更新！")

# 跑一次五欄位檢查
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
out_opinions_check = "\n".join(report_lines)
(HERE / "out_opinions_check_final.txt").write_text(out_opinions_check, encoding="utf-8")
print(out_opinions_check)

# ============================================================
# 任務 B：簽章前複查 (snapshots_recheck_20261127)
# ============================================================
print("\n=== 執行任務 B：待簽章區 33 條簽章前物理全量複查 ===")
recheck_dir = HERE / "snapshots_recheck_20261127"
recheck_dir.mkdir(parents=True, exist_ok=True)

pending_entries = bkg.parse_entries_from_markdown(pending_path.read_text(encoding="utf-8"))
print(f"待簽章區條目總數: {len(pending_entries)}")

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

recheck_table = []
recheck_table.append("==============================================================================================================")
recheck_table.append(f"{'編號':<4} | {'標題':<45} | {'HTTP':<6} | {'摘句仍在':<8} | {'截止日':<15} | {'舊快照檔名':<15}")
recheck_table.append("--------------------------------------------------------------------------------------------------------------")

count_still_there = 0
count_changed = 0
count_failed = 0

for idx, item in enumerate(pending_entries, 1):
    title = item["title"]
    url = item["url"]
    quote = item["quote"]
    old_snap_p = bkg.get_snapshot_path(url)
    old_snap_name = old_snap_p.name if old_snap_p.exists() else "none"

    # 新抓網頁
    http_status = "0"
    new_html = ""
    cutoff_date = "無標示"
    still_there = "未能複查"

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=12) as resp:
            http_status = str(resp.status)
            content_bytes = resp.read()
            # 存成新快照檔案
            new_snap_file = recheck_dir / f"recheck_{idx:03d}_{old_snap_name}"
            new_snap_file.write_bytes(content_bytes)
            new_html = content_bytes.decode('utf-8', errors='ignore')

        # 找法規整編截止日
        m_cutoff = re.search(r"法規整編資料截止日[：:]\s*(民國\s*\d+\s*年\s*\d+\s*月\s*\d+\s*日)", new_html)
        if m_cutoff:
            cutoff_date = re.sub(r"\s+", "", m_cutoff.group(1))

        # 檢查摘句是否在 new_html
        if quote_in_page(quote, new_html):
            still_there = "是 (仍在)"
            count_still_there += 1
        else:
            still_there = "否 (條文已變動)"
            count_changed += 1

    except Exception as e:
        http_status = f"ERR"
        still_there = "未能複查"
        count_failed += 1

    short_title = title if len(title) <= 42 else title[:40] + "..."
    row_str = f"{idx:<4} | {short_title:<45} | {http_status:<6} | {still_there:<8} | {cutoff_date:<15} | {old_snap_name:<15}"
    recheck_table.append(row_str)
    print(f"[{idx:02d}/{len(pending_entries):02d}] {short_title} -> {still_there} (截止日: {cutoff_date})")

recheck_table.append("==============================================================================================================")
recheck_table.append("【簽章前複查統計結果】（由程式計算）")
recheck_table.append(f"待簽章區總條目數: {len(pending_entries)} 條")
recheck_table.append(f"摘句仍在新頁面上: {count_still_there} 條")
recheck_table.append(f"條文已變動: {count_changed} 條")
recheck_table.append(f"未能複查: {count_failed} 條")
recheck_table.append("==============================================================================================================")

out_recheck_str = "\n".join(recheck_table)
(HERE / "out_recheck_table.txt").write_text(out_recheck_str, encoding="utf-8")
print("\n✅ 簽章前物理複查表已完成並輸出至 out_recheck_table.txt！")
