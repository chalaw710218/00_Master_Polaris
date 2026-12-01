import time
import requests

urls = [
    "https://chalaw710218.github.io/lifebutler-gbp/",
    "https://chalaw710218.github.io/lifebutler-gbp/privacy.html",
    "https://chalaw710218.github.io/lifebutler-gbp/terms.html"
]

max_attempts = 8
for attempt in range(1, max_attempts + 1):
    results = {}
    all_ok = True
    for u in urls:
        try:
            r = requests.get(u, timeout=10)
            results[u] = r.status_code
            if r.status_code != 200:
                all_ok = False
        except Exception as e:
            results[u] = str(e)
            all_ok = False
    print(f"Attempt {attempt}: {results}")
    if all_ok:
        print("ALL 3 URLS RETURNED HTTP 200!")
        break
    if attempt < max_attempts:
        time.sleep(6)
else:
    raise RuntimeError("Timed out waiting for GitHub Pages to return 200.")
