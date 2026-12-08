#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/skill_usage_ledger.py
======================================================================
極星技能使用帳本自動統計程式 (Polaris Skill Usage Ledger v1.0)
======================================================================
依據創辦人（品碩）親定準則：
1. 讀取 Antigravity 全量對話紀錄 (transcript.jsonl)，只讀不改。
2. 以「對話 (Conversation)」為單位計數：同一段對話內多次調用同一技能只計 1 次。
3. 僅計算模型以 read_file 載入 SKILL.md 之執行紀錄（edit_file 不計入）。
4. 排除技能整頓重構期 (2026-11-24 至 2026-11-28)：該區間紀錄另列一欄，不計入正式使用次數。
5. 自動產出繁體中文報表 SKILL_USAGE.md，含分類統計與淘汰規則警示。
"""

import os
import sys
import json
import re
from pathlib import Path
from collections import defaultdict

# 定義路徑
root = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris")
brain_dir = Path(r"C:\Users\lenovo\.gemini\antigravity\brain")
sys.path.insert(0, str(root / "scripts"))
import skill_scanner

# 技能整頓期常數
MAINT_START = "2026-11-24"
MAINT_END = "2026-11-28"

def classify_skill(name: str) -> str:
    """判斷技能屬於學習類或業務類"""
    lower = name.lower()
    if (
        lower.startswith("bionic-")
        or "learner" in lower
        or "learning" in lower
        or "evolver" in lower
        or "reflector" in lower
    ):
        return "學習類"
    return "業務類"

def main():
    print("=" * 70)
    print("📊 極星技能使用帳本統計程式 (Skill Usage Ledger v1.0)")
    print("=" * 70)

    # 1. 掃描工作區現役技能
    skill_files, _, _, _ = skill_scanner.find_all_workspace_files(root)
    active_skills = {}
    alias_to_skill = {}
    for p in skill_files:
        if p.name == "SKILL.md":
            sc = skill_scanner.scan_skill_file(p, root)
            sname = sc.get("name")
            if sname:
                meta = sc.get("metadata") or {}
                owner = meta.get("owner") or sc.get("owner") or "全域"
                cat = classify_skill(sname)
                is_atom = sname.startswith("atom-")
                active_skills[sname] = {
                    "path": p,
                    "owner": owner,
                    "category": cat,
                    "is_atom": is_atom,
                }
                alias_to_skill[sname] = sname
                alias_to_skill[p.parent.name] = sname

    total_active = len(active_skills)
    print(f"✅ 成功載入現役技能總數：{total_active} 份")

    # 2. 搜尋所有 transcript.jsonl
    if not brain_dir.exists():
        print(f"❌ 找不到 brain 目錄：{brain_dir}")
        sys.exit(1)

    conv_dirs = [
        d for d in brain_dir.iterdir()
        if d.is_dir() and (d / ".system_generated" / "logs" / "transcript.jsonl").exists()
    ]
    print(f"✅ 找到對話紀錄總數：{len(conv_dirs)} 段 (含主對話與 Subagent)")

    # 3. 解析對話日誌
    formal_convs = defaultdict(set)       # skill -> set(conv_id)
    maint_convs = defaultdict(set)        # skill -> set(conv_id)
    last_formal_date = {}                 # skill -> YYYY-MM-DD
    last_overall_date = {}                # skill -> YYYY-MM-DD

    monthly_formal_total = defaultdict(int)  # YYYY-MM -> total active formal convs
    monthly_formal_used = defaultdict(int)   # YYYY-MM -> convs using >=1 formal skill
    all_formal_convs = set()                 # 全域不重複非整頓期對話數
    all_used_convs = set()                   # 全域不重複曾使用技能對話數
    maint_conv_count = 0                     # 純整頓期對話總數

    path_pattern = re.compile(r"skills[\\/](?:(?:atoms|packs)[\\/])?([^\\/]+)[\\/]SKILL\.md", re.IGNORECASE)

    for d in conv_dirs:
        conv_id = d.name
        t_file = d / ".system_generated" / "logs" / "transcript.jsonl"
        conv_date = None
        conv_active_months = set()
        conv_used_months = set()
        conv_seen_maint = False

        try:
            with open(t_file, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line_date = None
                    if "created_at" in line:
                        m_time = re.search(r'"created_at"\s*:\s*"([^"]+)"', line)
                        if m_time:
                            line_date = m_time.group(1)[:10]
                            if not conv_date:
                                conv_date = line_date
                            if MAINT_START <= line_date <= MAINT_END:
                                conv_seen_maint = True
                            else:
                                conv_active_months.add(line_date[:7])

                    if "read_file" in line and "SKILL.md" in line:
                        try:
                            data = json.loads(line)
                            created_at = data.get("created_at", "")
                            date_str = created_at[:10] if created_at else (line_date or conv_date or "")

                            tool_calls = data.get("tool_calls", [])
                            for tc in tool_calls:
                                if tc.get("name") == "read_file":
                                    args = tc.get("args") or {}
                                    if isinstance(args, str):
                                        try:
                                            args = json.loads(args)
                                        except:
                                            pass
                                    if isinstance(args, dict):
                                        path_val = args.get("Path") or args.get("path") or ""
                                        if "SKILL.md" in path_val:
                                            norm_path = path_val.replace("\\\\", "/").replace("\\", "/").strip('"\'')
                                            m = path_pattern.search(norm_path)
                                            if m:
                                                raw_matched = m.group(1)
                                                matched_name = alias_to_skill.get(raw_matched)
                                                if matched_name and matched_name in active_skills:
                                                    is_maint = (MAINT_START <= date_str <= MAINT_END)
                                                    if is_maint:
                                                        maint_convs[matched_name].add(conv_id)
                                                    else:
                                                        formal_convs[matched_name].add(conv_id)
                                                        if date_str:
                                                            m_used = date_str[:7]
                                                            conv_used_months.add(m_used)
                                                            conv_active_months.add(m_used)
                                                        if (
                                                            matched_name not in last_formal_date
                                                            or date_str > last_formal_date[matched_name]
                                                        ):
                                                            last_formal_date[matched_name] = date_str

                                                    if (
                                                        matched_name not in last_overall_date
                                                        or date_str > last_overall_date[matched_name]
                                                    ):
                                                        last_overall_date[matched_name] = date_str
                        except:
                            pass
        except Exception:
            pass

        if conv_active_months:
            all_formal_convs.add(conv_id)
            for m_key in conv_active_months:
                monthly_formal_total[m_key] += 1
            for m_key in conv_used_months:
                monthly_formal_used[m_key] += 1
                all_used_convs.add(conv_id)
        elif conv_seen_maint:
            maint_conv_count += 1

    # 4. 統計分析
    used_skills = [s for s in active_skills if len(formal_convs[s]) > 0]
    unused_skills = [s for s in active_skills if len(formal_convs[s]) == 0]

    # 學習類 vs 業務類 使用次數與技能數
    learning_formal_count = sum(len(formal_convs[s]) for s in active_skills if active_skills[s]["category"] == "學習類")
    business_formal_count = sum(len(formal_convs[s]) for s in active_skills if active_skills[s]["category"] == "業務類")
    total_formal_usage = learning_formal_count + business_formal_count

    learning_skills_total = sum(1 for s in active_skills if active_skills[s]["category"] == "學習類")
    business_skills_total = sum(1 for s in active_skills if active_skills[s]["category"] == "業務類")

    learning_pct = (learning_formal_count / total_formal_usage * 100) if total_formal_usage else 0.0
    business_pct = (business_formal_count / total_formal_usage * 100) if total_formal_usage else 0.0

    tot_formal_convs = len(all_formal_convs)
    tot_used_convs = len(all_used_convs)
    tot_rate = (tot_used_convs / tot_formal_convs * 100) if tot_formal_convs else 0.0

    print("-" * 70)
    print("📈【正式使用統計（對話數去重）】")
    print(f"  • 現役技能總數：{total_active} 份")
    print(f"  • 正式曾使用技能數：{len(used_skills)} 份 ({len(used_skills)/total_active*100:.1f}%)")
    print(f"  • 從未正式使用技能數：{len(unused_skills)} 份 ({len(unused_skills)/total_active*100:.1f}%)")
    print(f"  • 學習類技能總調用：{learning_formal_count} 次 (佔 {learning_pct:.1f}%) ｜ 技能數: {learning_skills_total} 份")
    print(f"  • 業務類技能總調用：{business_formal_count} 次 (佔 {business_pct:.1f}%) ｜ 技能數: {business_skills_total} 份")
    print("-" * 70)
    print("📅【各月份技能調用率（有使用至少一個技能對話數／總對話數）】")
    print(f"  • 整頓期排除對話數：{maint_conv_count} 段 (2026-11-24 ~ 2026-11-28)")
    for m in sorted(monthly_formal_total.keys()):
        u = monthly_formal_used[m]
        t = monthly_formal_total[m]
        pct = (u / t * 100) if t else 0.0
        print(f"  • {m}：{u:2d} / {t:2d} 對話 ({pct:5.1f}%)")
    print(f"  • 總計 (正式)：{tot_used_convs:2d} / {tot_formal_convs:2d} 對話 ({tot_rate:5.1f}%)")
    print("-" * 70)

    # 5. 排序技能
    # 曾使用的依 formal_count 降冪，同次數依 last_formal_date 降冪，再依名稱
    used_sorted = sorted(
        used_skills,
        key=lambda s: (len(formal_convs[s]), last_formal_date.get(s, ""), s),
        reverse=True
    )
    # 從未使用的依整頓期次數、負責人、名稱排序
    unused_sorted = sorted(
        unused_skills,
        key=lambda s: (len(maint_convs[s]), active_skills[s]["owner"], s),
        reverse=True
    )

    print("\n🏆【正式使用次數前 20 名技能】")
    for i, s in enumerate(used_sorted[:20], 1):
        fcnt = len(formal_convs[s])
        mcnt = len(maint_convs[s])
        ldate = last_formal_date.get(s, "無")
        owner = active_skills[s]["owner"]
        cat = active_skills[s]["category"]
        print(f"  {i:2d}. {s:<35} ｜ 正式: {fcnt:2d} 對話 ｜ 整頓期: {mcnt:2d} ｜ 最後: {ldate} ｜ 閣員: {owner:<6} ｜ {cat}")

    # 6. 生成 SKILL_USAGE.md
    out_file = root / "SKILL_USAGE.md"
    lines = []
    lines.append("# 📊 極星技能使用帳本 (Polaris Skill Usage Ledger)")
    lines.append("")
    lines.append("> 💡 **帳本定位**：依據 Antigravity 全量對話日誌 (`transcript.jsonl`)，以「對話 (Conversation)」為單位，客觀遙測各技能之真實被調用頻率、最後活躍日期與負責首長。")
    lines.append("> ")
    lines.append("> 🛡️ **計數與淘汰憲則 (Founder Pinshuo Protocol)**：")
    lines.append("> 1. **對話去重原則**：同一段對話內多次調用同技能僅計為 1 次對話數，防止單次對話重複讀取造成數據膨脹。")
    lines.append("> 2. **純調用認列**：僅統計以 `read_file` 載入 `SKILL.md` 之執行行為（自主進化之 `edit_file` 不計入）。")
    lines.append("> 3. **整頓期隔離**：2026-11-24 至 2026-11-28 為全宇宙技能整頓重構期，此期間之調用另列一欄，不計入正式使用次數。")
    lines.append("> 4. **淘汰規則（先寫入備查，暫不執行）**：")
    lines.append(">    - 超過 60 天沒被使用的技能，每月列成清單呈報創辦人（品碩）決定是否封存。")
    lines.append(">    - 2026-11-28 剛貼標之 109 個原子技能（atom-*）享有保護寬限期，於 **2027-02-01 前不列入淘汰清單**。")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 📈 全局數據總覽")
    lines.append("")
    lines.append(f"- **現役技能總數**：{total_active} 份")
    lines.append(f"- **正式曾使用技能**：{len(used_skills)} 份 ({len(used_skills)/total_active*100:.1f}%)")
    lines.append(f"- **從未正式使用技能**：{len(unused_skills)} 份 ({len(unused_skills)/total_active*100:.1f}%)")
    lines.append(f"- **對話日誌母體**：{len(conv_dirs)} 段對話紀錄（純整頓期排除 {maint_conv_count} 段，正式對話 {tot_formal_convs} 段）")
    lines.append("")
    lines.append("### 📅 各月份技能調用率（依讀取／活躍當天月份歸帳；總計採全域對話去重）")
    lines.append(f"> 排除整頓期 (2026-11-24 至 2026-11-28)，依讀取當天月份統計；跨月對話於各活躍月分別計席，總計行採全域不重複對話數：")
    lines.append("")
    lines.append("| 年月份 | 有使用技能對話數 | 總對話數 | 調用覆蓋率 |")
    lines.append("| :---: | :---: | :---: | :---: |")
    for m in sorted(monthly_formal_total.keys()):
        u = monthly_formal_used[m]
        t = monthly_formal_total[m]
        pct = (u / t * 100) if t else 0.0
        lines.append(f"| **{m}** | {u} | {t} | {pct:.1f}% |")
    lines.append(f"| **總計 (正式)** | **{tot_used_convs}** | **{tot_formal_convs}** | **{tot_rate:.1f}%** |")
    lines.append("")
    lines.append("### 🏷️ 技能類別調用比例（正式使用對話數）")
    lines.append("")
    lines.append(f"| 類別 | 正式使用對話數 | 調用次數佔比 | 現役技能數 | 技能數佔比 |")
    lines.append(f"| :--- | :---: | :---: | :---: | :---: |")
    lines.append(f"| **學習類技能** (bionic-* / atom-*-learner) | **{learning_formal_count} 次** | **{learning_pct:.1f}%** | {learning_skills_total} 份 | {learning_skills_total/total_active*100:.1f}% |")
    lines.append(f"| **業務類技能** (行銷 / 發布 / 定價 / 營運 / 逆向) | **{business_formal_count} 次** | **{business_pct:.1f}%** | {business_skills_total} 份 | {business_skills_total/total_active*100:.1f}% |")
    lines.append(f"| **合計** | **{total_formal_usage} 次** | **100.0%** | {total_active} 份 | 100.0% |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 🏆 正式使用技能排行榜（已排序）")
    lines.append("")
    lines.append("| 排名 | 技能名稱 | 正式使用次數（對話數） | 整頓期次數 (11/24-11/28) | 最後正式使用日期 | 負責閣員 | 類別 |")
    lines.append("| :---: | :--- | :---: | :---: | :---: | :---: | :---: |")
    for i, s in enumerate(used_sorted, 1):
        fcnt = len(formal_convs[s])
        mcnt = len(maint_convs[s])
        ldate = last_formal_date.get(s, "無")
        owner = active_skills[s]["owner"]
        cat = active_skills[s]["category"]
        lines.append(f"| {i} | `{s}` | **{fcnt}** | {mcnt} | {ldate} | {owner} | {cat} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 🧊 從未正式使用之技能清單（待觀察／寬限期中）")
    lines.append("")
    lines.append("| 序號 | 技能名稱 | 整頓期次數 | 最後接觸日期 | 負責閣員 | 類別 | 狀態 / 淘汰寬限期說明 |")
    lines.append("| :---: | :--- | :---: | :---: | :---: | :---: | :--- |")
    for i, s in enumerate(unused_sorted, 1):
        mcnt = len(maint_convs[s])
        lodate = last_overall_date.get(s, "無紀錄")
        owner = active_skills[s]["owner"]
        cat = active_skills[s]["category"]
        is_atom = active_skills[s]["is_atom"]
        status_note = "🛡️ 貼標寬限期中 (2027-02-01 前免審)" if is_atom else "⚠️ 待月度審定候選"
        lines.append(f"| {i} | `{s}` | {mcnt} | {lodate} | {owner} | {cat} | {status_note} |")

    lines.append("")
    lines.append("---")
    lines.append("*本帳本由 `scripts/skill_usage_ledger.py` 自動生成。每日收工 (daily-closing-sop) 時自動更新。*")

    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n🎉 成功寫入使用帳本檔案：{out_file}")

if __name__ == "__main__":
    main()
