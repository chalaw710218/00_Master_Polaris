---
name: atom-raven-investigative-mind-evolver
description: >-
  渡鴉·調查心智存摺與每十輪審計原子 (v1.1)。維護公開紀錄調查存摺（vault_raven_public_links.jsonl），每滿十輪執行衝突審計並以 raven_real_learning.py 檢核來源分級結構。只由 bionic-learning-raven 呼叫，不單獨使用。
metadata:
  group: 渡鴉
  parent: bionic-learning-raven
  owner: 渡鴉
  status: draft
  version: "1.1"
---

# 🦅 渡鴉·調查心智存摺與每十輪審計原子 (v1.1)

> **遵守 bionic-learning-raven 第六章十條**

## 一、 調查存摺架構與每十輪審計

1. **公開紀錄調查存摺（`vaults/` 目錄）**：
   - **`vault_raven_public_links.jsonl`**：紀錄經核實之公開紀錄關聯（商工共同董監事、裁判書共同當事人、採購得標夥伴），每筆須含來源網址、查詢日期與證據等級。
   - **`vault_raven_query_methods.jsonl`**：紀錄司法院、商工登記、電子採購網與監察院公開查閱之有效檢索方法與除錯紀錄。
   - **`vault_raven_equity_records.jsonl`**：紀錄公開商工股權變更與監察院公開申報帳冊之查核摘要。
2. **十輪強制衝突審計 (Decadal Conflict Checkpoint)**：
   - 每滿 10 輪實戰調查，停機核對存摺紀錄是否與最新公開文件衝突，剔除過期或查無佐證之 C 級假設，並整理審計摘要呈報創辦人品碩。

## 二、 執行工具與真實資料入口 (v1.1)

* **真實資料來源分級檢核腳本**：`scripts/raven_real_learning.py`
  ```powershell
  python scripts/raven_real_learning.py --findings <論斷.jsonl>
  ```
  - 說明：檢核證據來源結構分級（A 多網域含官方、B 多網域無官方、C 單一來源、D 無來源），只評來源結構、不判真偽，不蒐集任何個人資料；僅 A 級可呈報為已查證事實。
* **存摺紀錄與十輪審計腳本**：`scripts/investigative_mind_evolver.py`（示範用公開紀錄指令範例）：
  ```powershell
  python scripts/investigative_mind_evolver.py --record-case --category "public_links" --summary "經濟部商工登記顯示甲乙兩公司共有同兩名董事，已附查詢日期與公示網址。"
  python scripts/investigative_mind_evolver.py --decadal-audit --round 10
  ```
  - 註：舊版示範腳本中之預設數字與評語僅為示範文字，非實測結果，請勿引用。
