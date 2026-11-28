# -*- coding: utf-8 -*-
import json

data = json.loads(open('scripts/bionic_audit_report.json', encoding='utf-8').read())
print('| 閣員 | 原母版版本 | 行數 前➔後 | 保留／已在母版／待核准 行數 | scanner 錯誤數 |')
print('|---|---|---|---|---|')
for r in data['summary']:
    counts = f"{r['retained']} / {r['in_master']} / {r['pending']}"
    lines_str = f"{r['orig_lines']} ➔ {r['prop_lines']}"
    print(f"| {r['minister']} | {r['orig_version']} | {lines_str} | {counts} | {r['scanner_errors']} |")
