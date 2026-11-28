# -*- coding: utf-8 -*-
import json
from pathlib import Path

data = json.loads(Path("scripts/bionic_audit_report.json").read_text(encoding="utf-8"))
pending = data["pending"]

# 收集所有 A 類行（去除空白與重複）
unique_a_lines = set()

for minister, items in pending.items():
    for it in items:
        text = it["text"].strip()
        if text:
            unique_a_lines.add(text)

sorted_a_lines = sorted(list(unique_a_lines))

print(f"總共收集到 {len(sorted_a_lines)} 條不重複之 A 類行")

# 讀取現有 allowlist
allowlist_path = Path("scripts/rule_diff_allowlist.txt")
existing_allowlist = allowlist_path.read_text(encoding="utf-8") if allowlist_path.exists() else ""

new_entries = []
new_entries.append("\n\n# ======================================================================")
new_entries.append("# 仿生學習特化版升級：A 類行（品碩核准刪除：A 類）")
new_entries.append("# 包含舊版 frontmatter、通用宣告句與 v5.2 母版通用流程骨架")
new_entries.append("# ======================================================================")

for line in sorted_a_lines:
    if line not in existing_allowlist:
        new_entries.append(f"{line}  # 品碩核准刪除：A 類")

print(f"新增進 allowlist 的條目數: {len(new_entries) - 4}")

# 寫入更新 allowlist
updated_allowlist = existing_allowlist + "\n" + "\n".join(new_entries) + "\n"
allowlist_path.write_text(updated_allowlist, encoding="utf-8")
print("✅ scripts/rule_diff_allowlist.txt 已成功更新！")
