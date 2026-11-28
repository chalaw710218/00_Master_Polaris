---
name: atom-threads-bi-protagonist
description: >-
  ✍️ Threads 雙主角生理週期原創隨筆創作原子微技能。嚴格遵循生理週率（週一至週三灰虎斑喵編、週四至週日知性女性影）。內建甲子發文四大軍規（單一 Topic Tag、自然語言 SEO、留白呼吸感、35mm 微瑕視覺 DNA），輸出具備高完讀率與深層認同感之原創貼文 payload。只由 threads-publisher 呼叫，不單獨使用。
metadata:
  group: 社群發布
  parent: threads-publisher
  owner: 影
  status: draft
  version: "1.0"
---

# ✍️ atom-threads-bi-protagonist · 雙主角原創隨筆創作原子

> **首長主政**：行銷長 泰勒絲 (Taylor) ✕ 生活管家 影 (Kage) ✕ 店貓 喵編 (Meow Editor)  
> **技術監製**：CTO 林納斯 (Linus)  
> **品質安燈**：首席品質長 戴明博士 (Dr. Deming)  
> **原屬解剖來源**：`threads-autonomous-walker` 【第四步：隨筆記】  
> **單一核心責任**：**依生理週率排程，生成雙主角純粹生活原創圖文 payload (文案 + SEO + 35mm 視覺提示詞)**  

---

## 🎯 為什麼將其獨立為專精原子？
原創內容是帳號長期增粉的核發動機。
本原子剝離了網路傳輸、留言巡邏與好友管理，**專精且僅專注於「寫出直擊心靈的高完讀率生活隨筆」**：
1. **雙主角生理週率鋼印**：
   * **週一至週三 · 灰虎斑喵編 (Gray Tabby Cat)**：自稱「本喵」，黃綠眼眸，抗擊開工焦慮。
   * **週四至週日 · 知性女性生活管家影 (28歲女性)**：大地色針織、私房料理、深夜心靈客廳。
2. **四大甲子發文軍規**：
   * 🏷️ 嚴格鎖定 1 個主題標籤。
   * 🔍 前兩行融入高頻搜尋詞。
   * 🌬️ 留白呼吸感（短句空行）。
   * 📷 35mm 自然光、微瑕真實感提示詞。

---

## 💻 物理調用介面 (CLI Interface)

```bash
# 生成今日隨筆記 (支援自動偵測星期或指定主角)
python .agents/skills/atoms/atom-threads-bi-protagonist/scripts/protagonist_writer.py --dry-run
```
