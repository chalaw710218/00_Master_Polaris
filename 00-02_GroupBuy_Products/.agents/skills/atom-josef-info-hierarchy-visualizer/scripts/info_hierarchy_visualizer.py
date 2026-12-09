#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
info_hierarchy_visualizer.py - 約瑟夫資訊階層與網格檢核引擎（實證對齊版）
僅實作 #4, #16, #18, #19, #21, #33, #41, #42, #44, #48, #49, #50。
"""

import argparse
import json
import math
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def _parse_num(val, name: str, as_int: bool = False):
    """嚴格解析數值欄位，拒絕 bool 與非數字字串。"""
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise TypeError(f"欄位 {name} 須為數字，不可為 {type(val).__name__}。")
    num = float(val)
    if not math.isfinite(num):
        raise ValueError(f"欄位 {name} 須為有限數值。")
    if as_int:
        if isinstance(val, float) and not val.is_integer():
            raise TypeError(f"欄位 {name} 須為整數。")
        return int(val)
    return num


def compute_visual_hierarchy(data: dict) -> dict:
    """依事實庫出處檢核；僅 #33、#44 為強制擋，#21、#48 為建議警示，空輸入回傳不通過。"""
    if not isinstance(data, dict):
        return {
            "is_passed": False,
            "violations": ["輸入 JSON 頂層必須為物件（object）。"],
            "advisories": [],
            "checked_refs": [],
            "verdict": "檢核未通過：輸入格式錯誤。",
        }

    violations = []
    advisories = []
    checked_refs = []

    try:
        grid_fields = _parse_num(data["grid_fields"], "grid_fields", as_int=True) if data.get("grid_fields") is not None else None
        whitespace_pct = _parse_num(data["whitespace_pct"], "whitespace_pct") if data.get("whitespace_pct") is not None else None
        if whitespace_pct is not None and not (0 <= whitespace_pct <= 100):
            raise ValueError(f"欄位 whitespace_pct（{whitespace_pct:g}%）須介於 0 到 100 之間。")
        bleed_mm = _parse_num(data["bleed_mm"], "bleed_mm") if data.get("bleed_mm") is not None else None
        safe_margin_mm = _parse_num(data["safe_margin_mm"], "safe_margin_mm") if data.get("safe_margin_mm") is not None else None
        qr_qz = _parse_num(data["qr_quiet_zone_modules"], "qr_quiet_zone_modules") if data.get("qr_quiet_zone_modules") is not None else None
        distance_m = _parse_num(data["target_distance_meters"], "target_distance_meters") if data.get("target_distance_meters") is not None else None
    except (TypeError, ValueError) as e:
        return {
            "is_passed": False,
            "violations": [f"型別檢核錯誤：{str(e)}"],
            "advisories": [],
            "checked_refs": [],
            "verdict": f"輸入欄位型別錯誤：{str(e)}",
        }

    # 1. 網格字段（#21 原典「涵蓋」8 到 32 個格網字段 → 屬參考範圍，改列 advisory 不擋）
    if grid_fields is not None:
        checked_refs.append("#21")
        if not (8 <= grid_fields <= 32):  # #21
            advisories.append(
                f"格網字段數 {grid_fields} 超出原典所涵蓋之 8 到 32 個格網字段範圍（依據 #21，參考提醒非強制）。"
            )

    # 2. 海報留白（#48「建議約 30%」→ 屬設計建議，改列 advisory 不擋）
    if whitespace_pct is not None:
        checked_refs.append("#48")
        if whitespace_pct < 30:  # #48 leaving about 30% of the design empty
            advisories.append(
                f"留白比例 {whitespace_pct:g}% 低於惠特曼海報指引建議之約 30% 版面空白（依據 #48，建議項目）。"
            )

    # 3. 印刷出血與向內安全位置（#33「須做／需預留」可擋）
    if bleed_mm is not None:
        checked_refs.append("#33")
        if bleed_mm < 2.0:  # #33
            violations.append(f"出血 {bleed_mm:g}mm 低於須做之 2~3mm 出血規範（依據 #33）。")

    if safe_margin_mm is not None:
        if "#33" not in checked_refs:
            checked_refs.append("#33")
        if safe_margin_mm < 2.0:  # #33
            violations.append(f"安全距 {safe_margin_mm:g}mm 低於須預留之 2-3mm 安全位置規範（依據 #33）。")

    # 4. QR Code 四邊靜區（#44「規定」可擋）
    if qr_qz is not None:
        checked_refs.append("#44")
        if qr_qz < 4:  # #44
            violations.append(f"QR Code 靜區 {qr_qz:g} 模組少於規定之 4 個模組寬度（依據 #44）。")

    # 5. 視距提醒（#41, #42 屬實務參考提醒）
    if distance_m is not None:
        checked_refs.extend(["#41", "#42"])
        advisories.append(
            f"目標視距 {distance_m:g} 公尺：參考同行評審指引「10 英呎（3 公尺）觀看海報約 10 秒法則」（#42）；"
            "#41 ADA 標準以英文大寫 I 訂 1830 mm 起算線性字高，不可直接套用中文海報。"
        )

    if not checked_refs:
        return {
            "is_passed": False,
            "violations": ["未提供可檢核欄位"],
            "advisories": [],
            "checked_refs": [],
            "verdict": "資訊階層檢核未通過：未提供可檢核欄位。",
        }

    is_passed = len(violations) == 0
    refs_str = ", ".join(checked_refs)
    return {
        "is_passed": is_passed,
        "violations": violations,
        "advisories": advisories,
        "checked_refs": checked_refs,
        "visual_architecture_summary": {
            "headline": data.get("headline"),
            "subhead": data.get("subhead"),
            "cta": data.get("cta"),
            "grid_fields": grid_fields,
            "whitespace_pct": whitespace_pct,
            "available_scale_options": "可依專案選用 4:5 大三度（#49）或預設倍率 1.200 小三度、1.250 大三度、1.333 完全四度（#50）。",
        },
        "verdict": (
            f"資訊階層與版面規格檢核通過（實際檢核：{refs_str}）。"
            if is_passed
            else f"資訊階層檢核未通過，共 {len(violations)} 項違規（實際檢核：{refs_str}）。"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="約瑟夫資訊階層與網格檢核引擎")
    parser.add_argument("--layout", type=str, required=True, help="受檢文案與版面規格 (JSON 字串)")
    args = parser.parse_args()

    try:
        data = json.loads(args.layout)
    except Exception as e:
        print(json.dumps({"is_passed": False, "violations": [f"JSON 解析失敗: {str(e)}"]}, ensure_ascii=False))
        sys.exit(1)

    res = compute_visual_hierarchy(data)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["is_passed"] else 1)


if __name__ == "__main__":
    main()
