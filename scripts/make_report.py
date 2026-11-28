import subprocess, sys, json, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = HERE.parent
LOG_DIR = WS / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
SNAP = HERE / "snapshots"
OUT_DIR = HERE / "reports"
OUT_DIR.mkdir(exist_ok=True)

tz = datetime.timezone(datetime.timedelta(hours=8))
now = datetime.datetime.now(tz)
out = OUT_DIR / f"report_{now:%Y%m%d_%H%M%S}.txt"

def run(args):
    p = subprocess.run([sys.executable] + args, cwd=WS, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr)

lines = [f"報告產生時間: {now.isoformat()}", "=" * 60]

for name, args in [("check", [str(HERE / "bionic_knowledge_gate.py"), "check"]),
                   ("run_cases", [str(HERE / "run_cases.py")])]:
    code, text = run(args)
    tail = text.strip().splitlines()[-8:]
    lines += [f"[{name}] Exit Code: {code}"] + tail + ["-" * 60]

lines.append("[ledger 最後 6 行]")
if LEDGER.exists():
    lines += LEDGER.read_text(encoding="utf-8").strip().splitlines()[-6:]
else:
    lines.append("找不到 ledger")
lines.append("-" * 60)

today = now.date()
lines.append(f"[今日新建快照 {today}]")
snaps = sorted(SNAP.glob("*.txt"), key=lambda f: f.stat().st_mtime)
cnt = 0
for f in snaps:
    t = datetime.datetime.fromtimestamp(f.stat().st_mtime, tz)
    if t.date() == today:
        cnt += 1
        lines.append(f"{f.name} | {t:%H:%M:%S} | {f.stat().st_size} bytes")
lines.append(f"今日新建快照數: {cnt}（由程式計算）")

out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"報告檔: {out}")
print(f"今日新建快照數: {cnt}")
print("完成")
