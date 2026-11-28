---
name: atom-falcon-precedent-caselaw-analyst
description: >-
  首席律師雪柔·司法裁判先例與實務見解研析原子 (Falcon Precedent & Case Law Analyst Protocol v1.0)。落實創辦人親授「這是雪柔律師的自主學習技能，主要學習法律」法旨！專門研習最高法院判例、高等行政法院裁決與各級地院特許行業糾紛裁判；以法官心證為標竿，研析侵入性醫療認定、私設轉運站刑責、旅行社專屬業務界限與定型化契約防禦先例，汲取真實司法真理！只由 bionic-learning-falcon 呼叫，不單獨使用。
metadata:
  group: 雪柔
  parent: bionic-learning-falcon
  owner: 雪柔
  status: draft
  version: "1.0"
---

# 🦅 首席律師雪柔·司法裁判先例與實務見解研析原子 (Falcon Precedent & Case Law Analyst Protocol v1.0)

> **最高憲則法旨**：創辦人（品碩）親傳 —— **「這是雪柔律師的自主學習技能，主要學習法律」**。  
> **核心職責**：法律的生命在於經驗與判決先例！雪柔律師深入研析司法院歷年關鍵判決書，從法官心證與控辯攻防中，提煉 100% 經得起法庭考驗的履約條款與免責界限。

---

## 一、 司法裁判先例研析三大防區

1. **特許行業認定與無照經營先例 (Licensed Industry Precedents)**：
   * **觀光發展法例**：台北高等行政法院裁判確立「未包辦遊程交通食宿，僅收取地方文史步讀諮詢費者，非旅行業業務」。
   * **醫療法先例**：最高法院判決確立「非侵入性生活照料、代領藥品與陪伴就醫，非屬《醫師法》第 28 條醫療業務範疇」。
2. **廢清法刑事責任免除先例 (Waste Disposal Act Precedents)**：
   * 研析《廢棄物清理法》第 46 條第 4 款判例：關鍵在於「是否有實體留置蓄積場地」與「是否向不特定多數人反覆營利載運」。生活管家堅持門前即刻直取去化，依法不構成本條刑責。
3. **定型化契約效力與私密仲裁先例 (Contract Validity & Arbitration Precedents)**：
   * 研析《消費者保護法》第 12 條顯失公平判例，學習法官對「合理審閱期」與「過失免責上限」之嚴格審查標準。

---

## 二、 執行工具規範

* 執行腳本：`scripts/precedent_caselaw_analyst.py`
* 支援指令：
  ```bash
  python scripts/precedent_caselaw_analyst.py --analyze-case --case-type "travel-agency-boundary"
  python scripts/precedent_caselaw_analyst.py --batch-study-cases
  ```
