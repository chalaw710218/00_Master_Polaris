import json
import os
import requests
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

mgr_dir = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager"
token_path = os.path.join(mgr_dir, "token.json")

with open(token_path, "r", encoding="utf-8") as f:
    creds = Credentials.from_authorized_user_info(json.load(f))

if not creds.valid or creds.expired:
    creds.refresh(Request())
    with open(token_path, "w", encoding="utf-8") as f:
        f.write(creds.to_json())

headers = {"Authorization": f"Bearer {creds.token}"}
loc_id = "1774177451467087781"
acc_id = "112884798662846885062"

read_mask = "name,title,storeCode,categories,phoneNumbers,storefrontAddress,websiteUri,regularHours,specialHours,serviceArea,labels,openInfo,metadata,profile,serviceItems,moreHours"
res = requests.get(f"https://mybusinessbusinessinformation.googleapis.com/v1/locations/{loc_id}?readMask={read_mask}", headers=headers)
print("Location status:", res.status_code)
data = res.json()
for k in ["regularHours", "specialHours", "moreHours", "openInfo", "serviceItems", "websiteUri", "phoneNumbers"]:
    print(f"{k}:", json.dumps(data.get(k), ensure_ascii=False))

res_media = requests.get(f"https://mybusiness.googleapis.com/v4/accounts/{acc_id}/locations/{loc_id}/media", headers=headers)
print("Media categories:", [m.get("locationAssociation", {}).get("category") for m in res_media.json().get("mediaItems", [])])
