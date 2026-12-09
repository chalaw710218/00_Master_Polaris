// ==========================================================================
// 雷達第二輪核心邏輯測試（林納斯）
// 驗證 ROUND2_CONTRACT.md 第 1~4 節與指定情境 (a)~(e)
// 執行：node test_radar_logic_round2.js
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
  fixedStationNotice,
  hmToMin,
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

let passed = 0;
function runTest(title, fn) {
  fn();
  passed += 1;
  console.log(`PASS [${passed}] ${title}`);
}

// --------------------------------------------------------------------------
// 0. 2026-11-26（週四）官方 XML 快照完整性檢查
// --------------------------------------------------------------------------
const thuRuns = getTodayRuns(garbageRoutes, recyclingRoutes, 4);
const thuSchedules = loadSnapshotMap(thuRuns);
const thuStops = buildTodayStops(thuRuns, thuSchedules);

runTest('快照完整性：週四 22 條路線（垃圾+回收）XML 皆存在且全部為 official 來源', () => {
  assert.strictEqual(thuRuns.length, 22, `週四應有 22 條路線，實得 ${thuRuns.length}`);
  for (const r of thuRuns) {
    assert.ok(thuSchedules[r.runId], `缺少快照 ${r.runId}.xml`);
    const parsed = parseScheduleXml(thuSchedules[r.runId]);
    assert.ok(parsed.length > 0, `${r.runId}.xml 解析站數應 > 0`);
  }
  assert.strictEqual(thuStops.every((s) => s.timeSource === 'official'), true);
});

// --------------------------------------------------------------------------
// (a) 週四 14:20、甘泉街20號 (22.75831, 121.1386)、使用今日官方快照
// --------------------------------------------------------------------------
runTest('(a) 週四 14:20 甘泉街20號：mode=list、nearest=甘泉街20號官方時間、nearbyList含漢中街(甘泉街口)且全<=2000m', () => {
  const run2558Stops = parseScheduleXml(thuSchedules['2558']);
  const officialStop = run2558Stops.find((s) => s.name === '甘泉街20號');
  assert.ok(officialStop, '2558 快照中應有甘泉街20號');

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
  assert.strictEqual(res.anyDataFallback, false);
  assert.strictEqual(res.nearest.name, '甘泉街20號');
  assert.strictEqual(res.nearest.state, 'upcoming');
  assert.strictEqual(res.nearest.time, minToHm(officialStop.stimeMin));
  assert.strictEqual(res.nearest.timeSource, 'official');
  assert.strictEqual(res.nearest.carNo, 'KEM-8325');
  assert.ok(res.nearbyList.length > 0 && res.nearbyList.length <= 5);
  assert.ok(res.nearbyList.some((x) => x.name === '漢中街(甘泉街口)'), 'nearbyList 應含「漢中街(甘泉街口)」');
  assert.ok(res.nearbyList.every((x) => x.dist <= 2000), 'nearbyList 不得出現 2000m 外站點');
});

// --------------------------------------------------------------------------
// (b) 週二 16:50、新生路460號 (22.7594, 121.14)、以資料檔建立模擬 XML
// --------------------------------------------------------------------------
runTest('(b) 週二 16:50 新生路460號：模擬 XML（car_no 空）→ mode=merged、reason=wait_here、車號 KEH-5218', () => {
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
  assert.strictEqual(res.fastest.name, '新生路460號');
  assert.strictEqual(res.fastest.reason, 'wait_here');
  assert.strictEqual(res.fastest.carNo, 'KEH-5218');
  assert.strictEqual(res.fastest.carNoSource, 'data');
  assert.strictEqual(res.fastest.timeSource, 'official');
});

// --------------------------------------------------------------------------
// (c) 真實資料情境（週四快照）：最近站 5 分鐘內有車 → wait_here
//     座標：(22.73621, 121.1148) 四川路二段156號，週四 15:55（官方時間 16:00，waitMin=5, margin=4）
//     另測 15:57（waitMin=3, margin=2 < 3 → isTight=true 附備案站）
// --------------------------------------------------------------------------
runTest('(c) 真實週四情境 四川路二段156號 (22.73621, 121.1148) 15:55 → wait_here (margin=4)', () => {
  const res = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 15 * 60 + 55,
    userLat: 22.73621,
    userLon: 121.1148,
    requireRecycle: false
  });

  assert.strictEqual(res.mode, 'merged');
  assert.strictEqual(res.nearest.name, '四川路二段156號');
  assert.strictEqual(res.fastest.name, '四川路二段156號');
  assert.strictEqual(res.fastest.reason, 'wait_here');
  assert.strictEqual(res.fastest.waitMin, 5);
  assert.strictEqual(res.fastest.margin, 4);
  assert.strictEqual(res.fastest.isTight, false);
  assert.strictEqual(res.fastest.carNo, 'KEH-5109');
});

runTest('(c-tight) 真實週四情境 四川路二段156號 15:57 → wait_here 且 margin=2<3 觸發 isTight 與備案站', () => {
  const res = computeRadar({
    allDataStops,
    todayStops: thuStops,
    nowMin: 15 * 60 + 57,
    userLat: 22.73621,
    userLon: 121.1148,
    requireRecycle: false
  });

  assert.strictEqual(res.mode, 'merged');
  assert.strictEqual(res.fastest.reason, 'wait_here');
  assert.strictEqual(res.fastest.margin, 2);
  assert.strictEqual(res.fastest.isTight, true);
  assert.ok(res.fastest.backup, 'margin < 3 應附備案站');
  assert.notStrictEqual(res.fastest.backup.name, res.fastest.name);
  assert.ok(res.fastest.backup.margin >= 3, '備案站 margin 應 >= 3');
});

// --------------------------------------------------------------------------
// (d) 真實資料情境（週四快照）：移動可快 5 分以上 → reason="move_faster", fasterByMin>=5
//     座標：(22.75671, 121.1187) 民航路653巷，週四 15:54
//     最近站 民航路653巷 16:09 (waitMin=15) vs 綏遠路1段152巷24弄 16:00 (dist=1240m, travel=3, margin=3)
//     fasterByMin = 9 >= 5
// --------------------------------------------------------------------------
runTest('(d) 真實週四情境 民航路653巷 (22.75671, 121.1187) 15:54 → move_faster 且 fasterByMin=9>=5', () => {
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
  assert.strictEqual(res.nearest.time, '16:09');
  assert.strictEqual(res.fastest.name, '綏遠路1段152巷24弄');
  assert.strictEqual(res.fastest.time, '16:00');
  assert.strictEqual(res.fastest.carNo, 'BXT-2067');
  assert.strictEqual(res.fastest.reason, 'move_faster');
  assert.ok(res.fastest.fasterByMin >= 5, `fasterByMin 應 >= 5，實得 ${res.fastest.fasterByMin}`);
  assert.strictEqual(res.fastest.fasterByMin, 9);
});

// --------------------------------------------------------------------------
// (e) car_no 即時覆寫：模擬 XML 帶 car_no="109-UL" 時 carNoSource="live"
// --------------------------------------------------------------------------
runTest('(e) car_no 即時覆寫：XML 帶 car_no="109-UL" 時 carNo="109-UL" 且 carNoSource="live"', () => {
  const thuRun1615 = thuRuns.find((r) => r.runId === '1615');
  assert.ok(thuRun1615, '週四應有回收路線 1615');
  const xmlLive = makeMockXmlFromData(thuRun1615, '109-UL');
  const stops = buildTodayStops([thuRun1615], { '1615': xmlLive });
  assert.ok(stops.length > 0);
  assert.strictEqual(stops[0].carNo, '109-UL');
  assert.strictEqual(stops[0].carNoSource, 'live');
  assert.strictEqual(stops[0].timeSource, 'official');

  const firstStop = stops[0];
  const res = computeRadar({
    allDataStops,
    todayStops: stops,
    nowMin: hmToMin(firstStop.stimeText) - 4,
    userLat: firstStop.lat,
    userLon: firstStop.lon,
    requireRecycle: true
  });
  assert.strictEqual(res.nearest.carNo, '109-UL');
  assert.strictEqual(res.nearest.carNoSource, 'live');
  assert.strictEqual(res.fastest.carNo, '109-UL');
  assert.strictEqual(res.fastest.carNoSource, 'live');
});

// --------------------------------------------------------------------------
// 補充邊界驗證：資料退回、即時 estimate、停收日、早晨定點救急站
// --------------------------------------------------------------------------
runTest('官方 XML 抓取失敗退回 dataStops：timeSource="data" 且 anyDataFallback=true', () => {
  const sampleRun = thuRuns.find((r) => r.runId === '2558');
  const stops = buildTodayStops([sampleRun], {}); // 空表模擬抓取失敗
  assert.ok(stops.length > 0);
  assert.strictEqual(stops[0].timeSource, 'data');
  assert.strictEqual(stops[0].carNoSource, 'data');
  assert.strictEqual(stops[0].carNo, 'KEM-8325');

  const res = computeRadar({
    allDataStops,
    todayStops: stops,
    nowMin: 14 * 60 + 20,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(res.anyDataFallback, true);
  assert.strictEqual(res.nearest.timeSource, 'data');
});

runTest('即時 estimate 解析：約N分 / 已抵達(margin<0不可入選) / 已清運 / 本日不清運', () => {
  const xml = `
    <Items>
      <ScheduleTime name="A站" lon="121.1386" lat="22.75831" car_no="AAA-1111" stime="18:00~18:00" estimate="約4分">1</ScheduleTime>
      <ScheduleTime name="B站" lon="121.1390" lat="22.75831" car_no="" stime="18:05~18:05" estimate="已抵達">2</ScheduleTime>
      <ScheduleTime name="C站" lon="121.1395" lat="22.75831" car_no="" stime="18:10~18:10" estimate="已清運">3</ScheduleTime>
      <ScheduleTime name="D站" lon="121.1400" lat="22.75831" car_no="" stime="" estimate="本日不清運">4</ScheduleTime>
    </Items>`;
  const dummyRun = [{ runId: '9999', plate: 'BBB-2222', routeName: '測試線', isRecycle: false, dataStops: [] }];
  const stops = buildTodayStops(dummyRun, { '9999': xml });
  const localData = [{ name: 'C站', lat: 22.75831, lon: 121.1395 }];
  const res = computeRadar({
    allDataStops: localData,
    todayStops: stops,
    nowMin: 17 * 60 + 50,
    userLat: 22.75831,
    userLon: 121.1395,
    requireRecycle: false
  });
  assert.strictEqual(res.nearest.name, 'C站');
  assert.strictEqual(res.nearest.state, 'done');
  assert.strictEqual(res.fastest.name, 'A站');
  assert.strictEqual(res.fastest.time, '17:54');
  assert.strictEqual(res.fastest.carNo, 'AAA-1111');
  assert.strictEqual(res.fastest.carNoSource, 'live');
  assert.ok(!res.nearbyList.some((x) => x.name === 'D站'), '本日不清運不可列入 nearbyList');
});

runTest('2 分鐘同速取近 + 移動快不到 5 分留最近站 (nearest_ok) + 停收日 (noservice_day)', () => {
  // (1) 同速 2 分鐘內取近
  const xmlTie = `
    <Items>
      <ScheduleTime name="遠站" lon="121.1500" lat="22.75831" car_no="" stime="18:10~18:10" estimate="18:10">1</ScheduleTime>
      <ScheduleTime name="近站" lon="121.1396" lat="22.75831" car_no="" stime="18:12~18:12" estimate="18:12">2</ScheduleTime>
    </Items>`;
  const dummy = [{ runId: '8888', plate: 'TST-0001', routeName: '測試', isRecycle: false, dataStops: [] }];
  const stopsTie = buildTodayStops(dummy, { '8888': xmlTie });
  const resTie = computeRadar({
    allDataStops: [{ name: '他站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsTie,
    nowMin: 18 * 60 + 0,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resTie.fastest.name, '近站');

  // (2) 移動快 4 分 (<5) → 留最近站 nearest_ok
  const xmlStay = `
    <Items>
      <ScheduleTime name="家門站" lon="121.1386" lat="22.75831" car_no="" stime="18:14~18:14" estimate="18:14">1</ScheduleTime>
      <ScheduleTime name="別站" lon="121.1420" lat="22.75831" car_no="" stime="18:10~18:10" estimate="18:10">2</ScheduleTime>
    </Items>`;
  const stopsStay = buildTodayStops(dummy, { '8888': xmlStay });
  const resStay = computeRadar({
    allDataStops: [{ name: '家門站', lat: 22.75831, lon: 121.1386 }],
    todayStops: stopsStay,
    nowMin: 18 * 60 + 0,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resStay.mode, 'merged');
  assert.strictEqual(resStay.fastest.name, '家門站');
  assert.strictEqual(resStay.fastest.reason, 'nearest_ok');

  // (3) 週三停收日
  const wedRuns = getTodayRuns(garbageRoutes, recyclingRoutes, 3);
  assert.strictEqual(wedRuns.length, 0);
  const resWed = computeRadar({
    allDataStops,
    todayStops: [],
    nowMin: 18 * 60,
    userLat: 22.75831,
    userLon: 121.1386,
    requireRecycle: false
  });
  assert.strictEqual(resWed.mode, 'noservice_day');
  assert.strictEqual(resWed.fastest, null);
});

runTest('早晨定點救急站 fixedStationNotice 週日至週六全數正確', () => {
  assert.deepStrictEqual(fixedStationNotice(0), { tomorrowOpen: true, text: '明早可用' });
  assert.deepStrictEqual(fixedStationNotice(1), { tomorrowOpen: true, text: '明早可用' });
  assert.deepStrictEqual(fixedStationNotice(2), { tomorrowOpen: false, text: '明早不開放，下一個開放日：週四' });
  assert.deepStrictEqual(fixedStationNotice(3), { tomorrowOpen: true, text: '明早可用' });
  assert.deepStrictEqual(fixedStationNotice(4), { tomorrowOpen: true, text: '明早可用' });
  assert.deepStrictEqual(fixedStationNotice(5), { tomorrowOpen: false, text: '明早不開放，下一個開放日：週一' });
  assert.deepStrictEqual(fixedStationNotice(6), { tomorrowOpen: false, text: '明早不開放，下一個開放日：週一' });
});

console.log(`\nALL ${passed} TESTS PASSED.`);
