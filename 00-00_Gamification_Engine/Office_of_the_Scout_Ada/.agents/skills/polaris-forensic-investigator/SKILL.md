---
name: polaris-forensic-investigator
description: 極星公開資料盡職調查實戰操作協議 v2.1。由渡鴉主導、林納斯架構監製，依公開紀錄五步 SOP、三級威脅分流與 A/B/C 證據分級輸出可查證卷宗，查無即報缺口。
metadata:
  owner: 渡鴉
  status: active
  version: "2.1"
  authorized_by: 陳品碩 (Pinshuo)
  co_owner: 林納斯 (Linus)
---

## 轉正證據
- 轉正日期：2026-11-30
- 任務編號：T-20261130-5b3c5e
- 審查紀錄：00-00_Gamification_Engine/Office_of_the_CQO_Deming/04_Audit_Certificates/Audit_Record_20261130_172817_DOSSIER_20261130_大同股份有限公司.md
- 結果：戴明 R1 退件（同一性不足）→ R2 修正後通過
- 核准人：品碩

# 🦅 ✕ 🛠️ 極星公開資料盡職調查實戰操作協議 (Polaris Forensic Protocol v2.1)

> **版本定位**：`v2.1 (Public-Record Due Diligence Protocol · 公開資料盡職調查版)`  
> **雙主權監製**：業務與情報定義 · **渡鴉 (Raven)** ｜ 底層工程與確定性架構 · **林納斯 (Linus)**  
> **最高授權**：極星創辦人 · **陳品碩 (Pinshuo)**  
> **法定作戰領地**：[`00-13_Cyber_Forensics_and_Investigation/`](file:///c:/Users/lenovo/我的雲端硬碟/00_Master_Polaris/00-13_Cyber_Forensics_and_Investigation/README.md)  
> **作戰核心工具**：[`00-13_Cyber_Forensics_and_Investigation/scripts/polaris_forensic_cli.py`](file:///c:/Users/lenovo/我的雲端硬碟/00_Master_Polaris/00-13_Cyber_Forensics_and_Investigation/scripts/polaris_forensic_cli.py)  
> **最高呈報憲則**：**只用公開資料、不腦補、每項結論皆標註證據等級（A/B/C）並明列缺口，由創辦人品碩獨立裁決。**

---

## 🏛️ 第一章｜公開紀錄五步標準作業程序 (Five-Step Public-Record SOP)

任何智能體或調查官受品碩委託執行背景盡職調查、合約排雷或反欺詐審查時，必須先依威脅分流（Tier 1 核心高危 / Tier 2 一般快篩 / Tier 3 邊界防禦）決定投入範圍，並嚴格遵循以下五步閉環：

```mermaid
flowchart TD
    S1["① 確認身分\n(統編公式校驗/登記資料至少2項吻合)"] --> S2["② 司法紀錄\n(司法院裁判書/支付命令/本票裁定/強制執行)"]
    S2 --> S3["③ 商工與股權\n(商業司公示/負責人/董監事/股東變動)"]
    S3 --> S4["④ 採購、公告與新聞\n(電子採購網/監察院申報/政府公告/具名新聞)"]
    S4 --> S5["⑤ 分級詳報與封存\n(A/B/C 分欄並列 + 缺口清單 + .gitignore 封存)"]
```

---

### ① 確認身分（統編／登記資料）
1. **三級動態威脅分流**：
   - **Tier 1（核心高危 · 涉資 10 萬以上 / 重要合約 / 關鍵夥伴）**：完整執行公開紀錄五步。
   - **Tier 2（一般往來 · 常態商戶 / 供應商評估）**：執行統編、商工登記與司法院裁判快篩。
   - **Tier 3（一般社交邊界）**：守住零借貸、零隱私原則，不進行調查。
2. **確定性代碼校驗**：調用 `polaris_forensic_cli.py` 驗證台灣統一編號（加權模數 10 法則）。
3. **同一性確認門檻**：統編、登記地址、負責人年齡或出生年、登記資料，至少 **2 項吻合** 才可判定為同一人或同一家公司，否則一律標示「疑似同名」。

---

### ② 司法紀錄（裁判書、支付命令、本票裁定、強制執行）
1. 查詢司法院公開裁判書系統與強制執行公告，鎖定關鍵案由：**本票裁定（司票字）、支付命令（司促字）、給付票款、詐欺、強制執行、選訴**。
2. 調用 `polaris_forensic_cli.py` 解析案號字別與年份，逐筆核對當事人同一性，排除全國同名案件。
3. 每筆紀錄必須附上案號、承辦法院、裁判年份、來源網址與查詢日期。

---

### ③ 商工與股權（負責人、董監事、股東變動）
1. 檢索經濟部商工登記公示資料，紀錄資本額、設立日期、登記地址、代表人、董監事與股東持股。
2. 關係人僅沿公開紀錄（共同董監事、股東、共同當事人、得標夥伴）延伸；家屬只有在上述公開紀錄中出現時才列入，未成年人一律不列。
3. 同列在一份公開紀錄上只代表有關聯，不代表有問題或有法律責任。

---

### ④ 採購、公告與新聞
1. 檢索政府電子採購網決標紀錄、監察院公職人員財產申報（廉政專刊）與政治獻金公開資料、地方政府與議會公開公告。
2. 檢索具名新聞報導作為 B 級佐證，不得將新聞轉述或未經查證之推論混寫為 A 級事實。
3. 每條資料皆須附上來源網址與查詢日期。

---

### ⑤ 分級詳報與安全封存（三階卷宗格式）
輸出至 `00-13_Cyber_Forensics_and_Investigation/05_Case_Dossiers/`（受 `.gitignore` 第 54 行永久屏蔽），三階結構必填欄位如下：
- **第一階｜30 秒極速決策層**：標的定性、威脅等級、**證據等級總覽（A/B/C 分布）**、**核心缺口摘要**、防禦建議。
- **第二階｜公開關聯脈絡圖譜**：僅繪製已確認之公開紀錄關聯（Mermaid），事實與推論分欄書寫。
- **第三階｜微觀硬證據庫（折疊式 `<details><summary>`）**：
  - 逐條列明：**證據等級（A＝法定公開文件 / B＝具名新聞報導 / C＝待查假設）**、來源網址、查詢日期。
  - **缺口（必填欄位）**：所有查無資料或缺乏同一性佐證之項目，必須逐項條列「缺口：○○查無」，嚴禁推測補字。

---

## ⚡ 第二章｜調查鐵律

調查規則以 `bionic-learning-raven` 第六章十條為準。

---

## 🛠️ 第三章｜底層命令列工具調用指引 (CLI Usage)

> 目前 CLI 只做統編與案號格式校驗、產生卷宗骨架，不會查詢任何資料庫；查詢須以瀏覽器或手動完成，並逐條記錄來源網址。

```powershell
# 1. 執行確定性單元測試
python scripts/polaris_forensic_cli.py --self-test

# 2. 針對個人進行建檔與三階卷宗骨架生成
python scripts/polaris_forensic_cli.py --target "標的姓名" --type person --tier 1 --output-dossier

# 3. 針對公司統編進行校驗與卷宗骨架生成
python scripts/polaris_forensic_cli.py --target "公司名稱" --tax-id "22099131" --type company --tier 1 --output-dossier
```

---

## 🛡️ 第四章｜跨內閣協同與品質把關

```mermaid
sequenceDiagram
    participant Raven as 🦅 渡鴉 (Forensic v2.1)
    participant Abacus as 🧮 算盤 (CFO)
    participant Falcon as ⚖️ 雪柔 (Falcon · 首席法務顧問兼情報長)
    participant Deming as 📐 戴明 (CQO)
    participant Boss as 👑 品碩 (Founder)
    
    Raven->>Abacus: 提交 A/B/C 分級公開財務與債務紀錄
    Abacus->>Abacus: 精算信用風險與現金流敞口
    Raven->>Falcon: 同步司法裁判案號與外部競品情資
    Falcon->>Falcon: 評估商戶風險與合作門禁
    Raven->>Deming: 提交含「證據等級」與「缺口」之三階卷宗
    Deming->>Deming: 稽核是否零腦補、來源齊備，未達標退件
    Deming-->>Boss: 呈報可查證盡職調查詳報，品碩獨立裁決
```

---
*本協議由渡鴉與林納斯共同維護，創辦人陳品碩授權生效。*

## 呼叫的原子技能

- `.agents/skills/atoms/atom-forensic-judicial-audit/SKILL.md`：司法院公開裁判書與執行紀錄審計原子
- `.agents/skills/atoms/atom-forensic-ubo-asymmetry/SKILL.md`：公開申報與商工登記資料比對原子
