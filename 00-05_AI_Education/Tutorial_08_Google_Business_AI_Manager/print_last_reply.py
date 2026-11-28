import json

with open("Tutorial_08_Google_Business_AI_Manager/clients/01_Taitung_Shokunin_Diner/data/autopilot_replies.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()
    if lines:
        last = json.loads(lines[-1].strip())
        print(json.dumps(last, ensure_ascii=False, indent=2))
