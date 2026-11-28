---
name: atom-event-intel-copy
description: >-
  📰 活動海報全網情報深掘與五階文案原子微技能。由行銷長泰勒絲 (Taylor) 掌舵。專精將活動海報進行外部權威背書深掘（講者生命故事、大報專題），並套用《五階段情感推進模型》（D1懸念 ➔ D2痛點 ➔ D3爆點 ➔ D4影音背書 ➔ D5極限轉換）產出全套宣傳文案矩陣，附帶實體地推話術與第一則留言私域導流設計。只由 one-shot-photo-marketer 呼叫，不單獨使用。
metadata:
  group: 單圖行銷
  parent: one-shot-photo-marketer
  owner: 泰勒絲
  status: draft
  version: "1.0"
---

# 📰 atom-event-intel-copy · 活動海報全網情報與五階文案原子

> **首長主政**：行銷長 泰勒絲 (Taylor · CMO)  
> **情報監製**：首席法務長 雪柔 (Falcon)  
> **品質安燈**：首席品質長 戴明博士 (Dr. Deming)  
> **原屬解剖來源**：`one-shot-photo-marketer` 【路線 A：活動海報類】  
> **單一核心責任**：**活動情報深掘、講者生命史背書與《五階段情感推進模型》文案矩陣生成**  

---

## 🎯 為什麼將其獨立為專精原子？
一張薄薄的活動海報，如果只照本宣科寫「時間、地點、歡迎參加」，注定乏人問津。
本原子專精於「將活動拉高至社會倡議與公共議題高度」：
1. **全網情報深掘**：挖掘講者或創作者背後「不為人知的掙扎與堅持」，提煉權威背書素材。
2. **五階段情感推進模型 (D1~D5 Copy Matrix)**：
   * 🎣 **D1 下鉤懸念**：打破日常盲點的顛覆式提問。
   * 💧 **D2 走心情感**：直擊內心深處的常民痛點。
   * 💥 **D3 核心爆點**：創作者拒絕妥協的生命故事。
   * 📺 **D4 權威背書**：主流媒體專題與權威評價。
   * ⏳ **D5 極限轉換**：席次最後 24 小時衝刺。
3. **私域閉環導流**：內文零外鏈防降權，第一則留言設計私域 LINE 或報名傳送門。

---

## 💻 物理調用介面 (CLI Interface)

```bash
# 輸入活動資訊生成五階段文案矩陣 (支援 dry-run)
python .agents/skills/atoms/atom-event-intel-copy/scripts/event_intel_copy.py --event-name "野莓酸種烘焙分享會" --host "草民料理" --dry-run
```
