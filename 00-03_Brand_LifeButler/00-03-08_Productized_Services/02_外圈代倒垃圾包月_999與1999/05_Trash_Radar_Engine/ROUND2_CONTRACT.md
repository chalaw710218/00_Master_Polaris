# 雷達第二輪改版・共用契約（雪 2026-11-26 制定，各子代理必讀）

## 0. 已查明的錯誤原因（雪親自查證，非推測）
- `index.html` 從未呼叫官方班表 `scheduletime.ashx`（Worker 已有 `/schedule?run_id=` 路由，但前端沒用）。
- 卡片時間 = `data/garbage_routes.json` 裡的靜態 `stops[].time`（檔案最後寫入 2026-11-17 06:49 的快照），
  不是當天官方 `stime`。即時只抓 `Appcarlocation.ashx` 的 GPS；14:20 沒有車在跑 → `hasLiveGps=false` → 顯示「依表定班次推算」。
- 2026-11-26 14:35 實抓 run_id=2558（KEM-8325 一四）甘泉街20號官方 `stime="20:48~20:48"`；
  run_id=1618（回KEH-5218 一五）新生路460號官方 `stime="18:00~18:10"`，資料檔為 17:32 → 資料檔確實會過時。
- 「3.8 公里外 15:30」原因：舊排序只看 `arrivalMin` 最小，沒有距離上限與 30 分鐘時窗。

## 1. 官方班表（林納斯負責 `radar_logic.js`）
- 端點：`https://taitung-trash-proxy.chalaw710218.workers.dev/schedule?run_id=<id>`，回 XML：
  `<ScheduleTime stop_id name lon lat car_no status_id stay_range stime="HH:MM~HH:MM" estimate="...">序號</ScheduleTime>`
- `estimate` 可能值：`HH:MM`（未到，表定）、`約N分`（即時預估）、`已抵達`、`已清運`、`本日不清運`。
- 今天要抓的路線 = garbage_routes.json + recycling_routes.json 中 `trash_day` 含今天星期字的路線
  （run_id：garbage 取 `route_id` 去掉 `TT_OFFICIAL_`；recycling 用 `run_id` 欄）。路線一律「車號＋今天星期幾」對應。
- 今天的站點清單**直接用官方 XML 的站（name/lat/lon/stime/estimate/car_no）**；資料檔只提供路線 meta（車號、是否回收車）。
- 某路線抓取失敗才退回資料檔的站與時間，並標 `timeSource:"data"`（卡片要寫明「官方班表暫時連不上，以資料時間推算」）。
- 車號：`car_no` 非空 → 用它（`carNoSource:"live"`）；否則用資料檔 `truck_plate`（`carNoSource:"data"`）。回收路線 TT_RECYCLE_1618 的資料車號即為 109-UL。

## 2. 挑站規則（品碩 11/26 裁示，不得更動）
- 交通時間 `travelMin`：距離 ≤600m 用步行（67 m/分），否則騎車（416 m/分），最少 1 分。
- 抵達時間 `arrivalMin`：`約N分`→now+N；`已抵達`→now；其他→stime 起始時間。
- 站狀態：`本日不清運`→noservice；`已清運` 或（非即時且 arrivalMin < now）→done；其餘 upcoming。
- 池：未勾回收 = 今天的垃圾車路線；勾回收 = 今天的回收車路線。

### 最近（純距離）
- 在「所有資料檔站點（不分星期）」中找離使用者最近的站名。
- 今天在池中有該站名的班次 → 取下一班 upcoming（時間＋車號，等多久照實寫）；都過了 → 「今天已收過」（附已收時間）；沒有 → 「今天沒有班次」。

### 最快（最早完成倒垃圾）
1. 最近站有 upcoming、`arrivalMin-now ≤ 5` 且趕得上（margin≥0）→ 推薦原地等：「車約 X 分到，建議現在就到路口等」，不看其他站。
2. 否則找候選：upcoming、margin≥0、`arrivalMin-now ≤ 30`、距離 ≤ 2000m。
3. 候選中完成時間與最早者差 ≤2 分鐘視為一樣快 → 取距離最近者。
4. 移動只有在比最近站原地等「快 5 分鐘以上」才推薦，寫「比在最近的站等快 X 分鐘」；
   最近站在 30 分鐘內有車但移動快不到 5 分 → 推薦最近站原地等。
5. 推薦站 margin < 3 → 標「勉強，要立刻出門」，附備案站（另一站、margin≥3）。
6. 30 分鐘內附近沒車 → 不推薦任何遠方站，改為「今天附近的班次」清單：
   每條今天路線取其離使用者最近、2000m 內、upcoming 的一站，依時間排序，最多 5 筆（時間、站名、車號、距離）。
- 最快與最近同一站 → 合併一張卡，標「最快也最近」。

## 3. `computeRadar` 回傳結構（尼奧照此渲染）
```js
{
  mode: "merged" | "split" | "list" | "noservice_day",
  nearest: { name, lat, lon, dist, state: "upcoming"|"done"|"none", time, waitMin, carNo, carNoSource, timeSource, routeName },
  fastest: null | { name, lat, lon, dist, time, waitMin, travelMin, margin, carNo, carNoSource, timeSource, routeName,
                    reason: "wait_here"|"move_faster"|"nearest_ok", fasterByMin, isTight, backup: null|{同欄位} },
  nearbyList: [ { time, name, carNo, dist, lat, lon } ],   // mode=list 時使用
  anyDataFallback: boolean
}
```

## 4. 早晨定點收運救急站（保留）
- 開放日：週一、二、四、五 07:30–08:30。
- 明天是開放日 → 顯示「明早可用」；否則寫「明早不開放，下一個開放日：週X」。

## 5. 測試注入（戴明驗收用）
- `window.RADAR_TEST_NOW`（Date）覆寫現在時間；`window.RADAR_TEST_SCHEDULES`（`{runId: xmlText}`）覆寫官方班表抓取。
