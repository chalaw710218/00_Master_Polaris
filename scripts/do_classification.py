# -*- coding: utf-8 -*-
"""
scripts/do_classification.py
======================================================================
精確分類 11 位閣員檔案中未在提案保留且未在母版現身的每一行：
A 類 (可刪，品碩核准)
B 類 (保留在第 6 章前的「閣員身分」小節)
C 類 (搬到第 6 章之後新增「本閣員在母版流程中的專屬檢查點」)
======================================================================
"""

import re
from pathlib import Path

ministers_data = [
    ("算盤", "bionic-learning-abacus"),
    ("艾達", "bionic-learning-ada"),
    ("戴明", "bionic-learning-deming"),
    ("雪柔", "bionic-learning-falcon"),
    ("約瑟夫", "bionic-learning-josef"),
    ("影", "bionic-learning-kage"),
    ("林納斯", "bionic-learning-linus"),
    ("尼奧", "bionic-learning-neo"),
    ("渡鴉", "bionic-learning-raven"),
    ("泰勒絲", "bionic-learning-taylor"),
    ("雪", "bionic-learning-yuki"),
]

# 讀取原本審核的 pending items
import json
audit_report = json.loads(Path("scripts/bionic_audit_report.json").read_text(encoding="utf-8"))
pending_by_min = audit_report["pending"]

classification_result = {}

for minister, skill_name in ministers_data:
    items = pending_by_min.get(minister, [])
    classified = {"A": [], "B": [], "C": []}

    for it in items:
        text = it["text"]
        ch = it["chapter"]
        line_num = it["line_num"]

        # -------------------------------------------------------------
        # 1. 判定 B 類：閣員身分、使命、信念、座右銘、專屬規則、零信任等
        # -------------------------------------------------------------
        is_b = False
        # 特化角色、法定責任領地、核心使命、核心信念／哲學／座右銘、人設、零信任
        if any(k in text for k in [
            "特化角色", "法定責任領地", "核心使命", "核心座右銘", "核心信念",
            "核心哲學", "雙主角人設", "雙主角增粉", "零信任原則", "雙生治理",
            "bionic_knowledge_gate.py sign", "事實庫入庫須經創辦人簽章",
            "114 天極限無債生存水庫", "114天極限無債生存水庫", "Talk is cheap",
            "Invert, always invert", "以法規為護城河", "全域組織自由能最小化",
            "深層知識體系 (SoPK)", "安燈天網", "流程防呆 (Poka-Yoke)"
        ]):
            is_b = True

        # -------------------------------------------------------------
        # 2. 判定 C 類：舊第 2-5 章屬於該閣員的具體業務檢查點、問題、調和範例
        # -------------------------------------------------------------
        is_c = False
        if not is_b:
            if "第二章" in ch or "第三章" in ch or "第四章" in ch or "第五章" in ch or "調和法器" in ch:
                # 算盤專屬檢查點
                if skill_name == "bionic-learning-abacus":
                    if any(k in text for k in [
                        "扣除冰衣損耗與運費計算", "毛利定價與話術策略推演", "扣除摩擦與冰衣後真實毛利驗算",
                        "真實帳本流水 / POS 實際出單", "商道道德 0 違規", "這是不是把水當肉賣",
                        "顧客解凍失水率抗議怎麼辦", "車手跑這趟真能賺到錢嗎", "產地小農現結現金流 vs 末端預售款浮存金",
                        "防禦砍單（算盤）與進攻議價", "代碼退出碼 0、毛利落差", "核心商業定價與業務決策規則之信任度",
                        "關鍵談判話術或核心決策", "數據讀取與成本拆解", "立即就地自癒修復",
                        "大膽假設、精算毛利、構思商業模式", "尋找最高邊際收益、設計抗風險定價、推演集單爆發點",
                        "苛刻挑刺、無情揭穿、行使一票否決", "動態修正、去除浮誇、回歸實重與客觀數字"
                    ]):
                        is_c = True

                # 尼奧專屬前端人機工程檢查點
                elif skill_name == "bionic-learning-neo":
                    if any(k in text for k in [
                        "解析用戶情境與痛點需求", "繪製極簡三步 User Flow 與狀態機",
                        "檢核 A11y 無障礙與拇指熱區", "TypeScript/Vite Build Exit Code 0",
                        "WCAG AAA 對比度 >= 7:1", "物理按鍵 >= 48px", "人機天平",
                        "隱形護盾 / 零極星外洩 / 零重複扣款", "品牌紅線防線", "邏輯驗證器"
                    ]):
                        is_c = True

                # 約瑟夫、渡鴉、泰勒絲：檢查是否有非母版通用骨架的專屬行
                elif skill_name in ["bionic-learning-josef", "bionic-learning-raven", "bionic-learning-taylor"]:
                    # 如果包含具體業務判定
                    if any(k in text for k in [
                        "扣除冰衣損耗與運費計算", "這是不是把水當肉賣", "顧客解凍失水率抗議怎麼辦",
                        "產地小農現結現金流 vs 末端預售款浮存金"
                    ]):
                        # 這是從算盤誤拷貝過來的算盤規則！在約瑟夫/渡鴉/泰勒絲中，這不屬於他們的專業
                        # 但如果品碩判定這段在他們檔案裡也要作為專屬流程，或者判定為 A 類？
                        pass

        # -------------------------------------------------------------
        # 3. 歸類
        # -------------------------------------------------------------
        if is_b:
            classified["B"].append(it)
        elif is_c:
            classified["C"].append(it)
        else:
            classified["A"].append(it)

    classification_result[minister] = classified

print("=== 分類統計 ===")
for minister, cl in classification_result.items():
    print(f"👤 {minister:<4} | A 類 (可刪): {len(cl['A']):>2} 行 | B 類 (身分保留): {len(cl['B']):>2} 行 | C 類 (母版專屬檢查點): {len(cl['C']):>2} 行")
