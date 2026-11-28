import os
import requests
import urllib.request
import ssl

print("Environment Proxies:")
print("HTTP_PROXY:", os.environ.get("HTTP_PROXY"))
print("HTTPS_PROXY:", os.environ.get("HTTPS_PROXY"))
print("ALL_PROXY:", os.environ.get("ALL_PROXY"))

# 測試 1: requests.get 到 google.com
try:
    r = requests.get("https://www.google.com", timeout=5)
    print("GET google.com:", r.status_code)
except Exception as e:
    print("GET google.com failed:", e)

# 測試 2: requests.post 到 oauth2.googleapis.com/token
try:
    r = requests.post("https://oauth2.googleapis.com/token", data={"grant_type": "refresh_token"}, timeout=10)
    print("POST oauth2 status:", r.status_code, r.text[:100])
except Exception as e:
    print("POST oauth2 failed:", e)

# 測試 3: urllib.request
try:
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=b"grant_type=refresh_token")
    with urllib.request.urlopen(req, timeout=10) as resp:
        print("urllib status:", resp.status)
except urllib.error.HTTPError as e:
    print("urllib HTTPError:", e.code, e.read().decode('utf-8')[:100])
except Exception as e:
    print("urllib failed:", e)
