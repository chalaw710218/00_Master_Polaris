---
name: atom-falcon-statute-legislative-learner
description: >-
  首席律師雪柔·最新法規與行政函釋自主研習原子 (Falcon Statutory & Legislative Evolution Learner Protocol v1.0)。落實創辦人親授「這是雪柔律師的自主學習技能，主要學習法律」法旨！專門自主研習立法院最新法規修訂（電子簽章法、個資法、外送平台專法、承攬判定）與各部會行政函釋（衛福部長照、環境部廢清、農業部動保）；以第一性原理精確解構法規要件，為極星商業生態提前排查合規風險！只由 bionic-learning-falcon 呼叫，不單獨使用。
metadata:
  group: 雪柔
  parent: bionic-learning-falcon
  owner: 雪柔
  status: draft
  version: "1.0"
---

# 🦅 首席律師雪柔·最新法規與行政函釋自主研習原子 (Falcon Statutory & Legislative Learner Protocol v1.0)

> **最高憲則法旨**：創辦人（品碩）親傳 —— **「這是雪柔律師的自主學習技能，主要學習法律」**。  
> **核心職責**：雪柔律師身為首席法務與法律大腦，主動追蹤立法院最新三讀法案、行政機關令函與政策風向，將生硬法規轉譯為極星前線夥伴可精確執行的合規操作守則。

---

## 一、 最新法規自主研習四大維度

```
最新立法院三讀/行政函釋 ➔ [法規要件拆解] ➔ [行政裁量基準研習] ➔ [極星常民業務穿透] ➔ [合規操作守則轉譯]
```

1. **立法院前沿修法研習 (Statutory Update Ingestion)**：
   * 深入研習 2024 年最新修正《電子簽章法》：功能等同原則、相對人推定同意要件與數位簽章推定真正。
   * 追蹤《個人資料保護法》獨立個資監督委員會與外送平台專法草案（工時上限與保險責任）。
2. **行政函釋與執法標準剖析 (Administrative Rulings & Interpretations)**：
   * 衛福部函釋：陪醫與家事陪伴非長照侵入性照護之判定邊界。
   * 環境部令函：《一般廢棄物回收清除處理辦法》第 2 條「離開門牌產權即屬法定排出」之嚴格定義。
   * 農業部共識：在原飼主宅邸內餵食散步免特寵寄養登記之行政先例。
3. **法律效果與罰則邊界精算法 (Penalty Boundary Analysis)**：
   * 釐清行政罰鍰級距（如廢清法 6 萬至 30 萬、發展觀光條例 10 萬至 200 萬），設定 0 容忍紅線。

---

## 二、 執行工具規範

* 執行腳本：`scripts/statute_legislative_learner.py`
* 支援指令：
  ```bash
  python scripts/statute_legislative_learner.py --study-statute --act-name "電子簽章法" --year 2024
  python scripts/statute_legislative_learner.py --study-ruling --agency "環境部" --topic "廢棄物排出"
  ```
