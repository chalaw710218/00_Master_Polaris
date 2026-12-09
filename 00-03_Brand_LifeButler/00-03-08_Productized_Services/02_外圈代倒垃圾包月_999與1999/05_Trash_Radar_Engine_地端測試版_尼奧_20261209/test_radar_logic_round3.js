// ==========================================================================
// 雷達第三輪核心邏輯測試（林納斯）
// 驗證 fastestList（最多 3 台不同車號）、hasLiveStatus、showEarlyWarning 與「最近」純距離不變性
// 執行：node test_radar_logic_round3.js
// ==========================================================================
'use strict';

const assert = require('assert');
const fs = require('fs');
const path = require('path');

const RadarLogic = require('./radar_logic.js');
const {
  parseScheduleXml,
  getTodayRuns,
  buildTodayStops,
  computeRadar,
  minToHm
} = RadarLogic;

const garbageRoutes = require('./data/garbage_routes.json');
const recyclingRoutes = require('./data/recycling_routes.json');
const allDataStops = garbageRoutes
  .flatMap((r) => r.stops || [])
  .concat(recyclingRoutes.flatMap((r) => r.stops || []));

const SNAPSHOT_DIR = path.join(__dirname, 'evidence', 'schedule_snapshot_20261126');

function loadSnapshotMap(runs) {
  const map = {};
  for (const r of runs) {
    const p = path.join(SNAPSHOT_DIR, `${r.runId}.xml`);
    if (fs.existsSync(p)) {
      map[r.runId] = fs.readFileSync(p, 'utf8');
    }
  }
  return map;
}

function makeMockXmlFromData(run, carNoOverride = '') {
  const esc = (s) => String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/"/g, '&quot;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
  const rows = run.dataStops.map((s, idx) => (
    `  <ScheduleTime stop_id="${idx + 1}" name="${esc(s.name)}" lon="${s.lon}" lat="${s.lat}" car_no="${esc(carNoOverride)}" status_id="0" stay_range="沿途清運" stime="${s.time}~${s.time}" estimate="${s.time}">${idx + 1}</ScheduleTime>`
  ));
  return `<?xml version="1.0" encoding="utf-8"?>\n<Items>\n${rows.join('\n')}\n</Items>`;
}

function assertUniqueCars(list, label) {
  const keys = list.map((c) => String(c.carNo || '').trim().toUpperCase());
  const set = new Set(keys);
  assert.strictEqual(set.size, keys.length, `${label} 車號不可重複，實得: ${keys.join(', ')}`);
}

let passed = 0;
function runTest(title, fn) {
  fn();
  passed += 1;
  console.log(`PASS [${passed}] ${title}`);
}

const thuRuns = getTodayRuns(garbageRoutes, recyclingRoutes, 4);
const thuSchedules = loadSnapshotMap(thuRuns);
const thuStops = buildTodayStops(thuRuns, thuSchedules);

// --------------------------------------------------------------------------
// 1. 前一輪 4 情境 (a)(b)(c)(d) 全部通過，且 (b)(c)(d) fastestList 車號互不相同
// --------------------------------------------------------------------------
runTest('1-(a) 週四 14:20 甘泉街20號：mode=list, fastestList=[], nearbyList 含 hasLiveStatus, showEarlyWarning=true', () => {
  const run2558Stops = parseScheduleXml(thuSchedules['2558']);
  const officialStop = run2558Stops.find((s) => s.name === '甘泉街20號');
  const res = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 14 * 60 + 20,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });

  assert.strictEqual(res.mode, 'list');
  assert.strictEqual(res.fastest, null);
  assert.deepStrictEqual(res.fastestList, []);
  assert.strictEqual(res.nearest.name, '甘泉街20號');
  assert.strictEqual(res.nearest.time, minToHm(officialStop.stimeMin));
  assert.strictEqual(res.nearest.hasLiveStatus, false);
  assert.strictEqual(res.nearest.liveStatusText, '');
  assert.ok(res.nearbyList.length > 0 && res.nearbyList.length <= 5);
  assert.ok(res.nearbyList.every((x) => typeof x.hasLiveStatus === 'boolean'));
  assert.strictEqual(res.showEarlyWarning, true);
  console.log(`   [數據 (a)] mode=${res.mode}, nearest=${res.nearest.name}(${res.nearest.time}), nearbyList=${res.nearbyList.length}, showEarlyWarning=${res.showEarlyWarning}`);
});

runTest('1-(b) 週二 16:50 新生路460號：mode=merged, fastestList 車號互不相同且欄位完整', () => {
  const tueRuns = getTodayRuns(garbageRoutes, recyclingRoutes, 2);
  const tueSchedules = {};
  for (const r of tueRuns) tueSchedules[r.runId] = makeMockXmlFromData(r, '');
  const tueStops = buildTodayStops(tueRuns, tueSchedules);

  const res = computeRadar({
    allDataStops,
    todayStops: tueStops,
    nowMin: 16 * 60 + 50,
    userLat: 22.7594,
    userLon: 121.14,
    requireRecycle: false
  });

  assert.strictEqual(res.mode, 'merged');
  assert.strictEqual(res.nearest.name, '新生路460號');
  assert.ok(res.fastestList.length >= 1 && res.fastestList.length <= 3);
  assert.strictEqual(res.fastest, res.fastestList[0]);
  assert.strictEqual(res.fastestList[0].rank, 1);
  assert.strictEqual(res.fastestList[0].reason, 'wait_here');
  assert.strictEqual(res.fastestList[0].isMerged, true);
  assert.strictEqual(res.fastestList[0].carNo, 'KEH-5218');
  for (let i = 1; i < res.fastestList.length; i++) {
    assert.strictEqual(res.fastestList[i].rank, i + 1);
    assert.strictEqual(res.fastestList[i].reason, 'alt_car');
    assert.strictEqual(res.fastestList[i].fasterByMin, null);
    assert.strictEqual(res.fastestList[i].isMerged, false);
    assert.strictEqual(res.fastestList[i].backup, null);
  }
  assertUniqueCars(res.fastestList, '(b)');
  assert.strictEqual(res.showEarlyWarning, true);
  console.log(`   [數據 (b)] mode=${res.mode}, fastestList=${res.fastestList.map((c) => `${c.rank}:${c.carNo}@${c.name}(${c.time})`).join(' | ')}`);
});

runTest('1-(c) 週四 15:55 / 15:57 四川路二段156號：mode=merged, fastestList 車號互不相同且保留第2輪 backup 相容性', () => {
  const res1555 = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 15 * 60 + 55,
    userLat: 22.73621,
    userLon: 121.1148,
    requireRecycle: false
  });
  assert.strictEqual(res1555.mode, 'merged');
  assert.strictEqual(res1555.fastest.name, '四川路二段156號');
  assert.strictEqual(res1555.fastest.reason, 'wait_here');
  assert.strictEqual(res1555.fastest.carNo, 'KEH-5109');
  assert.ok(res1555.fastestList.length >= 1 && res1555.fastestList.length <= 3);
  assertUniqueCars(res1555.fastestList, '(c-1555)');

  const res1557 = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 15 * 60 + 57,
    userLat: 22.73621,
    userLon: 121.1148,
    requireRecycle: false
  });
  assert.strictEqual(res1557.mode, 'merged');
  assert.strictEqual(res1557.fastestList[0].isTight, true);
  assert.ok(res1557.fastestList[0].backup, '第 1 名 isTight 時應保留 backup');
  assertUniqueCars(res1557.fastestList, '(c-1557)');
  console.log(`   [數據 (c-1555)] fastestList=${res1555.fastestList.map((c) => `${c.rank}:${c.carNo}@${c.name}(${c.time})`).join(' | ')}`);
});

runTest('1-(d) 週四 15:54 民航路653巷：mode=split, move_faster 且 fastestList 車號互不相同', () => {
  const res = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 15 * 60 + 54,
    userLat: 22.75671,
    userLon: 121.1187,
    requireRecycle: false
  });
  assert.strictEqual(res.mode, 'split');
  assert.strictEqual(res.nearest.name, '民航路653巷');
  assert.strictEqual(res.fastest.name, '綏遠路1段152巷24弄');
  assert.strictEqual(res.fastest.reason, 'move_faster');
  assert.strictEqual(res.fastest.fasterByMin, 9);
  assert.strictEqual(res.fastestList[0].isMerged, false);
  assert.ok(res.fastestList.length >= 1 && res.fastestList.length <= 3);
  assertUniqueCars(res.fastestList, '(d)');
  console.log(`   [數據 (d)] mode=${res.mode}, fastestList=${res.fastestList.map((c) => `${c.rank}:${c.carNo}@${c.name}(${c.time})`).join(' | ')}`);
});

// --------------------------------------------------------------------------
// 2. 不足 3 台不同車號 → fastestList.length 如實為 1 或 2，絕不補湊同車號
// --------------------------------------------------------------------------
runTest('2. 不足 3 台不同車號（同車號多站）：僅 1 台或 2 台時如實回傳 1 或 2 張卡', () => {
  // 僅 1 台車、3 個符合條件的站點
  const xml1Car = `
    <Items>
      <ScheduleTime name="A1站" lon="121.1386" lat="22.75831" car_no="CAR-0001" stime="18:10~18:10" estimate="18:10">1</ScheduleTime>
      <ScheduleTime name="A2站" lon="121.1392" lat="22.75831" car_no="CAR-0001" stime="18:12~18:12" estimate="18:12">2</ScheduleTime>
      <ScheduleTime name="A3站" lon="121.1398" lat="22.75831" car_no="CAR-0001" stime="18:15~18:15" estimate="18:15">3</ScheduleTime>
    </Items>`;
  const run1 = [{ runId: '9001', plate: 'CAR-0001', routeName: '測試一車', isRecycle: false, dataStops: [] }];
  const stops1 = buildTodayStops(run1, { '9001': xml1Car });
  const res1 = computeRadar({
    allDataStops: [{ name: 'A1站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stops1,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(res1.fastestList.length, 1, '只有 1 台車時 fastestList 長度必須為 1');
  assert.strictEqual(res1.fastestList[0].carNo, 'CAR-0001');

  // 2 台車、各自有多個站點（含第 2 台車大小寫空白差異仍視為同車號）
  const xmlCarA = `
    <Items>
      <ScheduleTime name="A1站" lon="121.1386" lat="22.75831" car_no="car-0001" stime="18:10~18:10" estimate="18:10">1</ScheduleTime>
      <ScheduleTime name="A2站" lon="121.1390" lat="22.75831" car_no=" CAR-0001 " stime="18:11~18:11" estimate="18:11">2</ScheduleTime>
    </Items>`;
  const xmlCarB = `
    <Items>
      <ScheduleTime name="B1站" lon="121.1420" lat="22.75831" car_no="CAR-0002" stime="18:13~18:13" estimate="18:13">1</ScheduleTime>
      <ScheduleTime name="B2站" lon="121.1400" lat="22.75831" car_no="CAR-0002" stime="18:14~18:14" estimate="18:14">2</ScheduleTime>
    </Items>`;
  const runs2 = [
    { runId: '9001', plate: 'CAR-0001', routeName: '一線', isRecycle: false, dataStops: [] },
    { runId: '9002', plate: 'CAR-0002', routeName: '二線', isRecycle: false, dataStops: [] }
  ];
  const stops2 = buildTodayStops(runs2, { '9001': xmlCarA, '9002': xmlCarB });
  const res2 = computeRadar({
    allDataStops: [{ name: 'A1站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stops2,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(res2.fastestList.length, 2, '只有 2 台不同車時 fastestList 長度必須為 2');
  assertUniqueCars(res2.fastestList, '2-car');
  // 驗證第 2 名於 2 分鐘同速門檻內選較近站 B2站
  assert.strictEqual(res2.fastestList[1].name, 'B2站');
});

// --------------------------------------------------------------------------
// 3. 勾選回收（requireRecycle: true，週四 18:10 甘泉街20號快照）→ 3 張回收車卡且車號互不相同
// --------------------------------------------------------------------------
runTest('3. 勾選回收（週四 18:10 甘泉街20號快照）：fastestList 回傳 3 張回收車卡且車號互不相同', () => {
  const res = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 18 * 60 + 10,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: true
  });

  assert.strictEqual(res.fastestList.length, 3, `應回傳 3 張回收車卡，實得 ${res.fastestList.length}`);
  assertUniqueCars(res.fastestList, '週四18:10回收');
  assert.deepStrictEqual(res.fastestList.map((c) => c.rank), [1, 2, 3]);
  assert.strictEqual(res.fastestList[1].reason, 'alt_car');
  assert.strictEqual(res.fastestList[2].reason, 'alt_car');
  console.log(`   [數據 回收18:10] mode=${res.mode}, fastestList=${res.fastestList.map((c) => `${c.rank}:${c.carNo}@${c.name}(${c.time},dist=${c.dist}m)`).join(' | ')}`);
});

// --------------------------------------------------------------------------
// 4. 已清運站點絕不進入 fastestList
// --------------------------------------------------------------------------
runTest('4. 已清運站點（及本日不清運）絕不進入 fastestList', () => {
  const xml = `
    <Items>
      <ScheduleTime name="已清站" lon="121.1386" lat="22.75831" car_no="CAR-DONE" stime="18:05~18:05" estimate="已清運">1</ScheduleTime>
      <ScheduleTime name="停收站" lon="121.1387" lat="22.75831" car_no="CAR-NONE" stime="18:06~18:06" estimate="本日不清運">2</ScheduleTime>
      <ScheduleTime name="正常站1" lon="121.1390" lat="22.75831" car_no="CAR-LIVE1" stime="18:10~18:10" estimate="約10分">3</ScheduleTime>
      <ScheduleTime name="正常站2" lon="121.1395" lat="22.75831" car_no="CAR-LIVE2" stime="18:15~18:15" estimate="約15分">4</ScheduleTime>
    </Items>`;
  const dummy = [{ runId: '7777', plate: 'DEF-0001', routeName: '混測線', isRecycle: false, dataStops: [] }];
  const stops = buildTodayStops(dummy, { '7777': xml });
  const res = computeRadar({
    allDataStops: [{ name: '已清站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stops,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(res.nearest.name, '已清站');
  assert.strictEqual(res.nearest.state, 'done');
  assert.ok(!res.fastestList.some((c) => c.name === '已清站' || c.name === '停收站'), '已清運/本日不清運不得進入 fastestList');
  assert.strictEqual(res.fastestList.length, 2);
  assert.deepStrictEqual(res.fastestList.map((c) => c.carNo), ['CAR-LIVE1', 'CAR-LIVE2']);
});

// --------------------------------------------------------------------------
// 5. showEarlyWarning：無即時狀態為 true；全部顯示卡片皆為 約X分 或 已抵達 時為 false
// --------------------------------------------------------------------------
runTest('5. showEarlyWarning：無即時狀態為 true，全數即時（約X分/已抵達）為 false，停收日為 false', () => {
  // 5a: 全部顯示卡片皆為 約X分 / 已抵達 → false（split 模式且 nearest 也為即時）
  const runsAllLive = [
    { runId: '6001', plate: 'L1', routeName: '線1', isRecycle: false, dataStops: [] },
    { runId: '6002', plate: 'L2', routeName: '線2', isRecycle: false, dataStops: [] },
    { runId: '6003', plate: 'L3', routeName: '線3', isRecycle: false, dataStops: [] }
  ];
  const stopsAllLive = buildTodayStops(runsAllLive, {
    '6001': `<Items><ScheduleTime name="最近站" lon="121.1386" lat="22.75831" car_no="LIVE-1" stime="18:20~18:20" estimate="約20分">1</ScheduleTime></Items>`,
    '6002': `<Items><ScheduleTime name="別站A" lon="121.1400" lat="22.75831" car_no="LIVE-2" stime="18:05~18:05" estimate="約5分">1</ScheduleTime></Items>`,
    '6003': `<Items><ScheduleTime name="別站B" lon="121.1405" lat="22.75831" car_no="LIVE-3" stime="18:00~18:00" estimate="已抵達">1</ScheduleTime></Items>`
  });
  const resAllLive = computeRadar({
    allDataStops: [{ name: '最近站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsAllLive,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resAllLive.mode, 'split');
  assert.strictEqual(resAllLive.nearest.hasLiveStatus, true);
  assert.strictEqual(resAllLive.nearest.liveStatusText, '約20分');
  assert.ok(resAllLive.fastestList.every((c) => c.hasLiveStatus === true));
  assert.strictEqual(resAllLive.showEarlyWarning, false, '全部顯示站皆為即時狀態時 showEarlyWarning 必須為 false');

  // 5b: split 模式中 nearest 為 upcoming 但無即時狀態（即使 fastestList 全即時）→ true
  const stopsNearNoLive = buildTodayStops(runsAllLive, {
    '6001': `<Items><ScheduleTime name="最近站" lon="121.1386" lat="22.75831" car_no="LIVE-1" stime="18:20~18:20" estimate="18:20">1</ScheduleTime></Items>`,
    '6002': `<Items><ScheduleTime name="別站A" lon="121.1400" lat="22.75831" car_no="LIVE-2" stime="18:05~18:05" estimate="約5分">1</ScheduleTime></Items>`,
    '6003': `<Items><ScheduleTime name="別站B" lon="121.1405" lat="22.75831" car_no="LIVE-3" stime="18:07~18:07" estimate="約7分">1</ScheduleTime></Items>`
  });
  const resNearNoLive = computeRadar({
    allDataStops: [{ name: '最近站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsNearNoLive,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resNearNoLive.mode, 'split');
  assert.strictEqual(resNearNoLive.nearest.state, 'upcoming');
  assert.strictEqual(resNearNoLive.nearest.hasLiveStatus, false);
  assert.strictEqual(resNearNoLive.showEarlyWarning, true, 'split 模式下 nearest upcoming 無即時狀態應為 true');

  // 5c: merged 模式下全部 fastestList 卡片皆為即時（約X分）→ false
  const stopsMergedLive = buildTodayStops(runsAllLive.slice(0, 2), {
    '6001': `<Items><ScheduleTime name="最近站" lon="121.1386" lat="22.75831" car_no="LIVE-1" stime="18:02~18:02" estimate="約2分">1</ScheduleTime></Items>`,
    '6002': `<Items><ScheduleTime name="別站A" lon="121.1386" lat="22.75831" car_no="LIVE-2" stime="18:04~18:04" estimate="約4分">1</ScheduleTime></Items>`
  });
  const resMergedLive = computeRadar({
    allDataStops: [{ name: '最近站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsMergedLive,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resMergedLive.mode, 'merged');
  assert.strictEqual(resMergedLive.fastestList.length, 2);
  assert.strictEqual(resMergedLive.fastestList[0].liveStatusText, '約2分');
  assert.strictEqual(resMergedLive.fastestList[1].liveStatusText, '約4分');
  assert.strictEqual(resMergedLive.showEarlyWarning, false);

  // 5d: nearest 為「已抵達」且 fastestList 為「約X分」→ mode=split，全數為即時狀態故 showEarlyWarning=false
  const stopsArrivedLive = buildTodayStops(runsAllLive.slice(0, 2), {
    '6001': `<Items><ScheduleTime name="最近站" lon="121.1386" lat="22.75831" car_no="LIVE-1" stime="18:00~18:00" estimate="已抵達">1</ScheduleTime></Items>`,
    '6002': `<Items><ScheduleTime name="別站A" lon="121.1390" lat="22.75831" car_no="LIVE-2" stime="18:03~18:03" estimate="約3分">1</ScheduleTime></Items>`
  });
  const resArrivedLive = computeRadar({
    allDataStops: [{ name: '最近站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsArrivedLive,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resArrivedLive.mode, 'split');
  assert.strictEqual(resArrivedLive.nearest.hasLiveStatus, true);
  assert.strictEqual(resArrivedLive.nearest.liveStatusText, '已抵達');
  assert.strictEqual(resArrivedLive.fastestList[0].hasLiveStatus, true);
  assert.strictEqual(resArrivedLive.showEarlyWarning, false);

  // 5e: list 模式下 nearbyList 全為即時（含 約X分 與 已抵達）且無 upcoming nearest → false
  const stopsListLive = buildTodayStops(runsAllLive.slice(0, 2), {
    '6001': `<Items><ScheduleTime name="遠點站1" lon="121.1420" lat="22.75831" car_no="LIVE-1" stime="18:45~18:45" estimate="約45分">1</ScheduleTime></Items>`,
    '6002': `<Items><ScheduleTime name="遠點站2" lon="121.1425" lat="22.75831" car_no="LIVE-2" stime="18:00~18:00" estimate="已抵達">1</ScheduleTime></Items>`
  });
  const resListLive = computeRadar({
    allDataStops: [{ name: '無班次站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsListLive,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resListLive.mode, 'list');
  assert.strictEqual(resListLive.nearest.state, 'none');
  assert.strictEqual(resListLive.nearbyList.length, 2);
  assert.ok(resListLive.nearbyList.every((x) => x.hasLiveStatus === true));
  assert.strictEqual(resListLive.showEarlyWarning, false);

  // 5e: noservice_day → false
  const resNoService = computeRadar({
    allDataStops,
    todayStops: [],
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resNoService.mode, 'noservice_day');
  assert.deepStrictEqual(resNoService.fastestList, []);
  assert.strictEqual(resNoService.showEarlyWarning, false);
});

// --------------------------------------------------------------------------
// 6. 「最近」卡純距離不分星期邏輯未被改動
// --------------------------------------------------------------------------
runTest('6. 「最近」卡純距離不分星期邏輯未被改動（即使今日 pool 無此站仍選純距離最近站）', () => {
  // 使用週日無垃圾車、或自訂僅週一有班的站為純距離最近站
  const mixedAllStops = [
    { name: '家門口(僅週六)', lat: 22.75831, lon: 121.1386 },
    { name: '巷口(週四)', lat: 22.7590, lon: 121.1390 }
  ];
  const xmlThu = `<Items><ScheduleTime name="巷口(週四)" lon="121.1390" lat="22.7590" car_no="THU-1111" stime="18:10~18:10" estimate="約10分">1</ScheduleTime></Items>`;
  const stops = buildTodayStops([{ runId: '5001', plate: 'THU-1111', routeName: '週四線', isRecycle: false, dataStops: [] }], { '5001': xmlThu });
  const res = computeRadar({
    allDataStops: mixedAllStops,
    todayStops: stops,
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(res.nearest.name, '家門口(僅週六)');
  assert.strictEqual(res.nearest.dist, 0);
  assert.strictEqual(res.nearest.state, 'none');
  assert.strictEqual(res.nearest.hasLiveStatus, false);
  assert.strictEqual(res.nearest.liveStatusText, '');
  assert.strictEqual(res.mode, 'split');
  assert.strictEqual(res.fastest.name, '巷口(週四)');
});

console.log(`\nALL ${passed} ROUND-3 TESTS PASSED.`);
