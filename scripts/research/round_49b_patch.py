"""第 49 輪補件：自既有快照 4a4eeb1eb2dc.txt 切出《全民健康保險醫療辦法》第 3 條第 3 項入待簽章區。"""
import datetime
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
SNAP = ROOT / "scripts" / "snapshots" / "4a4eeb1eb2dc.txt"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"
URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0060009"


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    text = SNAP.read_text(encoding="utf-8")
    m = re.search(r"第\s*3\s*條([\s\S]*?)(?=第\s*4\s*條)", text)
    if not m:
        print("ERROR: 找不到第 3 條", file=sys.stderr)
        return 1
    block = m.group(1)
    q_m = re.search(r"保險對象至第一項以外之保險醫事服務機構接受醫療服務[^。]+。", block)
    if not q_m:
        print("ERROR: 找不到第 3 條第 3 項摘句", file=sys.stderr)
        return 1
    quote = q_m.group(0).strip()
    print(f"[全民健康保險醫療辦法 第3條第3項] 程式自快照切出原文（{len(quote)} 字）：")
    print(f"  「{quote}」")

    cmd = [
        sys.executable,
        str(GATE),
        "add",
        "--title",
        "全民健康保險醫療辦法 第3條第3項 至醫院診所以外之保險醫事服務機構應繳驗健保卡身分證件及處方",
        "--source",
        "全民健康保險醫療辦法 第3條第3項",
        "--url",
        URL,
        "--quote",
        quote,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr.strip(), file=sys.stderr)
        return res.returncode

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 49,
        "sub_action": "supplement",
        "topic": "補齊第 49 輪：自快照 4a4eeb1eb2dc.txt 切出全民健康保險醫療辦法第 3 條第 3 項入待簽章區",
        "started": started,
        "ended": ended,
        "status": "completed",
        "add_ok": 1,
        "add_rejected": 0,
        "nhi_law_url": URL,
        "nhi_snapshot_file": "4a4eeb1eb2dc.txt",
        "note": "依靠的審查指示，自快照 4a4eeb1eb2dc.txt 切出全民健康保險醫療辦法第 3 條第 3 項（至特約醫院、診所以外之保險醫事服務機構應繳驗第一項文件並繳交門診處方）寫入待簽章區，並同步更新看法 002 與審查報告。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("ledger 已追加第 49 輪 supplement 紀錄。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
