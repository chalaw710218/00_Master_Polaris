# 雷達第二輪・卡片版面與文案規範（約瑟夫 2026-11-26，給尼奧照做）

> 依據：`ROUND2_CONTRACT.md` 第 2～4 節與 `radar_logic.js` 回傳結構。本文件只規範畫面、CSS 與文案，不動挑站邏輯。
> 對外文案鐵律：品牌全稱「生活管家，就醬點！」、自稱「生活管家」；我們的服務動詞一律只用「代倒」。
> 下方 `「 」` 內為**定稿文案**，請逐字照用（`{}` 為資料欄位或格式函式）。

---

## 0. 全頁順序（一屏一區塊，由上到下）

| 順序 | 區塊 | 出現時機 | 備註 |
|---|---|---|---|
| 1 | 品牌標頭 `.radar-header` | 永遠 | 沿用不動 |
| 2 | 首屏大按鈕 `.btn-hero-find`「📍 幫我找垃圾車」＋資源回收勾選 `.recycle-toggle-pill` | 永遠 | 沿用首屏「一個大按鈕」流程，僅微調回收文案與 48px 熱區 |
| 3 | **A 卡：立即行動答案**（最上方） | 有結果時永遠第一張 | `merged`／`split` 用 `.master-answer-card`；`list`／`noservice_day` 用 `.master-answer-card.is-list` |
| 4 | **B 卡：最近（純資訊）** `.nearest-card` | `split`、`list`、`noservice_day`（且 `nearest !== null`） | `merged` 時不出（已合併進 A 卡） |
| 5 | 早晨定點救急站卡 `.eod-card` | 有結果時 | 見第 7 節 |
| 6 | 生活管家服務卡 `.butler-service-card` | 有結果時 | 文案不動，僅修對比度（第 8 節） |
| — | 8 大生活圈兜底 `.district-fallback-matrix` | 僅定位失敗時 | 沿用不動 |

版面原則：
- A、B、早晨站三張卡依序渲染在 `#radarResultContainer`；服務卡維持在 `#radarPromoContainer`。
- **最上方永遠是立即行動答案**：不得在 A 卡上方插入任何提示橫幅、B 卡或服務卡。
- 每卡只做一件事：A 卡只回答「現在去哪、何時到（或附近班次表）」；B 卡只呈現「離您最近的站今天狀況」。
- 舊版 `.nearest-daily-status-box`、`.dual-collection-banner`、`.single-stream-banner`、「⏱️ 依表定班次推算」徽章、「車可能提早到，建議提早 15 分鐘出門」紅框**全部退場**，新渲染不再使用。

### 共用格式規則（全頁一致）
- `fmtDist(m)`：`m < 1000` →「`{m} 公尺`」；否則 →「`{(m / 1000).toFixed(1)} 公里`」。
- `fmtTravel(dist, travelMin)`：`dist <= 600` →「`走路約 {travelMin} 分`」；否則 →「`騎車約 {travelMin} 分`」（只顯示一種，不並列走路與騎車）。
- `X = Math.max(1, waitMin)`（確保倒數至少顯示 `1` 分）。
- `timeLabel(timeSource)`：`timeSource === "data"` →「`資料時間`」；否則（`"official"`）→「`官方時間`」。
- `leaveBy(time, travelMin)`：由 `hmToMin(time) - travelMin` 轉回 `HH:MM`。
- `kind`：未勾回收 →「`垃圾車`」；勾回收 →「`回收車`」。

---

## 1. 車號呈現（全頁共用 `.plate-chip`）

路口等車必須一眼辨識車牌：白底、炭墨黑（`#1A1A1A`）粗字、2px 黑框、等寬數字、寬字距。

```html
<!-- carNoSource === "data" 時：不加任何小標 -->
<span class="plate-chip">KEM-8325</span>

<!-- carNoSource === "live" 時：加「即時」小標 -->
<span class="plate-chip">KEM-8325<span class="plate-live-tag">即時</span></span>
```

規則：
- `carNoSource === "live"` → 加上 `<span class="plate-live-tag">即時</span>`；`carNoSource === "data"`（或無該欄位，如 `nearbyList`）→ **不加**任何小標。
- `carNo` 為空字串或 `null` → 整個 `.plate-chip` **不渲染**（不顯示「未知」或「—」）。
- `carNo` 原樣輸出（例如「`回KEH-5218`」保留原字元，不裁切）。
- 放置位置：
  - A 卡：站名正下方 `.station-meta-row`（與距離／交通方式同列）。
  - B 卡：`.nearest-card-row` 右側（用 `.plate-chip.is-sm`）。
  - `list` 表格：車號欄（用 `.plate-chip.is-sm`）。

---

## 2. `timeSource === "data"` 提示

當該卡的 `timeSource === "data"`（`list` 模式則以 `anyDataFallback === true` 判斷），在卡片內、站名或列表上方顯示一次：

```html
<p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>
```

- 文案固定為「`官方班表暫時連不上，以資料時間推算`」，一字不改。
- 視覺為中性灰底（`#F1F5F9`）配炭墨黑字（`#1A1A1A`），**不用紅色**，避免誤以為今日停駛。

---

## 3. `mode = "merged"`（最快也最近，單張 A 卡）

條件：`fastest` 與 `nearest` 同一站（`reason` 為 `"wait_here"` 或 `"nearest_ok"`）。只渲染 A 卡，不渲染 B 卡。

```html
<article class="master-answer-card">
  <div class="card-status-bar">
    <span class="answer-label is-both">最快也最近</span>
    <!-- 勾選回收時顯示 -->
    <span class="chip-recycle">♻️ 回收車</span>
    <!-- isTight === true 時追加 -->
    <span class="answer-label is-tight">勉強</span>
  </div>

  <!-- fastest.timeSource === "data" 時顯示 -->
  <p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>

  <h2 class="target-station-title">就在 <span class="station-name">{name}</span></h2>
  <div class="station-meta-row">
    <span class="badge-distance">距您 {fmtDist(dist)} · {fmtTravel(dist, travelMin)}</span>
    <!-- carNo 非空時顯示 -->
    <span class="plate-chip">{carNo}<!-- live 時加 <span class="plate-live-tag">即時</span> --></span>
  </div>

  <div class="arrival-time-block">
    <div class="primary-countdown">{主句，見下表}</div>
    <div class="transit-metric-row">{副句，見下表}</div>
  </div>

  <!-- isTight === true 時插入第 5 節勉強與備案站區塊 -->

  <div class="card-action-block">
    <a class="btn-nav-primary btn-tactile"
       href="https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
       target="_blank" rel="noopener noreferrer">🗺️ 導航到 {name}</a>
    <button type="button" class="btn-share-line btn-tactile"
            onclick="shareToLine(...)">📲 分享這班車給家人（LINE）</button>
  </div>
</article>
```

### 主句與副句文案（逐字照用）

| `fastest.reason` | 主句 `.primary-countdown` | 副句 `.transit-metric-row` |
|---|---|---|
| `"wait_here"` | `車約 <span class="countdown-num">{X}</span> 分到，建議現在就到路口等` | `{timeLabel(timeSource)} {time}` |
| `"nearest_ok"` | `車約 <span class="countdown-num">{X}</span> 分到（{time}）` | `{timeLabel(timeSource)} {time} · 最晚 {leaveBy} 出門就來得及` |

- `wait_here` 主句為固定文案「`車約 X 分到，建議現在就到路口等`」，不得增減字詞。

---

## 4. `mode = "split"`（「最快」在上、「最近」在下）

條件：`fastest` 與 `nearest` 不同站，或 `nearest` 今日無班次／已收過而另有可趕上的站。

### 4-1 A 卡「最快」（行動答案）

```html
<article class="master-answer-card">
  <div class="card-status-bar">
    <span class="answer-label is-fast">最快</span>
    <!-- 勾選回收時顯示 -->
    <span class="chip-recycle">♻️ 回收車</span>
    <!-- isTight === true 時追加 -->
    <span class="answer-label is-tight">勉強</span>
  </div>

  <!-- fastest.timeSource === "data" 時顯示 -->
  <p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>

  <h2 class="target-station-title">去 <span class="station-name">{name}</span></h2>
  <div class="station-meta-row">
    <span class="badge-distance">距您 {fmtDist(dist)} · {fmtTravel(dist, travelMin)}</span>
    <span class="plate-chip">{carNo}<!-- live 時加 <span class="plate-live-tag">即時</span> --></span>
  </div>

  <div class="arrival-time-block">
    <div class="primary-countdown">車約 <span class="countdown-num">{X}</span> 分到（{time}）</div>
    <div class="transit-metric-row">{timeLabel(timeSource)} {time} · 最晚 {leaveBy} 出門就來得及</div>
  </div>

  <p class="gain-line">{比較句，見下表}</p>

  <!-- isTight === true 時插入第 5 節勉強與備案站區塊 -->

  <div class="card-action-block">
    <a class="btn-nav-primary btn-tactile"
       href="https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
       target="_blank" rel="noopener noreferrer">🗺️ 導航到 {name}</a>
    <button type="button" class="btn-share-line btn-tactile"
            onclick="shareToLine(...)">📲 分享這班車給家人（LINE）</button>
  </div>
</article>
```

比較句 `.gain-line` 判定順序：

| 條件 | `.gain-line` 文案 |
|---|---|
| `fastest.reason === "move_faster"` 且 `fastest.fasterByMin != null` | `比在最近的站等快 {fasterByMin} 分鐘` |
| `nearest?.state === "none"` | `最近的站今天沒有班次，這站最快` |
| `nearest?.state === "done"` | `最近的站今天已收過，這站最快` |
| 其他（如最近站班次將至、已來不及趕上） | `最近的站這班趕不上，改去這站最快` |

### 4-2 B 卡「最近」（純資訊，無導航按鈕）

```html
<section class="nearest-card">
  <div class="card-status-bar">
    <span class="answer-label is-near">最近</span>
    <span class="badge-distance">距您 {fmtDist(nearest.dist)}</span>
  </div>

  <!-- nearest.timeSource === "data" 且 nearest.state !== "none" 時顯示 -->
  <p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>

  <h3 class="nearest-card-name">{nearest.name}</h3>
  <div class="nearest-card-row">
    <span class="nearest-card-status {狀態 class}">{狀態文案}</span>
    <!-- nearest.state !== "none" 且 nearest.carNo 非空時顯示 -->
    <span class="plate-chip is-sm">{nearest.carNo}<!-- live 時加 <span class="plate-live-tag">即時</span> --></span>
  </div>
</section>
```

狀態文案（照實呈現）：

| `nearest.state` | 狀態 class | 文案 |
|---|---|---|
| `"upcoming"` | `is-upcoming` | `waitMin <= 0` →「`今天{timeLabel(timeSource)} {time} · 車正到站`」<br>否則 →「`今天{timeLabel(timeSource)} {time} · 還要等 {waitMin} 分`」 |
| `"done"` | `is-done` | 「`今天已收過（{time}）`」 |
| `"none"` | `is-none` | 「`今天沒有班次`」（此狀態不渲染 `.plate-chip`） |

- B 卡**不放陰影加高、不放導航按鈕、整張卡不可點擊**，視覺重量明確低於 A 卡。

---

## 5. `isTight === true`（勉強＋備案站）

條件：`fastest.isTight === true`（僅在 `merged` 或 `split` 的 A 卡內出現）。
位置：狀態列追加 `<span class="answer-label is-tight">勉強</span>`；警告框放在 `.arrival-time-block`（或 `.gain-line`）正下方、`.card-action-block` 之上。

```html
<div class="urgency-warning-card">
  <div class="warning-header">⚠️ 勉強，要立刻出門</div>
  <p class="warning-desc">{fmtTravel(dist, travelMin)}到站，只剩 {Math.max(0, margin)} 分鐘緩衝。</p>

  <!-- fastest.backup !== null 時才渲染 -->
  <div class="alternative-station-box">
    <div class="alt-title">備案站（時間比較寬裕）</div>
    <div class="alt-station-name">{backup.name}</div>
    <div class="alt-time-meta">
      {timeLabel(backup.timeSource)} {backup.time} 到 · 距您 {fmtDist(backup.dist)} · {fmtTravel(backup.dist, backup.travelMin)}
    </div>
    <!-- backup.carNo 非空時顯示 -->
    <span class="plate-chip is-sm">{backup.carNo}<!-- live 時加 <span class="plate-live-tag">即時</span> --></span>
    <a class="btn-alt-nav btn-tactile"
       href="https://www.google.com/maps/dir/?api=1&destination={backup.lat},{backup.lon}"
       target="_blank" rel="noopener noreferrer">改去備案站導航</a>
  </div>
</div>
```

- 標題固定為「`⚠️ 勉強，要立刻出門`」。
- `fastest.backup === null` 時，不渲染 `.alternative-station-box`，僅保留警告標題與說明。
- 主導航按鈕 `.btn-nav-primary` 仍維持導向 `fastest` 原站。

---

## 6. `mode = "list"` 與 `mode = "noservice_day"`

### 6-1 `mode = "list"`（附近 30 分鐘內沒有車）

條件：`fastest === null` 且今日仍有班次。**嚴禁推薦任何遠方站**（A 卡不出現「去 XX」、不出現主導航大按鈕）。

```html
<article class="master-answer-card is-list">
  <div class="card-status-bar">
    <span class="answer-label is-near">附近班次</span>
    <!-- 勾選回收時顯示 -->
    <span class="chip-recycle">♻️ 回收車</span>
  </div>

  <h2 class="target-station-title">附近 30 分鐘內沒有車</h2>
  <p class="station-address">今天附近的班次</p>

  <!-- anyDataFallback === true 時顯示 -->
  <p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>

  <!-- nearbyList.length > 0 時顯示（前端保險 slice(0, 5)） -->
  <div class="nearby-table" role="table" aria-label="今天附近的班次">
    <div class="nearby-head" role="row">
      <span role="columnheader">時間</span>
      <span role="columnheader" class="head-name">站名</span>
      <span role="columnheader" class="head-plate">車號</span>
      <span role="columnheader" class="head-mobile-combo">站名・車號</span>
      <span role="columnheader" class="head-dist">距離</span>
    </div>
    <a class="nearby-row btn-tactile" role="row"
       href="https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
       target="_blank" rel="noopener noreferrer">
      <span class="nearby-time">{time}</span>
      <span class="nearby-name">{name}</span>
      <span class="nearby-plate">
        <!-- carNo 非空時顯示 -->
        <span class="plate-chip is-sm">{carNo}</span>
      </span>
      <span class="nearby-dist">{fmtDist(dist)}</span>
    </a>
  </div>
  <p class="nearby-hint">點擊任一列可開啟地圖導航</p>

  <!-- 若 nearbyList.length === 0，改為顯示以下單行文字（取代表格與 hint）：
  <p class="station-address">今天附近 2 公里內已經沒有班次了</p> -->
</article>
```

規則：
- 標題固定「`附近 30 分鐘內沒有車`」；表頭上方固定「`今天附近的班次`」。
- 表格固定呈現 4 項資訊：`時間`、`站名`、`車號`、`距離`，最多 5 筆。
  - `< 420px` 窄手機採用雙行格線（時間在左、站名在上、車牌在下、距離在右），確保 360px 螢幕站名不被擠成垂直單字；`>= 420px` 展開為四欄橫列。
- 每列熱區 `>= 52px`，且**不出現**「推薦」「建議」「最快」等字樣。
- A 卡下方**仍顯示 B 卡「最近」**（第 4-2 節同一元件）。

### 6-2 `mode = "noservice_day"`（今日無該車種班次）

條件：例如週三／週日例行停休，或勾選回收但今日無回收車出勤。

- A 卡沿用 `.master-answer-card.is-list` 外殼：
  - 狀態列：`<span class="answer-label is-near">今日休息</span>`（勾回收時加 `.chip-recycle`）。
  - 標題：若未勾回收且為週三／週日 →「`今天台東市清潔隊例行休息`」；其他情況 →「`今天沒有{kind}班次`」。
  - 副文：
    - 若勾選回收（`requireRecycle === true`）：附一顆按鈕 `.btn-alt-nav.btn-tactile`「`改查一般垃圾車班次 ➔`」，點擊後取消勾選 `#recycleFilterCheckbox` 並重算。
    - 若未勾回收：顯示「`請參考下方早晨定點救急站或預約生活管家代倒`」。
- 下方照常顯示 B 卡（若 `nearest !== null`）、早晨定點救急站卡、生活管家服務卡。

---

## 7. 早晨定點救急站卡（保留，換上明早狀態）

```html
<div class="eod-card">
  <div class="eod-title">🌅 早晨定點救急站</div>
  <div class="eod-desc">週一、二、四、五 07:30–08:30</div>
  <!-- 呼叫 RadarLogic.fixedStationNotice(now.getDay()) -->
  <span class="fixed-status-pill is-open">明早可用</span>
  <!-- 或 -->
  <span class="fixed-status-pill is-closed">明早不開放，下一個開放日：週{X}</span>

  <div class="forecast-list">
    <!-- 沿用 .forecast-item，依距離排序取最多 3 筆 -->
    <div class="forecast-item">
      <div>
        <div class="forecast-name">{st.name}</div>
        <div class="forecast-meta">距您 {fmtDist(dist)} ｜ {st.time}</div>
      </div>
      <a href="https://www.google.com/maps/dir/?api=1&destination={st.lat},{st.lon}"
         target="_blank" rel="noopener noreferrer" class="btn-alt-nav btn-tactile">導航</a>
    </div>
  </div>
</div>
```

規則：
- 星期計算務必使用測試注入時間 `const now = window.RADAR_TEST_NOW ? new Date(window.RADAR_TEST_NOW) : new Date();`，再呼叫 `RadarLogic.fixedStationNotice(now.getDay())`。
- 開放日為週一、二、四、五；狀態膠囊逐字使用回傳的 `text`：「`明早可用`」或「`明早不開放，下一個開放日：週{X}`」。
- **移除**原本小導航鈕上的行內 `style="font-size: 11px; padding: 4px 8px;"`，統一改由 `.btn-alt-nav` 控制（`min-height: 48px`）。
- 距離統一使用 `fmtDist(dist)`，並將說明文字改用 `.forecast-meta`（`14px`、`--color-text-muted`，對比 `>= 7:1`）。

---

## 8. 保留現有元件與局部修正

| 元件 | 處理方式 |
|---|---|
| 品牌標頭 `.radar-header` | 維持現狀不動 |
| 首屏大按鈕 `.btn-hero-find` | 維持「📍 幫我找垃圾車」與現有定位流程不動 |
| 資源回收勾選 `.recycle-toggle-pill` | 文案改為「`♻️ 我要倒資源回收（改找回收車）`」（反映第二輪池切換邏輯）；`min-height` 由 `46px` 升為 `48px` |
| 生活管家服務卡 `.butler-service-card` | 文案與雙方案價格全數保留；只修正對比度：<br>1. `.btn-service-cta` 底色 `#059669` → `#065F46`（白字對比 `7.7:1`）<br>2. `.tier-badge` 池上金底白字 → 改炭黑潮藍字 `#0F2537`（對比 `7.5:1`）<br>3. `.service-pill` 字色 `#92400E` → `#78350F`（對比 `8.7:1`） |
| 分享給家人按鈕 `.btn-share-line` | `min-height` 由 `44px` 升為 `48px` |
| `.countdown-num` 字色 | `--color-alert`（`#D84A38`）於淺底僅約 `4:1`，改用 `--color-alert-text`（`#9F1239`，對比 `>= 7.6:1`） |

---

## 9. 需新增／覆寫的 CSS（貼在 `index.html` `<style>` 最末端）

沿用既有的 `--color-*`、`--font-size-*`、`--space-*`、`--radius-*` 變數與 `.btn-tactile`、`.master-answer-card`、`.btn-alt-nav` 等 class；僅新增以下 9 組最小化樣式：

```css
/* ==========================================================================
   Round 2 新增與無障礙對比修正（約瑟夫視覺規範）
   ========================================================================== */
:root {
  --color-alert-text: #9F1239; /* 日出紅文字高對比版：白／米白底 >= 7.6:1 */
}

/* 現有元件對比與 >= 48px 熱區修正 */
.primary-countdown .countdown-num { color: var(--color-alert-text); }
.btn-share-line { min-height: 48px; }
.recycle-toggle-pill { min-height: 48px; }
.btn-service-cta {
  background-color: #065F46;
  box-shadow: 0 4px 12px rgba(6, 95, 70, 0.22);
}
.tier-badge { color: var(--color-primary); }
.service-pill { color: #78350F; }
.btn-alt-nav {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  min-width: 48px;
  padding: 0 var(--space-md);
  font-size: var(--font-size-sm);
}
.btn-nav-primary:active,
.btn-alt-nav:active,
.nearby-row:active {
  background-color: var(--color-primary-active);
}

/* 1. 卡片角色標籤 */
.answer-label {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 2px 12px;
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-heavy);
  letter-spacing: 0.5px;
}
.answer-label.is-fast { background: var(--color-primary); color: #FFFFFF; }            /* 15.7:1 */
.answer-label.is-both { background: var(--color-primary); color: var(--color-accent); } /* 7.5:1 */
.answer-label.is-near {
  background: #FFFFFF;
  color: var(--color-primary);
  border: 1.5px solid var(--color-primary);
}
.answer-label.is-tight {
  background: var(--color-alert-light);
  color: var(--color-alert-text);
  border: 1px solid #FECDD3;
}

/* 2. 回收車標籤 */
.chip-recycle {
  display: inline-flex;
  align-items: center;
  padding: 2px 10px;
  border-radius: var(--radius-full);
  background: #ECFDF5;
  color: #065F46;
  border: 1px solid #10B981;
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-heavy);
}

/* 3. 站名下方：距離 + 車牌同列 */
.station-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-xs);
  margin-top: -8px;
}
.station-meta-row .badge-distance { font-size: var(--font-size-sm); }

/* 4. 車牌樣式車號 */
.plate-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 3px 10px;
  background: #FFFFFF;
  color: var(--color-text-main);
  border: 2px solid var(--color-text-main);
  border-radius: 6px;
  font-family: "Roboto Mono", "SFMono-Regular", Consolas, var(--font-family-base);
  font-variant-numeric: tabular-nums;
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-heavy);
  letter-spacing: 1.5px;
  line-height: 1;
  white-space: nowrap;
}
.plate-chip.is-sm {
  min-height: 26px;
  padding: 2px 6px;
  font-size: var(--font-size-sm);
  letter-spacing: 1px;
  border-width: 1.5px;
}
.plate-live-tag {
  font-family: var(--font-family-base);
  letter-spacing: 0;
  font-size: 11px;
  font-weight: var(--font-weight-bold);
  background: #ECFDF5;
  color: #065F46;
  border: 1px solid #A7F3D0;
  padding: 1px 6px;
  border-radius: var(--radius-full);
}

/* 5. timeSource=data 資料時間提示（中性灰，非警報） */
.datasource-note {
  background: #F1F5F9;
  color: var(--color-text-main);
  border: 1px solid #CBD5E1;
  border-radius: var(--radius-sm);
  padding: 8px 12px;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
}

/* 6. 比較句 */
.gain-line {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-bold);
  color: var(--color-primary);
  border-left: 4px solid var(--color-accent);
  padding-left: var(--space-sm);
}

/* 7. B 卡：最近（純資訊，低視覺重量） */
.nearest-card {
  background: var(--color-bg-card);
  border: 1px solid var(--color-border-subtle);
  border-radius: var(--radius-lg);
  padding: var(--space-md) var(--space-lg);
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}
.nearest-card-name {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-heavy);
  color: var(--color-text-main);
  line-height: 1.3;
}
.nearest-card-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-xs);
}
.nearest-card-status {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-bold);
}
.nearest-card-status.is-upcoming { color: var(--color-text-main); }
.nearest-card-status.is-done,
.nearest-card-status.is-none { color: var(--color-text-muted); }

/* 8. list 模式：今天附近的班次（360px 窄螢幕自適應雙行格線） */
.master-answer-card.is-list { padding: var(--space-md); }
.nearby-table { display: flex; flex-direction: column; gap: 6px; }
.nearby-head {
  display: grid;
  grid-template-columns: 54px 1fr auto;
  align-items: center;
  gap: var(--space-xs);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-muted);
  padding: 0 10px;
}
.nearby-head .head-name,
.nearby-head .head-plate { display: none; }
.nearby-head .head-dist { text-align: right; }

.nearby-row {
  display: grid;
  grid-template-columns: 54px 1fr auto;
  grid-template-areas:
    "time name dist"
    "time plate dist";
  align-items: center;
  gap: 4px var(--space-xs);
  min-height: 56px;
  padding: 8px 10px;
  background: var(--color-bg-base);
  border: 1px solid var(--color-border-subtle);
  border-radius: var(--radius-sm);
  color: var(--color-text-main);
  text-decoration: none;
}
.nearby-time {
  grid-area: time;
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-heavy);
  color: var(--color-alert-text);
  font-variant-numeric: tabular-nums;
}
.nearby-name {
  grid-area: name;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-bold);
  line-height: 1.3;
}
.nearby-plate { grid-area: plate; display: flex; align-items: center; }
.nearby-dist {
  grid-area: dist;
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
  font-weight: var(--font-weight-bold);
  text-align: right;
  white-space: nowrap;
}
.nearby-hint {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
  text-align: center;
}
.nearby-row:active .nearby-time,
.nearby-row:active .nearby-name,
.nearby-row:active .nearby-dist { color: #FFFFFF; }

@media (min-width: 420px) {
  .master-answer-card.is-list { padding: var(--space-lg); }
  .nearby-head,
  .nearby-row {
    grid-template-columns: 56px 1fr auto 64px;
    grid-template-areas: "time name plate dist";
  }
  .nearby-head .head-name,
  .nearby-head .head-plate { display: block; }
  .nearby-head .head-mobile-combo { display: none; }
}

/* 9. 早晨定點救急站：明早狀態與列表文字 */
.fixed-status-pill {
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  min-height: 32px;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-heavy);
}
.fixed-status-pill.is-open {
  background: #ECFDF5;
  color: #065F46;
  border: 1px solid #A7F3D0;
}
.fixed-status-pill.is-closed {
  background: #F1F5F9;
  color: #334155;
  border: 1px solid #CBD5E1;
}
.forecast-meta {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}
```

### 需新增的 CSS Class 清單（共 9 組）
1. `.answer-label`（含 `.is-fast` / `.is-both` / `.is-near` / `.is-tight`）
2. `.chip-recycle`
3. `.station-meta-row`
4. `.plate-chip`（含 `.is-sm`）＋ `.plate-live-tag`
5. `.datasource-note`
6. `.gain-line`
7. `.nearest-card`（含 `.nearest-card-name` / `.nearest-card-row` / `.nearest-card-status`）
8. `.master-answer-card.is-list` ＋ `.nearby-table` 系列（`.nearby-head` / `.nearby-row` / `.nearby-time` / `.nearby-name` / `.nearby-plate` / `.nearby-dist` / `.nearby-hint`）
9. `.fixed-status-pill`（含 `.is-open` / `.is-closed`）＋ `.forecast-meta`

---

## 10. 驗收檢查點（戴明安燈對照）

1. **熱區**：大按鈕、主導航、備案站導航、清單列、早晨站導航、回收勾選、分享按鈕、服務 CTA 皆 `>= 48px`。
2. **物理按壓回饋**：所有互動元素掛 `.btn-tactile`，按壓瞬間縮放 `0.97`、變暗 `10%` 且無延遲。
3. **高對比 `>= 7:1`**：白/黑潮 `15.7:1`、池上金/黑潮 `7.5:1`、`#9F1239`/白 `8.0:1`、`#065F46`/`#ECFDF5` `7.3:1`、`#555`/白 `7.5:1`、`#334155`/`#F1F5F9` `9.4:1`。池上金 `#E5A93B` 不直接作白底文字。
4. **首屏與順位**：首屏只有一個大按鈕＋回收勾選；結果出來後最上方永遠是立即行動答案（A 卡）。
5. **早晨站測試**：`RADAR_TEST_NOW` 設週五晚 →「`明早不開放，下一個開放日：週一`」；設週日 →「`明早可用`」。
