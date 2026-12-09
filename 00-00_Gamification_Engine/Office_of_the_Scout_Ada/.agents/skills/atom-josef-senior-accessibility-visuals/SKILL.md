---
name: atom-josef-senior-accessibility-visuals
description: >-
  首席視覺長約瑟夫·高齡閱讀無障礙視覺引導原子 (Josef Senior Accessibility & Ergonomic Visuals Protocol v1.0)。落實創辦人親授「約瑟夫主要負責視覺化的部分」法旨！專門改善高齡受眾閱讀可及性：借用原本針對網頁內容制定之 WCAG 對比基準（#34, #35）避開低對比淺灰，考量漢字筆畫複雜度對高齡視覺廣度之影響（#46）與較大字級對操作時間之助益（#47，平板實驗不直接套用實體海報），並遵循 QR Code 四邊 4 模組靜區與盡量放大規範（#44, #45）。只由 bionic-learning-josef 呼叫，不單獨使用。
metadata:
  group: 約瑟夫
  parent: bionic-learning-josef
  owner: 約瑟夫
  status: draft
  version: "v1.0"
---

# 👁️ 約瑟夫高齡視力平權與人因視覺引導原子 (Josef Senior Accessibility Visuals)

> 📐 **原子使命**：貫徹創辦人親授心法——**「約瑟夫主要負責視覺化的部分。」** 在台東高齡化常民生活圈，許多長輩有老花、白內障與對比敏感度下降（CSF 衰退）的生理現實。如果海報字小如蟻、白底配淺灰字、標題斜看變形，那就是對長輩的視覺歧視！本原子專門落實高齡視力平權與人因工程光學修正，確保每位長者與行人都能輕鬆無障礙地看清每一項服務！

---

## 🏛️ 高齡人因視覺四大防線 (Four Senior Accessibility Bastions)

```mermaid
flowchart TD
    VisualBrief["海報 / 傳單視覺無障礙規格"] --> B1["1. 高齡對比參考（借用網頁 WCAG 標準 #34, #35）\n• 最小對比：常規文字 >= 4.5:1、大型文字 >= 3:1（#34）\n• 增強對比：常規文字 >= 7:1、大型文字 >= 4.5:1（#35）"]
    
    VisualBrief --> B2["2. 筆畫複雜度與放大字級考量（#46, #47）\n• 高複雜度漢字使高齡視覺廣度相比年輕成人幾乎減半（#46）\n• 9.7 吋觸控平板實驗顯示 22 pt 較 10 pt 縮短操作時間（#47，不可直接套用實體海報）"]
    
    VisualBrief --> B3["3. QR Code 靜區與放大規範（#44, #45）\n• 四周保留 4 個模組寬度無印刷留白靜區（#44）\n• 在可用印刷版面內盡可能放大，每模組建議由 4 個或更多列印點構成（#45）"]
    
    VisualBrief --> B4["4. 印廠裁切安全距（#33）\n• 檔案四邊做 2~3mm 出血並向內預留 2-3mm 安全位置，避免行動資訊遭裁切"]
    
    B1 & B2 & B3 & B4 --> Inspector["👁️ 高齡視覺品質檢核"]
```

---

## 🧭 視覺無障礙量化標準 (Metrics)

| 檢驗維度 | 實證基準來源 | **改版後檢核原則** | 處理方式 |
| :--- | :--- | :--- | :--- |
| **顏色對比度** | `#34`, `#35`（WCAG 網頁標準借用於紙本） | 最小 4.5:1（大字 3:1）；建議朝增強 7:1（大字 4.5:1）調整 | 加深文字或底色對比 |
| **漢字筆畫與字級** | `#46`, `#47`（【推論】移植設計提醒） | 減少高筆畫繁複用字，依觀看距離放大字級（#47 為 9.7 吋平板 22 pt 實驗，僅作概念參考） | 精簡繁複字彙並放大標題 |
| **QR Code 靜區** | `#44`, `#45`（DENSO WAVE 原廠規格） | 四周保留 4 模組靜區；每模組 4 點或以上並於可用版面盡量放大 | 擴大靜區或版面空間 |
| **安全邊距** | `#33`（藍格完稿須知） | 四邊做 2~3mm 出血並向內預留 2-3mm 安全位置 | 將重要文字內縮至安全區 |

---

## 🛠️ 命令列工具 (CLI Usage)

```powershell
# 示例，非規範：僅為 CLI 參數格式示範（檢核依據 #33, #34, #35, #44, #45, #52）
python scripts/senior_accessibility_visuals.py --audit-visual '{"contrast_ratio": 7.5, "is_large_text": false, "qr_quiet_zone_modules": 4, "qr_dots_per_module": 4, "bleed_mm": 3, "safe_margin_mm": 3, "small_text_k100_only": true, "total_ink_coverage_pct": 200}'
```
