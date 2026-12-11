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

# 1. 更新 Google 商家簡介 (自然埋入 台東午餐推薦、台東晚餐、台東必吃美食、台東美食小吃、台東鰻魚飯，統一稱「蒲燒鰻魚飯」)
new_desc = (
    "〔台東 職人食堂〕台東市區必吃美食小吃！由一對夫妻在安慶街60號用心經營，承襲加依軒現點現蒸手路菜，是許多在地人與旅客口中的台東午餐推薦、台東晚餐首選。\n\n"
    "🥢 招牌必點推薦：\n"
    "・爆汁手工小籠湯包（$80）：每日新鮮備餡、現點現蒸不微波（約需8–10分鐘）。\n"
    "・蒲燒鰻魚飯（台東鰻魚飯必吃）：嚴選台東知本山泉養殖鰻魚，肉質細緻無腥味。\n"
    "・職人燒肉丼與燒肉烏龍麵：嚴選台灣豬、炙燒焦香，丼飯免費調整飯量！\n\n"
    "⏰ 營業時段：11:00–14:30、16:00–20:30（每週三公休）\n"
    "💳 支援現金、LINE Pay、全支付與 TWQR 行動支付\n"
    "📞 外帶預訂專線：089-342900 / 0933-512-505"
)

loc_url = f"https://mybusinessbusinessinformation.googleapis.com/v1/locations/{location_id}?updateMask=profile.description"
r_desc = requests.patch(loc_url, headers=headers, json={"profile": {"description": new_desc}})
print("1. Patch profile.description:", r_desc.status_code)
if r_desc.status_code != 200:
    print("   Error:", r_desc.text[:300])
    raise SystemExit(1)

# 2. 發布最新免費動態 (主打 台東午餐推薦 / 台東鰻魚飯 / 台東必吃美食)
post_url = f"https://mybusiness.googleapis.com/v4/accounts/{account_id}/locations/{location_id}/localPosts"
post_payload = {
    "languageCode": "zh-Hant",
    "summary": (
        "【台東午餐推薦・台東必吃美食小吃｜安慶街60號職人手作】\n\n"
        "正在煩惱今天的台東午餐或台東晚餐要吃什麼嗎？來安慶街60號「職人食堂」，一次滿足全家大小不同的胃口！\n\n"
        "🔥 人氣招牌推薦：\n"
        "・蒲燒鰻魚飯（台東鰻魚飯老饕首選）：嚴選台東知本山泉養殖鰻魚，肉質細緻香醇。\n"
        "・炙燒泡菜燒肉丼飯：焦香肉片配爽脆泡菜與胡麻花椰，丼飯還可免費調整飯量，加購飲料只要 $5～$10！\n"
        "・現點現蒸爆汁小籠湯包（$80）：承襲加依軒手路，薄皮多汁。\n\n"
        "✨ 營業至晚間 20:30（每週三公休），現場支援 LINE Pay、全支付、TWQR 與現金，歡迎提前來電預訂外帶！\n"
        "📍 台東市安慶街60號｜📞 089-342900"
    ),
    "callToAction": {"actionType": "CALL"},
    "media": [{
        "mediaFormat": "PHOTO",
        "sourceUrl": "https://raw.githubusercontent.com/chalaw710218/shokunin-taitung/main/images/real/dish_real_donburi.jpg"
    }],
    "topicType": "STANDARD"
}

r_post = requests.post(post_url, headers=headers, json=post_payload)
print("2. Create LocalPost:", r_post.status_code)
if r_post.status_code in [200, 201]:
    pdata = r_post.json()
    pname = pdata.get("name")
    final_data = pdata
    for i in range(5):
        time.sleep(3)
        rc = requests.get(f"https://mybusiness.googleapis.com/v4/{pname}", headers=headers)
        if rc.status_code == 200:
            final_data = rc.json()
            print(f"   Check {i+1} state:", final_data.get("state"))
            if final_data.get("state") == "LIVE":
                break
    print("FINAL_POST_URL:", final_data.get("searchUrl"))
    print("FINAL_POST_STATE:", final_data.get("state"))

    profile_path = os.path.join(mgr_dir, "clients", "01_Taitung_Shokunin_Diner", "data", "store_profile.json")
    with open(profile_path, "r", encoding="utf-8") as f:
        prof = json.load(f)
    prof["latest_post_20261212"] = {
        "post_id": pname.split("/")[-1],
        "state": final_data.get("state"),
        "createTime": final_data.get("createTime"),
        "title_topic": "台東午餐推薦・台東必吃美食小吃｜安慶街60號職人手作",
        "searchUrl": final_data.get("searchUrl"),
        "call_to_action": "CALL"
    }
    with open(profile_path, "w", encoding="utf-8") as f:
        json.dump(prof, f, ensure_ascii=False, indent=2)
else:
    print("   Post error:", r_post.text[:300])
    raise SystemExit(1)
