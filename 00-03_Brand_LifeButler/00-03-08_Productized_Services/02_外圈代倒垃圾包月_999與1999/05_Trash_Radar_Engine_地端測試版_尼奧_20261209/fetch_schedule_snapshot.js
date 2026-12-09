// 抓取指定星期所有今日路線的官方班表 XML 快照（UTF-8）
// 用法：node fetch_schedule_snapshot.js [YYYYMMDD] [dayNum]
const fs = require('fs');
const path = require('path');
const { getTodayRuns } = require('./radar_logic.js');

const WORKER = 'https://taitung-trash-proxy.chalaw710218.workers.dev/schedule?run_id=';
const tag = process.argv[2] || '20261126';
const dayNum = process.argv[3] !== undefined ? Number(process.argv[3]) : 4;
const outDir = path.join(__dirname, 'evidence', `schedule_snapshot_${tag}`);

(async () => {
  const runs = getTodayRuns(require('./data/garbage_routes.json'), require('./data/recycling_routes.json'), dayNum);
  fs.mkdirSync(outDir, { recursive: true });
  const log = [];
  for (const r of runs) {
    try {
      const res = await fetch(WORKER + r.runId);
      const text = await res.text();
      const n = (text.match(/<ScheduleTime\b/g) || []).length;
      if (!res.ok || n === 0) throw new Error(`HTTP ${res.status}, stops=${n}`);
      fs.writeFileSync(path.join(outDir, `${r.runId}.xml`), text, 'utf8');
      log.push(`OK   ${r.runId} ${r.routeName} stops=${n}`);
    } catch (e) {
      log.push(`FAIL ${r.runId} ${r.routeName} ${e.message}`);
    }
  }
  const summary = `fetched_at=${new Date().toISOString()} dayNum=${dayNum}\n` + log.join('\n') + '\n';
  fs.writeFileSync(path.join(outDir, '_fetch_log.txt'), summary, 'utf8');
  process.stdout.write(summary);
})();
