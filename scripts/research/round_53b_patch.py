"""第 53 輪補件：嘗試自快照 11815b352185.txt 逐字切出《臺東市公所一般(事業)廢棄物代清運代處理收費標準》
第 3 條、第 4 條，呼叫 bionic_knowledge_gate.py add（若門禁無法驗證 PDF 則如實回報未入庫，不硬塞）。
"""
import pathlib
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
SNAP = ROOT / "scripts" / "snapshots" / "11815b352185.txt"
PDF_URL = "https://www.taitungcity.gov.tw/archive/article/9/MTExMTIxNl-muIXmvZTpmopf6Ie65p2x5biC5YWs5omA5LiA6IisKOS6i_alrSnlu6Lmo4Tnianku6PmuIXpgYvku6PomZXnkIbmlLbosrvmqJnmupYuMzczMTcyODEw.pdf"


def main() -> int:
    txt = SNAP.read_text(encoding="utf-8")
    clean = re.sub(r"\s+", " ", txt)
    m3 = re.search(r"申請人（單位）完成申請登記後[^。]+。[^。]+。", clean)
    m4 = re.search(r"廢棄物代清運代處理依下列標準收費：[\s\S]+?新台幣200\s*元整。", clean)
    if not (m3 and m4):
        print("ERROR: 無法從快照切出第3條或第4條")
        return 1

    targets = [
        (
            "臺東市公所一般(事業)廢棄物代清運代處理收費標準 第3條 申請登記後由清潔隊派專車至該處清運並收費開立收據",
            "臺東市公所一般(事業)廢棄物代清運代處理收費標準 第3條",
            m3.group(0).strip(),
        ),
        (
            "臺東市公所一般(事業)廢棄物代清運代處理收費標準 第4條 一般廢棄物每公噸4800元小傢俱100元大傢俱200元",
            "臺東市公所一般(事業)廢棄物代清運代處理收費標準 第4條",
            m4.group(0).strip(),
        ),
    ]
    for title, src, q in targets:
        print(f"=== 嘗試 add: {src} ({len(q)} 字) ===")
        print(f"摘句: {q}")
        r = subprocess.run(
            [sys.executable, str(GATE), "add", "--title", title, "--source", src, "--url", PDF_URL, "--quote", q],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        print("RC:", r.returncode)
        print((r.stdout + "\n" + r.stderr).strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
