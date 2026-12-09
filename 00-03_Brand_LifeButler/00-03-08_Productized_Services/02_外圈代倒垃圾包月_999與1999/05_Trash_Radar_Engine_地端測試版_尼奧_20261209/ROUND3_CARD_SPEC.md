# 雷達第三輪・三卡版面與唯一警語規範（約瑟夫，給尼奧照做）

> **適用範圍**：`05_Trash_Radar_Engine/index.html` 第三輪渲染與樣式微調（不動 `radar_logic.js` 演算法）。
> **對外文案鐵律**：品牌全稱「生活管家，就醬點！」、自稱「生活管家」，服務動詞一律只用「代倒」；**嚴禁出現「極星」、「Polaris」、「收運」、「收送」**與多餘客套廢話。
> **設計基準**：一屏一區塊、高對比 `>= 7:1`、所有互動熱區 `>= 48px`、按壓物理回饋 `.btn-tactile`。下方 `「 」` 內為**定稿文案**，請逐字照用。

---

## 0. 全頁區塊順序（由上到下）

| 順序 | 區塊 | 出現條件 | 說明 |
|---|---|---|---|
| 1 | 品牌標頭 `.radar-header` | 永遠 | 沿用不動 |
| 2 | 首屏大按鈕 `.btn-hero-find` ＋ 資源回收勾選 `.recycle-toggle-pill` | 永遠 | **不新增任何選單、切換鍵或篩選控制項** |
| 3 | **全畫面唯一警語 `.early-warning-banner`** | `res.showEarlyWarning === true` | 置於 `#radarResultContainer` 最上方，**全螢幕僅出現一次** |
| 4 | **「最快」1～3 張卡 `.fastest-cards-stack`** | `fastestList.length > 0`（`merged` / `split`） | 渲染 1～3 張 `.master-answer-card.is-compact`；不足 3 台不補湊 |
| 4b | `list` / `noservice_day` 主卡 `.master-answer-card.is-list` | `fastestList` 為空時 | 沿用第二輪規格（30 分鐘內無車清單／今日休息） |
| 5 | **獨立 B 卡「最近」 `.nearest-card`** | `nearest !== null` 且非合併卡（`!isMerged`） | 維持既有純距離顯示，無導航鈕、不可點擊 |
| 6 | 早晨定點救急站卡 `.eod-card` | 有結果時 | 沿用第二輪規格 |
| 7 | 生活管家服務卡 `.butler-service-card` | 有結果時 | 沿用第二輪規格（維持高對比與「代倒」用詞） |
| — | 8 大生活圈兜底 `.district-fallback-matrix` | 定位失敗時 | 沿用不動 |

### 共用格式化函式（沿用 `index.html`）
- `fmtDist(m)`：`m < 1000` →「`{m} 公尺`」；否則 →「`{(m / 1000).toFixed(1)} 公里`」
- `fmtTravel(dist, travelMin)`：`dist <= 600` →「`走路約 {travelMin} 分`」；否則 →「`騎車約 {travelMin} 分`」（只顯示單一交通方式）
- `X = Math.max(1, item.waitMin)`
- `timeLabel(timeSource)`：`timeSource === "data"` →「`資料時間`」；否則 →「`官方時間`」
- `leaveBy(time, travelMin)`：`hmToMin(time) - travelMin` 轉回 `HH:MM`
- `formatLiveStatus(text)`：若 `text` 已「`即時`」開頭則原樣回傳；否則回傳「`即時：${text}`」（例：`即時：約 4 分`、`即時：已抵達`）

---

## 1. 全畫面唯一警語 `.early-warning-banner`

- **出現條件**：`res.showEarlyWarning === true`（沒有即時狀態時為 `true`）。
- **位置與數量限制**：作為 `#radarResultContainer` 的**第一個子元素**，全螢幕只渲染一次；**嚴禁在任一張卡片內部重複出現**。
- **定稿文案**：`⚠️ 車可能提早到，建議提早出門`

```html
<!-- 僅當 res.showEarlyWarning === true 時，於 #radarResultContainer 最上方渲染一次 -->
<div class="early-warning-banner" role="status">
  ⚠️ 車可能提早到，建議提早出門
</div>
```

---

## 2. 「最快」1～3 張卡（`.fastest-cards-stack` 內渲染 `.master-answer-card.is-compact`）

### 2-1 渲染規則
1. 資料來源：`const list = Array.isArray(res.fastestList) ? res.fastestList.slice(0, 3) : [];`
2. 當 `list.length > 0` 時，將卡片全部包在 `<div class="fastest-cards-stack">` 中依序渲染；有幾張出幾張（1～3 張），**不足 3 台不補空白或兜底假卡**。
3. **3 張卡共用同一套精簡 HTML 格式**，無廢話、無多餘切換控件：
   - **狀態列 `.card-status-bar`**：
     - 排名標籤：
       - `item.rank === 1 && item.isMerged === true` → `<span class="answer-label is-both">最快也最近</span>`
       - `item.rank === 1 && !item.isMerged` → `<span class="answer-label is-fast">最快 #1</span>`
       - `item.rank > 1` → `<span class="answer-label is-rank">最快 #${item.rank}</span>`
     - 勾選回收（`requireRecycle === true`）→ `<span class="chip-recycle">♻️ 回收車</span>`
     - 該卡即時狀態（`item.hasLiveStatus === true && item.liveStatusText`）→ `<span class="live-status-pill">${escapeHtml(formatLiveStatus(item.liveStatusText))}</span>`
     - 時間勉強（`item.isTight === true`）→ `<span class="answer-label is-tight">勉強</span>`
   - **資料時間提醒**（僅該卡 `item.timeSource === "data"`）：
     - `<p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>`
   - **主標 `.target-station-title`**：
     - `item.rank === 1 && item.isMerged === true` → `就在 <span class="station-name">{name}</span>`
     - 其餘（第 1 張未合併、第 2 張、第 3 張）→ `去 <span class="station-name">{name}</span>`
   - **中繼列 `.station-meta-row`**：
     - 距離與單一交通方式：`<span class="badge-distance">距您 {fmtDist(dist)} · {fmtTravel(dist, travelMin)}</span>`
     - 各自車號：呼叫 `renderPlateChip(item.carNo, item.carNoSource, false)`（`carNoSource === "live"` 加 `<span class="plate-live-tag">即時</span>`，否則不加；無車號不渲染）。
   - **時間行 `.arrival-time-block`**：
     - 第 1 名且 `item.reason === "wait_here"`：
       - 主句：`車約 <span class="countdown-num">{X}</span> 分到，建議現在就到路口等`
       - 副句：`{timeLabel(timeSource)} {time}`
     - 其餘情況（第 1 名非 `wait_here`、第 2 名、第 3 名）：
       - 主句：`車約 <span class="countdown-num">{X}</span> 分到（{time}）`
       - 副句：`{timeLabel(timeSource)} {time} · 最晚 {leaveBy} 出門`
   - **比較句 `.gain-line`**（僅 `item.rank === 1 && !item.isMerged` 顯示，避免 #2/#3 冗長）：
     - `item.reason === "move_faster" && item.fasterByMin != null` → `比在最近的站等快 {fasterByMin} 分鐘`
     - 否則若 `res.nearest?.state === "none"` → `最近的站今天沒有班次，這站最快`
     - 否則若 `res.nearest?.state === "done"` → `最近的站今天已收過，這站最快`
     - 否則 → `最近的站這班趕不上，改去這站最快`
   - **勉強警告與備案 `.urgency-warning-card`**（僅 `item.isTight === true`）：
     - 沿用第二輪結構：`⚠️ 勉強，要立刻出門` + `{fmtTravel}到站，只剩 {Math.max(0, margin)} 分鐘緩衝。`；若 `item.backup !== null` 附上 `.alternative-station-box`。
   - **行動列 `.card-action-block`**：
     - 所有卡片：單一導航大按鈕 `.btn-nav-primary.btn-tactile`（`min-height: 48px`）→ `🗺️ 導航到 {name}`
     - **僅第 1 名（`item.rank === 1`）保留分享按鈕** `.btn-share-line.btn-tactile` → `📲 分享這班車給家人（LINE）`；第 2、3 名不放分享鈕以保持三卡精簡。

### 2-2 標準 HTML 結構範例

```html
<div class="fastest-cards-stack">
  <article class="master-answer-card is-compact" data-rank="{item.rank}">
    <div class="card-status-bar">
      <!-- rank===1: isMerged ? .is-both「最快也最近」 : .is-fast「最快 #1」；rank>1: .is-rank「最快 #{rank}」 -->
      <span class="answer-label is-fast">最快 #1</span>
      <!-- requireRecycle === true 時顯示 -->
      <span class="chip-recycle">♻️ 回收車</span>
      <!-- item.hasLiveStatus && item.liveStatusText 時顯示 -->
      <span class="live-status-pill">即時：約 4 分</span>
      <!-- item.isTight === true 時顯示 -->
      <span class="answer-label is-tight">勉強</span>
    </div>

    <!-- item.timeSource === "data" 時顯示 -->
    <p class="datasource-note">ⓘ 官方班表暫時連不上，以資料時間推算</p>

    <h2 class="target-station-title">去 <span class="station-name">{name}</span></h2>
    <div class="station-meta-row">
      <span class="badge-distance">距您 {fmtDist(dist)} · {fmtTravel(dist, travelMin)}</span>
      <span class="plate-chip">{carNo}<!-- carNoSource==='live' 加 <span class="plate-live-tag">即時</span> --></span>
    </div>

    <div class="arrival-time-block">
      <div class="primary-countdown">車約 <span class="countdown-num">{X}</span> 分到（{time}）</div>
      <div class="transit-metric-row">{timeLabel(timeSource)} {time} · 最晚 {leaveBy} 出門</div>
    </div>

    <!-- 僅 rank === 1 && !isMerged 時顯示 -->
    <p class="gain-line">比在最近的站等快 {fasterByMin} 分鐘</p>

    <!-- item.isTight === true 時插入 .urgency-warning-card -->

    <div class="card-action-block">
      <a class="btn-nav-primary btn-tactile"
         href="https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
         target="_blank" rel="noopener noreferrer">🗺️ 導航到 {name}</a>
      <!-- 僅 item.rank === 1 保留分享按鈕 -->
      <button type="button" class="btn-share-line btn-tactile"
              onclick="shareCurrentCard()">📲 分享這班車給家人（LINE）</button>
    </div>
  </article>
</div>
```

---

## 3. 獨立 B 卡「最近」（`.nearest-card`）

- **出現條件**：`res.nearest !== null` 且第 1 張未合併（`const firstMerged = list[0]?.isMerged || res.mode === "merged"; !firstMerged`）。
  - 即 `split`、`list`、`noservice_day` 時顯示於下方；`merged` 時已併入「最快也最近」卡，不重複渲染。
- **結構與文案**：100% 沿用第二輪 `renderNearestCard(res.nearest)`（無陰影加高、無導航按鈕、不可點擊）：
  - `upcoming`：`waitMin <= 0` →「`今天{timeLabel(timeSource)} {time} · 車正到站`」；否則 →「`今天{timeLabel(timeSource)} {time} · 還要等 {waitMin} 分`」
  - `done`：「`今天已收過（{time}）`」
  - `none`：「`今天沒有班次`」（不渲染 `.plate-chip`）

---

## 4. 其餘保留區塊與文案清理

| 區塊 | 第三輪處理方式 |
|---|---|
| `list` 模式（30 分鐘內無車） | 沿用 `.master-answer-card.is-list`（最多 5 筆，360px 雙行格線，熱區 `>= 56px`）；若 `res.showEarlyWarning === true`，唯一警語同樣僅出現在 `#radarResultContainer` 最上方 |
| `noservice_day` 模式 | 沿用 `.master-answer-card.is-list`（「`今天台東市清潔隊例行休息`」／「`今天沒有{kind}班次`」＋ 切換回垃圾車按鈕或引導至早晨定點救急站／生活管家代倒） |
| 資源回收勾選框 `.recycle-toggle-pill` | 保留現狀（`♻️ 我要倒資源回收（改找回收車）`，`min-height: 48px`），**不新增任何控制項** |
| 早晨定點救急站 `.eod-card` | 保留現狀（`明早可用`／`明早不開放，下一個開放日：週{X}`，最多 3 筆，`.btn-alt-nav` >= 48px） |
| 生活管家服務卡 `.butler-service-card` | 保留現狀與雙方案價格，維持高對比（`#065F46`、`#0F2537`、`#78350F`）與「代倒」用詞 |
| 8 大生活圈兜底 `.district-fallback-matrix` | 保留現狀 |
| 用詞與廢話清查 | 檢查整份頁面（含註解與錯誤訊息），**不得出現「收運」「收送」「極星」「Polaris」**；分享文案與卡片不加多餘說明文字 |

---

## 5. 相對 `index.html` 需新增與微調的 CSS 清單

以下 CSS 請直接追加於 `index.html` `<style>` 最末端（Round 2 區塊之後），沿用既有 Design Tokens（`--color-*`、`--font-size-*`、`--space-*`、`--radius-*`），不改動全域基準變數。

### 異動總覽
1. **新增 `.early-warning-banner`**：全螢幕唯一提早到警語（淡池上金 `#FDF6E9` 底、深棕 `#78350F` 字對比 `8.5:1`、4px 池上金左框）。
2. **新增 `.fastest-cards-stack`**：包覆 1～3 張「最快」卡片的縱向堆疊容器（`gap: var(--space-sm)`）。
3. **新增 `.master-answer-card.is-compact`（含 `[data-rank="2"]` / `[data-rank="3"]` 微降陰影）**：收斂單卡內距、字級與主導航鈕高度（`min-height: 48px`），讓 3 張卡在手機螢幕上節奏俐落不臃腫。
4. **新增 `.answer-label.is-rank`**：供「最快 #2」「最快 #3」使用（`#F1F5F9` 底配 `#0F2537` 字，對比 `14.2:1`），明確區隔第 1 名實心標籤。
5. **新增 `.live-status-pill`**：單張卡片的即時狀態小標（`#ECFDF5` 底配 `#065F46` 字，對比 `7.2:1`）。
6. **微調 `.card-status-bar`**：設定 `gap: 6px var(--space-xs);`，確保多枚狀態標籤換行時上下不貼死。

```css
/* ==========================================================================
   Round 3 三卡版面與唯一警語樣式（約瑟夫視覺規範，接續 Round 2 末端）
   ========================================================================== */

/* 1. 全畫面唯一提早到警語（#FDF6E9 底配 #78350F 字：對比 8.5:1） */
.early-warning-banner {
  background-color: var(--color-accent-light);
  color: #78350F;
  border: 1px solid #FDE68A;
  border-left: 4px solid var(--color-accent);
  border-radius: var(--radius-md);
  padding: 10px 14px;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-bold);
  line-height: 1.4;
}

/* 2. 「最快」1～3 張卡縱向容器 */
.fastest-cards-stack {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

/* 3. 多枚狀態小標換行間距微調 */
.card-status-bar {
  gap: 6px var(--space-xs);
}

/* 4. 第 2、3 名排名標籤（#0F2537 字 / #F1F5F9 底：對比 14.2:1） */
.answer-label.is-rank {
  background-color: #F1F5F9;
  color: var(--color-primary);
  border: 1.5px solid var(--color-primary);
}

/* 5. 各卡即時狀態小標（#065F46 字 / #ECFDF5 底：對比 7.2:1） */
.live-status-pill {
  display: inline-flex;
  align-items: center;
  min-height: 26px;
  padding: 2px 10px;
  border-radius: var(--radius-full);
  background-color: #ECFDF5;
  color: #065F46;
  border: 1px solid #10B981;
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-heavy);
  white-space: nowrap;
}

/* 6. 精簡三卡共用節奏（.master-answer-card.is-compact） */
.master-answer-card.is-compact {
  padding: var(--space-md);
  gap: var(--space-sm);
}
.master-answer-card.is-compact[data-rank="2"],
.master-answer-card.is-compact[data-rank="3"] {
  box-shadow: var(--shadow-card);
}
.master-answer-card.is-compact .target-station-title {
  font-size: var(--font-size-md);
  line-height: 1.3;
}
.master-answer-card.is-compact[data-rank="1"] .target-station-title {
  font-size: clamp(1.25rem, 5.2vw, 1.45rem);
}
.master-answer-card.is-compact .station-meta-row {
  margin-top: -4px;
}
.master-answer-card.is-compact .arrival-time-block {
  padding: var(--space-sm) var(--space-md);
  gap: 4px;
}
.master-answer-card.is-compact .primary-countdown {
  font-size: var(--font-size-base);
}
.master-answer-card.is-compact .primary-countdown .countdown-num {
  font-size: var(--font-size-lg);
}
.master-answer-card.is-compact .urgency-warning-card {
  padding: var(--space-sm);
}
.master-answer-card.is-compact .btn-nav-primary {
  min-height: 48px;
}
```

---

## 6. 驗收檢查點（戴明安燈對照）

1. **唯一警語不重複**：`res.showEarlyWarning === true` 時，畫面上僅 `#radarResultContainer` 最上方出現一次 `⚠️ 車可能提早到，建議提早出門`；三張卡內絕對找不到第二條。`showEarlyWarning === false` 時完全不渲染。
2. **1～3 張卡數量與車號**：`fastestList` 有幾筆就渲染幾張 `.master-answer-card.is-compact`（1～3 張，不足 3 張不補湊），每張各帶自己的車號 `.plate-chip` 與各自 `live-status-pill`（若 `hasLiveStatus === true`）。
3. **無新控制項**：畫面無任何新增下拉選單、分頁鈕或展開切換；僅保留首屏大按鈕與回收勾選框。
4. **熱區與對比**：所有導航、分享、勾選與兜底鈕皆 `>= 48px` 且掛 `.btn-tactile`；文字對比皆 `>= 7:1`。
5. **用詞零違規**：全頁無「極星」「Polaris」「收運」「收送」。
