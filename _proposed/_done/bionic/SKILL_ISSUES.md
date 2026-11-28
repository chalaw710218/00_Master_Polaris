# 🚨 極星宇宙全內閣技能架構與格式規範檢核報告 (SKILL ISSUES)

> ⚠️ **本檔由 `skill_scanner.py` 自動產生，請勿手改**  
> 執行者：**執行長 雪 (Yuki)** ｜ 依據：《00-00 極星格式規範 v1.0》  
> 掃描檔案總數：現役 **11** 份（已排除鏡像 **0** 份、封存 **0** 份）

---

## 🎯 格式規範合規總覽 (Format Standard Compliance Summary)

- **完全合規技能數（0 錯誤 0 提醒）**：**9** / **11** (81.8%)
- **無嚴重錯誤技能數（0 錯誤，含過渡提醒）**：**11** / **11** (100.0%)

### 📋 規則違規統計清冊

| 規則代號 | 規範項目 | 嚴重度 | 違反數量 | 處置方向 |
| :--- | :--- | :---: | :---: | :--- |
| **E1** | 缺少 name 或 description | ❌ 錯誤 | `0` 份 | 補齊 Frontmatter 必填欄位 |
| **E2** | name 格式非法（只能小寫/數字/連字號，<=64字） | ❌ 錯誤 | `0` 份 | 重新命名為小寫連字號格式 |
| **E3** | name 與所在資料夾名稱不一致 | ❌ 錯誤 | `0` 份 | 校正 name 使其與資料夾完全一致 |
| **E4** | description 超過 1024 字元 | ❌ 錯誤 | `0` 份 | 簡化描述至精簡字數 |
| **E5** | metadata.status 非 active/draft/archived | ❌ 錯誤 | `0` 份 | 正確設定狀態標籤 |
| **E6** | active 技能缺少 evidence 憑證或檔案不存在 | ❌ 錯誤 | `0` 份 | 補齊測試程式或降回 draft |
| **E7** | atom-* 技能缺少 metadata.group 或 parent | ❌ 錯誤 | `0` 份 | 於 metadata 補齊組別與母體標籤 |
| **E8** | 舊版 SKILL_*.md 滯留於非封存目錄 | ❌ 錯誤 | `0` 份 | 移入同層之 `_archive/` 目錄 |
| **E9** | 資料檔非 UTF-8 編碼 (.md/.txt/.json/.py) | ❌ 錯誤 | `0` 份 | 轉換為標準 UTF-8 編碼 |
| **W1** | description 超過 200 字（建議精簡） | ⚠️ 提醒 | `0` 份 | 精簡為做什麼/何時用/何時不用 |
| **W2** | 缺少 metadata.owner 或 metadata.version | ⚠️ 提醒 | `0` 份 | 補齊負責閣員與版本標籤 |
| **W3** | frontmatter 存在自訂欄位未收入 metadata | ⚠️ 提醒 | `0` 份 | 將自訂鍵搬入 metadata 底下 |
| **W4** | SKILL.md 內文超過 500 行 | ⚠️ 提醒 | `2` 份 | 將理論背景拆分至 references/ |
| **W5** | 工作資料夾存在殘留檔案 (.bak/.pyc/__pycache__) | ⚠️ 提醒 | `0` 處 | 執行清理或封存 |

---

## ❌ 一、技能檔嚴格違規清冊 (Skill Errors)

✅ **零違規**：所有現役技能檔皆無任何嚴重錯誤！

---

## ❌ 二、未歸檔之舊版技能檔 (Backups outside _archive/)

✅ **零滯留**：所有舊版與歷史檔皆已妥善存放於 `_archive/` 或 `_master_history/`。

---

## ❌ 三、非 UTF-8 資料檔清冊 (Non-UTF-8 Data Files)

✅ **零異常**：全工作區所有 `.md`、`.txt`、`.json`、`.jsonl`、`.py` 檔案皆為 100% 正確的 UTF-8 編碼。

---

## ⚠️ 四、技能檔格式提醒清冊 (Skill Format Warnings)

### 📄 [bionic-learning-neo/SKILL.md](bionic-learning-neo/SKILL.md)
- ⚠️ 技能內文超過 500 行（目前 706 行），建議將理論移至 references/

### 📄 [bionic-learning-taylor/SKILL.md](bionic-learning-taylor/SKILL.md)
- ⚠️ 技能內文超過 500 行（目前 672 行），建議將理論移至 references/

---

## ⚠️ 五、工作資料夾殘留垃圾清冊 (Residual Artifacts)

✅ **零殘留**：工作資料夾乾淨整潔，無任何 `.bak`、`.pyc` 或快取垃圾。
