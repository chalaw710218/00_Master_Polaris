---
name: atom-trend-visual-parody
description: >-
  📸 熱點視覺微戲劇反差與便簽工匠原子微技能。由首席視覺長約瑟夫 (Josef) 與店貓喵編掌舵。專精將時事熱點（股市崩跌、搶票塞爆、冷氣團）轉化為 35mm 微戲劇生活反差提示詞，並精工設計「牛皮紙手寫便簽微彩蛋」（自帶手寫幽默金句），翻倍提升社群讀者停留時間 (Dwell Time)。只由 hot-trend-scout 呼叫，不單獨使用。
metadata:
  group: 時事熱點
  parent: hot-trend-scout
  owner: 約瑟夫
  status: draft
  version: "1.0"
---

# 📸 atom-trend-visual-parody · 熱點視覺微戲劇反差與便簽工匠原子

> **首長主政**：首席視覺長 約瑟夫 (Josef · CVO) ✕ 店貓 喵編 (Meow Editor)  
> **敘事監製**：行銷長 泰勒絲 (Taylor)  
> **原屬解剖來源**：`hot-trend-scout` 【第四章：熱點視覺雙軌工坊】  
> **單一核心責任**：**時事反差 35mm 視覺微戲劇提示詞渲染與牛皮紙手寫便簽彩蛋設計**  

---

## 🎯 為什麼將其獨立為專精原子？
社群上單純搬運新聞截圖或劇照，容易引發版權問題且毫無辨識度。
本原子專精於「視覺的反差敘事」：
1. **文案講脈絡，圖片演生活反差**：
   * 股市大跌時，圖片不畫綠線，而是畫「喵編前爪死守金黃現炸大雞腿便當，眼神堅定傲嬌」。
   * 系統塞爆時，圖片畫「喵編液態癱軟在鍵盤上，眼神空洞」。
2. **手寫便簽微彩蛋 (Dwell Time 翻倍秘密武器)**：
   * 在真實木桌或便當盒邊緣，特寫一張牛皮紙手寫便利貼（如：*「2330 可以跌，但大雞腿必須香！—— 生活管家」*）。
   * 讀者會習慣性雙指放大尋找畫面細節，大幅拉長在貼文上的停留時間，激發演算法二度推薦！

---

## 💻 物理調用介面 (CLI Interface)

```bash
# 生成熱點視覺微戲劇提示詞與便簽彩蛋
python .agents/skills/atoms/atom-trend-visual-parody/scripts/visual_parody.py --topic "台積電盤面大跌" --category "STOCK" --dry-run
```
