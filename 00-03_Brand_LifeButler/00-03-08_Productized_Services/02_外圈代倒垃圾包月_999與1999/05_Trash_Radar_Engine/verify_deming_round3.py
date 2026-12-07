#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生活管家，就醬點！｜台東垃圾車雷達 第三輪戴明實機嚴格驗收 (Playwright)
原則：
1. 全部預期數字、車號、站名由程式呼叫 Node (RadarLogic.computeRadar) 動態算出，嚴禁手寫數字。
2. 每個情境「先列出預期結果，再比對實際 DOM 結果，不一致即判 FAIL」。
3. 離線確定性：stub 外部 LINE SDK、阻擋未授權外連 workers.dev（並驗證 0 次外連、0 Console/PageError）。
4. 品牌與法規紅線：必含「生活管家，就醬點！」，嚴禁出現「極星/Polaris/收運/收送」。
"""

import datetime
import functools
import http.server
import io
import json
import re
import socketserver
import subprocess
import sys
import threading
from html import escape
from pathlib import Path
from playwright.sync_api import sync_playwright

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = BASE_DIR / "evidence"
SNAPSHOT_DIR = EVIDENCE_DIR / "schedule_snapshot_20261126"
DATA_DIR = BASE_DIR / "data"
OUTPUT_TXT = EVIDENCE_DIR / "round3_verification_output.txt"

EARLY_WARNING_TEXT = "車可能提早到，建議提早出門"
EARLY_WARNING_FULL = "⚠️ 車可能提早到，建議提早出門"
FORBIDDEN_WORDS = ["極星", "Polaris", "收運", "收送"]

DUMMY_NO_SERVICE_XML = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    "<Items>\n"
    '  <ScheduleTime stop_id="1" name="停收測試站" lon="121.0000" lat="22.6000" '
    'car_no="OFF-0000" status_id="0" stay_range="" stime="00:01~00:01" estimate="本日不清運">1</ScheduleTime>\n'
    "</Items>"
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_local_server():
    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def load_thursday_snapshots():
    schedules = {}
    for xml_path in sorted(SNAPSHOT_DIR.glob("*.xml")):
        schedules[xml_path.stem] = xml_path.read_text(encoding="utf-8")
    return schedules


def build_tuesday_mock_schedules():
    day_char = "二"
    schedules = {}
    for fname, prefix in [("garbage_routes.json", "TT_OFFICIAL_"), ("recycling_routes.json", "TT_RECYCLE_")]:
        routes = json.loads((DATA_DIR / fname).read_text(encoding="utf-8"))
        for r in routes:
            td = r.get("trash_day") or ""
            if not (day_char in td or "每天" in td or "每日" in td):
                continue
            run_id = str(r.get("run_id") or str(r.get("route_id") or "").replace(prefix, ""))
            rows = []
            idx = 0
            for s in r.get("stops") or []:
                if not (s.get("lat") and s.get("lon") and s.get("time")):
                    continue
                idx += 1
                name = escape(str(s["name"]), quote=True)
                t = escape(str(s["time"]), quote=True)
                rows.append(
                    f'  <ScheduleTime stop_id="{idx}" name="{name}" lon="{s["lon"]}" lat="{s["lat"]}" '
                    f'car_no="" status_id="0" stay_range="沿途清運" stime="{t}~{t}" estimate="{t}">{idx}</ScheduleTime>'
                )
            schedules[run_id] = '<?xml version="1.0" encoding="utf-8"?>\n<Items>\n' + "\n".join(rows) + "\n</Items>"
    return schedules


def build_two_car_thursday_schedules(thu_schedules):
    """情境 (f)：保留 1551 與 1447 兩條週四官方快照，其餘設為本日不清運（避免觸發 dataStops 退回）"""
    keep_ids = {"1551", "1447"}
    out = {}
    for run_id, xml_text in thu_schedules.items():
        out[run_id] = xml_text if run_id in keep_ids else DUMMY_NO_SERVICE_XML
    return out


def build_all_live_thursday_schedules(thu_schedules):
    """情境 (g)：以週四部分路線快照將該時段候選站與最近站設為 estimate='約 4 分'，其餘設為本日不清運"""
    keep_ids = {"1519", "1449", "1509"}
    target_names = ["四川路二段156號", "臨海路3段469號(週六回收車)", "中華路4段611巷至(682號迴轉)"]
    escaped = "|".join(re.escape(n) for n in target_names)
    pattern = re.compile(rf'name="({escaped})"([^>]*?)estimate="[^"]*"')
    out = {}
    for run_id, xml_text in thu_schedules.items():
        if run_id in keep_ids:
            out[run_id] = pattern.sub(r'name="\1"\2estimate="約 4 分"', xml_text)
        else:
            out[run_id] = DUMMY_NO_SERVICE_XML
    return out


def compute_expected_via_node(cfg, schedules):
    """呼叫 Node (RadarLogic.computeRadar) 動態算出預期結果，嚴禁手寫預期數字"""
    y, mo, d, hh, mm = cfg["now_tuple"]
    # Python weekday(): Mon=0..Sun=6 -> JS getDay(): Sun=0..Sat=6
    js_day = (datetime.date(y, mo, d).weekday() + 1) % 7
    now_min = hh * 60 + mm

    node_script = """
const fs = require('fs');
const L = require('./radar_logic.js');
const g = JSON.parse(fs.readFileSync('./data/garbage_routes.json', 'utf8'));
const r = JSON.parse(fs.readFileSync('./data/recycling_routes.json', 'utf8'));
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const allDataStops = g.flatMap(x => x.stops || []).concat(r.flatMap(x => x.stops || []));
const todayRuns = L.getTodayRuns(g, r, input.dayNum);
const poolRuns = todayRuns.filter(x => !!x.isRecycle === !!input.requireRecycle);
const todayStops = L.buildTodayStops(poolRuns, input.schedules);
const res = L.computeRadar({
  allDataStops,
  todayStops,
  nowMin: input.nowMin,
  userLat: input.lat,
  userLon: input.lon,
  requireRecycle: !!input.requireRecycle
});
const fixedNotice = L.fixedStationNotice(input.dayNum);
process.stdout.write(JSON.stringify({ res, fixedNotice, poolRunCount: poolRuns.length }));
"""
    payload = json.dumps(
        {
            "dayNum": js_day,
            "nowMin": now_min,
            "lat": cfg["lat"],
            "lon": cfg["lon"],
            "requireRecycle": cfg["require_recycle"],
            "schedules": schedules,
        },
        ensure_ascii=False,
    )
    proc = subprocess.run(
        ["node", "-e", node_script],
        input=payload,
        text=True,
        capture_output=True,
        cwd=str(BASE_DIR),
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


# 與 index.html 完全一致的純格式化函式（依 Node 動態算出之數據推導顯示字串）
def fmt_dist(m):
    return f"{m} 公尺" if m < 1000 else f"{m / 1000:.1f} 公里"


def fmt_travel(dist, travel_min):
    return f"走路約 {travel_min} 分" if dist <= 600 else f"騎車約 {travel_min} 分"


def time_label(time_source):
    return "資料時間" if time_source == "data" else "官方時間"


def leave_by(time_str, travel_min):
    m_obj = re.match(r"^(\d{1,2}):(\d{2})$", str(time_str or ""))
    if not m_obj:
        return ""
    total = int(m_obj.group(1)) * 60 + int(m_obj.group(2))
    out = max(0, total - int(travel_min))
    return f"{out // 60:02d}:{out % 60:02d}"


def format_live_status(text):
    s = str(text or "").strip()
    if not s:
        return ""
    return s if s.startswith("即時") else f"即時：{s}"


def expected_gain_line(item, nearest):
    if item.get("reason") == "move_faster" and item.get("fasterByMin") is not None:
        return f"比在最近的站等快 {item['fasterByMin']} 分鐘"
    if nearest and nearest.get("state") == "none":
        return "最近的站今天沒有班次，這站最快"
    if nearest and nearest.get("state") == "done":
        return "最近的站今天已收過，這站最快"
    return "最近的站這班趕不上，改去這站最快"


def expected_card_fields(item, nearest, require_recycle):
    is_first = item["rank"] == 1
    is_merged = bool(is_first and item.get("isMerged"))
    rank_label = "最快也最近" if is_merged else ("最快 #1" if is_first else f"最快 #{item['rank']}")
    x = max(1, int(item["waitMin"]))
    t_lbl = time_label(item.get("timeSource"))
    if is_first and item.get("reason") == "wait_here":
        primary = f"車約 {x} 分到，建議現在就到路口等"
        transit = f"{t_lbl} {item['time']}"
    else:
        primary = f"車約 {x} 分到（{item['time']}）"
        transit = f"{t_lbl} {item['time']} · 最晚 {leave_by(item['time'], item['travelMin'])} 出門"

    title = f"{'就在' if is_merged else '去'} {item['name']}"
    meta_dist = f"距您 {fmt_dist(item['dist'])} · {fmt_travel(item['dist'], item['travelMin'])}"
    live_pill = format_live_status(item.get("liveStatusText")) if (item.get("hasLiveStatus") and item.get("liveStatusText")) else ""
    gain = expected_gain_line(item, nearest) if (is_first and not is_merged) else ""
    plate_text = (item.get("carNo") or "") + ("即時" if (item.get("carNo") and item.get("carNoSource") == "live") else "")
    return {
        "rank": item["rank"],
        "isMerged": is_merged,
        "rankLabel": rank_label,
        "hasRecycleChip": bool(require_recycle),
        "livePill": live_pill,
        "isTight": bool(item.get("isTight")),
        "title": title,
        "stationName": item["name"],
        "metaDist": meta_dist,
        "carNo": item.get("carNo") or "",
        "plateText": plate_text,
        "primary": primary,
        "transit": transit,
        "gain": gain,
        "hasShareBtn": is_first,
    }


def expected_nearest_fields(nearest):
    if not nearest:
        return None
    state = nearest.get("state")
    if state == "upcoming":
        t_lbl = time_label(nearest.get("timeSource"))
        status = (
            f"今天{t_lbl} {nearest['time']} · 車正到站"
            if nearest["waitMin"] <= 0
            else f"今天{t_lbl} {nearest['time']} · 還要等 {nearest['waitMin']} 分"
        )
    elif state == "done":
        status = f"今天已收過（{nearest['time']}）"
    else:
        status = "今天沒有班次"
    plate_text = ""
    if state != "none" and nearest.get("carNo"):
        plate_text = nearest["carNo"] + ("即時" if nearest.get("carNoSource") == "live" else "")
    return {
        "name": nearest["name"],
        "distText": f"距您 {fmt_dist(nearest['dist'])}",
        "status": status,
        "plateText": plate_text,
        "carNo": nearest.get("carNo") or "",
    }


def format_expected_summary(expected_bundle, require_recycle):
    res = expected_bundle["res"]
    fixed_notice = expected_bundle["fixedNotice"]
    lines = [
        f"    mode = {res['mode']} | showEarlyWarning = {res['showEarlyWarning']} (預期警語次數={1 if res['showEarlyWarning'] else 0})",
        f"    fastestList 數量 = {len(res['fastestList'])}",
    ]
    for c in res["fastestList"]:
        cf = expected_card_fields(c, res.get("nearest"), require_recycle)
        lines.append(
            f"    [卡 #{cf['rank']}] 標籤={cf['rankLabel']} | 標題=「{cf['title']}」 | 車號={cf['carNo']} (plate=「{cf['plateText']}」) | "
            f"{cf['metaDist']} | {cf['primary']} | {cf['transit']}"
            + (f" | live=「{cf['livePill']}」" if cf["livePill"] else "")
            + (f" | gain=「{cf['gain']}」" if cf["gain"] else "")
        )
    first_merged = bool((res["fastestList"] and res["fastestList"][0].get("isMerged")) or res["mode"] == "merged")
    if res.get("nearest") and not first_merged:
        nf = expected_nearest_fields(res["nearest"])
        lines.append(
            f"    [獨立 B 卡「最近」] 站名={nf['name']} | {nf['distText']} | {nf['status']} | 車號={nf['carNo'] or '(無)'}"
        )
    else:
        lines.append("    [獨立 B 卡「最近」] 無（已合併或不顯示）")
    if res["mode"] == "list":
        lines.append(f"    [附近班次清單] 筆數={len(res['nearbyList'])}")
        for r in res["nearbyList"]:
            lines.append(f"      - {r['time']} | {r['name']} | {r['carNo']} | {fmt_dist(r['dist'])} ({r['dist']}m)")
    lines.append(f"    [早晨定點救急站狀態] {fixed_notice['text']}")
    return lines


def run_scenario_in_browser(browser, port, cfg, schedules):
    context = browser.new_context(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        geolocation={"latitude": cfg["lat"], "longitude": cfg["lon"]},
        permissions=["geolocation"],
    )
    page = context.new_page()

    console_errors = []
    page_errors = []
    worker_calls = []

    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda err: page_errors.append(str(err)))

    def handle_route(route):
        url = route.request.url
        if "static.line-scdn.net" in url:
            route.fulfill(status=200, content_type="application/javascript", body="")
        elif "workers.dev" in url:
            worker_calls.append(url)
            route.abort()
        else:
            route.continue_()

    page.route("**/*", handle_route)

    y, mo, d, hh, mm = cfg["now_tuple"]
    init_script = f"""
        window.RADAR_TEST_NOW = new Date({y}, {mo - 1}, {d}, {hh}, {mm}, 0);
        window.RADAR_TEST_SCHEDULES = {json.dumps(schedules, ensure_ascii=False)};
    """
    page.add_init_script(init_script)

    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded")
    page.wait_for_selector("#btnHeroFind", state="visible")
    page.wait_for_function("() => typeof window.RadarLogic !== 'undefined'")

    if cfg["require_recycle"]:
        page.check("#recycleFilterCheckbox")
        page.wait_for_function(
            "() => { const b = document.getElementById('btnHeroFind'); return b && b.innerText.includes('回收車'); }"
        )

    # 執行真實點擊
    page.click("#btnHeroFind")
    page.wait_for_selector("#radarResultContainer .master-answer-card", state="visible", timeout=10000)
    page.wait_for_function(
        "() => { const el = document.getElementById('radarLoadingContainer'); return !el || getComputedStyle(el).display === 'none'; }",
        timeout=10000,
    )

    dom = page.evaluate("""() => {
        const resEl = document.getElementById('radarResultContainer');
        const promoEl = document.getElementById('radarPromoContainer');
        const fallbackEl = document.getElementById('radarFallbackContainer');
        const earlyBanners = Array.from(resEl.querySelectorAll('.early-warning-banner')).map(el => el.innerText.trim());
        const stackEl = resEl.querySelector('.fastest-cards-stack');
        const compactCards = stackEl
            ? Array.from(stackEl.querySelectorAll('.master-answer-card.is-compact')).map(card => {
                const labels = Array.from(card.querySelectorAll('.answer-label')).map(x => x.innerText.trim());
                const recycleChip = card.querySelector('.chip-recycle');
                const livePill = card.querySelector('.live-status-pill');
                const titleEl = card.querySelector('.target-station-title');
                const stationNameEl = card.querySelector('.target-station-title .station-name');
                const badgeDistEl = card.querySelector('.station-meta-row .badge-distance');
                const plateEl = card.querySelector('.station-meta-row .plate-chip');
                const plateLiveEl = plateEl ? plateEl.querySelector('.plate-live-tag') : null;
                const plateRaw = plateEl
                    ? Array.from(plateEl.childNodes).filter(n => n.nodeType === Node.TEXT_NODE).map(n => n.textContent).join('').trim()
                    : '';
                const countdownEl = card.querySelector('.primary-countdown');
                const transitEl = card.querySelector('.transit-metric-row');
                const gainEl = card.querySelector('.gain-line');
                const warningEl = card.querySelector('.urgency-warning-card');
                const navBtn = card.querySelector('.btn-nav-primary');
                const shareBtn = card.querySelector('.btn-share-line');
                return {
                    dataRank: card.getAttribute('data-rank'),
                    labels,
                    hasRecycleChip: !!recycleChip,
                    recycleChipText: recycleChip ? recycleChip.innerText.trim() : '',
                    livePill: livePill ? livePill.innerText.trim() : '',
                    title: titleEl ? titleEl.innerText.trim() : '',
                    stationName: stationNameEl ? stationNameEl.innerText.trim() : '',
                    metaDist: badgeDistEl ? badgeDistEl.innerText.trim() : '',
                    carNo: plateRaw,
                    plateText: plateEl ? plateEl.innerText.trim() : '',
                    hasPlateLiveTag: !!plateLiveEl,
                    primary: countdownEl ? countdownEl.innerText.trim() : '',
                    transit: transitEl ? transitEl.innerText.trim() : '',
                    gain: gainEl ? gainEl.innerText.trim() : '',
                    hasUrgencyWarning: !!warningEl,
                    hasNavBtn: !!navBtn,
                    hasShareBtn: !!shareBtn,
                    innerEarlyWarningCount: card.querySelectorAll('.early-warning-banner').length
                };
            })
            : [];

        const listCard = resEl.querySelector('.master-answer-card.is-list');
        const nearbyRows = listCard ? Array.from(listCard.querySelectorAll('.nearby-row')).map(r => ({
            time: r.querySelector('.nearby-time')?.innerText.trim() || '',
            name: r.querySelector('.nearby-name')?.innerText.trim() || '',
            plate: r.querySelector('.nearby-plate .plate-chip')?.innerText.trim() || '',
            dist: r.querySelector('.nearby-dist')?.innerText.trim() || ''
        })) : [];

        const nearestEl = resEl.querySelector('.nearest-card');
        const nearestObj = nearestEl ? {
            labels: Array.from(nearestEl.querySelectorAll('.answer-label')).map(x => x.innerText.trim()),
            distText: nearestEl.querySelector('.badge-distance')?.innerText.trim() || '',
            name: nearestEl.querySelector('.nearest-card-name')?.innerText.trim() || '',
            status: nearestEl.querySelector('.nearest-card-status')?.innerText.trim() || '',
            plateText: nearestEl.querySelector('.plate-chip')?.innerText.trim() || ''
        } : null;

        const eodEl = resEl.querySelector('.eod-card');
        const firstChildClass = resEl.firstElementChild ? resEl.firstElementChild.className : '';
        const bodyText = document.body.innerText || '';
        const htmlText = document.documentElement.outerHTML || '';

        return {
            bodyText,
            htmlText,
            firstChildClass,
            earlyBanners,
            earlyBannerCount: earlyBanners.length,
            earlyTextBodyCount: (bodyText.match(/車可能提早到，建議提早出門/g) || []).length,
            fallbackDisplay: fallbackEl ? getComputedStyle(fallbackEl).display : null,
            promoDisplay: promoEl ? getComputedStyle(promoEl).display : null,
            compactCards,
            hasListCard: !!listCard,
            listTitle: listCard ? (listCard.querySelector('.target-station-title')?.innerText.trim() || '') : '',
            hasDataNote: !!resEl.querySelector('.datasource-note'),
            nearbyRows,
            nearest: nearestObj,
            eodTitle: eodEl ? (eodEl.querySelector('.eod-title')?.innerText.trim() || '') : '',
            eodPill: eodEl ? (eodEl.querySelector('.fixed-status-pill')?.innerText.trim() || '') : ''
        };
    }""")

    screenshot_path = EVIDENCE_DIR / cfg["screenshot"]
    page.screenshot(path=str(screenshot_path), full_page=True)
    context.close()
    return dom, console_errors, page_errors, worker_calls, screenshot_path


def parse_dist_meters(dist_text):
    m_km = re.search(r"(\d+(?:\.\d+)?)\s*公里", dist_text)
    if m_km:
        return int(round(float(m_km.group(1)) * 1000))
    m_m = re.search(r"(\d+)\s*公尺", dist_text)
    if m_m:
        return int(m_m.group(1))
    return None


def verify_against_expected(cfg, expected_bundle, dom, console_errors, page_errors, worker_calls):
    res = expected_bundle["res"]
    fixed_notice = expected_bundle["fixedNotice"]
    checks = []

    def add_check(label, expected, actual, ok):
        clean_exp = str(expected).replace("\r", " ").replace("\n", " ")
        clean_act = str(actual).replace("\r", " ").replace("\n", " ")
        checks.append({
            "label": label,
            "expected": clean_exp,
            "actual": clean_act,
            "ok": bool(ok),
        })

    # 0. 全域離線 / 錯誤 / 品牌用詞紅線
    add_check(
        "Console/PageError 與離線隔離",
        "console=0, page=0, worker=0",
        f"console={len(console_errors)}, page={len(page_errors)}, worker={len(worker_calls)}",
        len(console_errors) == 0 and len(page_errors) == 0 and len(worker_calls) == 0,
    )
    body_text = dom["bodyText"]
    found_forbidden = [w for w in FORBIDDEN_WORDS if w in body_text]
    add_check(
        "品牌與用詞紅線（含生活管家，就醬點！且無極星/Polaris/收運/收送）",
        "含「生活管家，就醬點！」且違規詞=[]",
        f"含品牌={'生活管家，就醬點！' in body_text}, 違規詞={found_forbidden}",
        ("生活管家，就醬點！" in body_text) and len(found_forbidden) == 0,
    )

    # 1. 全畫面唯一警語比對（由 Node showEarlyWarning 決定 1 或 0）
    exp_warn_cnt = 1 if res["showEarlyWarning"] else 0
    add_check(
        "全畫面唯一警語 .early-warning-banner 數量",
        str(exp_warn_cnt),
        f"banner={dom['earlyBannerCount']}, textMatches={dom['earlyTextBodyCount']}, firstChild={dom['firstChildClass']}",
        dom["earlyBannerCount"] == exp_warn_cnt
        and dom["earlyTextBodyCount"] == exp_warn_cnt
        and (exp_warn_cnt == 0 or (dom["earlyBanners"][0] == EARLY_WARNING_FULL and "early-warning-banner" in dom["firstChildClass"])),
    )

    # 2. 最快卡堆疊與逐卡完整比對（由 Node fastestList 動態決定）
    exp_list = res["fastestList"][:3]
    act_cards = dom["compactCards"]
    add_check(
        "最快卡張數（.fastest-cards-stack .master-answer-card）",
        str(len(exp_list)),
        str(len(act_cards)),
        len(act_cards) == len(exp_list),
    )

    exp_cars = [c["carNo"] for c in exp_list]
    act_cars = [c["carNo"] for c in act_cards]
    unique_act_cars = len({c.strip().upper() for c in act_cars if c.strip()}) == len(act_cars)
    add_check(
        "最快卡車號清單與互不相同檢查",
        f"{exp_cars} (unique={len(set(c.upper() for c in exp_cars)) == len(exp_cars)})",
        f"{act_cars} (unique={unique_act_cars})",
        act_cars == exp_cars and unique_act_cars,
    )

    for idx, exp_item in enumerate(exp_list):
        ef = expected_card_fields(exp_item, res.get("nearest"), cfg["require_recycle"])
        if idx >= len(act_cards):
            add_check(f"最快卡 #{idx + 1} 存在性", ef["title"], "缺失", False)
            continue
        ac = act_cards[idx]
        act_rank_lbl = next((l for l in ac["labels"] if l in ("最快也最近", "最快 #1", "最快 #2", "最快 #3")), "")
        card_ok = (
            ac["dataRank"] == str(ef["rank"])
            and act_rank_lbl == ef["rankLabel"]
            and ac["hasRecycleChip"] == ef["hasRecycleChip"]
            and (not ef["hasRecycleChip"] or ac["recycleChipText"] == "♻️ 回收車")
            and ac["livePill"] == ef["livePill"]
            and ("勉強" in ac["labels"]) == ef["isTight"]
            and ac["title"] == ef["title"]
            and ac["stationName"] == ef["stationName"]
            and ac["metaDist"] == ef["metaDist"]
            and ac["plateText"] == ef["plateText"]
            and ac["primary"] == ef["primary"]
            and ac["transit"] == ef["transit"]
            and ac["gain"] == ef["gain"]
            and ac["hasShareBtn"] == ef["hasShareBtn"]
            and ac["innerEarlyWarningCount"] == 0
        )
        exp_desc = (
            f"rank={ef['rank']}, label={ef['rankLabel']}, recycle={ef['hasRecycleChip']}, "
            f"live=「{ef['livePill']}」, tight={ef['isTight']}, title=「{ef['title']}」, "
            f"meta=「{ef['metaDist']}」, plate=「{ef['plateText']}」, primary=「{ef['primary']}」, "
            f"transit=「{ef['transit']}」, gain=「{ef['gain']}」, share={ef['hasShareBtn']}"
        )
        act_desc = (
            f"rank={ac['dataRank']}, label={act_rank_lbl}, recycle={ac['hasRecycleChip']}, "
            f"live=「{ac['livePill']}」, tight={'勉強' in ac['labels']}, title=「{ac['title']}」, "
            f"meta=「{ac['metaDist']}」, plate=「{ac['plateText']}」, primary=「{ac['primary']}」, "
            f"transit=「{ac['transit']}」, gain=「{ac['gain']}」, share={ac['hasShareBtn']}"
        )
        add_check(f"最快卡 #{ef['rank']}（{ef['stationName']}）全欄位比對", exp_desc, act_desc, card_ok)

    # 3. 獨立「最近」B 卡比對
    first_merged = bool((exp_list and exp_list[0].get("isMerged")) or res["mode"] == "merged")
    exp_has_nearest = bool(res.get("nearest") is not None and not first_merged)
    if not exp_has_nearest:
        add_check(
            "獨立「最近」B 卡應隱藏（已合併或無）",
            "nearest=None",
            f"nearest={dom['nearest']}",
            dom["nearest"] is None,
        )
    else:
        enf = expected_nearest_fields(res["nearest"])
        an = dom["nearest"]
        near_ok = bool(
            an
            and an["name"] == enf["name"]
            and an["distText"] == enf["distText"]
            and an["status"] == enf["status"]
            and an["plateText"] == enf["plateText"]
        )
        add_check(
            "獨立「最近」B 卡全欄位比對",
            f"name={enf['name']}, {enf['distText']}, status=「{enf['status']}」, plate=「{enf['plateText']}」",
            (
                f"name={an['name']}, {an['distText']}, status=「{an['status']}」, plate=「{an['plateText']}」"
                if an else "無B卡"
            ),
            near_ok,
        )

    # 4. list 模式附近班次清單比對
    if res["mode"] == "list":
        exp_nearby = res["nearbyList"][:5]
        act_nearby = dom["nearbyRows"]
        rows_ok = (
            dom["hasListCard"]
            and dom["listTitle"] == "附近 30 分鐘內沒有車"
            and len(act_nearby) == len(exp_nearby)
            and all(
                act_nearby[i]["time"] == exp_nearby[i]["time"]
                and act_nearby[i]["name"] == exp_nearby[i]["name"]
                and act_nearby[i]["plate"] == (exp_nearby[i]["carNo"] or "")
                and act_nearby[i]["dist"] == fmt_dist(exp_nearby[i]["dist"])
                for i in range(len(exp_nearby))
            )
        )
        add_check(
            "list 模式附近班次清單比對",
            f"title=「附近 30 分鐘內沒有車」, rows={[(r['time'], r['name'], r['carNo'], fmt_dist(r['dist'])) for r in exp_nearby]}",
            f"title=「{dom['listTitle']}」, rows={[(r['time'], r['name'], r['plate'], r['dist']) for r in act_nearby]}",
            rows_ok,
        )

    # 5. 早晨定點救急站狀態比對
    add_check(
        "早晨定點救急站狀態（.fixed-status-pill）",
        fixed_notice["text"],
        dom["eodPill"],
        dom["eodPill"] == fixed_notice["text"],
    )

    # 6. 情境特定結構門檻（由任務規格要求，但不手寫動態數字，依結構斷言）
    if cfg.get("extra_verify"):
        cfg["extra_verify"](res, dom, add_check)

    return checks


def extra_a(res, dom, add_check):
    dists = [parse_dist_meters(r["dist"]) for r in dom["nearbyRows"]]
    has_hanzhong = any(r["name"] == "漢中街(甘泉街口)" for r in dom["nearbyRows"])
    all_within_2000 = len(dists) > 0 and all(d is not None and d <= 2000 for d in dists)
    add_check(
        "情境(a)必驗條件：mode=list、含漢中街(甘泉街口)、全部<=2000m、最近=甘泉街20號",
        "mode=list, has_hanzhong=True, all<=2000m, nearest=甘泉街20號",
        f"mode={res['mode']}, has_hanzhong={has_hanzhong}, dists={dists}, nearest={dom['nearest']['name'] if dom['nearest'] else None}",
        res["mode"] == "list" and has_hanzhong and all_within_2000 and dom["nearest"] and dom["nearest"]["name"] == "甘泉街20號",
    )


def extra_b(res, dom, add_check):
    add_check(
        "情境(b)必驗條件：3張卡且3車號互異、無B卡、警語=1",
        "cards=3, uniqueCars=3, nearest=None, banner=1",
        f"cards={len(dom['compactCards'])}, cars={[c['carNo'] for c in dom['compactCards']]}, nearest={dom['nearest']}, banner={dom['earlyBannerCount']}",
        len(dom["compactCards"]) == 3
        and len({c["carNo"] for c in dom["compactCards"]}) == 3
        and dom["nearest"] is None
        and dom["earlyBannerCount"] == 1,
    )


def extra_c(res, dom, add_check):
    first_primary = dom["compactCards"][0]["primary"] if dom["compactCards"] else ""
    add_check(
        "情境(c)必驗條件：reason=wait_here(建議現在就到路口等)、3張卡車號互異、無B卡、警語=1",
        "reason=wait_here, cards=3, uniqueCars=3, nearest=None, banner=1",
        f"reason={res['fastestList'][0]['reason'] if res['fastestList'] else None}, primary=「{first_primary}」, cards={len(dom['compactCards'])}, banner={dom['earlyBannerCount']}",
        res["fastestList"]
        and res["fastestList"][0]["reason"] == "wait_here"
        and "建議現在就到路口等" in first_primary
        and len(dom["compactCards"]) == 3
        and len({c["carNo"] for c in dom["compactCards"]}) == 3
        and dom["nearest"] is None
        and dom["earlyBannerCount"] == 1,
    )


def extra_d(res, dom, add_check):
    add_check(
        "情境(d)必驗條件：mode=split、reason=move_faster、3張卡車號互異、B卡存在、警語=1",
        "mode=split, reason=move_faster, cards=3, uniqueCars=3, hasNearest=True, banner=1",
        f"mode={res['mode']}, reason={res['fastestList'][0]['reason'] if res['fastestList'] else None}, cards={len(dom['compactCards'])}, nearest={dom['nearest']['name'] if dom['nearest'] else None}, banner={dom['earlyBannerCount']}",
        res["mode"] == "split"
        and res["fastestList"]
        and res["fastestList"][0]["reason"] == "move_faster"
        and len(dom["compactCards"]) == 3
        and len({c["carNo"] for c in dom["compactCards"]}) == 3
        and dom["nearest"] is not None
        and dom["earlyBannerCount"] == 1,
    )


def extra_e(res, dom, add_check):
    all_recycle_chip = len(dom["compactCards"]) == 3 and all(c["hasRecycleChip"] and c["recycleChipText"] == "♻️ 回收車" for c in dom["compactCards"])
    add_check(
        "情境(e)必驗條件：3張皆為回收車(♻️ 回收車)、車號互異、警語=1",
        "cards=3, allRecycleChip=True, uniqueCars=3, banner=1",
        f"cards={len(dom['compactCards'])}, allRecycleChip={all_recycle_chip}, cars={[c['carNo'] for c in dom['compactCards']]}, banner={dom['earlyBannerCount']}",
        all_recycle_chip
        and len({c["carNo"] for c in dom["compactCards"]}) == 3
        and dom["earlyBannerCount"] == 1,
    )


def extra_f(res, dom, add_check):
    add_check(
        "情境(f)必驗條件：不足3台車絕不補湊(卡片數===2且車號互異)",
        "cards===2, uniqueCars=2",
        f"cards={len(dom['compactCards'])}, cars={[c['carNo'] for c in dom['compactCards']]}",
        len(dom["compactCards"]) == 2
        and len({c["carNo"] for c in dom["compactCards"]}) == 2,
    )


def extra_g(res, dom, add_check):
    all_live_pills = len(dom["compactCards"]) > 0 and all(bool(c["livePill"]) for c in dom["compactCards"])
    add_check(
        "情境(g)必驗條件：全即時狀態下警語=0、各卡 .live-status-pill 正確顯示",
        "showEarlyWarning=False, banner=0, textMatches=0, allLivePills=True",
        f"showEarlyWarning={res['showEarlyWarning']}, banner={dom['earlyBannerCount']}, textMatches={dom['earlyTextBodyCount']}, pills={[c['livePill'] for c in dom['compactCards']]}",
        res["showEarlyWarning"] is False
        and dom["earlyBannerCount"] == 0
        and dom["earlyTextBodyCount"] == 0
        and all_live_pills,
    )


def main():
    thu_schedules = load_thursday_snapshots()
    tue_schedules = build_tuesday_mock_schedules()
    two_car_schedules = build_two_car_thursday_schedules(thu_schedules)
    all_live_schedules = build_all_live_thursday_schedules(thu_schedules)

    scenarios = [
        {
            "id": "a",
            "title": "情境 (a) 甘泉街20號附近・週四 14:20（週四22條官方快照・list模式與唯一警語）",
            "lat": 22.75831,
            "lon": 121.1386,
            "now_tuple": (2026, 11, 26, 14, 20),
            "require_recycle": False,
            "schedules": thu_schedules,
            "screenshot": "round3_scenario_a_ganquan_1420.png",
            "extra_verify": extra_a,
        },
        {
            "id": "b",
            "title": "情境 (b) 新生路460號門口・週二 16:50（週二模擬XML・merged三卡互異車號）",
            "lat": 22.7594,
            "lon": 121.14,
            "now_tuple": (2026, 11, 24, 16, 50),
            "require_recycle": False,
            "schedules": tue_schedules,
            "screenshot": "round3_scenario_b_xinsheng460_1650.png",
            "extra_verify": extra_b,
        },
        {
            "id": "c",
            "title": "情境 (c) 四川路二段156號・週四 15:55（週四官方快照・5分內wait_here三卡）",
            "lat": 22.73621,
            "lon": 121.1148,
            "now_tuple": (2026, 11, 26, 15, 55),
            "require_recycle": False,
            "schedules": thu_schedules,
            "screenshot": "round3_scenario_c_wait_here_1555.png",
            "extra_verify": extra_c,
        },
        {
            "id": "d",
            "title": "情境 (d) 民航路653巷・週四 15:54（週四官方快照・move_faster三卡+獨立最近卡）",
            "lat": 22.75671,
            "lon": 121.1187,
            "now_tuple": (2026, 11, 26, 15, 54),
            "require_recycle": False,
            "schedules": thu_schedules,
            "screenshot": "round3_scenario_d_move_faster_1554.png",
            "extra_verify": extra_d,
        },
        {
            "id": "e",
            "title": "情境 (e) 甘泉街20號附近・週四 18:10（實際勾選資源回收・3張回收車互異車號）",
            "lat": 22.75831,
            "lon": 121.1386,
            "now_tuple": (2026, 11, 26, 18, 10),
            "require_recycle": True,
            "schedules": thu_schedules,
            "screenshot": "round3_scenario_e_recycle_3cars.png",
            "extra_verify": extra_e,
        },
        {
            "id": "f",
            "title": "情境 (f) 甘泉街20號附近・週四 17:20（僅1551與1447兩車・不足3台絕不補湊）",
            "lat": 22.75831,
            "lon": 121.1386,
            "now_tuple": (2026, 11, 26, 17, 20),
            "require_recycle": False,
            "schedules": two_car_schedules,
            "screenshot": "round3_scenario_f_less_than_3.png",
            "extra_verify": extra_f,
        },
        {
            "id": "g",
            "title": "情境 (g) 四川路二段156號・週四 15:55（全即時estimate='約 4 分'・警語次數=0）",
            "lat": 22.73621,
            "lon": 121.1148,
            "now_tuple": (2026, 11, 26, 15, 55),
            "require_recycle": False,
            "schedules": all_live_schedules,
            "screenshot": "round3_scenario_g_all_live_no_warning.png",
            "extra_verify": extra_g,
        },
    ]

    httpd, port = start_local_server()
    report_lines = [
        "======================================================================",
        "📐 首席品質長戴明 (CQO Deming) 第三輪 Playwright 實機驗收報告",
        "原則：全部預期結果由 Node (RadarLogic.computeRadar) 動態算出，再比對實際 DOM，不一致即判 FAIL。",
        f"測試對象：index.html + radar_logic.js (本地 HTTP 127.0.0.1:{port})",
        f"週四官方快照數：{len(thu_schedules)} 條；週二模擬班表數：{len(tue_schedules)} 條",
        "======================================================================",
        "",
    ]

    all_ok = True
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            for sc in scenarios:
                expected_bundle = compute_expected_via_node(sc, sc["schedules"])
                dom, console_errors, page_errors, worker_calls, shot_path = run_scenario_in_browser(
                    browser, port, sc, sc["schedules"]
                )
                checks = verify_against_expected(sc, expected_bundle, dom, console_errors, page_errors, worker_calls)
                sc_ok = all(c["ok"] for c in checks)
                if not sc_ok:
                    all_ok = False

                report_lines.append(f"▶ {sc['title']}")
                report_lines.append(
                    f"  輸入條件：座標 ({sc['lat']}, {sc['lon']})，注入時間 "
                    f"{sc['now_tuple'][0]}-{sc['now_tuple'][1]:02d}-{sc['now_tuple'][2]:02d} "
                    f"{sc['now_tuple'][3]:02d}:{sc['now_tuple'][4]:02d}，requireRecycle={sc['require_recycle']}"
                )
                report_lines.append(f"  實機截圖：evidence/{sc['screenshot']} (bytes={shot_path.stat().st_size})")
                report_lines.append("  [Node RadarLogic.computeRadar 動態算出預期結果]：")
                report_lines.extend(format_expected_summary(expected_bundle, sc["require_recycle"]))
                report_lines.append("  | 檢驗項目 | 預期結果 | 實際結果 | 判定 |")
                report_lines.append("  | :--- | :--- | :--- | :--- |")
                for c in checks:
                    verdict = "PASS" if c["ok"] else "FAIL（對不上）"
                    report_lines.append(f"  | {c['label']} | {c['expected']} | {c['actual']} | {verdict} |")
                report_lines.append(f"  情境總結：{'PASS（全部一致）' if sc_ok else 'FAIL（拉下安燈繩）'}")
                report_lines.append("")
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    report_lines.append("======================================================================")
    report_lines.append(f"📊 第三輪 7 大情境總判定：{'ALL PASS (Exit Code 0)' if all_ok else 'FAILED (拉下安燈繩，Exit Code 1)'}")
    report_lines.append("======================================================================")

    report_text = "\n".join(report_lines) + "\n"
    OUTPUT_TXT.write_text(report_text, encoding="utf-8")
    print(report_text)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
