# 尼奧｜垃圾車雷達唯讀盤點報告（2026-12-09）

- **盤點目標**：`00-03_Brand_LifeButler/00-03-08_Productized_Services/02_外圈代倒垃圾包月_999與1999/05_Trash_Radar_Engine/`
- **原則聲明**：本次純唯讀盤點，未修改目標資料夾任何檔案；且嚴守創辦人（品碩）已決定的 7 項設計，不列為問題。

---

## 1. 雷達程式與資料檔案清單

（以下僅列實際執行／資料檔，已排除 `_archive/` 舊備份與 `evidence/` 截圖；同目錄之驗證／測試／建置腳本另列於表後）

| 檔名 | 行數 | 原始大小 |
| --- | ---: | ---: |
| `index.html` | 1,925 | 64,660 B (63.14 KB) |
| `radar_logic.js` | 297 | 12,687 B (12.39 KB) |
| `cf_worker_trash_proxy.js` | 234 | 9,271 B (9.05 KB) |
| `radar_server.py` | 268 | 11,325 B (11.06 KB) |
| `preview_server.py` | 62 | 2,112 B (2.06 KB) |
| `fetch_schedule_snapshot.js` | 31 | 1,441 B (1.41 KB) |
| `data/garbage_routes.json` | 1 | 111,042 B (108.44 KB) |
| `data/recycling_routes.json` | 6,295 | 164,739 B (160.88 KB) |
| `data/fixed_stations.json` | 1 | 337 B (0.33 KB) |
| `wrangler.toml` | 4 | 116 B (0.11 KB) |

- **同目錄其他輔助／驗證／建置腳本（非線上執行檔案）**：
  - `verify_deming_round2.py`（372 行 / 19,496 B）、`verify_deming_round3.py`（869 行 / 39,550 B）
  - `test_radar_logic_round2.js`（348 行 / 15,448 B）、`test_radar_logic_round3.js`（433 行 / 21,651 B）、`test_frontend_build.py`（165 行 / 8,847 B）、`test_radar_api.py`（155 行 / 7,034 B）、`test_phase4_blind_simulation.py`（136 行 / 6,750 B）、`test_nearest_logic.py`（62 行 / 2,592 B）、`test_recycle_toggle_logic.py`（66 行 / 2,885 B）、`test_founder_cases_round4.py`（12 行 / 356 B）
  - `apply_founder_radar_rules.py`（277 行 / 13,818 B）、`apply_round3_upgrades.py`（414 行 / 20,886 B）、`calc_expected_cases.py`（79 行 / 3,425 B）、`fix_nearest_live.py`（14 行 / 481 B）、`probe_cleanbus_api.py`（218 行 / 10,560 B）、`simulate_fixed_rule.py`（110 行 / 3,938 B）、`simulate_pick_station.py`（107 行 / 3,506 B）、`scratch_check_460.py`（11 行 / 455 B）
  - 種子資料：`taitung_trash_routes_seed.json`（8,766 行 / 271,941 B）、`taitung_fixed_points.json`（48 行 / 1,953 B）

---

## 2. 首屏載入資源實測（原始大小 vs gzip 壓縮後大小）

依據 `index.html` 載入順序（第 11 行 `<script>` 外部 LIFF SDK、第 1242 行 `<script>` 本機 `radar_logic.js`、第 1922 行 `bootstrap()` → 第 1305–1309 行 `Promise.all` 預載三份 JSON）：

| 資源 | 原始大小 | gzip 後大小 |
| --- | ---: | ---: |
| `index.html` | 64,660 B (63.14 KB) | 15,596 B (15.23 KB) |
| `radar_logic.js` | 12,687 B (12.39 KB) | 4,456 B (4.35 KB) |
| `data/garbage_routes.json` | 111,042 B (108.44 KB) | 17,222 B (16.82 KB) |
| `data/recycling_routes.json` | 164,739 B (160.88 KB) | 17,916 B (17.50 KB) |
| `data/fixed_stations.json` | 337 B (0.33 KB) | 220 B (0.21 KB) |
| 外部 `https://static.line-scdn.net/liff/edge/2/sdk.js` | 129,979 B (126.93 KB) | 35,033 B (34.21 KB) |

### 合計與驗收標準（首屏 < 50 KB）對照

- **首屏全部載入資源合計（含外部 LIFF SDK 與首屏 3 份 JSON）**：原始 **483,444 B (472.11 KB)** ｜ gzip **90,443 B (88.32 KB)** → **超出 50 KB 標準（+38.32 KB）**
- **僅計本機首屏資源（不含外部 LIFF SDK）**：原始 **353,465 B (345.18 KB)** ｜ gzip **55,410 B (54.11 KB)** → **超出 50 KB 標準（+4.11 KB）**
- **僅計本機程式碼（`index.html` + `radar_logic.js`，不含 JSON 與外部 SDK）**：原始 **77,347 B (75.53 KB)** ｜ gzip **20,052 B (19.58 KB)**

---

## 3. 最需要改的 5 個地方

1. **禁止使用者縮放頁面**
   - **位置**：`05_Trash_Radar_Engine/index.html` 第 5 行
   - **問題（程式碼事實）**：`<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">` 設定了 `user-scalable=no` 與 `maximum-scale=1.0`，禁止使用者手動縮放頁面。
   - **依據**：#29（設定 `user-scalable` 為 `no` 會阻礙低視能使用者閱讀與理解頁面內容）。

2. **外部 LINE LIFF SDK 同步阻塞 HTML 解析且佔用首屏大多數流量**
   - **位置**：`05_Trash_Radar_Engine/index.html` 第 11 行
   - **問題（程式碼事實）**：`<head>` 內以 `<script charset="utf-8" src="https://static.line-scdn.net/liff/edge/2/sdk.js"></script>` 同步載入外部腳本（原始 126.93 KB、gzip 34.21 KB），未加 `defer` 也未依需要時才載入，會阻斷 HTML 解析，且單檔 gzip 已佔首屏 50 KB 預算的 68.4%。
   - **依據**：#19（延遲載入非阻塞／非關鍵資源）、#23（`defer` 的執行與阻塞行為）。

3. **開頁即預載未勾選的回收車 JSON，且本機資料 `fetch` 無超時控制與畫面錯誤提示**
   - **位置**：`05_Trash_Radar_Engine/index.html` 第 1301、1305–1309、1913–1922 行
   - **問題（程式碼事實）**：頁面載入即由 `bootstrap()` 透過 `Promise.all` 預載全部三份 JSON，包含未勾選「我要倒資源回收」時並不會用到的 `data/recycling_routes.json`（6,295 行、未壓縮空白、gzip 17.50 KB），使本機首屏 gzip 達到 54.11 KB（超標）；此外第 1301 行 `fetch` 未設定 `AbortController` 超時中止，且第 1916–1918 行失敗時僅寫 `console.error`，畫面上沒有任何失敗提示。
   - **依據**：#19（延遲載入非關鍵資源）、#40（使用 `AbortController.abort()` 中止未完成的 `fetch` 請求）；JSON 檔移除多餘縮排與畫面失敗提示為「事實庫沒有」。

4. **即時狀態區初始設為 `display: none`**
   - **位置**：`05_Trash_Radar_Engine/index.html` 第 265–266 行與第 1161 行
   - **問題（程式碼事實）**：第 1161 行的 `<div id="radarLoadingContainer" class="radar-loading-container" aria-live="polite">` 在 CSS 第 265–266 行設為 `display: none;`，使該即時區域初始不在無障礙樹中，動態顯示並更新文字時螢幕閱讀器可能無法正常播報。
   - **依據**：#38（`aria-live` 即時區域應先建立存在於頁面，之後才更新內容）。

5. **缺乏 `prefers-reduced-motion: reduce` 動態降級規則**
   - **位置**：`05_Trash_Radar_Engine/index.html` 第 64–65、110–116、265–289 行等 CSS 動態定義（全檔掃描 `prefers-reduced-motion` 為 0 筆）
   - **問題（程式碼事實）**：全檔定義了按鈕按壓縮放（`scale(0.97)`）、卡片進場過渡及定位轉圈動畫，但沒有任何 `@media (prefers-reduced-motion: reduce)` 規則，無法回應使用者在裝置啟用的減少動態效果設定。
   - **依據**：#34（`prefers-reduced-motion` 設為 `reduce` 值時表示使用者已在裝置啟用減少動態效果設定）。
