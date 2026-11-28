# -*- coding: utf-8 -*-
"""
scripts/classify_pending_lines.py
======================================================================
依品碩法旨將待核准行嚴格分類為 A 類、B 類、C 類
======================================================================
【A 類：可刪，品碩核准】
- 舊 frontmatter 自訂欄位
- 重複的「第 2–5 章依母版執行」宣告、「嚴禁修改／鎖定」橫幅、「基石繼承」「母版繼承標記」「版本定位」宣告句
- v5.2 母版通用的流程圖骨架、方程式和通用表頭

【B 類：不可刪，保留在特化版第 6 章之前的「閣員身分」小節】
- 特化角色、法定責任領地、核心使命、核心信念／哲學／座右銘、人設、零信任原則、具體規則句子
- 雪的「事實庫入庫須經創辦人簽章（bionic_knowledge_gate.py sign）」
- 算盤的「114 天極限無債生存水庫」

【C 類：不可刪，搬到第 6 章之後新增一節「本閣員在母版流程中的專屬檢查點」，原文照搬】
- 舊第 2–5 章裡屬於該閣員的具體內容（PRM 步驟、判別者問題、衝突調和範例、Π_global 對應等）
"""

import json
from pathlib import Path

data = json.loads(Path("scripts/bionic_audit_report.json").read_text(encoding="utf-8"))
pending = data["pending"]

for minister, items in pending.items():
    print(f"\n======================================================================")
    print(f"👤 閣員：{minister} (總待審條目: {len(items)})")
    print(f"======================================================================")
    for it in items:
        line_num = it["line_num"]
        ch = it["chapter"]
        text = it["text"]
        print(f"  [L{line_num:03d}] ({ch}) {text}")
