import json
import os
import time
import requests
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

mgr_dir = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager"
with open(os.path.join(mgr_dir, "token.json"), "r", encoding="utf-8") as f:
    creds = Credentials.from_authorized_user_info(json.load(f))
if not creds.valid or creds.expired:
    creds.refresh(Request())
    with open(os.path.join(mgr_dir, "token.json"), "w", encoding="utf-8") as f:
        f.write(creds.to_json())

headers = {"Authorization": f"Bearer {creds.token}"}
loc_id = "1774177451467087781"
base_url = f"https://businessprofileperformance.googleapis.com/v1/locations/{loc_id}"

def fetch_range(sy, sm, sd, ey, em, ed):
    url = f"{base_url}:fetchMultiDailyMetricsTimeSeries"
    params = [
        ("dailyMetrics", "WEBSITE_CLICKS"),
        ("dailyMetrics", "CALL_CLICKS"),
        ("dailyMetrics", "BUSINESS_DIRECTION_REQUESTS"),
        ("dailyMetrics", "BUSINESS_IMPRESSIONS_DESKTOP_MAPS"),
        ("dailyMetrics", "BUSINESS_IMPRESSIONS_MOBILE_MAPS"),
        ("dailyMetrics", "BUSINESS_IMPRESSIONS_DESKTOP_SEARCH"),
        ("dailyMetrics", "BUSINESS_IMPRESSIONS_MOBILE_SEARCH"),
        ("dailyRange.startDate.year", sy),
        ("dailyRange.startDate.month", sm),
        ("dailyRange.startDate.day", sd),
        ("dailyRange.endDate.year", ey),
        ("dailyRange.endDate.month", em),
        ("dailyRange.endDate.day", ed),
    ]
    for attempt in range(4):
        res = requests.get(url, headers=headers, params=params, timeout=20)
        if res.status_code == 200:
            return res.json()
        print(f"Attempt {attempt+1} status {res.status_code}, waiting 5s...")
        time.sleep(5)
    raise RuntimeError(f"Failed fetching {sy}-{sm}: {res.status_code} {res.text[:200]}")

def summarize(data):
    totals = {}
    for multi in data.get("multiDailyMetricTimeSeries", []):
        for ts in multi.get("dailyMetricTimeSeries", []):
            metric = ts.get("dailyMetric")
            val_sum = 0
            for dv in ts.get("timeSeries", {}).get("datedValues", []):
                v = dv.get("value")
                if v:
                    val_sum += int(v)
            totals[metric] = val_sum
    impressions = (
        totals.get("BUSINESS_IMPRESSIONS_DESKTOP_MAPS", 0)
        + totals.get("BUSINESS_IMPRESSIONS_MOBILE_MAPS", 0)
        + totals.get("BUSINESS_IMPRESSIONS_DESKTOP_SEARCH", 0)
        + totals.get("BUSINESS_IMPRESSIONS_MOBILE_SEARCH", 0)
    )
    return {
        "total_impressions": impressions,
        "maps_impressions": totals.get("BUSINESS_IMPRESSIONS_DESKTOP_MAPS", 0) + totals.get("BUSINESS_IMPRESSIONS_MOBILE_MAPS", 0),
        "search_impressions": totals.get("BUSINESS_IMPRESSIONS_DESKTOP_SEARCH", 0) + totals.get("BUSINESS_IMPRESSIONS_MOBILE_SEARCH", 0),
        "direction_requests": totals.get("BUSINESS_DIRECTION_REQUESTS", 0),
        "call_clicks": totals.get("CALL_CLICKS", 0),
        "website_clicks": totals.get("WEBSITE_CLICKS", 0),
        "total_actions": totals.get("BUSINESS_DIRECTION_REQUESTS", 0) + totals.get("CALL_CLICKS", 0) + totals.get("WEBSITE_CLICKS", 0)
    }

# 1. 2025年11月 (去年同期完整月) vs 2026年11月 (今年剛結束完整月)
raw_2025_11 = fetch_range(2025, 11, 1, 2025, 11, 30)
raw_2026_11 = fetch_range(2026, 11, 1, 2026, 11, 30)

# 2. 2025年11/23~12/06 (去年這兩週) vs 2026年11/23~12/06 (導入生活管家這兩週)
raw_2025_2w = fetch_range(2025, 11, 23, 2025, 12, 6)
raw_2026_2w = fetch_range(2026, 11, 23, 2026, 12, 6)

# 3. 2026年11月熱門搜尋關鍵字
kw_url = f"{base_url}/searchkeywords/impressions/monthly"
kw_params = {
    "monthlyRange.startMonth.year": 2026,
    "monthlyRange.startMonth.month": 11,
    "monthlyRange.endMonth.year": 2026,
    "monthlyRange.endMonth.month": 11,
    "pageSize": 15
}
r_kw = requests.get(kw_url, headers=headers, params=kw_params, timeout=15)
keywords_2026_11 = []
if r_kw.status_code == 200:
    for item in r_kw.json().get("searchKeywordsCounts", []):
        val = item.get("insightsValue", {})
        cnt = val.get("value") or val.get("threshold") or "N/A"
        keywords_2026_11.append({"keyword": item.get("searchKeyword"), "impressions": cnt})

report = {
    "2025_11_summary": summarize(raw_2025_11),
    "2026_11_summary": summarize(raw_2026_11),
    "2025_1123_1206_summary": summarize(raw_2025_2w),
    "2026_1123_1206_summary": summarize(raw_2026_2w),
    "top_keywords_2026_11": keywords_2026_11,
    "raw_2025_11": raw_2025_11,
    "raw_2026_11": raw_2026_11
}

out_path = os.path.join(mgr_dir, "clients", "01_Taitung_Shokunin_Diner", "data", "performance_yoy_baseline.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("=== 2025-11 vs 2026-11 ===")
print("2025-11:", json.dumps(report["2025_11_summary"], ensure_ascii=False))
print("2026-11:", json.dumps(report["2026_11_summary"], ensure_ascii=False))
print("=== 2025 (11/23-12/06) vs 2026 (11/23-12/06) ===")
print("2025-2W:", json.dumps(report["2025_1123_1206_summary"], ensure_ascii=False))
print("2026-2W:", json.dumps(report["2026_1123_1206_summary"], ensure_ascii=False))
print("=== Top Search Keywords (2026-11) ===")
print(json.dumps(keywords_2026_11[:10], ensure_ascii=False))
