# -*- coding: utf-8 -*-
import re
from pathlib import Path

opinions_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\04_看法帳本.md")
content = opinions_path.read_text(encoding="utf-8")

# 將所有「待簽章區」替換為「事實庫」（因為已經完成簽章入庫）
content = content.replace("待簽章區「", "事實庫「")
content = content.replace("待簽章區第", "事實庫第")

# 更新 看法 008 的結果
old_008_res = "- **【結果】**：持續追蹤中。"
new_008_res = "- **【結果】**：依創辦人品碩 2026-11-27 裁決，階段一嚴格限制專員僅施作免拆管之表面耗材更換；階段二推進與在地合規特許水電業者簽約合作出工，徹底阻斷無照營業風險。"

# 更新 看法 009 的結果
new_009_res = "- **【結果】**：依創辦人品碩 2026-11-27 裁決，確立採【選項 B：混合架構】——核心督導採正職僱傭制確保服務品質底線，外圍跑腿專員採純承攬制（落實自主接單與免強制出勤打卡）。"

parts = re.split(r'\n(?=### 看法 \d+)', content)
new_parts = []
for p in parts:
    if "### 看法 008：" in p:
        p = p.replace("- **【結果】**：持續追蹤中。", new_008_res)
    elif "### 看法 009：" in p:
        p = p.replace("- **【結果】**：持續追蹤中。", new_009_res)
    new_parts.append(p)

content = "\n".join(new_parts)
opinions_path.write_text(content, encoding="utf-8")
print("✅ 看法帳本已更新【根據】出處為事實庫，並注入品碩 2026-11-27 正式裁決結果！")

# 驗證五欄位
entries = re.split(r'\n(?=### 看法 \d+)', content)
print("\n=== 看法帳本五欄位核驗 ===")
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
    print(f"{title}: {'PASS' if ok else 'FAIL'}")

print("總體核驗:", "ALL_PASS" if all_pass else "FAIL")
