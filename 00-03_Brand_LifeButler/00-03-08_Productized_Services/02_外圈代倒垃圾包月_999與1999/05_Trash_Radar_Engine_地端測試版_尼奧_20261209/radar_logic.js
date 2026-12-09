// ==========================================================================
// 生活管家・垃圾車雷達 第三輪純函式邏輯（林納斯）
// 規則來源：ROUND2_CONTRACT.md 第 1、2、3、4 節 + 第三輪多車推薦/警語收斂。瀏覽器與 Node 共用，無副作用。
// ==========================================================================
(function (root) {
  'use strict';

  const SPEED_WALK_MPM = 67;
  const SPEED_BIKE_MPM = 416;
  const WALK_MAX_M = 600;
  const WAIT_HERE_MIN = 5;
  const WINDOW_MIN = 30;
  const MAX_DIST_M = 2000;
  const SAME_SPEED_MIN = 2;
  const MOVE_GAIN_MIN = 5;
  const TIGHT_MARGIN = 3;
  const LIST_MAX = 5;
  const DAY_CHARS = ['日', '一', '二', '三', '四', '五', '六'];
  const FIXED_OPEN_DAYS = [1, 2, 4, 5];

  function isDayActive(dayStr, dayNum) {
    if (!dayStr) return false;
    if (dayStr.includes('每天') || dayStr.includes('每日')) return true;
    const c = DAY_CHARS[dayNum];
    return c ? dayStr.includes(c) : false;
  }

  function haversine(lat1, lon1, lat2, lon2) {
    const R = 6371000, toRad = (x) => (x * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1), dLon = toRad(lon2 - lon1);
    const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return Math.round(R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a)));
  }

  function hmToMin(s) {
    const m = /(\d{1,2}):(\d{2})/.exec(s || '');
    return m ? Number(m[1]) * 60 + Number(m[2]) : null;
  }

  function minToHm(min) {
    if (min == null) return null;
    const h = Math.floor(min / 60), m = min % 60;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`;
  }

  function decodeXml(s) {
    return s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
      .replace(/&apos;/g, "'").replace(/&#(\d+);/g, (_, d) => String.fromCharCode(Number(d)))
      .replace(/&amp;/g, '&');
  }

  // 官方 scheduletime XML → 站點陣列（regex 解析，Node 無 DOMParser）
  function parseScheduleXml(xmlText) {
    const out = [];
    if (!xmlText) return out;
    const nodeRe = /<ScheduleTime\b([^>]*?)\/?>/g;
    let m;
    while ((m = nodeRe.exec(xmlText)) !== null) {
      const a = {};
      const attrRe = /([\w:-]+)\s*=\s*"([^"]*)"/g;
      let am;
      while ((am = attrRe.exec(m[1])) !== null) a[am[1]] = decodeXml(am[2]);
      const lat = parseFloat(a.lat), lon = parseFloat(a.lon);
      if (isNaN(lat) || isNaN(lon)) continue;
      out.push({
        name: a.name || '',
        lat, lon,
        stimeMin: hmToMin(a.stime),
        stimeText: a.stime || '',
        estimate: a.estimate || '',
        carNo: (a.car_no || '').trim()
      });
    }
    return out;
  }

  // 今日路線：車號＋今天星期幾
  function getTodayRuns(garbageRoutes, recyclingRoutes, dayNum) {
    const pick = (routes, isRecycle) => (routes || [])
      .filter((r) => isDayActive(r.trash_day, dayNum))
      .map((r) => ({
        runId: String(r.run_id || String(r.route_id || '').replace(/^TT_(OFFICIAL|RECYCLE)_/, '')),
        plate: r.truck_plate || '',
        routeName: r.route_name || '',
        isRecycle,
        dataStops: (r.stops || []).filter((s) => s.lat && s.lon && s.time)
          .map((s) => ({ name: s.name, lat: s.lat, lon: s.lon, time: s.time }))
      }));
    return pick(garbageRoutes, false).concat(pick(recyclingRoutes, true));
  }

  // 官方 XML 優先；抓不到（undefined / null / 解析 0 站）退回資料檔
  // schedulesByRunId[runId] 可為 XML 字串或 parseScheduleXml 結果陣列
  function buildTodayStops(todayRuns, schedulesByRunId) {
    const stops = [];
    (todayRuns || []).forEach((run) => {
      const raw = schedulesByRunId ? schedulesByRunId[run.runId] : null;
      const official = Array.isArray(raw) ? raw : parseScheduleXml(raw);
      const base = { runId: run.runId, routeName: run.routeName, isRecycle: run.isRecycle };
      if (official.length > 0) {
        official.forEach((s) => stops.push(Object.assign({}, base, {
          name: s.name, lat: s.lat, lon: s.lon, stimeMin: s.stimeMin, stimeText: s.stimeText,
          estimate: s.estimate,
          carNo: s.carNo || run.plate, carNoSource: s.carNo ? 'live' : 'data', timeSource: 'official'
        })));
      } else {
        run.dataStops.forEach((s) => stops.push(Object.assign({}, base, {
          name: s.name, lat: s.lat, lon: s.lon, stimeMin: hmToMin(s.time), stimeText: s.time,
          estimate: '', carNo: run.plate, carNoSource: 'data', timeSource: 'data'
        })));
      }
    });
    return stops;
  }

  function travelMinOf(dist) {
    return Math.max(1, Math.round(dist / (dist <= WALK_MAX_M ? SPEED_WALK_MPM : SPEED_BIKE_MPM)));
  }

  // 契約第 2 節：抵達時間與站狀態
  function enrich(s, nowMin, userLat, userLon) {
    const est = s.estimate || '';
    const live = /約\s*\d+\s*分/.test(est) || est.includes('已抵達');
    let arrivalMin;
    if (/約\s*(\d+)\s*分/.test(est)) arrivalMin = nowMin + Number(/約\s*(\d+)\s*分/.exec(est)[1]);
    else if (est.includes('已抵達')) arrivalMin = nowMin;
    else arrivalMin = s.stimeMin;
    let state;
    if (est.includes('本日不清運')) state = 'noservice';
    else if (arrivalMin == null) state = 'unknown';
    else if (est.includes('已清運') || (!live && arrivalMin < nowMin)) state = 'done';
    else state = 'upcoming';
    const dist = haversine(userLat, userLon, s.lat, s.lon);
    const travelMin = travelMinOf(dist);
    return Object.assign({}, s, {
      dist, travelMin, arrivalMin, state,
      hasLiveStatus: live,
      liveStatusText: live ? est : '',
      waitMin: arrivalMin == null ? null : arrivalMin - nowMin,
      margin: arrivalMin == null ? null : arrivalMin - (nowMin + travelMin)
    });
  }

  function card(s) {
    return {
      name: s.name, lat: s.lat, lon: s.lon, dist: s.dist, time: minToHm(s.arrivalMin),
      waitMin: s.waitMin, travelMin: s.travelMin, margin: s.margin,
      carNo: s.carNo, carNoSource: s.carNoSource, timeSource: s.timeSource, routeName: s.routeName,
      hasLiveStatus: !!s.hasLiveStatus,
      liveStatusText: s.liveStatusText || ''
    };
  }

  function carKeyOf(s) {
    const k = String(s.carNo || '').trim().toUpperCase();
    return k || ('RUN_' + s.runId);
  }

  const byArrivalThenDist = (a, b) => (a.arrivalMin - b.arrivalMin) || (a.dist - b.dist);

  function computeRadar(opts) {
    const { allDataStops, todayStops, nowMin, userLat, userLon, requireRecycle } = opts;
    const pool = (todayStops || []).filter((s) => !!s.isRecycle === !!requireRecycle)
      .map((s) => enrich(s, nowMin, userLat, userLon));
    const upcoming = pool.filter((s) => s.state === 'upcoming');
    const anyDataFallback = pool.some((s) => s.timeSource === 'data');

    // ---- 最近（純距離，所有資料檔站點不分星期）----
    let near = null;
    (allDataStops || []).forEach((s) => {
      if (!s.lat || !s.lon) return;
      const d = haversine(userLat, userLon, s.lat, s.lon);
      if (!near || d < near.dist) near = { name: s.name, lat: s.lat, lon: s.lon, dist: d };
    });
    const sameName = near ? pool.filter((s) => s.name === near.name) : [];
    const nearUp = sameName.filter((s) => s.state === 'upcoming').sort(byArrivalThenDist)[0] || null;
    const nearDone = sameName.filter((s) => s.state === 'done').sort((a, b) => b.arrivalMin - a.arrivalMin)[0] || null;
    const nearSrc = nearUp || nearDone;
    const nearest = near ? Object.assign({}, near, {
      state: nearUp ? 'upcoming' : nearDone ? 'done' : 'none',
      time: nearSrc ? minToHm(nearSrc.arrivalMin) : null,
      waitMin: nearUp ? nearUp.waitMin : null,
      carNo: nearSrc ? nearSrc.carNo : null,
      carNoSource: nearSrc ? nearSrc.carNoSource : null,
      timeSource: nearSrc ? nearSrc.timeSource : null,
      routeName: nearSrc ? nearSrc.routeName : null,
      hasLiveStatus: nearSrc ? !!nearSrc.hasLiveStatus : false,
      liveStatusText: nearSrc ? (nearSrc.liveStatusText || '') : ''
    }) : null;

    // ---- 今天附近的班次（每路線最近一站，2000m 內、upcoming，依時間，最多 5 筆）----
    const perRun = {};
    upcoming.filter((s) => s.dist <= MAX_DIST_M).forEach((s) => {
      const cur = perRun[s.runId];
      if (!cur || s.dist < cur.dist || (s.dist === cur.dist && s.arrivalMin < cur.arrivalMin)) perRun[s.runId] = s;
    });
    const nearbyList = Object.values(perRun).sort(byArrivalThenDist).slice(0, LIST_MAX)
      .map((s) => ({
        time: minToHm(s.arrivalMin), name: s.name, carNo: s.carNo, dist: s.dist, lat: s.lat, lon: s.lon,
        hasLiveStatus: !!s.hasLiveStatus
      }));

    if (!pool.some((s) => s.state === 'upcoming' || s.state === 'done')) {
      return {
        mode: 'noservice_day', nearest, fastest: null, fastestList: [],
        nearbyList: [], anyDataFallback, showEarlyWarning: false
      };
    }

    // ---- 最快（最多 3 台不同車號）----
    const candidates = upcoming.filter((s) => s.margin >= 0 && s.waitMin <= WINDOW_MIN && s.dist <= MAX_DIST_M)
      .sort(byArrivalThenDist);
    const nearReachable = nearUp && nearUp.margin >= 0 ? nearUp : null;
    let firstPick = null, reason = null, fasterByMin = null;

    if (nearReachable && nearReachable.waitMin <= WAIT_HERE_MIN) {
      firstPick = nearReachable; reason = 'wait_here';
    } else if (candidates.length > 0) {
      const earliest = candidates[0].arrivalMin;
      const best = candidates.filter((s) => s.arrivalMin - earliest <= SAME_SPEED_MIN)
        .sort((a, b) => (a.dist - b.dist) || (a.arrivalMin - b.arrivalMin))[0];
      if (!nearReachable) {
        firstPick = best; reason = 'move_faster';
      } else {
        const gain = nearReachable.arrivalMin - best.arrivalMin;
        if (best.name !== nearReachable.name && gain >= MOVE_GAIN_MIN) {
          firstPick = best; reason = 'move_faster'; fasterByMin = gain;
        } else {
          firstPick = nearReachable; reason = 'nearest_ok';
        }
      }
    }

    const fastestPicks = [];
    const usedCars = new Set();
    if (firstPick) {
      fastestPicks.push(firstPick);
      usedCars.add(carKeyOf(firstPick));
      while (fastestPicks.length < 3) {
        const rem = candidates.filter((s) => !usedCars.has(carKeyOf(s)));
        if (rem.length === 0) break;
        const earliest = rem[0].arrivalMin;
        const nextPick = rem.filter((s) => s.arrivalMin - earliest <= SAME_SPEED_MIN)
          .sort((a, b) => (a.dist - b.dist) || (a.arrivalMin - b.arrivalMin))[0];
        fastestPicks.push(nextPick);
        usedCars.add(carKeyOf(nextPick));
      }
    }

    let mode;
    if (fastestPicks.length === 0) mode = 'list';
    else if (nearest && nearest.state === 'upcoming' && fastestPicks[0].name === nearest.name) mode = 'merged';
    else mode = 'split';

    const fastestList = fastestPicks.map((p, idx) => {
      const isTight = p.margin < TIGHT_MARGIN;
      const backupSrc = (idx === 0 && isTight)
        ? candidates.find((s) => s.name !== p.name && s.margin >= TIGHT_MARGIN) || null
        : null;
      return Object.assign(card(p), {
        rank: idx + 1,
        reason: idx === 0 ? reason : 'alt_car',
        fasterByMin: idx === 0 ? fasterByMin : null,
        isTight,
        isMerged: idx === 0 && mode === 'merged',
        backup: backupSrc ? card(backupSrc) : null
      });
    });
    const fastest = fastestList[0] || null;

    const displayedUpcoming = [].concat(
      fastestList,
      mode === 'list' ? nearbyList : [],
      (mode !== 'merged' && nearest && nearest.state === 'upcoming') ? [nearest] : []
    );
    const showEarlyWarning = displayedUpcoming.some((item) => !item.hasLiveStatus);

    return { mode, nearest, fastest, fastestList, nearbyList, anyDataFallback, showEarlyWarning };
  }

  // 早晨定點收運救急站（週一、二、四、五 07:30–08:30）
  function fixedStationNotice(dayNum) {
    const tomorrow = (dayNum + 1) % 7;
    if (FIXED_OPEN_DAYS.includes(tomorrow)) return { tomorrowOpen: true, text: '明早可用' };
    let d = tomorrow;
    do { d = (d + 1) % 7; } while (!FIXED_OPEN_DAYS.includes(d));
    return { tomorrowOpen: false, text: `明早不開放，下一個開放日：週${DAY_CHARS[d]}` };
  }

  const api = {
    parseScheduleXml, getTodayRuns, buildTodayStops, computeRadar, fixedStationNotice,
    isDayActive, haversine, hmToMin, minToHm
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof window !== 'undefined') window.RadarLogic = api;
  else if (root) root.RadarLogic = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
