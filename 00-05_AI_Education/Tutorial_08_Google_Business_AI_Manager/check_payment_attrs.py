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
res = requests.get("https://mybusinessbusinessinformation.googleapis.com/v1/attributes?categoryName=categories/gcid:mandarin_restaurant&regionCode=TW&languageCode=zh-TW", headers=headers)
print("Attr metadata status:", res.status_code)
if res.status_code == 200:
    for a in res.json().get("attributeMetadata", []):
        if any(k in a.get("parent", "") for k in ["pay", "payment"]) or "pay" in a.get("displayName", "").lower() or "付" in a.get("displayName", ""):
            print(a.get("parent"), "->", a.get("displayName"))
