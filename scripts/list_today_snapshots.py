# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path
from datetime import datetime

snapshots_dir = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts\snapshots")

print(f"=== snapshots 資料夾 2026-11-27 建立之檔案清單 ===")
print(f"資料夾路徑: {snapshots_dir}")

found = []
for p in snapshots_dir.glob("*.txt"):
    mtime = datetime.fromtimestamp(p.stat().st_mtime)
    ctime = datetime.fromtimestamp(p.stat().st_ctime)
    # 檢查是否為 2026-11-27
    if ctime.strftime("%Y-%m-%d") == "2026-11-27" or mtime.strftime("%Y-%m-%d") == "2026-11-27":
        found.append((p.name, ctime.strftime("%Y-%m-%d %H:%M:%S"), mtime.strftime("%Y-%m-%d %H:%M:%S"), p.stat().st_size))

found.sort(key=lambda x: x[1])

print(f"今日建立/修改檔案數: {len(found)}")
for name, ct, mt, sz in found:
    print(f"檔名: {name} | 建立時間: {ct} | 修改時間: {mt} | 大小: {sz} bytes")
