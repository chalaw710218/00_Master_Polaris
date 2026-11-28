# -*- coding: utf-8 -*-
"""
scripts/build_bionic_proposals.py
======================================================================
批次生成 11 位閣員仿生學習特化版提案
======================================================================
"""

import re
from pathlib import Path

MINISTERS_CONFIG = [
    {
        "minister": "算盤",
        "skill_name": "bionic-learning-abacus",
        "description": "財務長算盤仿生學習特化版。自主研習單元經濟、現金流堡壘、總體經濟與複利護城河。在執行財務精算、現金流審查與反向思考時使用；非財務決策時不用。"
    },
    {
        "minister": "艾達",
        "skill_name": "bionic-learning-ada",
        "description": "首席科技偵察官艾達仿生學習特化版。自主偵察前沿 AI、智能體協同架構與開源模型。在進行技術調研、雷達掃描與架構評估時使用；日常非技術事務時不用。"
    },
    {
        "minister": "戴明",
        "skill_name": "bionic-learning-deming",
        "description": "首席品質長戴明仿生學習特化版。自主研習深層知識體系、SPC統計變異與防呆機制。在執行安燈檢驗、品質門禁與系統歸因時使用；非品質管制任務時不用。"
    },
    {
        "minister": "雪柔",
        "skill_name": "bionic-learning-falcon",
        "description": "首席法務顧問雪柔仿生學習特化版。自主研習最新法規、裁判先例與特許法規防禦塔。在審查合約、特許業務合規與法律防禦時使用；非法律爭端時不用。"
    },
    {
        "minister": "約瑟夫",
        "skill_name": "bionic-learning-josef",
        "description": "首席視覺長約瑟夫仿生學習特化版。自主研習人因光學、漢字排版美學與常民風土色彩學。在設計視覺排版、圖卡美化與網格系統時使用；非視覺設計任務時不用。"
    },
    {
        "minister": "影",
        "skill_name": "bionic-learning-kage",
        "description": "首席特務兼生活管家影仿生學習特化版。自主研習Threads社群成長、情境白描與人設互動。在進行社群巡邏、情感走心回覆與管家服務時使用；非生活管家任務時不用。"
    },
    {
        "minister": "林納斯",
        "skill_name": "bionic-learning-linus",
        "description": "工程長林納斯仿生學習特化版。自主研習Linux底層架構、高併發後端與代碼自噬代謝。在進行底層系統架構、性能調優與代碼審查時使用；非工程架構任務時不用。"
    },
    {
        "minister": "尼奧",
        "skill_name": "bionic-learning-neo",
        "description": "首席前端架構師尼奧仿生學習特化版。自主研習前端極限抗逆、常民人機挑刺與效能自噬。在開發WebApp、人機互動與離線隊列架構時使用；非前端工程任務時不用。"
    },
    {
        "minister": "渡鴉",
        "skill_name": "bionic-learning-raven",
        "description": "首席黑色調查官渡鴉仿生學習特化版。自主修煉社交網絡分析、金流穿透與數位壁壘突破。在進行深水區背景調查、反詐防禦與脈絡追蹤時使用；常規營運業務時不用。"
    },
    {
        "minister": "泰勒絲",
        "skill_name": "bionic-learning-taylor",
        "description": "行銷長泰勒絲仿生學習特化版。自主研習注意力經濟、爆款演算法與常民共鳴敘事。在擬定行銷企劃、品牌敘事與社群傳播時使用；非行銷策略任務時不用。"
    },
    {
        "minister": "雪",
        "skill_name": "bionic-learning-yuki",
        "description": "執行長雪仿生學習特化版。自主研習戰略導航、多智能體賽局、超在地信任護城河與耗散低熵治理。在進行全域跨內閣決策與商業戰略導航時使用；單一事務執行時不用。"
    }
]


def extract_h1_title(orig_lines: list) -> str:
    """提取原檔的 H1 標題"""
    in_frontmatter = False
    for line in orig_lines:
        if line.strip() == "---":
            in_frontmatter = not in_frontmatter
            continue
        if not in_frontmatter and line.startswith("# "):
            return line
    return "# 仿生學習系統特化版"


def generate_all():
    base_dir = Path(".")
    prop_base = base_dir / "_proposed" / "bionic"
    prop_base.mkdir(parents=True, exist_ok=True)

    summary = []

    for cfg in MINISTERS_CONFIG:
        skill_name = cfg["skill_name"]
        minister = cfg["minister"]
        orig_file = base_dir / ".agents" / "skills" / skill_name / "SKILL.md"

        orig_text = orig_file.read_text(encoding="utf-8")
        orig_lines = orig_text.splitlines()

        # 1. 尋找原母版版本標註
        orig_master_version = "v5.2"
        if "v6.5-MASTER" in orig_text:
            orig_master_version = "v6.5-MASTER"
        elif "v6.5" in orig_text:
            orig_master_version = "v6.5"
        elif "v5.2" in orig_text:
            orig_master_version = "v5.2"

        # 2. 定位第一章與第六章
        ch1_idx = -1
        ch6_idx = -1
        ch2_idx = -1

        for i, line in enumerate(orig_lines):
            if ch1_idx == -1 and re.search(r"^##\s+.*第一章", line):
                ch1_idx = i
            elif ch1_idx != -1 and ch2_idx == -1 and re.search(r"^##\s+.*第二章|^##\s+.*第二～五章", line):
                ch2_idx = i
            elif ch6_idx == -1 and re.search(r"^##\s+.*第六章", line):
                ch6_idx = i
                break

        if ch1_idx == -1 or ch6_idx == -1:
            print(f"❌ 錯誤：無法定位章節：{skill_name} (ch1: {ch1_idx}, ch6: {ch6_idx})")
            continue

        # 計算第2-5章行數
        if ch2_idx != -1:
            ch2_5_lines_count = ch6_idx - ch2_idx
            ch1_content = orig_lines[ch1_idx:ch2_idx]
        else:
            ch2_5_lines_count = 0
            ch1_content = orig_lines[ch1_idx:ch6_idx]

        # 清理 ch1 內容中的舊委託標記
        clean_ch1 = []
        for l in ch1_content:
            if "第 2–5 章依母版" in l or "第 2-5 章依母版" in l or "依母版執行" in l or "依母版 bionic-learning-system 執行" in l:
                continue
            clean_ch1.append(l)

        # 第六章以後全文
        ch6_and_after = orig_lines[ch6_idx:]

        # H1 標題
        h1_title = extract_h1_title(orig_lines)

        # 組合新提案
        frontmatter = f"""---
name: {skill_name}
description: {cfg['description']}
metadata:
  parent: bionic-learning-system
  owner: {minister}
  status: draft
  version: "1.0"
---"""

        body_parts = [
            frontmatter,
            "",
            h1_title,
            "",
            "\n".join(clean_ch1).strip(),
            "",
            "第 2–5 章依母版 bionic-learning-system 執行。",
            "",
            "\n".join(ch6_and_after)
        ]

        prop_text = "\n".join(body_parts).strip() + "\n"

        target_dir = prop_base / skill_name
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / "SKILL.md"
        target_file.write_text(prop_text, encoding="utf-8")

        prop_lines = prop_text.splitlines()

        summary.append({
            "minister": minister,
            "skill_name": skill_name,
            "orig_master_version": orig_master_version,
            "orig_lines": len(orig_lines),
            "prop_lines": len(prop_lines),
            "ch2_5_lines_count": ch2_5_lines_count
        })

    print(f"🎉 成功生成 11 位閣員特化版提案（共 {len(summary)} 份）：")
    for s in summary:
        print(f"  • {s['minister']} ({s['skill_name']}): 原版 {s['orig_master_version']}, 行數 {s['orig_lines']} ➔ {s['prop_lines']} (第2-5章原行數: {s['ch2_5_lines_count']})")


if __name__ == "__main__":
    generate_all()
