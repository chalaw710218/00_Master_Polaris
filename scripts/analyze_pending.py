# -*- coding: utf-8 -*-
import json

data = json.loads(open('scripts/bionic_audit_report.json', encoding='utf-8').read())
pending = data['pending']

print("=== 審查待核准條目的性質分析 ===")
for minister, items in pending.items():
    print(f"\n👤 {minister}: 共 {len(items)} 條待核准")
    categories = {}
    for it in items:
        text = it['text']
        ch = it['chapter']
        if "lock_status" in text or "version:" in text or "role_key" in text or "is_daughter_variant" in text or "can_evolve" in text or "description:" in text or "base_master" in text or "delegated_chapters" in text:
            cat = "舊版 Frontmatter 欄位"
        elif "第二章" in ch or "第三章" in ch or "第四章" in ch or "第五章" in ch or "依母版執行" in ch:
            cat = "第 2-5 章舊版母版內容（Mermaid圖表、PRM、SPIN、十輪審計、突觸方程表格）"
        elif "母版繼承" in text or "母版防護" in text or "版本座標" in text or "核心座右銘" in text or "第 2–5 章" in text or "特化演化界限" in text or "版本定位" in text or "特化角色" in text or "法定責任領地" in text or "核心使命" in text or "基石繼承" in text:
            cat = "H1 引言說明塊（元數據引言，已由 Frontmatter 取代）"
        else:
            cat = f"其他 ({ch})"
        categories[cat] = categories.get(cat, 0) + 1
    for c, cnt in categories.items():
        print(f"  • {c}: {cnt} 條")
