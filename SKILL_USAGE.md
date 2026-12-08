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
- **正式曾使用技能**：57 份 (32.8%)
- **從未正式使用技能**：117 份 (67.2%)
- **對話日誌母體**：274 段對話紀錄（純整頓期排除 21 段，正式對話 253 段）

### 📅 各月份技能調用率（依讀取／活躍當天月份歸帳；總計採全域對話去重）
> 排除整頓期 (2026-11-24 至 2026-11-28)，依讀取當天月份統計；跨月對話於各活躍月分別計席，總計行採全域不重複對話數：

| 年月份 | 有使用技能對話數 | 總對話數 | 調用覆蓋率 |
| :---: | :---: | :---: | :---: |
| **2026-07** | 0 | 1 | 0.0% |
| **2026-08** | 0 | 2 | 0.0% |
| **2026-09** | 0 | 6 | 0.0% |
| **2026-10** | 12 | 80 | 15.0% |
| **2026-11** | 14 | 156 | 9.0% |
| **2026-12** | 28 | 60 | 46.7% |
| **總計 (正式)** | **41** | **253** | **16.2%** |

### 🏷️ 技能類別調用比例（正式使用對話數）

| 類別 | 正式使用對話數 | 調用次數佔比 | 現役技能數 | 技能數佔比 |
| :--- | :---: | :---: | :---: | :---: |
| **學習類技能** (bionic-* / atom-*-learner) | **81 次** | **50.3%** | 37 份 | 21.3% |
| **業務類技能** (行銷 / 發布 / 定價 / 營運 / 逆向) | **80 次** | **49.7%** | 137 份 | 78.7% |
| **合計** | **161 次** | **100.0%** | 174 份 | 100.0% |

---

## 🏆 正式使用技能排行榜（已排序）

| 排名 | 技能名稱 | 正式使用次數（對話數） | 整頓期次數 (11/24-11/28) | 最後正式使用日期 | 負責閣員 | 類別 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `facebook-publisher` | **9** | 1 | 2026-12-08 | 林納斯 | 業務類 |
| 2 | `bionic-learning-system` | **9** | 1 | 2026-12-08 | 全域 | 學習類 |
| 3 | `bionic-learning-taylor` | **8** | 0 | 2026-12-08 | 泰勒絲 | 學習類 |
| 4 | `threads-publisher` | **7** | 0 | 2026-12-08 | 全域 | 業務類 |
| 5 | `bionic-learning-deming` | **7** | 1 | 2026-12-08 | 戴明 | 學習類 |
| 6 | `threads-growth-auditor` | **6** | 0 | 2026-12-08 | 全域 | 業務類 |
| 7 | `bionic-learning-yuki` | **6** | 0 | 2026-12-08 | 雪 | 學習類 |
| 8 | `bionic-learning-kage` | **6** | 1 | 2026-12-08 | 影 | 學習類 |
| 9 | `bionic-learning-josef` | **6** | 0 | 2026-12-08 | 約瑟夫 | 學習類 |
| 10 | `bionic-learning-linus` | **5** | 0 | 2026-12-08 | 林納斯 | 學習類 |
| 11 | `bionic-learning-abacus` | **5** | 0 | 2026-12-08 | 芒格 | 學習類 |
| 12 | `bionic-learning-raven` | **5** | 0 | 2026-12-07 | 渡鴉 | 學習類 |
| 13 | `bionic-self-evolution` | **5** | 0 | 2026-11-13 | 全域 | 學習類 |
| 14 | `bionic-learning-falcon` | **4** | 2 | 2026-12-01 | 雪柔 | 學習類 |
| 15 | `threads-autonomous-walker` | **3** | 0 | 2026-12-08 | 全域 | 業務類 |
| 16 | `daily-closing-sop` | **3** | 1 | 2026-12-08 | 全域 | 業務類 |
| 17 | `bionic-learning-neo` | **3** | 0 | 2026-12-08 | 尼奧 | 學習類 |
| 18 | `atom-yuki-autonomous-executive-learner` | **3** | 1 | 2026-12-08 | 雪 | 學習類 |
| 19 | `polaris-forensic-investigator` | **3** | 0 | 2026-12-03 | 渡鴉 | 業務類 |
| 20 | `shadow-soul-memory` | **3** | 0 | 2026-11-14 | 全域 | 業務類 |
| 21 | `persona-reverse-engineer` | **3** | 0 | 2026-11-13 | 全域 | 業務類 |
| 22 | `threads-rss-sentinel` | **2** | 0 | 2026-12-08 | 全域 | 業務類 |
| 23 | `atom-deming-andon-gatekeeper` | **2** | 0 | 2026-12-08 | 戴明 | 業務類 |
| 24 | `polaris-cabinet-onboarding` | **2** | 0 | 2026-12-07 | 全域 | 業務類 |
| 25 | `bionic-learning-ada` | **2** | 1 | 2026-12-07 | 艾達 | 學習類 |
| 26 | `rea-reverse-engineer` | **2** | 0 | 2026-11-23 | 全域 | 業務類 |
| 27 | `polaris-poster-artisan` | **2** | 1 | 2026-11-19 | 約瑟夫 | 業務類 |
| 28 | `google-colab-commander` | **2** | 0 | 2026-11-18 | 全域 | 業務類 |
| 29 | `polaris-motion-reels` | **2** | 0 | 2026-11-16 | 影 | 業務類 |
| 30 | `sharp-groupbuy-analyzer` | **2** | 1 | 2026-11-13 | 泰勒絲 | 業務類 |
| 31 | `polaris-productization-master` | **2** | 0 | 2026-11-13 | 雪 | 業務類 |
| 32 | `polaris-flywheel-orchestrator` | **2** | 0 | 2026-11-13 | 雪 | 業務類 |
| 33 | `polaris-5d-pricing-engine` | **2** | 0 | 2026-11-13 | 芒格 | 業務類 |
| 34 | `one-shot-photo-marketer` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 35 | `hot-trend-scout` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 36 | `design-taste-frontend` | **2** | 0 | 2026-11-13 | 全域 | 業務類 |
| 37 | `bionic-cognition-compiler` | **2** | 0 | 2026-11-13 | 全域 | 學習類 |
| 38 | `atom-neo-frontend-vault-evolver` | **1** | 0 | 2026-12-08 | 尼奧 | 學習類 |
| 39 | `polaris-slimming` | **1** | 0 | 2026-12-07 | 全域 | 業務類 |
| 40 | `atom-taylor-marketing-psychology-learner` | **1** | 0 | 2026-12-07 | 泰勒絲 | 學習類 |
| 41 | `atom-taylor-ip-meow-marketer` | **1** | 0 | 2026-12-07 | 影 | 業務類 |
| 42 | `atom-closing-git-security-gate` | **1** | 0 | 2026-12-07 | 林納斯 | 業務類 |
| 43 | `atom-closing-gamification-xp` | **1** | 0 | 2026-12-07 | 雪 | 業務類 |
| 44 | `atom-raven-causal-nexus-tracer` | **1** | 0 | 2026-12-03 | 渡鴉 | 業務類 |
| 45 | `atom-raven-shadow-finance-forensics` | **1** | 0 | 2026-11-29 | 渡鴉 | 業務類 |
| 46 | `atom-raven-investigative-mind-evolver` | **1** | 0 | 2026-11-29 | 渡鴉 | 學習類 |
| 47 | `atom-raven-deep-barrier-breaker` | **1** | 0 | 2026-11-29 | 渡鴉 | 業務類 |
| 48 | `atom-forensic-ubo-asymmetry` | **1** | 0 | 2026-11-29 | 渡鴉 | 業務類 |
| 49 | `atom-forensic-judicial-audit` | **1** | 0 | 2026-11-29 | 渡鴉 | 業務類 |
| 50 | `atom-kage-walk-reflector` | **1** | 0 | 2026-11-16 | 影 | 學習類 |
| 51 | `atom-kage-vault-hypothesis-reflector` | **1** | 0 | 2026-11-16 | 影 | 學習類 |
| 52 | `polaris-gentle-ui` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 53 | `polaris-frontier-radar` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |
| 54 | `polaris-course-master` | **1** | 0 | 2026-11-13 | 雪 | 業務類 |
| 55 | `polaris-client-architect` | **1** | 0 | 2026-11-13 | 尼奧 | 業務類 |
| 56 | `lifebutler-care-artisan` | **1** | 0 | 2026-11-13 | 雪 | 業務類 |
| 57 | `inspiring-moments` | **1** | 0 | 2026-11-13 | 全域 | 業務類 |

---

## 🧊 從未正式使用之技能清單（待觀察／寬限期中）

| 序號 | 技能名稱 | 整頓期次數 | 最後接觸日期 | 負責閣員 | 類別 | 狀態 / 淘汰寬限期說明 |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `atom-flywheel-event-router` | 1 | 2026-11-25 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 2 | `atom-abacus-ice-friction-stripper` | 1 | 2026-11-25 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 3 | `atom-poster-grid-architect` | 1 | 2026-11-25 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 4 | `atom-poster-print-andon` | 1 | 2026-11-25 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 5 | `atom-kage-synaptic-metabolic-learner` | 1 | 2026-11-24 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 6 | `atom-supplychain-tactical-negotiator` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 7 | `atom-falcon-statute-legislative-learner` | 0 | 無紀錄 | 雪柔 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 8 | `atom-falcon-regulatory-moat-architect` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 9 | `atom-falcon-precedent-caselaw-analyst` | 0 | 無紀錄 | 雪柔 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 10 | `atom-falcon-legal-vault-decadal-evolver` | 0 | 無紀錄 | 雪柔 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 11 | `atom-yuki-strategic-arbitrator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 12 | `atom-yuki-hyperlocal-artisan` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 13 | `atom-yuki-founder-shield` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 14 | `atom-yuki-cabinet-orchestrator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 15 | `atom-yuki-brand-redline-gate` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 16 | `atom-slimming-working-card` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 17 | `atom-product-trio-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 18 | `atom-persona-utterance-miner` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 19 | `atom-persona-concentric-compiler` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 20 | `atom-onboarding-roster-sync` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 21 | `atom-onboarding-office-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 22 | `atom-flywheel-launch-cockpit` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 23 | `atom-evolution-meta-mutator` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 24 | `atom-course-syllabus-scaffolder` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 25 | `atom-course-enrollment-pipeline` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 26 | `atom-care-order-dispatcher` | 0 | 無紀錄 | 雪 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 27 | `atom-supplychain-layer-deconstructor` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 28 | `atom-pricing-bulletproof-clause` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 29 | `atom-pricing-5d-calculator` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 30 | `atom-groupbuy-cost-auditor` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 31 | `atom-abacus-survival-reservoir-opex` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 32 | `atom-abacus-negative-float-cashflow` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 33 | `atom-abacus-munger-vision-moat` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 34 | `atom-abacus-munger-inversion-veto` | 0 | 無紀錄 | 芒格 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 35 | `atom-abacus-macro-compound-learner` | 0 | 無紀錄 | 芒格 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 36 | `atom-trend-scout` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 37 | `atom-radar-first-principles` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 38 | `atom-radar-edge-quantizer` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 39 | `atom-photo-classifier` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 40 | `atom-ada-research-dossier-evolver` | 0 | 無紀錄 | 艾達 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 41 | `atom-ada-frontier-paper-evaluator` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 42 | `atom-ada-efficient-inference-scout` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 43 | `atom-ada-agentic-paradigm-researcher` | 0 | 無紀錄 | 艾達 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 44 | `atom-trend-visual-parody` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 45 | `atom-taste-hyperlocal-design-system` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 46 | `atom-taste-antislop-gatekeeper` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 47 | `atom-motion-overlay-safezone` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 48 | `atom-motion-camera-engine` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 49 | `atom-josef-visual-aesthetics-learner` | 0 | 無紀錄 | 約瑟夫 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 50 | `atom-josef-typography-optical-engine` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 51 | `atom-josef-senior-accessibility-visuals` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 52 | `atom-josef-info-hierarchy-visualizer` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 53 | `atom-josef-data-diagram-artisan` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 54 | `atom-care-telehealth-card` | 0 | 無紀錄 | 約瑟夫 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 55 | `atom-threads-trio-crafter` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 56 | `atom-taylor-funnel-telemetry` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 57 | `atom-taylor-four-prism-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 58 | `atom-taylor-campaign-launchpad` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 59 | `atom-groupbuy-four-prism-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 60 | `atom-event-intel-copy` | 0 | 無紀錄 | 泰勒絲 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 61 | `atom-threads-tree-watcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 62 | `atom-threads-telemetry-compass` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 63 | `atom-threads-post-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 64 | `atom-threads-engine` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 65 | `atom-slimming-4d-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 66 | `atom-reverse-sandbox-triage` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 67 | `atom-reverse-protocol-auditor` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 68 | `atom-linus-security-sandbox` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 69 | `atom-linus-network-transport` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 70 | `atom-linus-kernel-evolution-learner` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 71 | `atom-linus-db-cache-concurrency` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 72 | `atom-linus-compute-architecture` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 73 | `atom-learning-synaptic-equation-engine` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 74 | `atom-learning-spin-tone-discriminator` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 75 | `atom-learning-prm-step-verifier` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 76 | `atom-learning-decadal-conflict-auditor` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 77 | `atom-learning-cognitive-vault-keeper` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 78 | `atom-learning-circuit-breaker-guard` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 79 | `atom-learning-autonomous-navigator` | 0 | 無紀錄 | 林納斯 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 80 | `atom-fb-feed-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 81 | `atom-evolution-knowledge-pruner` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 82 | `atom-colab-task-dispatcher` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 83 | `atom-colab-session-guardian` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 84 | `atom-cognition-artifact-compiler` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 85 | `atom-client-resilient-transport` | 0 | 無紀錄 | 林納斯 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 86 | `atom-threads-preflight-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 87 | `atom-product-redteam-audit` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 88 | `atom-growth-quality-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 89 | `atom-fb-preflight-gate` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 90 | `atom-deming-sopk-attribution` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 91 | `atom-deming-redbead-funnel` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 92 | `atom-deming-quality-sopk-learner` | 0 | 無紀錄 | 戴明 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 93 | `atom-deming-pokayoke-joy` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 94 | `atom-deming-poka-yoke-engineer` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 95 | `atom-deming-joy-flow-allocator` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 96 | `atom-cognition-vault-auditor` | 0 | 無紀錄 | 戴明 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 97 | `atom-trend-radar-converter` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 98 | `atom-threads-tea-funnel` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 99 | `atom-threads-rss-watcher` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 100 | `atom-threads-reply-bridge` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 101 | `atom-threads-neighbor-crm` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 102 | `atom-threads-frontdoor` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 103 | `atom-threads-bi-protagonist` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 104 | `atom-shadow-episodic-vault` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 105 | `atom-shadow-circadian-guardian` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 106 | `atom-meow-voice` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 107 | `atom-kage-learning-clutch-judge` | 0 | 無紀錄 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 108 | `atom-kage-decadal-audit-evolver` | 0 | 無紀錄 | 影 | 學習類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 109 | `atom-kage-clout-tea` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 110 | `atom-boss-direct-copy` | 0 | 無紀錄 | 影 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 111 | `atom-neo-web-vitals-autophagy` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 112 | `atom-neo-frontend-tech-evaluator` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 113 | `atom-neo-ergonomic-spin-tester` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 114 | `atom-gentle-tremor-guard` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 115 | `atom-gentle-optical-tokens` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 116 | `atom-client-offline-heartbeat` | 0 | 無紀錄 | 尼奧 | 業務類 | 🛡️ 貼標寬限期中 (2027-02-01 前免審) |
| 117 | `pack-qu-guang-guang` | 0 | 無紀錄 | 全域 | 業務類 | ⚠️ 待月度審定候選 |

---
*本帳本由 `scripts/skill_usage_ledger.py` 自動生成。每日收工 (daily-closing-sop) 時自動更新。*