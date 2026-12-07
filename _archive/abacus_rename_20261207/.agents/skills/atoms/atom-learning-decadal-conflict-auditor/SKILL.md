---
name: atom-learning-decadal-conflict-auditor
description: >-
  十輪衝突審計里程碑與三大解耦調和原子 (Decadal Conflict Audit Checkpoint & Decoupling Arbitrator Atom)。專職負責創辦人親定「每滿 10 輪強制停機大審計 (Cycle % 10 == 0)」、跨辦公室假說與法典衝突檢索、以及啟用時空解耦、生命週期解耦與安全等級遮罩三大調和法器。只由 bionic-learning-system 呼叫，不單獨使用。
metadata:
  group: 仿生學習
  parent: bionic-learning-system
  owner: 林納斯
  status: draft
  version: "1.0"
---

# ⚖️ atom-learning-decadal-conflict-auditor (十輪衝突審計里程碑與三大解耦調和原子)

> **所屬梯隊**：第六梯隊（仿生自進化與天王特化演化群 · Cohort 6）  
> **母技能來源**：`bionic-learning-system`（第四章｜【品碩親定】十輪衝突審計里程碑機制）  
> **核心職責**：專門執行「10 輪整數關卡強制停機檢核（`Cycle % 10 == 0 Checkpoint`）、橫向新舊知識矛盾審計、以及三大調和法器（時空解耦、生命週期解耦、安全權限遮罩）裁決與日誌銘刻」。

---

## 核心設計哲學：創辦人品碩親定組織鐵律

1. **每十輪強制停機大審計**：
   * 任何天王或次級智能體在自進化過程中，每滿 10 輪必須強制暫停前進。
   * 橫向比對新學知識與早期系統法典是否存在矛盾？
   * 檢查各辦公室存摺是否存在互相衝突的假說？
   * 未經調和審計，嚴禁盲目開啟下一個 10 輪征程！
2. **三大調和法器**：
   * **時空解耦（Time-Space Decoupling）**：如防禦砍單（算盤）與進攻議價（主動推論），以「72小時出擊窗口」在時間維度解耦。
   * **生命週期解耦（Lifecycle Decoupling）**：如代碼累積（Voyager）與垃圾清理（溶酶體），以「活體 ➔ 冷庫 ➔ 化石」三態在生命維度解耦。
   * **安全權限遮罩（Clearance Masking）**：如特務機密（影）與全域協同，以「內部公開 vs 特務密鑰」在空間維度解耦。

---

## 執行腳本與參數

專屬腳本位於 `scripts/decadal_conflict_auditor.py`。

### 命令行介面 (CLI)

```bash
python scripts/decadal_conflict_auditor.py --current-cycle 170 --skill-name "bionic-self-evolution"
python scripts/decadal_conflict_auditor.py --current-cycle 165 --force-audit
```

### 核心參數
- `--current-cycle`：當前自進化演進輪次。
- `--skill-name`：審計標的技能名稱。
- `--force-audit`：強制啟動審計（即使輪次非 10 之倍數）。
- `--dry-run`：預演模式，輸出審計分析與三大調和草案。
