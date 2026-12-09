#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""從 data/recycling_routes.json 產生精簡版站點索引 data/recycling_stops_index.json（僅含 name、lat、lon，去重複）。"""

import gzip
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_PATH = BASE_DIR / "data" / "recycling_routes.json"
OUT_PATH = BASE_DIR / "data" / "recycling_stops_index.json"


def build_index() -> None:
    routes = json.loads(SRC_PATH.read_text(encoding="utf-8"))
    seen: set[tuple[str, float, float]] = set()
    index: list[dict] = []

    for route in routes:
        for stop in route.get("stops", []):
            name = str(stop.get("name") or "").strip()
            lat = stop.get("lat")
            lon = stop.get("lon")
            if not name or lat is None or lon is None:
                continue
            key = (name, float(lat), float(lon))
            if key in seen:
                continue
            seen.add(key)
            index.append({"name": name, "lat": lat, "lon": lon})

    payload = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    OUT_PATH.write_text(payload, encoding="utf-8")
    raw = OUT_PATH.read_bytes()
    gz = len(gzip.compress(raw, 6))
    print(f"count={len(index)} raw={len(raw)} B ({len(raw)/1024:.2f} KB) gz={gz} B ({gz/1024:.2f} KB)")


if __name__ == "__main__":
    build_index()
