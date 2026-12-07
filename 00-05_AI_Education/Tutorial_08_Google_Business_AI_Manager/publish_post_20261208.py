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

headers = {
    "Authorization": f"Bearer {creds.token}",
    "Content-Type": "application/json"
}

account_id = "112884798662846885062"
location_id = "1774177451467087781"
post_url = f"https://mybusiness.googleapis.com/v4/accounts/{account_id}/locations/{location_id}/localPosts"

post_payload = {
    "languageCode": "zh-Hant",
    "summary": "【晚間暖胃營業至 20:30・支援 LINE Pay & 全支付！】\n\n冷冷的夜晚，來安慶街吃一碗熱氣騰騰的手作燒肉烏龍麵吧！🍜\n\n湯頭每天現熬、肉片現點現炒出焦香氣，搭配鮮蝦、脆綠高麗菜與飽滿配料，端上桌就是實實在在的溫暖滿足；喜歡米食的朋友，也有配菜豐富的職人燒肉丼飯、以及現點現蒸的爆汁小籠湯包！\n\n✨ 來店貼心小提醒：\n・營業時間：午餐 11:00-14:30｜晚餐 16:00-20:30（週三公休）\n・付款更方便：現場除了現金，也支援 LINE Pay、全支付及 TWQR 行動支付，買外帶免掏零錢！\n\n📍 地址：台東市安慶街60號\n📞 外帶預訂專線：089-342900 / 0920-081-326",
    "callToAction": {
        "actionType": "CALL"
    },
    "media": [
        {
            "mediaFormat": "PHOTO",
            "sourceUrl": "https://raw.githubusercontent.com/chalaw710218/shokunin-taitung/main/images/real/dish_real_udon.jpg"
        }
    ],
    "topicType": "STANDARD"
}

res = requests.post(post_url, headers=headers, json=post_payload)
print("Create Post status:", res.status_code)
if res.status_code not in [200, 201]:
    print("Error:", res.text)
    raise SystemExit(1)

data = res.json()
post_name = data.get("name")
print("Post Name:", post_name)
print("Initial State:", data.get("state"))

# 輪詢確認狀態轉為 LIVE
get_url = f"https://mybusiness.googleapis.com/v4/{post_name}"
final_data = data
for i in range(5):
    time.sleep(3)
    r_check = requests.get(get_url, headers=headers)
    if r_check.status_code == 200:
        final_data = r_check.json()
        print(f"Check {i+1} state:", final_data.get("state"))
        if final_data.get("state") == "LIVE":
            break

# 更新 store_profile.json
profile_path = os.path.join(mgr_dir, "clients", "01_Taitung_Shokunin_Diner", "data", "store_profile.json")
with open(profile_path, "r", encoding="utf-8") as f:
    profile = json.load(f)

profile["latest_post_20261208"] = {
    "post_id": post_name.split("/")[-1],
    "state": final_data.get("state"),
    "createTime": final_data.get("createTime"),
    "title_topic": "晚間暖胃營業至 20:30・支援 LINE Pay & 全支付！",
    "searchUrl": final_data.get("searchUrl"),
    "media_google_url": final_data.get("media", [{}])[0].get("googleUrl"),
    "call_to_action": "CALL"
}

with open(profile_path, "w", encoding="utf-8") as f:
    json.dump(profile, f, ensure_ascii=False, indent=2)

print("FINAL_SEARCH_URL:", final_data.get("searchUrl"))
print("FINAL_MEDIA_URL:", final_data.get("media", [{}])[0].get("googleUrl"))
print("FINAL_STATE:", final_data.get("state"))
