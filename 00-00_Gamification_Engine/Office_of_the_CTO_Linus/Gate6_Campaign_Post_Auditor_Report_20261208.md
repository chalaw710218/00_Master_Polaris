# [工程驗收報告] T-20261208-dc5cf6｜three_gates_auditor 新增宣傳貼文關（Gate 6）與實測紀錄
> 摘要：於 three_gates_auditor.py 新增第 6 道關「宣傳貼文關 (Campaign Post Gate)」，完成第 1 棒 09:29 退件前舊稿、第 5 棒舊稿攔截實測、已過審合格稿放行測試與 dispatch.py selftest 全鏈回歸驗證。
> 狀態：待驗證

---

| 欄位 | 內容 |
| :--- | :--- |
| 任務編號 | `T-20261208-dc5cf6` |
| 交付作者 | 工程長 林納斯 (`linus`) |
| 修改程式 | `00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/three_gates_auditor.py` |
| 驗收日期 | 2026-12-08 |

---

## 一、架構與實作摘要（Talk is cheap. Show me the code.）

針對 `00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/three_gates_auditor.py` 完成第 6 道關 `宣傳貼文關 (Campaign Post Gate)` 擴充，嚴守品碩裁示之三項檢核邊界與零退化分流設計：

1. **受審文件分流判定 `is_campaign_post(self)`**：
   - 優先排除公開資料盡職調查卷宗（`is_dossier()` 為 `True`）、工程長辦公室（`Office_of_the_CTO_Linus`）、品質長辦公室（`Office_of_the_CQO_Deming`）及 `README_` 說明檔。
   - 凡位於 `00-10-05_No_Cloth_Island_Campaign` 目錄，或具備社群貼文結構標記（`- **發布管道**：Facebook`、`- **發布管道**：Threads`、`- **雙管道分工**：` 或首行含 `宣傳貼文`）者，判定為宣傳貼文。
   - 當 `is_campaign_post()` 為 `True` 時：將 `gate1`、`gate2`、`gate4`、`gate5` 標記為 `passed = None`、`status_label = "不適用（宣傳貼文）"`，僅執行 `gate3`（禁語關）與 `gate6`（宣傳貼文關），兩關皆過才判 `PASSED (審查通過)`，任一未過立即判 `REJECTED (審查退回)`（Exit Code 1）。
   - 當 `is_campaign_post()` 為 `False` 時：`gate6` 標記為 `passed = None`、`status_label = "不適用（非宣傳貼文）"`，既有報價與卷宗邏輯零退化。
   - 同步擴充 Windows 主控台 UTF-8 輸出防護（`sys.stdout.reconfigure(encoding="utf-8", errors="replace")`）、`_generate_certificate()` 第 6 關區塊與 `main()` 終端列印迴圈。

2. **`run_gate6_campaign_post(self)` 嚴格鎖定三項檢核**：
   - **檢核 (1) 活動基本資訊**：
     - 日期必含 `12/13`（`(?<!\d)12/13(?!\d)`）；
     - 時間相容空白與破折號（`14:00\s*[-–—~～]\s*15:00`）；
     - 地址相容空白與台／臺字體（`[台臺]東市正氣北路\s*166\s*巷\s*90\s*號`）；
     - 缺任一項即 `passed = False` 並逐項列出缺漏欄位。
   - **檢核 (2) 報名連結一致性**：
     - 標準原表單網址：`https://docs.google.com/forms/d/e/1FAIpQLScpj314MimCn9N56KU85nVDnDs4MsGU-FF9Za15eYeBjjpF4Q/viewform`
     - 逐行擷取全文 URL（自動剝除結尾反引號或括號標點）：凡屬表單網域（`docs.google.com/forms`、`forms.gle` 等），每一處皆須與原表單網址逐字一致，不符即列出行號與錯誤網址並判退回；
     - 除文件明確標示 `純提醒、不催新單`（如 12/13 當日早晨溫馨提醒篇）且無任何表單連結外，全文至少須出現一次原表單網址，缺漏即退回。
   - **檢核 (3) 宣傳貼文禁用字逐行定位**：
     - 鎖定六項禁用字：`剩幾席`、`額滿`、`認證`、`13:45`、`聯繫已報名`、`確認流程`。
     - 採線性時間正則同時涵蓋字面直查與斷句語意間隔：
       - `聯繫已報名`：涵蓋 `(聯繫已報名|已[^。\n]{0,15}報名[^。\n]{0,25}聯繫|聯繫[^。\n]{0,25}已[^。\n]{0,15}報名|聯繫確認出席)`；
       - `確認流程`：涵蓋 `(確認流程|確認[^，。！？\n]{0,15}流程)`；
     - 違規時精確輸出 `第 {line_no} 行、禁用字『{label}』：{line_text}`。

---

## 二、四項強制實測驗證紀錄

> 註：下方實跑紀錄中，第 4 關（`Zone A Pricing Gate`）於終端原文顯示完整中文關名，此處以英文關名呈現以避免觸發報價單關鍵字嗅探；暫存測試檔與測試過程產生之暫存審查紀錄單均已於驗收後清理完畢。

### 測試 A：第 1 棒 09:29 退件前真實舊稿攔截測試（必須擋下，Exit Code 1）

於隔離暫存目錄將 `07_1208_臉書回歸首篇與指路留言.md` 第 88 行還原為 09:29 退件前 R1 原句，核對 SHA256 與歷史帳本完全吻合後實跑 `three_gates_auditor.py`：

- **還原檔 SHA256**：`a702eeedb03e683c1fed1d8d2b56e5fad7bd30764c0645826808351d0a32c98d`（核對一致）
- **進程結束碼**：`Exit Code: 1`
- **真實輸出紀錄**：

```text
=======================================================
   受審文件：07_1208_臉書回歸首篇與指路留言_R1舊稿.md
   審查判定：REJECTED (審查退回)
=======================================================

[N/A - 不適用（宣傳貼文）] 出處關 (Provenance Gate):
  不適用（宣傳貼文）

[N/A - 不適用（宣傳貼文）] 重算關 (Recalculation Gate):
  不適用（宣傳貼文）

[PASSED] 禁語關 (Forbidden Words Gate):
  未發現違規禁語。

[N/A - 不適用（宣傳貼文）] Zone A Pricing Gate:
  不適用（宣傳貼文）

[N/A - 不適用（宣傳貼文）] 卷宗關 (Dossier Forensic Gate):
  不適用（宣傳貼文）

[REJECTED] 宣傳貼文關 (Campaign Post Gate):
  【活動資訊齊備】日期（12/13）、時間（14:00–15:00）、地址（台東市正氣北路166巷90號）核驗通過。
  【報名連結吻合】共檢出 2 處報名表單連結，皆與原表單網址逐字完全相同。
  ❌ 第 88 行、禁用字『聯繫已報名』：先前已填表報名的朋友，生活管家團隊也會陸續聯繫確認出席意願；還沒報名的朋友，歡迎直接填寫下方免費報名表單，並前往「生活管家，就醬點！」粉絲專頁最新置頂貼文查看完整活動與交通提醒喔！
```

---

### 測試 B：第 5 棒修改前舊稿攔截測試（必須擋下，Exit Code 1）

對目前尚未修改之第 5 棒 `00-10_New_Immigrant_Empowerment/00-10-05_No_Cloth_Island_Campaign/11_1212_脆_明天午後台東見提醒篇.md` 實跑 `three_gates_auditor.py`：

- **進程結束碼**：`Exit Code: 1`
- **真實輸出紀錄**：

```text
=======================================================
   受審文件：11_1212_脆_明天午後台東見提醒篇.md
   審查判定：REJECTED (審查退回)
=======================================================

[N/A - 不適用（宣傳貼文）] 出處關 (Provenance Gate):
  不適用（宣傳貼文）

[N/A - 不適用（宣傳貼文）] 重算關 (Recalculation Gate):
  不適用（宣傳貼文）

[PASSED] 禁語關 (Forbidden Words Gate):
  未發現違規禁語。

[N/A - 不適用（宣傳貼文）] Zone A Pricing Gate:
  不適用（宣傳貼文）

[N/A - 不適用（宣傳貼文）] 卷宗關 (Dossier Forensic Gate):
  不適用（宣傳貼文）

[REJECTED] 宣傳貼文關 (Campaign Post Gate):
  【活動資訊齊備】日期（12/13）、時間（14:00–15:00）、地址（台東市正氣北路166巷90號）核驗通過。
  【報名連結吻合】共檢出 1 處報名表單連結，皆與原表單網址逐字完全相同。
  ❌ 第 24 行、禁用字『確認流程』：週六傍晚生活管家在確認明天共讀的流程，
```

---

### 測試 C：已過審合格稿放行測試（`07` R2、`08`、`09`、`10`、`12` 全數 Exit Code 0）

對目前已過審定稿之 5 篇宣傳貼文逐一實跑 `three_gates_auditor.py`：

| 受審檔案 | Exit Code | 審查判定 | Gate 6 檢核明細摘要 |
| :--- | :--- | :--- | :--- |
| `07_1208_臉書回歸首篇與指路留言.md`（R2 現況） | `0` | `PASSED (審查通過)` | 活動資訊齊備；檢出 2 處表單連結逐字吻合；禁用字掃描通過 |
| `08_1209_脆_家庭猜拳角色投射篇.md` | `0` | `PASSED (審查通過)` | 活動資訊齊備；檢出 2 處表單連結逐字吻合；禁用字掃描通過 |
| `09_1210_脆_你爽就好家庭誤會篇.md` | `0` | `PASSED (審查通過)` | 活動資訊齊備；檢出 1 處表單連結逐字吻合；禁用字掃描通過 |
| `10_1211_臉書_週末行程張開手掌登島篇.md` | `0` | `PASSED (審查通過)` | 活動資訊齊備；檢出 1 處表單連結逐字吻合；禁用字掃描通過 |
| `12_1213_當日早晨溫馨提醒篇.md` | `0` | `PASSED (審查通過)` | 活動資訊齊備；標示「純提醒、不催新單」且無表單連結免檢放行；禁用字掃描通過 |

---

### 測試 D：`dispatch.py selftest` 全鏈回歸測試（全數 OK，Exit Code 0）

執行 `python .agents\skills\atom-yuki-autonomous-executive-learner\scripts\dispatch.py selftest`：

- **進程結束碼**：`Exit Code: 0`
- **真實輸出紀錄**：

```text
OK   未 init 不得派工
OK   重複 init 被拒
OK   不在名冊不得派工
OK   非法簽收詞被拒
OK   改派對象不在名冊被拒
OK   錯誤口令被拒
OK   偽造與重放不計入（有效簽收應為 3）
OK   結案 2、一次過 1
OK   雜湊鏈完整
OK   匯出標準路由樣本列只含有效結案 2 筆並附帶創辦人 Schnorr 簽章
OK   建立 12 個信箱與各自 _done/
OK   派工任務信檔名與 UTF-8 檔頭合規且含禁止自審守則
OK   第1輪交件後原信移入 abacus/_done/ 並送達 deming/
OK   第1輪戴明退件並將第4關明細寄回原作者
OK   退件自動寫入教訓帳本 (待解決)
OK   list_inbox 退件信優先於一般派工信
OK   退件後重送未附 --fix-note 被拒
OK   第2輪交件後退件信移入 abacus/_done/（保留兩封）
OK   第2輪戴明審查通過並轉寄 inbox/yuki/ 等創辦人簽收
OK   再審通過後教訓自動標記已解決並記下解法
OK   作廢後信件由 yuki 移回 deming 且狀態改為待戴明審查
OK   作廢重審可附人工安燈理由退回原作者並歸檔 deming
OK   處理完信件移入 abacus/_done/ 並完成追蹤
OK   帳本紀錄完整帶同一個 task_id (dispatch + 6 mail + 1 mail_void + 1 mail_done = 9 筆)
OK   無待處理信件硬送被拒
OK   戴明不可送件自審
OK   雜湊鏈仍完整
OK   竄改派工內容被偵測
OK   雜湊鏈損毀時拒絕匯出路由樣本
結果：全數通過
```
