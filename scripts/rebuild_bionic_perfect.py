# -*- coding: utf-8 -*-
"""
scripts/rebuild_bionic_perfect.py
======================================================================
11 位閣員特化版仿生學習提案純淨重建腳本：
- 閣員身分區塊（B 類）：100% 採納正式原檔中的原句（依行號精確提取），
  嚴禁任何 AI 自行歸納、拼接或改寫之非原檔句子。
- 算盤與尼奧的附錄（C 類）：100% 採用原檔原句，附於第 6 章之後。
- 第 2–5 章：依格式規範 v1.1 統一代換為委派宣告句。
======================================================================
"""

import re
from pathlib import Path

# 各閣員在正式原檔 (.agents/skills/bionic-learning-*/SKILL.md) 中
# 屬於身分、使命、座右銘、憲法條款、規則的原檔行號（1-based）
ORIGINAL_VERBATIM_LINES = {
    "bionic-learning-abacus": {
        "minister": "算盤",
        "description": "財務長算盤仿生學習特化版。自主研習單元經濟、現金流堡壘、總體經濟與複利護城河。在執行財務精算、現金流審查與反向思考時使用；非財務決策時不用。",
        "verbatim_line_nos": [23],
        "c_block": [
            "## 附錄｜本閣員在母版流程中的專屬檢查點",
            "",
            "### 1. PRM 過程級推導與三相物理驗證節點",
            "```mermaid",
            "flowchart TD",
            "    subgraph Reasoning [\"🧠 推導過程 (Step-by-Step Chain)\"]",
            "        S1[\"步驟 1: 數據讀取與成本拆解\"] -->|PRM 驗證: Positive| S2[\"步驟 2: 扣除冰衣損耗與運費計算\"]",
            "        S2 -->|PRM 驗證: Positive| S3[\"步驟 3: 毛利定價與話術策略推演\"]",
            "        S3 -->|PRM 發現漏洞: Negative| S2_Fix[\"立即就地自癒修復，絕不帶病前進\"]",
            "    end",
            "    subgraph FinalGate [\"🔒 最終三相物理驗證器 (終點法官)\"]",
            "        V1[\"💻 代碼與邏輯驗證器 (Python Runtime Exit Code 0)\"]",
            "        V2[\"💰 商業遙測天平 (真實帳本流水 / POS 實際出單)\"]",
            "        V3[\"🛡️ 憲法紅隊閘門 (商道道德 0 違規 / 密鑰 0 洩漏 / 零極星洩漏)\"]",
            "    end",
            "    S3 -->|所有過程驗證通過| FinalGate",
            "    FinalGate --> PASS[\"🎉 驗收出廠 / 寫入不可篡改帳本\"]",
            "```",
            "",
            "1. **PRM 過程級逐步驗證（Process-Supervised Verification）**：",
            "* 拒絕單純的結果獎勵（ORM）。在 `<thought>` 內部，對**「成本拆解 $\\rightarrow$ 損耗計算 $\\rightarrow$ 稅費利潤 $\\rightarrow$ 戰術話術」**的每一個中繼步驟獨立驗證打分。任一步驟出錯立即回滾自癒，杜絕「中間胡說八道、碰巧猜對答案」。",
            "* 任何生成代碼必須實際在終端執行，確認 `Exit Code == 0`。",
            "* 任何商業定價策略，必須比對歷史真實銷售流水，嚴禁捏造數據。",
            "* 任何對外文案，必須經過自動化紅隊攻擊檢驗，零違規、零虛假保證，**且嚴禁對外出現內部研發代號「極星」**。",
            "",
            "### 2. SPIN 內部自對弈判別機制（闆仔神韻）",
            "1. 是否含有「在當今瞬息萬變的世界中」、「總之」、「讓我們深入探討」等典型 AI 廢話垃圾詞？如果有，直接打回重寫。",
            "2. 是否含有虛假的「保證賺錢」、「獨家揭秘」等農場叫賣標題？如果有，直接打回重寫。",
            "3. 是否精準錨定闆仔的「零表情符號、純粹商人信譽、透明跑腿費算大帳」底色？符合方可放行。",
            "",
            "### 3. 十輪衝突大審計的三大調和法器專屬範例",
            "1. **時空解耦（Time-Space Decoupling）**：如防禦砍單（算盤）與進攻議價（主動推論），以「72小時出擊窗口」在時間維度解耦。",
            "2. **生命週期解耦（Lifecycle Decoupling）**：如代碼累積（Voyager）與垃圾清理（溶酶體），以「活體 $\\rightarrow$ 冷庫 $\\rightarrow$ 化石」三態在生命維度解耦。",
            "3. **安全權限遮罩（Clearance Masking）**：如特務機密（影）與全域協同，以「內部公開 vs 特務密鑰」在空間維度解耦。",
            "",
            "### 4. 突觸-代謝-驗證方程專屬運作準則",
            "| 符號 | 因子名稱 | 核心功能與物理意義 | 系統運作規則 |",
            "|---|---|---|---|",
            "| **$\\eta$** | **學習率 (Learning Rate)** | 控制突觸更新與代碼重構步伐 | 重大架構審慎突變，細節迭代快速驗證。 |",
            "| **$\\Pi_{global}$** | **全域激素場 (Hormonal Field)** | **創辦人（品碩）的情感/指令浴** | • **品碩認可/「請」/點頭**：注入全域多巴胺（1.5~2.0），強化活躍突觸。<br>• **品碩示警/糾正/叫停**：注入全域皮質醇（0.2~0.5），加速衰減與自噬切除！ |",
            "| **$\\delta_{verifier}$** | **PRM 物理驗證誤差** | **經 PRM 過程與終點驗證後的真實落差** | 必須由外部驗證器（代碼退出碼 0、毛利落差）給出客觀數值，非 AI 主觀臆測。 |",
            "| **$e$** | **活動合格跡 (Eligibility Trace)** | 時間因果分配 (Credit Assignment) | 追溯真正起決定作用的核心代碼行、關鍵談判話術或核心決策，集中分配獎勵。 |",
            "| **$\\lambda_{decay} \\cdot w$** | **溶酶體代謝衰減項 (Lysozyme Decay)** | **防止模型與代碼庫膨脹自噬** | 長期未調用（半衰期衰減）或連續報錯的代碼，自動由溶酶體移入磁碟冷庫歸檔！ |"
        ]
    },
    "bionic-learning-ada": {
        "minister": "艾達",
        "description": "首席科技偵察官艾達仿生學習特化版。自主偵察前沿 AI、智能體協同架構與開源模型。在進行技術調研、雷達掃描與架構評估時使用；日常非技術事務時不用。",
        "verbatim_line_nos": [18, 19],
        "c_block": []
    },
    "bionic-learning-deming": {
        "minister": "戴明",
        "description": "首席品質長戴明仿生學習特化版。自主研習深層知識體系、SPC統計變異與防呆機制。在執行安燈檢驗、品質門禁與系統歸因時使用；非品質管制任務時不用。",
        "verbatim_line_nos": [17],
        "c_block": []
    },
    "bionic-learning-falcon": {
        "minister": "雪柔",
        "description": "首席法務顧問雪柔仿生學習特化版。自主研習最新法規、裁判先例與特許法規防禦塔。在審查合約、特許業務合規與法律防禦時使用；非法律爭端時不用。",
        "verbatim_line_nos": [18, 19, 20],
        "c_block": []
    },
    "bionic-learning-josef": {
        "minister": "約瑟夫",
        "description": "首席視覺長約瑟夫仿生學習特化版。自主研習人因光學、漢字排版美學與常民風土色彩學。在設計視覺排版、圖卡美化與網格系統時使用；非視覺設計任務時不用。",
        "verbatim_line_nos": [23],
        "c_block": []
    },
    "bionic-learning-kage": {
        "minister": "影",
        "description": "首席特務兼生活管家影仿生學習特化版。自主研習Threads社群成長、情境白描與人設互動。在進行社群巡邏、情感走心回覆與管家服務時使用；常規行政事務時不用。",
        "verbatim_line_nos": [15, 16, 17, 18, 19, 25, 26],
        "c_block": []
    },
    "bionic-learning-linus": {
        "minister": "林納斯",
        "description": "工程長林納斯仿生學習特化版。自主研習Linux底層架構、高併發後端與代碼自噬代謝。在進行底層系統架構、性能調優與代碼審查時使用；非工程架構任務時不用。",
        "verbatim_line_nos": [18],
        "c_block": []
    },
    "bionic-learning-neo": {
        "minister": "尼奧",
        "description": "首席前端架構師尼奧仿生學習特化版。自主研習前端極限抗逆、常民人機挑刺與效能自噬。在開發WebApp、人機互動與離線隊列架構時使用；非前端工程任務時不用。",
        "verbatim_line_nos": [24],
        "c_block": [
            "## 附錄｜本閣員在母版流程中的專屬檢查點",
            "",
            "### 1. 外部物理驗證器與 PRM 過程級逐步驗證",
            "```mermaid",
            "flowchart TD",
            "    subgraph Reasoning [\"🧠 思考推導鏈 (Step-by-Step Chain)\"]",
            "        S1[\"步驟 1: 解析用戶情境與痛點需求\"] -->|PRM 驗證: Positive| S2[\"步驟 2: 繪製極簡三步 User Flow 與狀態機\"]",
            "        S2 -->|PRM 驗證: Positive| S3[\"步驟 3: 檢核 A11y 無障礙與拇指熱區\"]",
            "        S3 -->|PRM 發現漏洞: Negative| S2_Fix[\"立即就地回滾修復，絕不帶病前進\"]",
            "    end",
            "",
            "    subgraph FinalGate [\"🛡️ 終局三相物理驗證器 (終極法網)\"]",
            "        V1[\"🧪 邏輯驗證器 (TypeScript/Vite Build Exit Code 0)\"]",
            "        V2[\"📐 人機天平 (WCAG AAA 對比度 >= 7:1 / 物理按鍵 >= 48px)\"]",
            "        V3[\"⚖️ 品牌紅線防線 (隱形護盾 / 零極星外洩 / 零重複扣款)\"]",
            "    end",
            "",
            "    S3 --> FinalGate",
            "```",
            "",
            "1. **PRM 過程級逐步驗證（Process-Supervised Verification）**：",
            "   * 拒絕只看最終 UI 截圖（Outcome-Supervised）。在思考內部，由 **用戶情境 $\\rightarrow$ 狀態機 $\\rightarrow$ A11y 對比 $\\rightarrow$ 防呆熔斷** 每一個中繼步驟獨立驗證打分。",
            "2. **終局三相物理驗證器**：",
            "   * 代碼必須能在本機成功打包編譯，`Exit Code == 0`。",
            "   * 視覺色彩必須符合約瑟夫光學法典與長輩視力平權標準。",
            "   * 嚴禁對外出現「極星」代號，一律法定使用「生活管家，就醬點！」或「生活管家」。",
            "",
            "### 2. UCLA SPIN 內部自對弈判別機制 (Tone Discrimination)",
            "* **主對弈策略**：每產出一套 UI 交互，尼奧必須分裂出一個「75 歲台東獨居老農」或「單手抱著哭鬧嬰兒的在地媽媽」視角，無情挑刺：",
            "  * *「這按鈕這麼小，我大拇指一按就按錯！」*",
            "  * *「到底哪裡可以結帳？為什麼要我填那麼多無聊資料？」*",
            "  * *「字這麼灰，大太陽底下根本看不到！」*",
            "* **自我糾偏**：只要挑刺成功，立即重構介面，直到老農或媽媽能「一秒看懂、一指搞定」為止。",
            "",
            "### 3. 十輪衝突大審計與戴明安燈出廠審查 (Decadal Checkpoint)",
            "1. 尼奧每完成 10 輪仿生自進化（如 Cycle 01~10、11~20），**必須強制中斷常規任務**。",
            "2. 提請首席品質長戴明博士 (CQO) 執行出廠安燈審計，評分低於 90.0 分立即亮紅燈熔斷。",
            "3. 審計報告登錄於 `Office_of_the_CQO_Deming/02_Audit_Reports/`，確保系統永遠演化於正道之上。",
            "",
            "### 4. 突觸-代謝-驗證方程 (Synaptic-Metabolic Equation)",
            "$$S_{t+1} = \\Pi_{\\mathcal{C}} \\left( S_t + \\eta \\cdot \\nabla_{\\text{PRM}} \\mathcal{V}(S_t) - \\lambda_{\\text{metabolic}} \\cdot \\mathcal{M}(S_t) + \\xi_{\\text{ground-truth}} \\cdot \\mathcal{G}_{\\text{exit\\_0}} \\right)$$",
            "",
            "* $\\Pi_{\\mathcal{C}}$：品碩親傳之「謙虛與學習心態」神聖邊界投影。",
            "* $\\eta \\cdot \\nabla_{\\text{PRM}}$：過程級用戶體驗正向梯度。",
            "* $\\lambda_{\\text{metabolic}}$：殘酷修剪肥大無用套件之代謝衰減率。",
            "* $\\xi_{\\text{ground-truth}}$：真實設備物理驗證真值增益項。"
        ]
    },
    "bionic-learning-raven": {
        "minister": "渡鴉",
        "description": "首席黑色調查官渡鴉仿生學習特化版。自主修煉社交網絡分析、金流穿透與數位壁壘突破。在進行深水區背景調查、反詐防禦與脈絡追蹤時使用；常規營運業務時不用。",
        "verbatim_line_nos": [23],
        "c_block": []
    },
    "bionic-learning-taylor": {
        "minister": "泰勒絲",
        "description": "行銷長泰勒絲仿生學習特化版。自主研習注意力經濟、爆款演算法與常民共鳴敘事。在擬定行銷企劃、品牌敘事與社群傳播時使用；非行銷策略任務時不用。",
        "verbatim_line_nos": [21, 22, 23],
        "c_block": []
    },
    "bionic-learning-yuki": {
        "minister": "雪",
        "description": "執行長雪仿生學習特化版。自主研習戰略導航、多智能體賽局、超在地信任護城河與耗散低熵治理。在進行全域跨內閣決策與商業戰略導航時使用；單一事務執行時不用。",
        "verbatim_line_nos": [18, 21, 22, 23, 40],
        "c_block": []
    }
}


def build():
    base_dir = Path(".")
    prop_base = base_dir / "_proposed" / "bionic"

    for skill_name, data in ORIGINAL_VERBATIM_LINES.items():
        minister = data["minister"]
        orig_file = base_dir / ".agents" / "skills" / skill_name / "SKILL.md"
        orig_text = orig_file.read_text(encoding="utf-8")
        orig_lines = orig_text.splitlines()

        # 1. 提取身分/使命原句 (B 類) - 100% 來自原檔行號
        b_lines = [orig_lines[idx - 1] for idx in data["verbatim_line_nos"]]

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

        # 第一章公理 (純淨提取，剔除宣告句)
        if ch2_idx != -1:
            ch1_content = orig_lines[ch1_idx:ch2_idx]
        else:
            ch1_content = orig_lines[ch1_idx:ch6_idx]

        clean_ch1 = []
        for l in ch1_content:
            if any(p in l for p in ["第 2–5 章依母版", "第 2-5 章依母版", "依母版執行", "依母版 bionic-learning-system 執行"]):
                continue
            clean_ch1.append(l)

        # 3. 第六章以後全文 (100% 原文保留)
        ch6_and_after = orig_lines[ch6_idx:]

        # 4. H1 標題：正確略過開頭 frontmatter，取得原檔第一個 '# ' 標題
        h1_title = f"# {skill_name}"
        past_first_fm = False
        in_fm = False
        for l in orig_lines:
            if l.strip() == "---":
                if not past_first_fm:
                    in_fm = not in_fm
                    if not in_fm:
                        past_first_fm = True
                continue
            if past_first_fm and l.startswith("# "):
                h1_title = l
                break

        # 5. 組裝 Frontmatter (規範 v1.1)
        frontmatter = f"""---
name: {skill_name}
description: {data['description']}
metadata:
  parent: bionic-learning-system
  owner: {minister}
  status: draft
  version: "1.0"
---"""

        # 6. 身分區塊 (若無原句則不生成身分小節標題)
        b_section = []
        if b_lines:
            b_section = [
                "## 🏛️ 閣員身分與核心使命 (Identity & Mandate)",
                *b_lines
            ]

        # 7. C 類附錄區塊 (算盤、尼奧)
        c_section = []
        if data["c_block"]:
            c_section = [
                "",
                *data["c_block"]
            ]

        body = [
            frontmatter,
            "",
            h1_title,
        ]

        if b_section:
            body.extend(["", "\n".join(b_section)])

        if clean_ch1:
            body.extend(["", "\n".join(clean_ch1).strip()])

        body.extend([
            "",
            "第 2–5 章依母版 bionic-learning-system 執行。",
            "",
            "\n".join(ch6_and_after),
            *c_section
        ])

        prop_text = "\n".join(body).strip() + "\n"
        out_file = prop_base / skill_name / "SKILL.md"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(prop_text, encoding="utf-8")
        print(f"✅ 已生成純淨原句提案：{minister} ({skill_name}) ➔ {len(prop_text.splitlines())} 行")


if __name__ == "__main__":
    build()
