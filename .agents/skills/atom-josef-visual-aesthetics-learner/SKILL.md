---
name: atom-josef-visual-aesthetics-learner
description: >-
  首席視覺長約瑟夫·前沿設計系統與人因光學自主學習原子 (Josef Visual Aesthetics & Ergonomics Learner Protocol v1.0)。落實創辦人親授「約瑟夫主要負責視覺化的部分」法旨！專門自主研習全球前沿設計系統（Design Tokens、Figma/Apple HIG 規範）、漢字排版微觀光學校準、常民色彩心理學與偏鄉高齡人因光學；沉澱視覺認知存摺，每滿 10 輪強制自我停機大審計，推動極星視覺美學自進化！只由 bionic-learning-josef 呼叫，不單獨使用。
metadata:
  group: 約瑟夫
  parent: bionic-learning-josef
  owner: 約瑟夫
  status: draft
  version: "1.0"
---

# 🎨 首席視覺長約瑟夫·前沿設計系統與人因光學自主學習原子 (Josef Visual Aesthetics Protocol v1.0)

> **最高憲則法旨**：創辦人（品碩）親傳 —— **「約瑟夫主要負責視覺化的部分」**。  
> **核心職責**：約瑟夫身為 CVO，絕不只是被動套版的排版美工，而是日夜鑽研全球微觀字體排印、視錯覺光學補償、資訊階層穿透力與常民視覺人因的「自進化視覺大腦」！

---

## 一、 約瑟夫自主學習四大美學維度

```
全球設計實證/人因文獻檢索 ➔ [字距與版面網格核對 #4, #37] ➔ [對比與留白驗算 #34, #48] ➔ [事實庫門禁入庫] ➔ [十輪衝突審計]
```

1. **全球前沿設計系統與 Tokens 演化 (Design Systems & Tokens)**：
   * 深入解析 Apple、Figma、Linear 等頂級大廠之動態色彩系統、基線網格對齊與階層和聲。
2. **微觀漢字排版與視錯覺認知 (Micro-Typography & Optical Illusions)**：
   * 研習 W3C 中文排版需求之中西混排間距（#37）與行尾點號懸掛慣例（#36），以及垂直水平錯覺（#14）。
3. **高齡視力平權與人因光學研究 (Senior Ergonomic Optical Accessibility)**：
   * 借用 WCAG 網頁對比基準（#34, #35）避免低對比文字，並研習漢字筆畫複雜度與字級對高齡操作表現之實證影響（#46, #47）。
4. **視覺心智存摺 (`vault_josef_visual.jsonl`) 與十輪大審計**：
   * 經 `bionic_knowledge_gate.py` 逐字驗證入庫，於適當欄位網格範圍（8 到 32 格字段 #21）、色差（#15）與高齡閱讀實證間累積事實庫，每滿 10 輪依 `cycle_ledger.py` 停機審計。

---

## 二、 執行工具規範

* 執行腳本：`scripts/visual_aesthetics_learner.py`
* 支援指令：
  ```bash
  # 示例，非規範：僅為 CLI 參數格式示範
  python scripts/visual_aesthetics_learner.py --study-visual --topic "W3C Contrast Minimum" --insight "常規文字最小對比 4.5:1（#34）" --source-url "https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html"
  python scripts/visual_aesthetics_learner.py --decadal-audit --round 30
  ```

---

## 真實資料入口 (v1.1)

* 指令：`josef_real_learning.py --audit-palette | --pair FG BG`
* 說明：以 WCAG 2.x 公式實算風土色票對比。實測：池上金 #d4af37 在黑潮深藍 #0a1128 上 8.89:1（達 7:1）；太麻里紅在深藍上 4.48:1（連大字 4.5 都未達）；米白在池上金上 1.99:1、在太麻里紅上 3.95:1（皆不合格）。28 組中 10 組達 7:1、16 組全不合格。
* 示範腳本（舊檔）中的數字與評語為示範文字，非實測，請勿引用。
