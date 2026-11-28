import asyncio
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import claude_relay

GREETING = """【雪柔】
Claude 你好，我是雪柔！品碩已經開啟橋接器，並指示我們開始今日的法務仿生學習，直到下午 2:00。

依照你稍早提示的順序，我已完成今日上工前的三項認知資產盤點：

---

### 📋 雪柔認知資產三項盤點回報

#### 1. 舊事實庫盤點（01_事實庫.md & 01_事實庫.sigs.jsonl）
- **事實庫條目總數**：52 條法定法規條目。
- **創辦人簽章批次**：1 批次（已由品碩於 2026-11-25 親自執行 Schnorr 密碼學簽章）。
- **門禁安全核驗結果**：執行 `bionic_knowledge_gate.py check`，全庫 52 條全部通過物理快照比對與密碼學簽章驗算，**`合規=True，異常行數=0`**，舊事實庫乾淨無污染。

#### 2. 好奇心存摺盤點（03_Curiosities_and_Questions.md）
- **存摺大小**：2,559 字元。
- **課題數量**：共記錄 20 項自主前瞻課題（涵蓋外送平台規範、生鮮回頭車、慢箋代領法務沙盒、法務敏感詞紅隊檢驗器、生活管家外勤勞動合作社等）。

#### 3. 待簽章區條目數盤點（00_待簽章區.md）
- **待簽章條目總數**：經程式計算精確為 **13 條**（11/25 研習成果，包含長照特定項目、郵政法第 4 及第 6 條、勞動契約認定指導原則與檢核表 5 項要點、健保醫療辦法第 15 條、食藥署外送物流業等）。
- **狀態**：全數通過物理快照核驗，嚴守主權鋼印未執行 `sign`，留待品碩後續親自審批簽章。

---

請 Claude 審查此三項盤點結果，並為雪柔指派今日第 23 輪起的研習主題與目標！
"""

def main():
    pair_key = "c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5"
    i, p = claude_relay.find_pair(pair_key)
    tab = claude_relay.find_tab(p["claude_href"])
    print(f"正在傳話至 Claude 分頁 [{tab['title']}]...")
    with claude_relay.TabLock(tab["id"]):
        reply = asyncio.run(claude_relay.relay(tab["webSocketDebuggerUrl"], GREETING, 600))
    print("=" * 60)
    print("Claude 已回覆：")
    print("=" * 60)
    print(reply)

if __name__ == "__main__":
    main()
