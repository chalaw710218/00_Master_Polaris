---
name: atom-forensic-judicial-audit
description: >-
  渡鴉·司法院公開裁判書與執行紀錄審計原子 (v1.1)。只使用司法院公開裁判書系統與強制執行公告，案號、裁判日期與來源網址三項必填，排除同名混淆後分級呈報。只由 polaris-forensic-investigator 呼叫，不單獨使用。
metadata:
  group: 黑色調查
  parent: polaris-forensic-investigator
  owner: 渡鴉
  status: active
  version: "1.1"
---

## 轉正證據
- 轉正日期：2026-11-30
- 任務編號：T-20261130-5b3c5e
- 審查紀錄：00-00_Gamification_Engine/Office_of_the_CQO_Deming/04_Audit_Certificates/Audit_Record_20261130_172817_DOSSIER_20261130_大同股份有限公司.md
- 結果：戴明 R1 退件（同一性不足）→ R2 修正後通過
- 核准人：品碩

# 🦅 司法院公開裁判書與執行紀錄審計原子 (v1.1)

> **遵守 bionic-learning-raven 第六章十條**

## 一、 核心定位與法定公開範圍

本原子只檢索**司法院公開資料**（司法院裁判書查詢系統及法院公開強制執行公告），用於核查商業往來對象或公職標的之公開民刑事與票據債務紀錄：

1. **重點公開案由**：本票裁定（司票字）、支付命令（司促字）、給付票款、民事重訴、詐欺、強制執行、選訴。
2. **必填三項欄位**：每筆列入卷宗的司法紀錄，**案號、裁判日期、來源網址**三項缺一不可，並須註明查詢日期與證據等級（司法院原始裁判書為 A 級）。
3. **同一性確認與同名排除**：須與統一編號、登記地址、所屬公司或地區等資料至少 2 項吻合，始可歸屬於標的；僅姓名相同者一律標示「疑似同名」，不得納入標的紀錄。
4. **缺口揭露**：若司法院公開系統查無相關裁判，直接記載「缺口：司法院公開系統查無相符裁判紀錄」，不得推論隱匿案件。

## 二、 實作與工具說明

- 查詢透過瀏覽器檢索司法院公開系統完成；可用 `00-13_Cyber_Forensics_and_Investigation/scripts/polaris_forensic_cli.py --case-no "<案號>"` 驗證案號格式與民國轉西元年份。
- 本資料夾內原有 `scripts/judicial_audit_legacy.py` 為舊版 `--dry-run` 演練腳本，**不會連線查詢司法院資料庫**，不得引用其演練輸出作為真實司法證據。
