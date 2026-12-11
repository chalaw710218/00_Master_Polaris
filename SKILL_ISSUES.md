# 🚨 極星宇宙全內閣技能架構與格式規範檢核報告 (SKILL ISSUES)

> ⚠️ **本檔由 `skill_scanner.py` 自動產生，請勿手改**  
> 執行者：**執行長 雪 (Yuki)** ｜ 依據：《00-00 極星格式規範 v1.0》  
> 掃描檔案總數：現役 **174** 份（已排除鏡像 **778** 份、封存 **214** 份）

---

## 🎯 格式規範合規總覽 (Format Standard Compliance Summary)

- **完全合規技能數（0 錯誤 0 提醒）**：**70** / **174** (40.2%)
- **無嚴重錯誤技能數（0 錯誤，含過渡提醒）**：**147** / **174** (84.5%)

### 📋 規則違規統計清冊

| 規則代號 | 規範項目 | 嚴重度 | 違反數量 | 處置方向 |
| :--- | :--- | :---: | :---: | :--- |
| **E1** | 缺少 name 或 description | ❌ 錯誤 | `0` 份 | 補齊 Frontmatter 必填欄位 |
| **E2** | name 格式非法（只能小寫/數字/連字號，<=64字） | ❌ 錯誤 | `0` 份 | 重新命名為小寫連字號格式 |
| **E3** | name 與所在資料夾名稱不一致 | ❌ 錯誤 | `1` 份 | 校正 name 使其與資料夾完全一致 |
| **E4** | description 超過 1024 字元 | ❌ 錯誤 | `0` 份 | 簡化描述至精簡字數 |
| **E5** | metadata.status 非 active/draft/archived | ❌ 錯誤 | `21` 份 | 正確設定狀態標籤 |
| **E6** | active 技能缺少 evidence 憑證或檔案不存在 | ❌ 錯誤 | `6` 份 | 補齊測試程式或降回 draft |
| **E7** | atom-* 技能缺少 metadata.group 或 parent | ❌ 錯誤 | `0` 份 | 於 metadata 補齊組別與母體標籤 |
| **E8** | 舊版 SKILL_*.md 滯留於非封存目錄 | ❌ 錯誤 | `8` 份 | 移入同層之 `_archive/` 目錄 |
| **E9** | 資料檔非 UTF-8 編碼 (.md/.txt/.json/.py) | ❌ 錯誤 | `30` 份 | 轉換為標準 UTF-8 編碼 |
| **W1** | description 超過 200 字（建議精簡） | ⚠️ 提醒 | `86` 份 | 精簡為做什麼/何時用/何時不用 |
| **W2** | 缺少 metadata.owner 或 metadata.version | ⚠️ 提醒 | `21` 份 | 補齊負責閣員與版本標籤 |
| **W3** | frontmatter 存在自訂欄位未收入 metadata | ⚠️ 提醒 | `6` 份 | 將自訂鍵搬入 metadata 底下 |
| **W4** | SKILL.md 內文超過 500 行 | ⚠️ 提醒 | `2` 份 | 將理論背景拆分至 references/ |
| **W5** | 工作資料夾存在殘留檔案 (.bak/.pyc/__pycache__) | ⚠️ 提醒 | `111` 處 | 執行清理或封存 |

---

## ❌ 一、技能檔嚴格違規清冊 (Skill Errors)

### 📄 [.agents/skills/atoms/atom-forensic-judicial-audit/SKILL.md](.agents/skills/atoms/atom-forensic-judicial-audit/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/bionic-cognition-compiler/SKILL.md](.agents/skills/bionic-cognition-compiler/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/bionic-learning-ada/SKILL.md](.agents/skills/bionic-learning-ada/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/bionic-learning-falcon/SKILL.md](.agents/skills/bionic-learning-falcon/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/bionic-learning-kage/SKILL.md](.agents/skills/bionic-learning-kage/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/bionic-learning-system/SKILL.md](.agents/skills/bionic-learning-system/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/bionic-learning-yuki/SKILL.md](.agents/skills/bionic-learning-yuki/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/bionic-self-evolution/SKILL.md](.agents/skills/bionic-self-evolution/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/daily-closing-sop/SKILL.md](.agents/skills/daily-closing-sop/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/google-colab-commander/SKILL.md](.agents/skills/google-colab-commander/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/hot-trend-scout/SKILL.md](.agents/skills/hot-trend-scout/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/inspiring-moments/SKILL.md](.agents/skills/inspiring-moments/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/one-shot-photo-marketer/SKILL.md](.agents/skills/one-shot-photo-marketer/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/packs/pack-qu-guang-guang/SKILL.md](.agents/skills/packs/pack-qu-guang-guang/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/persona-reverse-engineer/SKILL.md](.agents/skills/persona-reverse-engineer/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/polaris-cabinet-onboarding/SKILL.md](.agents/skills/polaris-cabinet-onboarding/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/polaris-forensic-investigator/SKILL.md](.agents/skills/polaris-forensic-investigator/SKILL.md)
- ❌ active 技能缺少 metadata.evidence 憑證路徑

### 📄 [.agents/skills/polaris-frontier-radar/SKILL.md](.agents/skills/polaris-frontier-radar/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/polaris-gentle-ui/SKILL.md](.agents/skills/polaris-gentle-ui/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/polaris-slimming/SKILL.md](.agents/skills/polaris-slimming/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/rea-reverse-engineer/SKILL.md](.agents/skills/rea-reverse-engineer/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/shadow-soul-memory/SKILL.md](.agents/skills/shadow-soul-memory/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/taste-skill/SKILL.md](.agents/skills/taste-skill/SKILL.md)
- ❌ name (`design-taste-frontend`) 與所在資料夾 (`taste-skill`) 不符
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/threads-autonomous-walker/SKILL.md](.agents/skills/threads-autonomous-walker/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/threads-growth-auditor/SKILL.md](.agents/skills/threads-growth-auditor/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/threads-publisher/SKILL.md](.agents/skills/threads-publisher/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

### 📄 [.agents/skills/threads-rss-sentinel/SKILL.md](.agents/skills/threads-rss-sentinel/SKILL.md)
- ❌ metadata.status 非法（需為 active/draft/archived，目前為 `未填`）

---

## ❌ 二、未歸檔之舊版技能檔 (Backups outside _archive/)

| 滯留舊版路徑 | 處置建議 |
| :--- | :--- |
| [.agents/skills/atom-josef-data-diagram-artisan/SKILL_封存_20261210.md](.agents/skills/atom-josef-data-diagram-artisan/SKILL_封存_20261210.md) | 移至同層 `_archive/` |
| [.agents/skills/atom-josef-info-hierarchy-visualizer/SKILL_封存_20261210.md](.agents/skills/atom-josef-info-hierarchy-visualizer/SKILL_封存_20261210.md) | 移至同層 `_archive/` |
| [.agents/skills/atom-josef-senior-accessibility-visuals/SKILL_封存_20261210.md](.agents/skills/atom-josef-senior-accessibility-visuals/SKILL_封存_20261210.md) | 移至同層 `_archive/` |
| [.agents/skills/atom-josef-typography-optical-engine/SKILL_封存_20261210.md](.agents/skills/atom-josef-typography-optical-engine/SKILL_封存_20261210.md) | 移至同層 `_archive/` |
| [.agents/skills/atom-josef-visual-aesthetics-learner/SKILL_封存_20261210.md](.agents/skills/atom-josef-visual-aesthetics-learner/SKILL_封存_20261210.md) | 移至同層 `_archive/` |
| [.agents/skills/bionic-learning-josef/SKILL_封存_20261209.md](.agents/skills/bionic-learning-josef/SKILL_封存_20261209.md) | 移至同層 `_archive/` |
| [00-00_Gamification_Engine/Office_of_the_CMO_Taylor/01_Cognitive_Log/_未驗證封存/SKILL_Ch6_120條舊鐵律_20261208.md](00-00_Gamification_Engine/Office_of_the_CMO_Taylor/01_Cognitive_Log/_未驗證封存/SKILL_Ch6_120條舊鐵律_20261208.md) | 移至同層 `_archive/` |
| [00-00_Gamification_Engine/Office_of_the_CVO_Josef/01_Cognitive_Log/SKILL_完整替換預覽_20261209.md](00-00_Gamification_Engine/Office_of_the_CVO_Josef/01_Cognitive_Log/SKILL_完整替換預覽_20261209.md) | 移至同層 `_archive/` |

---

## ❌ 三、非 UTF-8 資料檔清冊 (Non-UTF-8 Data Files)

| 異常檔案路徑 | 解碼錯誤原因 |
| :--- | :--- |
| [scripts/all_before_ch6_dump.txt](scripts/all_before_ch6_dump.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/all_pending_details.txt](scripts/all_pending_details.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/ch2_5_v52_dump.txt](scripts/ch2_5_v52_dump.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check.txt](scripts/out_check.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check_final.txt](scripts/out_check_final.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check_final_taskb.txt](scripts/out_check_final_taskb.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check_r34.txt](scripts/out_check_r34.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check_r37.txt](scripts/out_check_r37.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_check_r40.txt](scripts/out_check_r40.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_ledger_correction.txt](scripts/out_ledger_correction.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_round27_search.txt](scripts/out_round27_search.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases.txt](scripts/out_run_cases.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases_final.txt](scripts/out_run_cases_final.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases_final_taskb.txt](scripts/out_run_cases_final_taskb.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases_r34.txt](scripts/out_run_cases_r34.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases_r37.txt](scripts/out_run_cases_r37.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_run_cases_r40.txt](scripts/out_run_cases_r40.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_supplementary_add.txt](scripts/out_supplementary_add.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_today_snapshots.txt](scripts/out_today_snapshots.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_today_snapshots_final.txt](scripts/out_today_snapshots_final.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_today_snapshots_r34.txt](scripts/out_today_snapshots_r34.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_today_snapshots_r37.txt](scripts/out_today_snapshots_r37.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/out_today_snapshots_r40.txt](scripts/out_today_snapshots_r40.txt) | `'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_007_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_007_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_008_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_008_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_009_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_009_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_010_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_010_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_011_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_011_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_012_209fe9dcf955.txt](scripts/snapshots_recheck_20261127/recheck_012_209fe9dcf955.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |
| [scripts/snapshots_recheck_20261127/recheck_013_ba61fda896c7.txt](scripts/snapshots_recheck_20261127/recheck_013_ba61fda896c7.txt) | `'utf-8' codec can't decode byte 0xb5 in position 11: invalid start byte` |

---

## ⚠️ 四、技能檔格式提醒清冊 (Skill Format Warnings)

### 📄 [.agents/skills/atom-abacus-ice-friction-stripper/SKILL.md](.agents/skills/atom-abacus-ice-friction-stripper/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 288 字）

### 📄 [.agents/skills/atom-abacus-macro-compound-learner/SKILL.md](.agents/skills/atom-abacus-macro-compound-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 249 字）

### 📄 [.agents/skills/atom-abacus-munger-inversion-veto/SKILL.md](.agents/skills/atom-abacus-munger-inversion-veto/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 227 字）

### 📄 [.agents/skills/atom-abacus-munger-vision-moat/SKILL.md](.agents/skills/atom-abacus-munger-vision-moat/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 281 字）

### 📄 [.agents/skills/atom-abacus-negative-float-cashflow/SKILL.md](.agents/skills/atom-abacus-negative-float-cashflow/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atom-abacus-survival-reservoir-opex/SKILL.md](.agents/skills/atom-abacus-survival-reservoir-opex/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 267 字）

### 📄 [.agents/skills/atom-ada-agentic-paradigm-researcher/SKILL.md](.agents/skills/atom-ada-agentic-paradigm-researcher/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 275 字）

### 📄 [.agents/skills/atom-ada-efficient-inference-scout/SKILL.md](.agents/skills/atom-ada-efficient-inference-scout/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 301 字）

### 📄 [.agents/skills/atom-ada-frontier-paper-evaluator/SKILL.md](.agents/skills/atom-ada-frontier-paper-evaluator/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 294 字）

### 📄 [.agents/skills/atom-ada-research-dossier-evolver/SKILL.md](.agents/skills/atom-ada-research-dossier-evolver/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 271 字）

### 📄 [.agents/skills/atom-deming-andon-gatekeeper/SKILL.md](.agents/skills/atom-deming-andon-gatekeeper/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 202 字）

### 📄 [.agents/skills/atom-deming-joy-flow-allocator/SKILL.md](.agents/skills/atom-deming-joy-flow-allocator/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 275 字）

### 📄 [.agents/skills/atom-deming-poka-yoke-engineer/SKILL.md](.agents/skills/atom-deming-poka-yoke-engineer/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 248 字）

### 📄 [.agents/skills/atom-deming-quality-sopk-learner/SKILL.md](.agents/skills/atom-deming-quality-sopk-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 255 字）

### 📄 [.agents/skills/atom-deming-sopk-attribution/SKILL.md](.agents/skills/atom-deming-sopk-attribution/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atom-falcon-legal-vault-decadal-evolver/SKILL.md](.agents/skills/atom-falcon-legal-vault-decadal-evolver/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 268 字）

### 📄 [.agents/skills/atom-falcon-precedent-caselaw-analyst/SKILL.md](.agents/skills/atom-falcon-precedent-caselaw-analyst/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 231 字）

### 📄 [.agents/skills/atom-falcon-regulatory-moat-architect/SKILL.md](.agents/skills/atom-falcon-regulatory-moat-architect/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atom-falcon-statute-legislative-learner/SKILL.md](.agents/skills/atom-falcon-statute-legislative-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 252 字）

### 📄 [.agents/skills/atom-josef-data-diagram-artisan/SKILL.md](.agents/skills/atom-josef-data-diagram-artisan/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 262 字）

### 📄 [.agents/skills/atom-josef-info-hierarchy-visualizer/SKILL.md](.agents/skills/atom-josef-info-hierarchy-visualizer/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 239 字）

### 📄 [.agents/skills/atom-josef-senior-accessibility-visuals/SKILL.md](.agents/skills/atom-josef-senior-accessibility-visuals/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 296 字）

### 📄 [.agents/skills/atom-josef-typography-optical-engine/SKILL.md](.agents/skills/atom-josef-typography-optical-engine/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 250 字）

### 📄 [.agents/skills/atom-josef-visual-aesthetics-learner/SKILL.md](.agents/skills/atom-josef-visual-aesthetics-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 262 字）

### 📄 [.agents/skills/atom-kage-decadal-audit-evolver/SKILL.md](.agents/skills/atom-kage-decadal-audit-evolver/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 240 字）

### 📄 [.agents/skills/atom-kage-learning-clutch-judge/SKILL.md](.agents/skills/atom-kage-learning-clutch-judge/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 271 字）

### 📄 [.agents/skills/atom-kage-synaptic-metabolic-learner/SKILL.md](.agents/skills/atom-kage-synaptic-metabolic-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atom-kage-vault-hypothesis-reflector/SKILL.md](.agents/skills/atom-kage-vault-hypothesis-reflector/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atom-kage-walk-reflector/SKILL.md](.agents/skills/atom-kage-walk-reflector/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 281 字）

### 📄 [.agents/skills/atom-linus-kernel-evolution-learner/SKILL.md](.agents/skills/atom-linus-kernel-evolution-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 257 字）

### 📄 [.agents/skills/atom-neo-ergonomic-spin-tester/SKILL.md](.agents/skills/atom-neo-ergonomic-spin-tester/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 261 字）

### 📄 [.agents/skills/atom-neo-frontend-tech-evaluator/SKILL.md](.agents/skills/atom-neo-frontend-tech-evaluator/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 291 字）

### 📄 [.agents/skills/atom-neo-frontend-vault-evolver/SKILL.md](.agents/skills/atom-neo-frontend-vault-evolver/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 255 字）

### 📄 [.agents/skills/atom-neo-web-vitals-autophagy/SKILL.md](.agents/skills/atom-neo-web-vitals-autophagy/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 288 字）

### 📄 [.agents/skills/atom-taste-antislop-gatekeeper/SKILL.md](.agents/skills/atom-taste-antislop-gatekeeper/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 278 字）

### 📄 [.agents/skills/atom-taste-hyperlocal-design-system/SKILL.md](.agents/skills/atom-taste-hyperlocal-design-system/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 267 字）

### 📄 [.agents/skills/atom-taylor-marketing-psychology-learner/SKILL.md](.agents/skills/atom-taylor-marketing-psychology-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 238 字）

### 📄 [.agents/skills/atom-yuki-autonomous-executive-learner/SKILL.md](.agents/skills/atom-yuki-autonomous-executive-learner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 269 字）

### 📄 [.agents/skills/atoms/atom-closing-gamification-xp/SKILL.md](.agents/skills/atoms/atom-closing-gamification-xp/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 317 字）

### 📄 [.agents/skills/atoms/atom-closing-git-security-gate/SKILL.md](.agents/skills/atoms/atom-closing-git-security-gate/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 278 字）

### 📄 [.agents/skills/atoms/atom-cognition-artifact-compiler/SKILL.md](.agents/skills/atoms/atom-cognition-artifact-compiler/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 330 字）

### 📄 [.agents/skills/atoms/atom-cognition-vault-auditor/SKILL.md](.agents/skills/atoms/atom-cognition-vault-auditor/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 308 字）

### 📄 [.agents/skills/atoms/atom-colab-session-guardian/SKILL.md](.agents/skills/atoms/atom-colab-session-guardian/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 280 字）

### 📄 [.agents/skills/atoms/atom-colab-task-dispatcher/SKILL.md](.agents/skills/atoms/atom-colab-task-dispatcher/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 301 字）

### 📄 [.agents/skills/atoms/atom-deming-pokayoke-joy/SKILL.md](.agents/skills/atoms/atom-deming-pokayoke-joy/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 282 字）

### 📄 [.agents/skills/atoms/atom-deming-redbead-funnel/SKILL.md](.agents/skills/atoms/atom-deming-redbead-funnel/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 279 字）

### 📄 [.agents/skills/atoms/atom-gentle-optical-tokens/SKILL.md](.agents/skills/atoms/atom-gentle-optical-tokens/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 224 字）

### 📄 [.agents/skills/atoms/atom-gentle-tremor-guard/SKILL.md](.agents/skills/atoms/atom-gentle-tremor-guard/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 227 字）

### 📄 [.agents/skills/atoms/atom-kage-clout-tea/SKILL.md](.agents/skills/atoms/atom-kage-clout-tea/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 234 字）

### 📄 [.agents/skills/atoms/atom-learning-autonomous-navigator/SKILL.md](.agents/skills/atoms/atom-learning-autonomous-navigator/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 208 字）

### 📄 [.agents/skills/atoms/atom-learning-decadal-conflict-auditor/SKILL.md](.agents/skills/atoms/atom-learning-decadal-conflict-auditor/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 206 字）

### 📄 [.agents/skills/atoms/atom-learning-prm-step-verifier/SKILL.md](.agents/skills/atoms/atom-learning-prm-step-verifier/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 219 字）

### 📄 [.agents/skills/atoms/atom-learning-spin-tone-discriminator/SKILL.md](.agents/skills/atoms/atom-learning-spin-tone-discriminator/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 202 字）

### 📄 [.agents/skills/atoms/atom-linus-compute-architecture/SKILL.md](.agents/skills/atoms/atom-linus-compute-architecture/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 254 字）

### 📄 [.agents/skills/atoms/atom-linus-db-cache-concurrency/SKILL.md](.agents/skills/atoms/atom-linus-db-cache-concurrency/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 241 字）

### 📄 [.agents/skills/atoms/atom-linus-network-transport/SKILL.md](.agents/skills/atoms/atom-linus-network-transport/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 246 字）

### 📄 [.agents/skills/atoms/atom-linus-security-sandbox/SKILL.md](.agents/skills/atoms/atom-linus-security-sandbox/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 263 字）

### 📄 [.agents/skills/atoms/atom-onboarding-office-scaffolder/SKILL.md](.agents/skills/atoms/atom-onboarding-office-scaffolder/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 293 字）

### 📄 [.agents/skills/atoms/atom-onboarding-roster-sync/SKILL.md](.agents/skills/atoms/atom-onboarding-roster-sync/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 268 字）

### 📄 [.agents/skills/atoms/atom-persona-concentric-compiler/SKILL.md](.agents/skills/atoms/atom-persona-concentric-compiler/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 304 字）

### 📄 [.agents/skills/atoms/atom-persona-utterance-miner/SKILL.md](.agents/skills/atoms/atom-persona-utterance-miner/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 272 字）

### 📄 [.agents/skills/atoms/atom-radar-edge-quantizer/SKILL.md](.agents/skills/atoms/atom-radar-edge-quantizer/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 326 字）

### 📄 [.agents/skills/atoms/atom-radar-first-principles/SKILL.md](.agents/skills/atoms/atom-radar-first-principles/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 261 字）

### 📄 [.agents/skills/atoms/atom-reverse-protocol-auditor/SKILL.md](.agents/skills/atoms/atom-reverse-protocol-auditor/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 307 字）

### 📄 [.agents/skills/atoms/atom-reverse-sandbox-triage/SKILL.md](.agents/skills/atoms/atom-reverse-sandbox-triage/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 300 字）

### 📄 [.agents/skills/atoms/atom-shadow-circadian-guardian/SKILL.md](.agents/skills/atoms/atom-shadow-circadian-guardian/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 258 字）

### 📄 [.agents/skills/atoms/atom-shadow-episodic-vault/SKILL.md](.agents/skills/atoms/atom-shadow-episodic-vault/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 290 字）

### 📄 [.agents/skills/atoms/atom-slimming-4d-dispatcher/SKILL.md](.agents/skills/atoms/atom-slimming-4d-dispatcher/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 269 字）

### 📄 [.agents/skills/atoms/atom-slimming-working-card/SKILL.md](.agents/skills/atoms/atom-slimming-working-card/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 286 字）

### 📄 [.agents/skills/atoms/atom-taylor-four-prism-copy/SKILL.md](.agents/skills/atoms/atom-taylor-four-prism-copy/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 205 字）

### 📄 [.agents/skills/atoms/atom-taylor-ip-meow-marketer/SKILL.md](.agents/skills/atoms/atom-taylor-ip-meow-marketer/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 227 字）

### 📄 [.agents/skills/atoms/atom-threads-telemetry-compass/SKILL.md](.agents/skills/atoms/atom-threads-telemetry-compass/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 207 字）

### 📄 [.agents/skills/atoms/atom-trend-scout/SKILL.md](.agents/skills/atoms/atom-trend-scout/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 227 字）

### 📄 [.agents/skills/atoms/atom-yuki-brand-redline-gate/SKILL.md](.agents/skills/atoms/atom-yuki-brand-redline-gate/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 213 字）

### 📄 [.agents/skills/atoms/atom-yuki-founder-shield/SKILL.md](.agents/skills/atoms/atom-yuki-founder-shield/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 201 字）

### 📄 [.agents/skills/bionic-cognition-compiler/SKILL.md](.agents/skills/bionic-cognition-compiler/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 292 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/bionic-learning-ada/SKILL.md](.agents/skills/bionic-learning-ada/SKILL.md)
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['version']`

### 📄 [.agents/skills/bionic-learning-neo/SKILL.md](.agents/skills/bionic-learning-neo/SKILL.md)
- ⚠️ 技能內文超過 500 行（目前 761 行），建議將理論移至 references/

### 📄 [.agents/skills/bionic-learning-system/SKILL.md](.agents/skills/bionic-learning-system/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 239 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['authorized_by', 'is_master', 'lock_status', 'version']`

### 📄 [.agents/skills/bionic-learning-taylor/SKILL.md](.agents/skills/bionic-learning-taylor/SKILL.md)
- ⚠️ 技能內文超過 500 行（目前 731 行），建議將理論移至 references/

### 📄 [.agents/skills/bionic-self-evolution/SKILL.md](.agents/skills/bionic-self-evolution/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/daily-closing-sop/SKILL.md](.agents/skills/daily-closing-sop/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/google-colab-commander/SKILL.md](.agents/skills/google-colab-commander/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 364 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/hot-trend-scout/SKILL.md](.agents/skills/hot-trend-scout/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 332 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/inspiring-moments/SKILL.md](.agents/skills/inspiring-moments/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 264 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['author', 'authorized_by', 'role_key', 'verified_by', 'version']`

### 📄 [.agents/skills/one-shot-photo-marketer/SKILL.md](.agents/skills/one-shot-photo-marketer/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/packs/pack-qu-guang-guang/SKILL.md](.agents/skills/packs/pack-qu-guang-guang/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/persona-reverse-engineer/SKILL.md](.agents/skills/persona-reverse-engineer/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/polaris-cabinet-onboarding/SKILL.md](.agents/skills/polaris-cabinet-onboarding/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 232 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/polaris-frontier-radar/SKILL.md](.agents/skills/polaris-frontier-radar/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 296 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['authorized_by', 'role_key', 'version']`

### 📄 [.agents/skills/polaris-gentle-ui/SKILL.md](.agents/skills/polaris-gentle-ui/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 350 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['authorized_by', 'role_key', 'version']`

### 📄 [.agents/skills/polaris-slimming/SKILL.md](.agents/skills/polaris-slimming/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 217 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/rea-reverse-engineer/SKILL.md](.agents/skills/rea-reverse-engineer/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/shadow-soul-memory/SKILL.md](.agents/skills/shadow-soul-memory/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/taste-skill/SKILL.md](.agents/skills/taste-skill/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 904 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version
- ⚠️ frontmatter 最外層含有過渡自訂欄位，應搬入 metadata：`['hooks']`

### 📄 [.agents/skills/threads-autonomous-walker/SKILL.md](.agents/skills/threads-autonomous-walker/SKILL.md)
- ⚠️ description 建議控制在 200 字以內（目前 356 字）
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/threads-growth-auditor/SKILL.md](.agents/skills/threads-growth-auditor/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/threads-publisher/SKILL.md](.agents/skills/threads-publisher/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

### 📄 [.agents/skills/threads-rss-sentinel/SKILL.md](.agents/skills/threads-rss-sentinel/SKILL.md)
- ⚠️ 缺少建議欄位：metadata.owner, metadata.version

---

## ⚠️ 五、工作資料夾殘留垃圾清冊 (Residual Artifacts)

| 殘留類型 | 檔案相對路徑 | 建議動作 |
| :--- | :--- | :--- |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-ice-friction-stripper/scripts/__pycache__](.agents/skills/atom-abacus-ice-friction-stripper/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-ice-friction-stripper/scripts/__pycache__/ice_friction_stripper.cpython-312.pyc](.agents/skills/atom-abacus-ice-friction-stripper/scripts/__pycache__/ice_friction_stripper.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__](.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__/abacus_real_learning.cpython-312.pyc](.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__/abacus_real_learning.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__/macro_compound_learner.cpython-312.pyc](.agents/skills/atom-abacus-macro-compound-learner/scripts/__pycache__/macro_compound_learner.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-munger-inversion-veto/scripts/__pycache__](.agents/skills/atom-abacus-munger-inversion-veto/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-munger-inversion-veto/scripts/__pycache__/munger_inversion_veto.cpython-312.pyc](.agents/skills/atom-abacus-munger-inversion-veto/scripts/__pycache__/munger_inversion_veto.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-munger-vision-moat/scripts/__pycache__](.agents/skills/atom-abacus-munger-vision-moat/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-munger-vision-moat/scripts/__pycache__/munger_vision_moat.cpython-312.pyc](.agents/skills/atom-abacus-munger-vision-moat/scripts/__pycache__/munger_vision_moat.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-negative-float-cashflow/scripts/__pycache__](.agents/skills/atom-abacus-negative-float-cashflow/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-negative-float-cashflow/scripts/__pycache__/negative_float_cashflow.cpython-312.pyc](.agents/skills/atom-abacus-negative-float-cashflow/scripts/__pycache__/negative_float_cashflow.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-abacus-survival-reservoir-opex/scripts/__pycache__](.agents/skills/atom-abacus-survival-reservoir-opex/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-abacus-survival-reservoir-opex/scripts/__pycache__/survival_reservoir_opex.cpython-312.pyc](.agents/skills/atom-abacus-survival-reservoir-opex/scripts/__pycache__/survival_reservoir_opex.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__](.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__/dispatch.cpython-312.pyc](.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__/dispatch.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__/yuki_real_learning.cpython-312.pyc](.agents/skills/atom-yuki-autonomous-executive-learner/scripts/__pycache__/yuki_real_learning.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atoms/atom-persona-concentric-compiler/scripts/__pycache__](.agents/skills/atoms/atom-persona-concentric-compiler/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atoms/atom-persona-concentric-compiler/scripts/__pycache__/concentric_compiler.cpython-312.pyc](.agents/skills/atoms/atom-persona-concentric-compiler/scripts/__pycache__/concentric_compiler.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atoms/atom-persona-utterance-miner/scripts/__pycache__](.agents/skills/atoms/atom-persona-utterance-miner/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atoms/atom-persona-utterance-miner/scripts/__pycache__/utterance_miner.cpython-312.pyc](.agents/skills/atoms/atom-persona-utterance-miner/scripts/__pycache__/utterance_miner.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atoms/atom-pricing-5d-calculator/scripts/__pycache__](.agents/skills/atoms/atom-pricing-5d-calculator/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atoms/atom-pricing-5d-calculator/scripts/__pycache__/pricing_5d_calculator.cpython-312.pyc](.agents/skills/atoms/atom-pricing-5d-calculator/scripts/__pycache__/pricing_5d_calculator.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/atoms/atom-product-trio-scaffolder/scripts/__pycache__](.agents/skills/atoms/atom-product-trio-scaffolder/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/atoms/atom-product-trio-scaffolder/scripts/__pycache__/product_trio_scaffolder.cpython-312.pyc](.agents/skills/atoms/atom-product-trio-scaffolder/scripts/__pycache__/product_trio_scaffolder.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/bionic-cognition-compiler/scripts/__pycache__](.agents/skills/bionic-cognition-compiler/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-cognition-compiler/scripts/__pycache__/cognition_compiler_cli.cpython-312.pyc](.agents/skills/bionic-cognition-compiler/scripts/__pycache__/cognition_compiler_cli.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/bionic-learning-system/bionic_core/__pycache__](.agents/skills/bionic-learning-system/bionic_core/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/cycle_ledger.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/cycle_ledger.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/enforce.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/enforce.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/evidence_gate.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/evidence_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/founder_auth.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/founder_auth.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/perceive_web.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/perceive_web.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/rule_store.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/rule_store.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/bionic-learning-system/bionic_core/__pycache__/rule_store.py.cpython-312.pyc](.agents/skills/bionic-learning-system/bionic_core/__pycache__/rule_store.py.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/hot-trend-scout/scripts/__pycache__](.agents/skills/hot-trend-scout/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/hot-trend-scout/scripts/__pycache__/scan_taiwan_trends.cpython-312.pyc](.agents/skills/hot-trend-scout/scripts/__pycache__/scan_taiwan_trends.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/threads-growth-auditor/scripts/__pycache__](.agents/skills/threads-growth-auditor/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/threads-growth-auditor/scripts/__pycache__/bionic_closed_loop_gatekeeper.cpython-312.pyc](.agents/skills/threads-growth-auditor/scripts/__pycache__/bionic_closed_loop_gatekeeper.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/threads-growth-auditor/scripts/__pycache__/_common.cpython-312.pyc](.agents/skills/threads-growth-auditor/scripts/__pycache__/_common.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [.agents/skills/threads-rss-sentinel/scripts/__pycache__](.agents/skills/threads-rss-sentinel/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [.agents/skills/threads-rss-sentinel/scripts/__pycache__/rss_sentinel.cpython-312.pyc](.agents/skills/threads-rss-sentinel/scripts/__pycache__/rss_sentinel.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/__pycache__](00-00_Gamification_Engine/__pycache__) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_CFO_Abacus/scripts/__pycache__](00-00_Gamification_Engine/Office_of_the_CFO_Abacus/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_CFO_Abacus/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_CFO_Abacus/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_CMO_Taylor/scripts/__pycache__](00-00_Gamification_Engine/Office_of_the_CMO_Taylor/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_CMO_Taylor/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_CMO_Taylor/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_CMO_Taylor/tools/__pycache__](00-00_Gamification_Engine/Office_of_the_CMO_Taylor/tools/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_CMO_Taylor/tools/__pycache__/taylor_omnichannel_launcher.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_CMO_Taylor/tools/__pycache__/taylor_omnichannel_launcher.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/__pycache__](00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/__pycache__/three_gates_auditor.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/__pycache__/three_gates_auditor.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_CVO_Josef/scripts/__pycache__](00-00_Gamification_Engine/Office_of_the_CVO_Josef/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_CVO_Josef/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_CVO_Josef/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-00_Gamification_Engine/Office_of_the_Scout_Ada/scripts/__pycache__](00-00_Gamification_Engine/Office_of_the_Scout_Ada/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/Office_of_the_Scout_Ada/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](00-00_Gamification_Engine/Office_of_the_Scout_Ada/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/__pycache__/cross_vault_attention_router.cpython-312.pyc](00-00_Gamification_Engine/__pycache__/cross_vault_attention_router.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/__pycache__/email_manager.cpython-312.pyc](00-00_Gamification_Engine/__pycache__/email_manager.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/__pycache__/polaris_5d_pricing_engine.cpython-312.pyc](00-00_Gamification_Engine/__pycache__/polaris_5d_pricing_engine.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-00_Gamification_Engine/__pycache__/polaris_workspace_hub.cpython-312.pyc](00-00_Gamification_Engine/__pycache__/polaris_workspace_hub.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.bak) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/01_Meow_Threads_Codex.md.bak](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/01_Meow_Threads_Codex.md.bak) | 刪除或移至 _archive/ |
| 殘留檔案 (*.bak) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/persona.md.bak](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/persona.md.bak) | 刪除或移至 _archive/ |
| 殘留檔案 (*.bak) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/threads-autonomous-walker_SKILL.md.bak](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/threads-autonomous-walker_SKILL.md.bak) | 刪除或移至 _archive/ |
| 殘留檔案 (*.bak) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/threads-rss-sentinel_SKILL.md.bak](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scratch/backups/20261208_meow_revision/threads-rss-sentinel_SKILL.md.bak) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/auto_image_engine.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/auto_image_engine.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/character_dna_engine.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/character_dna_engine.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/data_integrity_guard.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/data_integrity_guard.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/feedback_loop.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/feedback_loop.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/friend_ledger.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/friend_ledger.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/image_hash_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/image_hash_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/interaction_safety_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/interaction_safety_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/k_slot_rotator.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/k_slot_rotator.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/reciprocal_visitor.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/reciprocal_visitor.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/service_truth_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/service_truth_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/smart_comment_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/smart_comment_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/text_hash_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/text_hash_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/threads_publisher.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/threads_publisher.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/topic_safety_gate.cpython-312.pyc](00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/__pycache__/topic_safety_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__](00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/auth_google_business.cpython-312.pyc](00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/auth_google_business.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/autopilot_google_business.cpython-312.pyc](00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/autopilot_google_business.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/publish_post_gbp.cpython-312.pyc](00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/publish_post_gbp.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/send_post_via_webhook.cpython-312.pyc](00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/__pycache__/send_post_via_webhook.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-10_New_Immigrant_Empowerment/00-10-05_No_Cloth_Island_Campaign/__pycache__](00-10_New_Immigrant_Empowerment/00-10-05_No_Cloth_Island_Campaign/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-10_New_Immigrant_Empowerment/00-10-05_No_Cloth_Island_Campaign/__pycache__/run_no_cloth_threads_scheduler.cpython-312.pyc](00-10_New_Immigrant_Empowerment/00-10-05_No_Cloth_Island_Campaign/__pycache__/run_no_cloth_threads_scheduler.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [00-12_Quality_Assurance_and_Control/scripts/__pycache__](00-12_Quality_Assurance_and_Control/scripts/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [00-12_Quality_Assurance_and_Control/scripts/__pycache__/joy_in_work_engine.cpython-312.pyc](00-12_Quality_Assurance_and_Control/scripts/__pycache__/joy_in_work_engine.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [scratch/__pycache__](scratch/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scratch/__pycache__/generate_mapping_table.cpython-312.pyc](scratch/__pycache__/generate_mapping_table.cpython-312.pyc) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [scripts/__pycache__](scripts/__pycache__) | 刪除或移至 _archive/ |
| __pycache__ 快取資料夾 | [scripts/research/__pycache__](scripts/research/__pycache__) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/apply_rule_store_patch.cpython-312.pyc](scripts/research/__pycache__/apply_rule_store_patch.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/round_60_audit.cpython-312.pyc](scripts/research/__pycache__/round_60_audit.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/round_63_research.cpython-312.pyc](scripts/research/__pycache__/round_63_research.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/round_66_fix.cpython-312.pyc](scripts/research/__pycache__/round_66_fix.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/round_66_research.cpython-312.pyc](scripts/research/__pycache__/round_66_research.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/round_75_replaces.cpython-312.pyc](scripts/research/__pycache__/round_75_replaces.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/research/__pycache__/rule_store_patch_test.cpython-312.pyc](scripts/research/__pycache__/rule_store_patch_test.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc](scripts/__pycache__/bionic_knowledge_gate.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/build_all_proposals.cpython-312.pyc](scripts/__pycache__/build_all_proposals.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/build_bionic_proposals.cpython-312.pyc](scripts/__pycache__/build_bionic_proposals.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/cabinet_inventory.cpython-312.pyc](scripts/__pycache__/cabinet_inventory.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/claude_relay.cpython-312.pyc](scripts/__pycache__/claude_relay.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/cognitive_slimming_engine.cpython-312.pyc](scripts/__pycache__/cognitive_slimming_engine.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/generate_atom_proposals.cpython-312.pyc](scripts/__pycache__/generate_atom_proposals.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/rebuild_bionic_perfect.cpython-312.pyc](scripts/__pycache__/rebuild_bionic_perfect.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/rule_diff_check.cpython-312.pyc](scripts/__pycache__/rule_diff_check.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/run_cases.cpython-312.pyc](scripts/__pycache__/run_cases.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/skill_scanner.cpython-312.pyc](scripts/__pycache__/skill_scanner.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/tg_approval.cpython-312.pyc](scripts/__pycache__/tg_approval.cpython-312.pyc) | 刪除或移至 _archive/ |
| 殘留檔案 (*.pyc) | [scripts/__pycache__/verify_opinions_fields.cpython-312.pyc](scripts/__pycache__/verify_opinions_fields.cpython-312.pyc) | 刪除或移至 _archive/ |
