import os
import shutil
import subprocess
import time
import requests

src_html = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager\clients\01_Taitung_Shokunin_Diner\website\index.html"
temp_clone = r"C:\Users\lenovo\AppData\Local\Temp\shokunin-taitung"

with open(src_html, "r", encoding="utf-8") as f:
    text = f.read()

for bad in ["極星", "polaris"]:
    if bad in text.lower():
        raise RuntimeError(f"Brand leak detected: {bad}")

if not os.path.exists(temp_clone):
    subprocess.run(["git", "clone", "https://github.com/chalaw710218/shokunin-taitung.git", temp_clone], check=True)
else:
    subprocess.run(["git", "pull", "origin", "main"], cwd=temp_clone, check=True)

shutil.copy2(src_html, os.path.join(temp_clone, "index.html"))
subprocess.run(["git", "add", "index.html"], cwd=temp_clone, check=True)
c = subprocess.run(["git", "commit", "-m", "seo: inject high-growth Taitung dining keywords and unify eel rice wording"], cwd=temp_clone, capture_output=True, text=True)
print("Commit:", c.stdout.strip() or c.stderr.strip())
p = subprocess.run(["git", "push", "origin", "main"], cwd=temp_clone, capture_output=True, text=True)
print("Push returncode:", p.returncode, p.stderr.strip())

# 等待幾秒後檢查線上 200 與標題
time.sleep(8)
r = requests.get("https://chalaw710218.github.io/shokunin-taitung/", timeout=10)
print("Live HTTP:", r.status_code, "Bytes:", len(r.content), "Has_Unagi_Word:", "蒲燒鰻魚飯" in r.text)
