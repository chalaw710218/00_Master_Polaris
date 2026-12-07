import json
import os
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

# 測試呼叫 Business Profile Performance API 抓取去年同期 (2025-11 ~ 2025-12) 與今年 (2026-11 ~ 2026-12)
url = f"https://businessprofileperformance.googleapis.com/v1/locations/{loc_id}:fetchMultiDailyMetricsTimeSeries"
params = [
    ("dailyMetrics", "WEBSITE_CLICKS"),
    ("dailyMetrics", "CALL_CLICKS"),
    ("dailyMetrics", "BUSINESS_DIRECTION_REQUESTS"),
    ("dailyMetrics", "BUSINESS_IMPRESSIONS_DESKTOP_MAPS"),
    ("dailyMetrics", "BUSINESS_IMPRESSIONS_MOBILE_MAPS"),
    ("dailyMetrics", "BUSINESS_IMPRESSIONS_DESKTOP_SEARCH"),
    ("dailyMetrics", "BUSINESS_IMPRESSIONS_MOBILE_SEARCH"),
    ("dailyRange.startDate.year", 2025),
    ("dailyRange.startDate.month", 11),
    ("dailyRange.startDate.day", 1),
    ("dailyRange.endDate.year", 2025),
    ("dailyRange.endDate.month", 11),
    ("dailyRange.endDate.day", 30),
]

res = requests.get(url, headers=headers, params=params)
print("Performance API (2025-11) status:", res.status_code)
print("Response snippet:", res.text[:500])
