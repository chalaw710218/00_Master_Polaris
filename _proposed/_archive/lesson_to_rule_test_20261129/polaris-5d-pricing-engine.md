# [經驗規則草案] polaris-5d-pricing-engine
> 摘要：依教訓帳本累積 2 次以上且已解決之同類問題，建議寫入 polaris-5d-pricing-engine 的經驗規則草案（待品碩收／退）。
> 狀態：草稿（待品碩審批「收／退」）

- 產生時間：2026-11-29 16:34:59
- 建議寫入技能：`polaris-5d-pricing-engine`（`.agents/skills/polaris-5d-pricing-engine/SKILL.md`）

---

## 提案規則 1

- **規則內容**：【防區A報價審查｜防範：戴明人工複核退回】交件審查前必須確保：於前三行補齊標題、摘要與狀態檔頭；依00-00格式規範補上標準前三行檔頭。
- **依據的任務編號**：T-20261129-31fd0c、T-20261129-e3893a
- **建議寫入哪個技能**：`polaris-5d-pricing-engine`（`.agents/skills/polaris-5d-pricing-engine/SKILL.md`）

### 來源教訓明細

| 教訓編號 | 任務編號 | 原作者 | 退件日期 | 退件原因 | 已驗證解法 (`fix_note`) |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `L-20261129-001` | `T-20261129-e3893a` | `abacus` | 2026-11-29 | 戴明人工複核退回：交付物缺少檔頭（未依格式規範寫標題與摘要） | 於前三行補齊標題、摘要與狀態檔頭 |
| `L-20261129-002` | `T-20261129-31fd0c` | `abacus` | 2026-11-29 | 戴明人工複核退回：交付物缺少檔頭：缺少摘要與狀態行 | 依00-00格式規範補上標準前三行檔頭 |

---
## 創辦人審批欄（品碩決定「收／退」）

- 核准「收」後追加執行指令：
  `python scripts/lesson_to_rule.py apply --proposal _proposed/rules/polaris-5d-pricing-engine.md --skill-file .agents/skills/polaris-5d-pricing-engine/SKILL.md`
