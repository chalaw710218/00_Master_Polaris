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

headers = {
    "Authorization": f"Bearer {creds.token}",
    "Content-Type": "application/json"
}

account_id = "112884798662846885062"
location_id = "1774177451467087781"

# 1. 更新 regularHours (11:00-14:30, 16:00-20:30, 週三公休) 與清空過期 specialHours
days = ["SUNDAY", "MONDAY", "TUESDAY", "THURSDAY", "FRIDAY", "SATURDAY"]
periods = []
for d in days:
    periods.append({"openDay": d, "openTime": {"hours": 11, "minutes": 0}, "closeDay": d, "closeTime": {"hours": 14, "minutes": 30}})
    periods.append({"openDay": d, "openTime": {"hours": 16, "minutes": 0}, "closeDay": d, "closeTime": {"hours": 20, "minutes": 30}})

loc_patch_url = f"https://mybusinessbusinessinformation.googleapis.com/v1/locations/{location_id}?updateMask=regularHours,specialHours"
loc_payload = {
    "regularHours": {"periods": periods},
    "specialHours": {"specialHourPeriods": []}
}
r_loc = requests.patch(loc_patch_url, headers=headers, json=loc_payload)
print("1. Patch regularHours & specialHours:", r_loc.status_code)
if r_loc.status_code != 200:
    print("   Error:", r_loc.text[:300])

# 2. 更新支付屬性 (關閉只收現金、開啟 NFC 行動支付)
attr_url = f"https://mybusinessbusinessinformation.googleapis.com/v1/locations/{location_id}/attributes?attributeMask=attributes/requires_cash_only,attributes/pay_mobile_nfc"
attr_payload = {
    "attributes": [
        {"name": "attributes/requires_cash_only", "valueType": "BOOL", "values": [False]},
        {"name": "attributes/pay_mobile_nfc", "valueType": "BOOL", "values": [True]}
    ]
}
r_attr = requests.patch(attr_url, headers=headers, json=attr_payload)
print("2. Patch payment attributes:", r_attr.status_code)
if r_attr.status_code != 200:
    print("   Error:", r_attr.text[:300])

# 3. 上傳 7 張實拍照片至 Media API v4
raw_base = "https://raw.githubusercontent.com/chalaw710218/shokunin-taitung/main/images/real"
media_url = f"https://mybusiness.googleapis.com/v4/accounts/{account_id}/locations/{location_id}/media"

media_items = [
    ("cover_facade.jpg", "COVER", "職人食堂安慶街60號門市正面外觀"),
    ("interior_dining.jpg", "INTERIOR", "職人食堂明亮溫馨內用座位區"),
    ("interior_counter.jpg", "INTERIOR", "職人食堂店內紅色收銀台、暖簾與日式燈籠"),
    ("menu_real_donburi.jpg", "MENU", "職人食堂實體菜單（丼飯・定食系列）"),
    ("menu_real_udon.jpg", "MENU", "職人食堂實體菜單（燒肉烏龍麵・小籠湯包系列）"),
    ("dish_real_udon.jpg", "FOOD_AND_DRINK", "職人食堂現場實拍燒肉烏龍麵"),
    ("dish_real_donburi.jpg", "FOOD_AND_DRINK", "職人食堂現場實拍炙燒泡菜燒肉丼飯"),
]

uploaded_results = []
for fn, cat, desc in media_items:
    payload = {
        "mediaFormat": "PHOTO",
        "locationAssociation": {"category": cat},
        "sourceUrl": f"{raw_base}/{fn}",
        "description": desc
    }
    r_m = requests.post(media_url, headers=headers, json=payload)
    print(f"3. Upload {fn} ({cat}): {r_m.status_code}")
    if r_m.status_code in [200, 201]:
        uploaded_results.append({"file": fn, "category": cat, "name": r_m.json().get("name")})
    else:
        print("   Error:", r_m.text[:200])

print(f"Total uploaded successfully: {len(uploaded_results)}/7")
