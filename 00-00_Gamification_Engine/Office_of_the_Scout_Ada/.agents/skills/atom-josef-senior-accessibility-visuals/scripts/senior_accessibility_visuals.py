#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
senior_accessibility_visuals.py - 約瑟夫高齡閱讀無障礙與印前實證檢核引擎（實證對齊版）
僅實作 01_事實庫.md 有明確出處之檢核（#33, #34, #35, #44, #45, #46, #47, #52）。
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


def _parse_bool(val, name: str) -> bool:
    """嚴格解析布林欄位，拒絕字串如 \"false\"。"""
    if not isinstance(val, bool):
        raise TypeError(f"欄位 {name} 須為布林值（true/false），不可為 {type(val).__name__}。")
    return val


def audit_senior_accessibility(data: dict) -> dict:
    """依事實庫實證條目進行檢核；未提供任何可檢核欄位時回傳不通過。"""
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
        contrast = _parse_num(data["contrast_ratio"], "contrast_ratio") if data.get("contrast_ratio") is not None else None
        is_large_text = _parse_bool(data["is_large_text"], "is_large_text") if "is_large_text" in data and data["is_large_text"] is not None else False
        qr_qz = _parse_num(data["qr_quiet_zone_modules"], "qr_quiet_zone_modules") if data.get("qr_quiet_zone_modules") is not None else None
        qr_dots = _parse_num(data["qr_dots_per_module"], "qr_dots_per_module", as_int=True) if data.get("qr_dots_per_module") is not None else None
        bleed_mm = _parse_num(data["bleed_mm"], "bleed_mm") if data.get("bleed_mm") is not None else None
        safe_margin_mm = _parse_num(data["safe_margin_mm"], "safe_margin_mm") if data.get("safe_margin_mm") is not None else None
        has_k100 = "small_text_k100_only" in data and data["small_text_k100_only"] is not None
        k100_val = _parse_bool(data["small_text_k100_only"], "small_text_k100_only") if has_k100 else None
        tac = _parse_num(data["total_ink_coverage_pct"], "total_ink_coverage_pct") if data.get("total_ink_coverage_pct") is not None else None
    except (TypeError, ValueError) as e:
        return {
            "is_passed": False,
            "violations": [f"型別檢核錯誤：{str(e)}"],
            "advisories": [],
            "checked_refs": [],
            "verdict": f"輸入欄位型別錯誤：{str(e)}",
        }

    # 1. 對比度（#34 規定「至少須達」為硬擋；#35 增強對比建議僅提醒）
    if contrast is not None:
        checked_refs.append("#34")
        min_req = 3.0 if is_large_text else 4.5  # #34
        enh_req = 4.5 if is_large_text else 7    # #35
        if contrast < min_req:
            violations.append(
                f"色彩對比度 {contrast:.2f}:1 低於借用 WCAG 網頁最小標準 {min_req}:1（依據 #34）。"
            )
        elif contrast < enh_req:
            checked_refs.append("#35")
            advisories.append(
                f"對比度 {contrast:.2f}:1 已達最小基準 {min_req}:1（#34），可朝借用 WCAG 增強基準 {enh_req}:1 改善（依據 #35，建議項目）。"
            )

    # 2. QR Code 靜區（#44「規定」可擋）與每模組點數（#45「建議」改為 advisory）
    if qr_qz is not None:
        checked_refs.append("#44")
        if qr_qz < 4:  # #44 明確規定四周須保留 4 個模組寬度靜區
            violations.append(
                f"QR Code 靜區僅 {qr_qz:g} 模組，少於規定之 4 個模組寬度（依據 #44）。"
            )

    if qr_dots is not None:
        checked_refs.append("#45")
        if qr_dots < 4:  # #45 原廠「建議」每模組由 4 個或更多列印點構成
            advisories.append(
                f"QR Code 每模組 {qr_dots} 點少於發明商建議之 4 個或更多列印點（依據 #45，建議項目）。"
            )

    # 3. 印刷出血與向內安全位置（#33「須做／需預留」可擋）
    if bleed_mm is not None:
        checked_refs.append("#33")
        if bleed_mm < 2.0:  # #33
            violations.append(
                f"出血寬度 {bleed_mm:g}mm 不足，須做 2~3mm 出血（依據 #33）。"
            )

    if safe_margin_mm is not None:
        if "#33" not in checked_refs:
            checked_refs.append("#33")
        if safe_margin_mm < 2.0:  # #33
            violations.append(
                f"向內安全距離僅 {safe_margin_mm:g}mm，須預留 2-3mm 安全位置（依據 #33）。"
            )

    # 4. 小字單色黑（#52「建議」改為 advisory）與四色總墨量上限（#33/#52「嚴禁超過 250%」可擋）
    if has_k100:
        checked_refs.append("#52")
        if k100_val is False:  # #52 建議小字與細線設為單色黑 K100
            advisories.append(
                "建議將小字與細線設為單色黑（C0 M0 Y0 K100），以免套色不準產生重影或毛邊（依據 #52，建議項目）。"
            )

    if tac is not None:
        for ref in ("#33", "#52"):
            if ref not in checked_refs:
                checked_refs.append(ref)
        if tac > 250:  # #33, #52 嚴禁超過 250%
            violations.append(
                f"四色總墨量 {tac:g}% 超過 250% 上限（依據 #33, #52）。"
            )

    # 空輸入檢查：未提供任何可檢核欄位不可判通過
    if not checked_refs:
        return {
            "is_passed": False,
            "violations": ["未提供可檢核欄位"],
            "advisories": advisories,
            "checked_refs": [],
            "verdict": "檢核未通過：未提供可檢核欄位。",
        }

    is_passed = len(violations) == 0
    refs_str = ", ".join(checked_refs)
    verdict = (
        f"通過實證檢核（實際檢核：{refs_str}）。"
        if is_passed
        else f"檢核未通過，共 {len(violations)} 項違規（實際檢核：{refs_str}）。"
    )

    return {
        "is_passed": is_passed,
        "violations": violations,
        "advisories": advisories,
        "checked_refs": checked_refs,
        "checked_inputs": {
            "contrast_ratio": contrast,
            "is_large_text": is_large_text if "is_large_text" in data else None,
            "qr_quiet_zone_modules": qr_qz,
            "qr_dots_per_module": qr_dots,
            "bleed_mm": bleed_mm,
            "safe_margin_mm": safe_margin_mm,
            "small_text_k100_only": k100_val,
            "total_ink_coverage_pct": tac,
        },
        "verdict": verdict,
    }


def main():
    parser = argparse.ArgumentParser(description="約瑟夫高齡無障礙與印前實證檢核引擎")
    parser.add_argument("--audit-visual", type=str, required=True, help="受檢視覺與印前參數 (JSON 字串)")
    args = parser.parse_args()

    try:
        data = json.loads(args.audit_visual)
    except Exception as e:
        print(json.dumps({"is_passed": False, "violations": [f"JSON 解析失敗: {str(e)}"]}, ensure_ascii=False))
        sys.exit(1)

    res = audit_senior_accessibility(data)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["is_passed"] else 1)


if __name__ == "__main__":
    main()
