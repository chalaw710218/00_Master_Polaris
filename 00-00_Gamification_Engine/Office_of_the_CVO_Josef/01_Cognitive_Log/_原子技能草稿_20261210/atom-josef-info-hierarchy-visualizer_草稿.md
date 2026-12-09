---
name: atom-josef-info-hierarchy-visualizer
description: >-
  首席視覺長約瑟夫·資訊階層與網格視覺化原子 (Josef Information Hierarchy & Modular Grid Visualizer Protocol v1.0)。落實創辦人親授「約瑟夫主要負責視覺化的部分」法旨！將商業文案與活動內容，以適當欄位網格骨架（#4, #21）、約 30% 策略性留白（#48）與模組化字階比例（#49, #50），依主標題、核心訊息與行動呼籲建立清晰閱讀階層。只由 bionic-learning-josef 呼叫，不單獨使用。
metadata:
  group: 約瑟夫
  parent: bionic-learning-josef
  owner: 約瑟夫
  status: draft
  version: "v1.0"
---

# 🏛️ 約瑟夫資訊階層與網格視覺化原子 (Josef Info Hierarchy Visualizer)

> 📐 **原子使命**：貫徹創辦人親授心法——**「約瑟夫主要負責視覺化的部分。」** 海報與圖卡是資訊傳遞的輔助架構！本原子以網格框架（#4, #18, #19, #21）、約 30% 策略性留白（#48）與模組化字階比例（#49, #50），【推論】減少外生視覺認知負荷（#16）並依主標題、核心訊息與行動呼籲建立清晰閱讀階層。

---

## 🏛️ 三級視覺穿透架構 (Three-Tier Visual Penetration)

```mermaid
flowchart TD
    RawCopy["原始文案 / 服務介紹 / 活動內容"] --> Grid["適當欄位網格骨架（原典涵蓋 8 到 32 個格網字段 #21；輔助工具非保證 #19）\n• 建議策略性運用留白，保留約 30% 版面空白以凸顯核心內容（#48）"]
    
    Grid --> L1["Level 1: 遠距主標層級\n• 採模組化字階較高倍率放大標題（#49, #50）\n• 參照 10 英呎（3 公尺）海報約 10 秒瀏覽法則（#42）"]
    Grid --> L2["Level 2: 核心訊息層級\n• 採次級模組化比例區分重點與內文（#49, #50）\n• 精簡服務亮點，減少外生負荷（#16）"]
    Grid --> L3["Level 3: 近距行動呼籲\n• 保持足夠字級對比與清晰資訊\n• QR Code 四周保留 4 個模組寬度靜區（#44）"]
    
    L1 & L2 & L3 --> Output["✨ 高保真視覺階層規格 (info_hierarchy_visualizer.py)"]
```

---

## 🧭 模組化字階與視讀檢查原則 (Visual Hierarchy Spec)

1. **模組化字階比例選項（依據：#49, #50）**：
   * 模組化字階是將比例乘以基準數值以產出彼此成比例關聯之數列，可如尺規般設定字級、負空間與網格尺寸（`#49`）。
   * 常用選項包含 4:5 大三度（`#49`），以及預設倍率 1.200 小三度、1.250 大三度、1.333 完全四度（`#50`），依專案選用（非單一強制數字）。
2. **海報視距瀏覽參考（依據：#41, #42）**：
   * 實務經驗法則指出與會者常從 10 英呎（3 公尺）觀看海報約 10 秒，因此關鍵訊息應使用足夠大字級讓人可從 3 公尺外閱讀（`#42`）。
   * 美國無障礙標準（`#41`）以英文大寫 I 訂 1830 mm 起算線性字高公式（離地 40～70 吋），**不可直接套用於中文海報**。

---

## 🛠️ 命令列工具 (CLI Usage)

```powershell
# 示例，非規範：僅為 CLI 參數格式示範（檢核依據 #21, #33, #41, #42, #44, #48）
python scripts/info_hierarchy_visualizer.py --layout '{"headline": "台東黑潮野生海魚直送", "subhead": "清晨捕撈，當日急速冷凍真空保鮮", "body_points": ["純肉無包冰", "去鱗去腮去內臟完成", "每週家宅自取安排"], "cta": "掃碼了解細節", "grid_fields": 16, "whitespace_pct": 30, "bleed_mm": 3, "safe_margin_mm": 3, "qr_quiet_zone_modules": 4, "target_distance_meters": 3.0}'
```
