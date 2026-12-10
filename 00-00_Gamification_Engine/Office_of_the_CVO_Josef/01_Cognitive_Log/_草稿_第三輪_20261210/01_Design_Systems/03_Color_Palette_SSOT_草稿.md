# 🎨 品牌全域標準色票 (Color Palette SSOT)
## Color System, Printing Limits & Design Tokens

> **主政首長**：約瑟夫·米勒-布羅克曼 (Josef) ✕ 尼奧 (Neo) ✕ 戴明 (Deming)  
> **適用載體**：健豪/藍格印刷送印、LINE OA 圖文選單、Tailwind CSS / 網頁 UI、FB/Threads 社群。

---

## 一、 品牌色彩矩陣一覽（以下色票與色號均為品牌決定，非事實）

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ 寶桑暖陽黃       │  │ 太平洋暖褐       │  │ 常民生活米白     │
│ #F5A623         │  │ #8B572A         │  │ #FAF8F3         │
│ C0 M38 Y95 K0   │  │ C30 M65 Y90 K25 │  │ C2 M2 Y4 K0     │
└─────────────────┘  └─────────────────┘  └─────────────────┘
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ 單色黑 K100      │  │ 蔬果翠綠 (生鮮)  │  │ 炙熱熟成紅 (活動)│
│ #1A1A1A         │  │ #2E7D32         │  │ #D32F2F         │
│ C0 M0 Y0 K100   │  │ C80 M20 Y100 K15│  │ C15 M95 Y90 K5  │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

---

## 二、 印前油墨與完稿規範（依據：#33, #52）

### 1. 印刷小字與細線建議使用單色黑 K100（#52）
* ⚠️ **風險提示**：小文字與細線若使用四色黑，容易因印刷套色不準出現重影（#52）。
* ⭕ **實務建議**：印刷小字與細線建議設為單色黑 **`C0 M0 Y0 K100`**（依據 `#52`）。

### 2. 總油墨覆蓋率（TAC）上限（#33, #52）
* **印前上限**：四色總墨量 $\text{TAC} = C + M + Y + K$ 嚴禁超過 `250%`（依據 `#33`, `#52`），避免因油墨過重造成背印髒污。

---

## 三、 數位開發者 Tokens (CSS & Tailwind Config — 品牌決定，非事實)

### 1. CSS Custom Properties
```css
:root {
  /* Brand Core Colors (以下色彩代碼皆為品牌決定，非事實) */
  --color-brand-primary: #F5A623;    /* 寶桑暖陽黃 */
  --color-brand-secondary: #8B572A;  /* 太平洋暖褐 */
  --color-brand-ink: #1A1A1A;        /* 單色黑 K100 */
  --color-brand-canvas: #FAF8F3;     /* 常民生活米白 */

  /* Functional Accents */
  --color-brand-fresh: #2E7D32;      /* 蔬果翠綠 */
  --color-brand-alert: #D32F2F;      /* 炙熱熟成紅 */

  /* Surface & Border Neutrals */
  --color-border-subtle: #E8E4DA;
  --color-card-bg: #FFFFFF;
}
```

### 2. Tailwind CSS Config (tailwind.config.js)
```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        brand: {
          primary: '#F5A623',
          secondary: '#8B572A',
          ink: '#1A1A1A',
          canvas: '#FAF8F3',
          fresh: '#2E7D32',
          alert: '#D32F2F',
        }
      }
    }
  }
}
```
