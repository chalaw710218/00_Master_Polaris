# 📊 極星技能使用帳本 (Polaris Skill Usage Ledger)

> 💡 **帳本定位**：依據 Antigravity 全量對話日誌 (`transcript.jsonl`)，以「對話 (Conversation)」為單位，客觀遙測各技能之真實被調用頻率、最後活躍日期與負責首長。
> 
> 🛡️ **計數與淘汰憲則 (Founder Pinshuo Protocol)**：
> 1. **對話去重原則**：同一段對話內多次調用同技能僅計為 1 次對話數，防止單次對話重複讀取造成數據膨脹。
> 2. **純調用認列**：僅統計以 `read_file` 載入 `SKILL.md` 之執行行為（自主進化之 `edit_file` 不計入）。
> 3. **整頓期隔離**：2026-11-24 至 2026-11-28 為全宇宙技能整頓重構期，此期間之調用另列一欄，不計入正式使用次數。
> 4. **淘汰規則（先寫入備查，暫不執行）**：
>    - 超過 60 天沒被使用的技能，每月列成清單呈報創辦人（品碩）決定是否封存。
>    - 2026-11-28 剛貼標之 109 個原子技能（atom-*）享有保護寬限期，於 **2027-02-01 前不列入淘汰清單**。

---

## 📈 全局數據總覽

- **現役技能總數**：174 份
- **正式曾使用技能**：45 份 (25.9%)
- **從未正式使用技能**：129 份 (74.1%)
- **對話日誌母體**：243 段對話紀錄（含整頓期排除 24 段，正式對話 219 段）

### 📅 各月份技能調用率（有使用至少一個技能之對話數／總對話數）
> 排除整頓期 (2026-11-24 至 2026-11-28，共 24 段對話)，依月份分開列出：

| 年月份 | 有使用技能對話數 | 總對話數 | 調用覆蓋率 |
| :---: | :---: | :---: | :---: |
| **2026-07** | 0 | 1 | 0.0% |
| **2026-08** | 0 | 2 | 0.0% |
| **2026-09** | 2 | 6 | 33.3% |
| **2026-10** | 12 | 75 | 16.0% |
| **2026-11** | 6 | 135 | 4.4% |
| **總計 (正式)** | **20** | **219** | **9.1%** |

### 🏷️ 技能類別調用比例（正式使用對話數）

| 類別 | 正式使用對話數 | 調用次數佔比 | 現役技能數 | 技能數佔比 |
| :--- | :---: | :---: | :---: | :---: |
| **學習類技能** (bionic-* / atom-*-learner) | **44 次** | **41.1%** | 37 份 | 21.3% |
| **業務類技能** (行銷 / 發布 / 定價 / 營運 / 逆向) | **63 次** | **58.9%** | 137 份 | 78.7% |
| **合計** | **107 次** | **100.0%** | 174 份 | 100.0% |

---

## 🏆 正式使用技能排行榜（已排序）

| 排名 | 技能名稱 | 正式使用次數（對話數） | 整頓期次數 (11/24-11/28) | 最後正式使用日期 | 負責閣員 | 類別 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `facebook-publisher` | **7** | 1 | 2026-11-21 | 林納斯 | 業務類 |
| 2 | `threads-publisher` | **6** | 0 | 2026-11-22 | 全域 | 業務類 |
| 3 | `bionic-learning-system` | **5** | 1 | 2026-11-21 | 全域 | 學習類 |
| 4 | `bionic-self-evolution` | **5** | 0 | 2026-11-13 | 全域 | 學習類 |
| 5 | `bionic-learning-yuki` | **4** | 0 | 2026-11-21 | 雪 | 學習類 |
| 6 | `bionic-learning-linus` | **4** | 0 | 2026-11-13 | 林納斯 | 學習類 |
| 7 | `threads-autonomous-walker` | **3** | 0 | 2026-11-23 | 全域 | 業務類 |
| 8 | `daily-closing-sop` | **3** | 1 | 2026-11-22 | 全域 | 業務類 |
| 9 | `bionic-learning-deming` | **3** | 1 | 2026-11-19 | 戴明 | 學習類 |
| 10 | `shadow-soul-memory` | **3** | 0 | 2026-11-14 | 全域 | 業務類 |
| 11 | `polaris-forensic-investigator` | **3** | 0 | 2026-11-13 | 全域 | 業務類 |
| 12 | `persona-reverse-engineer` | **3** | 0 | 2026-11-13 | 全域 | 業務類 |
| 13 | `bionic-learning-taylor` | **3** | 0 | 2026-11-13 | 泰勒絲 | 學習類 |
| 14 | `bionic-learning-raven` | **3** | 0 | 2026-11-13 | 渡鴉 | 學習類 |
| 15 | `rea-reverse-engineer` | **2** | 0 | 2026-11-23 | 全域 | 業務類 |
| 16 | `atom-yuki-autonomous-executive-learner` | **2** | 1 | 2026-11-20 | 雪 | 學習類 |
| 17 | `polaris-poster-artisan` | **2** | 1 | 2026-11-19 | 約瑟夫 | 業務類 |
| 18 | `polaris-cabinet-onboarding` | **2** | 0 | 2026-11-19 | 全域 | 業務類 |
| 19 | `google-colab-commander` | **2** | 0 | 2026-11-18 | 全域 | 業務類 |
| 20 | `polaris-motion-reels` | **2** | 0 | 2026-11-16 | 影 | 業務類 |
| 21 | `bionic-learning-kage` | **2** | 1 | 2026-11-14 | 影 | 學習類 |
| 22 | `threads-rss-sentinel` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 23 | `threads-growth-auditor` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 24 | `sharp-groupbuy-analyzer` | **2** | 1 | 2026-11-13 | 泰勒絲 | 業務類 |
| 25 | `polaris-productization-master` | **2** | 0 | 2026-11-13 | 雪 | 業務類 |
| 26 | `polaris-flywheel-orchestrator` | **2** | 0 | 2026-11-13 | 雪 | 業務類 |
| 27 | `polaris-5d-pricing-engine` | **2** | 0 | 2026-11-13 | 算盤 | 業務類 |
| 28 | `one-shot-photo-marketer` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 29 | `hot-trend-scout` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 30 | `design-taste-frontend` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 31 | `bionic-learning-neo` | **2** | 0 | 2026-11-13 | 尼奧 | 學習類 |
| 32 | `bionic-learning-josef` | **2** | 0 | 2026-11-13 | 約瑟夫 | 學習類 |
| 33 | `bionic-learning-falcon` | **2** | 2 | 2026-11-13 | 雪柔 | 學習類 |
| 34 | `bionic-learning-abacus` | **2** | 0 | 2026-11-13 | 算盤 | 學習類 |
| 35 | `bionic-cognition-compiler` | **2** | 0 | 2026-11-13 | 全域 | 學習類 |
| 36 | `atom-kage-walk-reflector` | **1** | 0 | 2026-11-16 | 影 | 學習類 |
| 37 | `atom-kage-vault-hypothesis-reflector` | **1** | 0 | 2026-11-16 | 影 | 學習類 |
| 38 | `polaris-slimming` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 39 | `polaris-gentle-ui` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 40 | `polaris-frontier-radar` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 41 | `polaris-course-master` | **1** | 0 | 2026-11-13 | 雪 | 業務類 |
| 42 | `polaris-client-architect` | **1** | 0 | 2026-11-13 | 尼奧 | 業務類 |
| 43 | `lifebutler-care-artisan` | **1** | 0 | 2026-11-13 | 雪 | 業務類 |
| 44 | `inspiring-moments` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 45 | `bionic-learning-ada` | **1** | 1 | 2026-11-13 | 艾達 | 學習類 |

---

## 🧊 從未正式使用之技能清單（待觀察／寬限期中）

| 序號 | 技能名稱 | 整頓期次數 | 最後接觸日期 | 負責閣員 | 類別 | 狀態 / 淘汰寬限期說明 |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `atom-abacus-ice-friction-stripper` | 1 | 2026-11-25 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 2 | `atom-kage-synaptic-metabolic-learner` | 1 | 2026-11-24 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 3 | `atom-supplychain-tactical-negotiator` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 4 | `atom-falcon-statute-legislative-learner` | 0 | 無紀錄 | 雪柔 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 5 | `atom-falcon-regulatory-moat-architect` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 6 | `atom-falcon-precedent-caselaw-analyst` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 7 | `atom-falcon-legal-vault-decadal-evolver` | 0 | 無紀錄 | 雪柔 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 8 | `atom-yuki-strategic-arbitrator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 9 | `atom-yuki-hyperlocal-artisan` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 10 | `atom-yuki-founder-shield` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 11 | `atom-yuki-cabinet-orchestrator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 12 | `atom-yuki-brand-redline-gate` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 13 | `atom-slimming-working-card` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 14 | `atom-product-trio-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 15 | `atom-persona-utterance-miner` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 16 | `atom-persona-concentric-compiler` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 17 | `atom-onboarding-roster-sync` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 18 | `atom-onboarding-office-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 19 | `atom-flywheel-launch-cockpit` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 20 | `atom-flywheel-event-router` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 21 | `atom-evolution-meta-mutator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 22 | `atom-course-syllabus-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 23 | `atom-course-enrollment-pipeline` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 24 | `atom-closing-gamification-xp` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 25 | `atom-care-order-dispatcher` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 26 | `atom-trend-scout` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 27 | `atom-radar-first-principles` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 28 | `atom-radar-edge-quantizer` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 29 | `atom-photo-classifier` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 30 | `atom-ada-research-dossier-evolver` | 0 | 無紀錄 | 艾達 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 31 | `atom-ada-frontier-paper-evaluator` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 32 | `atom-ada-efficient-inference-scout` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 33 | `atom-ada-agentic-paradigm-researcher` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 34 | `atom-trend-visual-parody` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 35 | `atom-taste-hyperlocal-design-system` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 36 | `atom-taste-antislop-gatekeeper` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 37 | `atom-poster-grid-architect` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 38 | `atom-motion-overlay-safezone` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 39 | `atom-motion-camera-engine` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 40 | `atom-josef-visual-aesthetics-learner` | 0 | 無紀錄 | 約瑟夫 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 41 | `atom-josef-typography-optical-engine` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 42 | `atom-josef-senior-accessibility-visuals` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 43 | `atom-josef-info-hierarchy-visualizer` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 44 | `atom-josef-data-diagram-artisan` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 45 | `atom-care-telehealth-card` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 46 | `atom-supplychain-layer-deconstructor` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 47 | `atom-pricing-bulletproof-clause` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 48 | `atom-pricing-5d-calculator` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 49 | `atom-groupbuy-cost-auditor` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 50 | `atom-abacus-survival-reservoir-opex` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 51 | `atom-abacus-negative-float-cashflow` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 52 | `atom-abacus-munger-vision-moat` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 53 | `atom-abacus-munger-inversion-veto` | 0 | 無紀錄 | 算盤 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 54 | `atom-abacus-macro-compound-learner` | 0 | 無紀錄 | 算盤 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 55 | `atom-raven-shadow-finance-forensics` | 0 | 無紀錄 | 渡鴉 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 56 | `atom-raven-investigative-mind-evolver` | 0 | 無紀錄 | 渡鴉 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 57 | `atom-raven-deep-barrier-breaker` | 0 | 無紀錄 | 渡鴉 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 58 | `atom-raven-causal-nexus-tracer` | 0 | 無紀錄 | 渡鴉 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 59 | `atom-forensic-ubo-asymmetry` | 0 | 無紀錄 | 渡鴉 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 60 | `atom-forensic-judicial-audit` | 0 | 無紀錄 | 渡鴉 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 61 | `atom-threads-trio-crafter` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 62 | `atom-taylor-marketing-psychology-learner` | 0 | 無紀錄 | 泰勒絲 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 63 | `atom-taylor-ip-meow-marketer` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 64 | `atom-taylor-funnel-telemetry` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 65 | `atom-taylor-four-prism-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 66 | `atom-taylor-campaign-launchpad` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 67 | `atom-groupbuy-four-prism-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 68 | `atom-event-intel-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 69 | `atom-threads-tree-watcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 70 | `atom-threads-telemetry-compass` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 71 | `atom-threads-post-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 72 | `atom-threads-engine` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 73 | `atom-slimming-4d-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 74 | `atom-reverse-sandbox-triage` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 75 | `atom-reverse-protocol-auditor` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 76 | `atom-linus-security-sandbox` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 77 | `atom-linus-network-transport` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 78 | `atom-linus-kernel-evolution-learner` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 79 | `atom-linus-db-cache-concurrency` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 80 | `atom-linus-compute-architecture` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 81 | `atom-learning-synaptic-equation-engine` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 82 | `atom-learning-spin-tone-discriminator` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 83 | `atom-learning-prm-step-verifier` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 84 | `atom-learning-decadal-conflict-auditor` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 85 | `atom-learning-cognitive-vault-keeper` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 86 | `atom-learning-circuit-breaker-guard` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 87 | `atom-learning-autonomous-navigator` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 88 | `atom-fb-feed-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 89 | `atom-evolution-knowledge-pruner` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 90 | `atom-colab-task-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 91 | `atom-colab-session-guardian` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 92 | `atom-cognition-artifact-compiler` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 93 | `atom-closing-git-security-gate` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 94 | `atom-client-resilient-transport` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 95 | `atom-threads-preflight-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 96 | `atom-product-redteam-audit` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 97 | `atom-poster-print-andon` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 98 | `atom-growth-quality-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 99 | `atom-fb-preflight-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 100 | `atom-deming-sopk-attribution` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 101 | `atom-deming-redbead-funnel` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 102 | `atom-deming-quality-sopk-learner` | 0 | 無紀錄 | 戴明 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 103 | `atom-deming-pokayoke-joy` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 104 | `atom-deming-poka-yoke-engineer` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 105 | `atom-deming-joy-flow-allocator` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 106 | `atom-deming-andon-gatekeeper` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 107 | `atom-cognition-vault-auditor` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 108 | `atom-trend-radar-converter` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 109 | `atom-threads-tea-funnel` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 110 | `atom-threads-rss-watcher` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 111 | `atom-threads-reply-bridge` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 112 | `atom-threads-neighbor-crm` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 113 | `atom-threads-frontdoor` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 114 | `atom-threads-bi-protagonist` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 115 | `atom-shadow-episodic-vault` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 116 | `atom-shadow-circadian-guardian` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 117 | `atom-meow-voice` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 118 | `atom-kage-learning-clutch-judge` | 0 | 無紀錄 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 119 | `atom-kage-decadal-audit-evolver` | 0 | 無紀錄 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 120 | `atom-kage-clout-tea` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 121 | `atom-boss-direct-copy` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 122 | `atom-neo-web-vitals-autophagy` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 123 | `atom-neo-frontend-vault-evolver` | 0 | 無紀錄 | 尼奧 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 124 | `atom-neo-frontend-tech-evaluator` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 125 | `atom-neo-ergonomic-spin-tester` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 126 | `atom-gentle-tremor-guard` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 127 | `atom-gentle-optical-tokens` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 128 | `atom-client-offline-heartbeat` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 129 | `pack-qu-guang-guang` | 0 | 無紀錄 | 全域 | 業務類 | ⚠️ 待月度審定候選 |

---
*本帳本由 `scripts/skill_usage_ledger.py` 自動生成。每日收工 (daily-closing-sop) 時自動更新。*