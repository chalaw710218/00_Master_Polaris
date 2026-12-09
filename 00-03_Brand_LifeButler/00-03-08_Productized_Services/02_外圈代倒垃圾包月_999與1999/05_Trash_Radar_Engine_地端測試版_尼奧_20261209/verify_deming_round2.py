#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生活管家，就醬點！｜台東垃圾車雷達 第二輪戴明實機嚴格驗收 (Playwright)
原則：每個情境先列「預期結果」，再執行真實點擊與渲染並比對「實際結果」，不一致即判失敗。
"""

import functools
import http.server
import io
import json
import os
import re
import socketserver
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
OUTPUT_TXT = EVIDENCE_DIR / "scenarios_verification_output.txt"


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
            schedules[run_id] = f'<?xml version="1.0" encoding="utf-8"?>\n<Items>\n' + "\n".join(rows) + "\n</Items>"
    return schedules


def parse_dist_meters(dist_text):
    m_km = re.search(r"(\d+(?:\.\d+)?)\s*公里", dist_text)
    if m_km:
        return int(round(float(m_km.group(1)) * 1000))
    m_m = re.search(r"(\d+)\s*公尺", dist_text)
    if m_m:
        return int(m_m.group(1))
    return None


def run_scenario(browser, port, cfg, schedules):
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
        const master = resEl.querySelector('.master-answer-card');
        const nearest = resEl.querySelector('.nearest-card');
        const eod = resEl.querySelector('.eod-card');

        const labels = master ? Array.from(master.querySelectorAll('.answer-label')).map(x => x.innerText.trim()) : [];
        const titleEl = master ? master.querySelector('.target-station-title') : null;
        const stationNameEl = master ? master.querySelector('.target-station-title .station-name') : null;
        const metaRowEl = master ? master.querySelector('.station-meta-row') : null;
        const plateEl = master ? master.querySelector('.plate-chip') : null;
        const countdownEl = master ? master.querySelector('.primary-countdown') : null;
        const transitEl = master ? master.querySelector('.transit-metric-row') : null;
        const gainEl = master ? master.querySelector('.gain-line') : null;
        const warningEl = master ? master.querySelector('.urgency-warning-card') : null;
        const dataNoteEl = resEl.querySelector('.datasource-note');

        const nearbyRows = master ? Array.from(master.querySelectorAll('.nearby-row')).map(r => ({
            time: r.querySelector('.nearby-time')?.innerText.trim() || '',
            name: r.querySelector('.nearby-name')?.innerText.trim() || '',
            plate: r.querySelector('.nearby-plate .plate-chip')?.innerText.trim() || '',
            dist: r.querySelector('.nearby-dist')?.innerText.trim() || ''
        })) : [];

        const nearestObj = nearest ? {
            labels: Array.from(nearest.querySelectorAll('.answer-label')).map(x => x.innerText.trim()),
            dist: nearest.querySelector('.badge-distance')?.innerText.trim() || '',
            name: nearest.querySelector('.nearest-card-name')?.innerText.trim() || '',
            status: nearest.querySelector('.nearest-card-status')?.innerText.trim() || '',
            plate: nearest.querySelector('.plate-chip')?.innerText.trim() || ''
        } : null;

        return {
            bodyText: document.body.innerText,
            fallbackDisplay: fallbackEl ? getComputedStyle(fallbackEl).display : null,
            promoDisplay: promoEl ? getComputedStyle(promoEl).display : null,
            hasMaster: !!master,
            isListMode: master ? master.classList.contains('is-list') : false,
            masterLabels: labels,
            masterTitle: titleEl ? titleEl.innerText.trim() : '',
            masterStationName: stationNameEl ? stationNameEl.innerText.trim() : '',
            masterMeta: metaRowEl ? metaRowEl.innerText.trim() : '',
            masterPlate: plateEl ? plateEl.innerText.trim() : '',
            masterCountdown: countdownEl ? countdownEl.innerText.trim() : '',
            masterTransit: transitEl ? transitEl.innerText.trim() : '',
            masterGain: gainEl ? gainEl.innerText.trim() : '',
            hasWarning: !!warningEl,
            hasDataNote: !!dataNoteEl,
            nearbyRows,
            nearest: nearestObj,
            eodTitle: eod ? eod.querySelector('.eod-title')?.innerText.trim() : '',
            eodPill: eod ? eod.querySelector('.fixed-status-pill')?.innerText.trim() : ''
        };
    }""")

    # 截圖存證
    screenshot_path = EVIDENCE_DIR / cfg["screenshot"]
    page.screenshot(path=str(screenshot_path), full_page=True)

    # 品牌與法規紅線檢查
    checks = []
    def add_check(label, expected, actual, ok):
        clean_actual = str(actual).replace("\r", " ").replace("\n", " ")
        checks.append({
            "label": label,
            "expected": expected,
            "actual": clean_actual,
            "ok": ok
        })

    add_check(
        "Console/PageError 與離線隔離",
        "0 errors / 0 worker network calls",
        f"console={len(console_errors)}, page={len(page_errors)}, worker={len(worker_calls)}",
        len(console_errors) == 0 and len(page_errors) == 0 and len(worker_calls) == 0,
    )
    add_check(
        "品牌與法規紅線（無極星/Polaris/收運/收送）",
        "含「生活管家，就醬點！」，不含「極星/Polaris/收運/收送」",
        "通過" if ("生活管家，就醬點！" in dom["bodyText"] and not any(w in dom["bodyText"] for w in ["極星", "Polaris", "收運", "收送"])) else "違規字樣出現",
        "生活管家，就醬點！" in dom["bodyText"] and not any(w in dom["bodyText"] for w in ["極星", "Polaris", "收運", "收送"]),
    )

    cfg["verify"](dom, add_check)

    context.close()
    return dom, checks, screenshot_path


def verify_a(dom, add_check):
    add_check("模式判定（不推薦3.8公里遠方站）", "isListMode=True, 標題「附近 30 分鐘內沒有車」, 無 B 卡以上主推薦", f"isListMode={dom['isListMode']}, title=「{dom['masterTitle']}」", dom["isListMode"] and dom["masterTitle"] == "附近 30 分鐘內沒有車" and dom["masterStationName"] == "")
    add_check("官方班表來源（無退回資料時間提示）", "hasDataNote=False", f"hasDataNote={dom['hasDataNote']}", not dom["hasDataNote"])
    add_check("最近站（B 卡）站名", "甘泉街20號", dom["nearest"]["name"] if dom["nearest"] else "無B卡", bool(dom["nearest"] and dom["nearest"]["name"] == "甘泉街20號"))
    add_check("最近站（B 卡）官方時間", "包含「今天官方時間 20:48」", dom["nearest"]["status"] if dom["nearest"] else "", bool(dom["nearest"] and "今天官方時間 20:48" in dom["nearest"]["status"]))
    add_check("最近站（B 卡）車號", "KEM-8325", dom["nearest"]["plate"] if dom["nearest"] else "", bool(dom["nearest"] and dom["nearest"]["plate"] == "KEM-8325"))

    rows = dom["nearbyRows"]
    hanzhong = next((r for r in rows if r["name"] == "漢中街(甘泉街口)"), None)
    add_check("附近班次含「漢中街(甘泉街口)」", "時間 17:28, 車號 KEH-5193", json.dumps(hanzhong, ensure_ascii=False) if hanzhong else "未出現", bool(hanzhong and hanzhong["time"] == "17:28" and hanzhong["plate"] == "KEH-5193"))

    dists = [parse_dist_meters(r["dist"]) for r in rows]
    all_within_2000 = len(rows) > 0 and all(d is not None and d <= 2000 for d in dists)
    add_check("附近班次皆在 2000m 內（絕無 3.8km）", "筆數 1~5 且全部 <= 2000m", f"count={len(rows)}, dists={dists}", len(rows) <= 5 and all_within_2000)


def verify_b(dom, add_check):
    add_check("模式判定（merged 單卡，無 B 卡）", "nearest=None, 標籤含「最快也最近」", f"nearest={dom['nearest']}, labels={dom['masterLabels']}", dom["nearest"] is None and "最快也最近" in dom["masterLabels"])
    add_check("主卡站名", "就在 新生路460號", dom["masterTitle"], dom["masterTitle"] == "就在 新生路460號")
    add_check("主卡車號", "KEH-5218", dom["masterPlate"], dom["masterPlate"] == "KEH-5218")
    add_check("原地等文案（wait_here）", "車約 4 分到，建議現在就到路口等", dom["masterCountdown"], dom["masterCountdown"] == "車約 4 分到，建議現在就到路口等")
    add_check("班次時間來源", "官方時間 16:54", dom["masterTransit"], dom["masterTransit"] == "官方時間 16:54")


def verify_c(dom, add_check):
    add_check("模式判定（merged 單卡，無 B 卡）", "nearest=None, 標籤含「最快也最近」", f"nearest={dom['nearest']}, labels={dom['masterLabels']}", dom["nearest"] is None and "最快也最近" in dom["masterLabels"])
    add_check("主卡站名", "就在 四川路二段156號", dom["masterTitle"], dom["masterTitle"] == "就在 四川路二段156號")
    add_check("主卡車號", "KEH-5109", dom["masterPlate"], dom["masterPlate"] == "KEH-5109")
    add_check("5分內原地等文案（wait_here）", "車約 5 分到，建議現在就到路口等", dom["masterCountdown"], dom["masterCountdown"] == "車約 5 分到，建議現在就到路口等")
    add_check("表定官方時間", "官方時間 16:00", dom["masterTransit"], dom["masterTransit"] == "官方時間 16:00")


def verify_d(dom, add_check):
    add_check("模式判定（split 雙卡）", "A卡標籤「最快」且 B卡存在", f"labels={dom['masterLabels']}, hasB={dom['nearest'] is not None}", "最快" in dom["masterLabels"] and dom["nearest"] is not None)
    add_check("A 卡（最快）站名", "去 綏遠路1段152巷24弄", dom["masterTitle"], dom["masterTitle"] == "去 綏遠路1段152巷24弄")
    add_check("A 卡交通與車號", "含「騎車約 3 分」且車號「BXT-2067」", f"meta=「{dom['masterMeta']}」, plate=「{dom['masterPlate']}」", "騎車約 3 分" in dom["masterMeta"] and dom["masterPlate"] == "BXT-2067")
    add_check("A 卡倒數與時間", "車約 6 分到（16:00）", dom["masterCountdown"], dom["masterCountdown"] == "車約 6 分到（16:00）")
    add_check("A 卡快幾分鐘比較句", "比在最近的站等快 9 分鐘", dom["masterGain"], dom["masterGain"] == "比在最近的站等快 9 分鐘")
    add_check("B 卡（最近）站名", "民航路653巷", dom["nearest"]["name"] if dom["nearest"] else "", bool(dom["nearest"] and dom["nearest"]["name"] == "民航路653巷"))
    add_check("B 卡（最近）時間與等候", "今天官方時間 16:09 · 還要等 15 分", dom["nearest"]["status"] if dom["nearest"] else "", bool(dom["nearest"] and dom["nearest"]["status"] == "今天官方時間 16:09 · 還要等 15 分"))
    add_check("B 卡（最近）車號", "KEH-5109", dom["nearest"]["plate"] if dom["nearest"] else "", bool(dom["nearest"] and dom["nearest"]["plate"] == "KEH-5109"))


def main():
    thu_schedules = load_thursday_snapshots()
    tue_schedules = build_tuesday_mock_schedules()

    scenarios = [
        {
            "id": "a",
            "title": "情境 (a) 甘泉街20號附近・週四 14:20（真實官方快照・附近30分內無車改列清單）",
            "lat": 22.75831,
            "lon": 121.1386,
            "now_tuple": (2026, 11, 26, 14, 20),
            "schedules": thu_schedules,
            "screenshot": "round2_scenario_a_ganquan_1420.png",
            "verify": verify_a,
        },
        {
            "id": "b",
            "title": "情境 (b) 新生路460號門口・週二 16:50（週二模擬班表・最快也最近原地等）",
            "lat": 22.7594,
            "lon": 121.14,
            "now_tuple": (2026, 11, 24, 16, 50),
            "schedules": tue_schedules,
            "screenshot": "round2_scenario_b_xinsheng460_1650.png",
            "verify": verify_b,
        },
        {
            "id": "c",
            "title": "情境 (c) 四川路二段156號・週四 15:55（真實官方快照・5分鐘內有車原地等）",
            "lat": 22.73621,
            "lon": 121.1148,
            "now_tuple": (2026, 11, 26, 15, 55),
            "schedules": thu_schedules,
            "screenshot": "round2_scenario_c_wait_here_1555.png",
            "verify": verify_c,
        },
        {
            "id": "d",
            "title": "情境 (d) 民航路653巷・週四 15:54（真實官方快照・移動快9分鐘雙卡並陳）",
            "lat": 22.75671,
            "lon": 121.1187,
            "now_tuple": (2026, 11, 26, 15, 54),
            "schedules": thu_schedules,
            "screenshot": "round2_scenario_d_move_faster_1554.png",
            "verify": verify_d,
        },
    ]

    httpd, port = start_local_server()
    report_lines = [
        "======================================================================",
        "📐 首席品質長戴明 (CQO Deming) 第二輪 Playwright 實機驗收報告",
        "原則：先寫「預期結果」，再比對雷達「實際渲染結果」，不一致即判 FAIL。",
        f"測試對象：index.html + radar_logic.js (本地 HTTP 127.0.0.1:{port})",
        f"週四官方快照數：{len(thu_schedules)} 條路線 XML；週二模擬班表數：{len(tue_schedules)} 條路線 XML",
        "======================================================================",
        "",
    ]

    all_ok = True
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            for sc in scenarios:
                dom, checks, shot_path = run_scenario(browser, port, sc, sc["schedules"])
                sc_ok = all(c["ok"] for c in checks)
                if not sc_ok:
                    all_ok = False

                report_lines.append(f"▶ {sc['title']}")
                report_lines.append(f"  輸入條件：座標 ({sc['lat']}, {sc['lon']})，注入時間 {sc['now_tuple'][0]}-{sc['now_tuple'][1]:02d}-{sc['now_tuple'][2]:02d} {sc['now_tuple'][3]:02d}:{sc['now_tuple'][4]:02d}")
                report_lines.append(f"  實機截圖：evidence/{sc['screenshot']} (bytes={shot_path.stat().st_size})")
                report_lines.append("  | 檢驗項目 | 預期結果 | 實際結果 | 判定 |")
                report_lines.append("  | :--- | :--- | :--- | :--- |")
                for c in checks:
                    verdict = "PASS" if c["ok"] else "FAIL（對不上）"
                    report_lines.append(f"  | {c['label']} | {c['expected']} | {c['actual']} | {verdict} |")
                if sc["id"] == "a" and dom["nearbyRows"]:
                    report_lines.append("  [情境 (a) 實際渲染附近班次明細]：")
                    for r in dom["nearbyRows"]:
                        report_lines.append(f"    - {r['time']} | {r['name']} | {r['plate']} | {r['dist']}")
                report_lines.append(f"  情境總結：{'PASS（全部一致）' if sc_ok else 'FAIL（拉下安燈繩）'}")
                report_lines.append("")
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    report_lines.append("======================================================================")
    report_lines.append(f"📊 第二輪 4 大情境總判定：{'ALL PASS (Exit Code 0)' if all_ok else 'FAILED (拉下安燈繩，Exit Code 1)'}")
    report_lines.append("======================================================================")

    report_text = "\n".join(report_lines) + "\n"
    OUTPUT_TXT.write_text(report_text, encoding="utf-8")
    print(report_text)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
