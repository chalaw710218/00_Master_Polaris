# 🔤 字體階層與光學比例尺 (Typography Scale)
## Optical Gray Balance & Inclusive Readability

> **主政首長**：約瑟夫·米勒-布羅克曼 (Josef) ✕ 尼奧 (Neo) ✕ 戴明 (Deming)  
> **核心標準**：借用網頁 WCAG 對比基準（最小 4.5:1／大字 3:1 #34；增強建議 7:1／大字 4.5:1 #35）✕ 品牌漢字字階系統（品牌決定，非事實）。

---

## 一、 字體家族規範 (Font Stack)

### 1. 中文字體標準（品牌決定，非事實；商業授權另須確認 #39, #40）
* **主要指定字型**：**思源黑體 (Source Han Sans TW / Noto Sans TC)**（品牌決定，非事實）
  * 開源、字重齊全（ExtraLight 至 Heavy）。
* **系統替代字型（Fallbacks）**（品牌決定，非事實）：
  * Windows：微軟正黑體 (Microsoft JhengHei)
  * macOS / iOS：PingFang TC (蘋方-繁)
  * Android：Noto Sans CJK TC

### 2. 西文與數字專用字型（品牌決定，非事實）
* **主要指定字型**：**DIN Next / Barlow Semi-Condensed / Inter**（品牌決定，非事實）。

---

## 二、 品牌字階比例尺矩陣（模組化字階參考 #49, #50；以下具體字級、字重與行距均為品牌決定，非事實）

本表選用 `#50` Typescale 預設倍率之一 `1.250`（大三度）作為參考基準，具體字級數值為 **品牌決定，非事實**：

| 階層層級 | 標記名稱 | 印刷字級 (品牌決定) | 數位字級 (品牌決定) | 字重 (品牌決定) | 行距 (品牌決定) | 應用情境與參考 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hero / H0** | 巨幅標題 | `48pt` | `48px` (`3rem`) | Heavy (`900`) | `1.20` | 遠距大標題（約 3 公尺瀏覽參考 #42） |
| **Title / H1** | 大標題 | `36pt` | `36px` (`2.25rem`) | Heavy (`900`) | `1.25` | 海報主標題、核心標語 |
| **Section / H2**| 中標題 | `24pt` | `24px` (`1.5rem`) | Bold (`700`) | `1.35` | 區塊分類、產品名稱 |
| **Subhead / H3**| 小標題 | `18pt` | `18px` (`1.125rem`) | Bold (`700`) | `1.40` | 卡片標題、表格欄頭 |
| **Body / P** | 正文內文 | `12pt` | `15px` (`0.9375rem`) | Medium (`500`) | `1.70` | 產品描述、服務說明 |
| **Caption / C** | 輔助說明 | `9pt` | `12px` (`0.75rem`) | Regular (`400`) | `1.50` | 法律免責、附註微字 |
| **Price / Num** | 價格專用 | `28pt` | `32px` (`2rem`) | DIN Bold (`800`) | `1.10` | 醒目價格標籤 |

---

## 三、 排版規範與文字設計原則

1. **視覺錯覺與漢字筆畫複雜度考量（#14, #46）**：
   * 垂直水平錯覺（#14）使觀察者容易高估垂直線段長度；且高複雜度漢字會縮減高齡閱讀視覺廣度（#46），標題與關鍵資訊應挑選清晰字型並避免過於繁複用字。
2. **標點與中西文排版慣例（#36, #37）**：
   * 依 #36 絕多數中文出版無行尾點號懸掛慣例；若延伸避頭尾處理，通常行尾只可懸掛一個頓號、逗號或句號。
   * 依 #37 橫排漢字與西文數字之間，原則上使用不多於四分之一個漢字寬的字距或空白（西文與數字在行首行尾時毋須加空白）。
3. **品牌內文行距與字距預設（品牌決定，非事實）**：
   * 品牌預設中文內文行距 `1.65` 倍以上、字距微調 `+50`（品牌決定，非事實）。

---

## 四、 前端開發者 Tokens (CSS Variables — 數值均為品牌決定，非事實)

```css
:root {
  /* 以下字族、尺寸與行距皆為品牌決定，非事實 */
  /* Font Families */
  --font-sans: 'Source Han Sans TW', 'Noto Sans TC', 'Microsoft JhengHei', sans-serif;
  --font-mono: 'DIN Next', 'Barlow Semi-Condensed', 'Inter', monospace;

  /* Font Sizes */
  --text-h0: clamp(2.5rem, 5vw, 3.5rem);
  --text-h1: clamp(1.875rem, 3.5vw, 2.5rem);
  --text-h2: clamp(1.25rem, 2vw, 1.75rem);
  --text-h3: 1.125rem;
  --text-body: 1rem;
  --text-caption: 0.8125rem;

  /* Line Heights */
  --leading-tight: 1.2;
  --leading-normal: 1.4;
  --leading-relaxed: 1.75; /* 品牌寬鬆行距預設（品牌決定） */
}
```
