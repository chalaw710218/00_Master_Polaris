#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
data_diagram_artisan.py - 約瑟夫商業數據與流程圖卡視覺化引擎（實證對齊版）
僅實作 #4, #16, #18, #33, #34, #52（250% 總墨量嚴禁超標為硬擋；K100 建議列 advisory）。
"""

import argparse
import json
import math
import os
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

COLOR_DEEP_BLUE = "#0F2537"
COLOR_GOLD = "#D4AF37"
COLOR_SUNRISE_RED = "#E24A3B"
COLOR_RICE_WHITE = "#F9F8F5"
COLOR_CARBON_BLACK = "#1E1E1E"


def _parse_num(val, name: str):
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise TypeError(f"欄位 {name} 須為數字。")
    num = float(val)
    if not math.isfinite(num):
        raise ValueError(f"欄位 {name} 須為有限數值。")
    return num


def _parse_bool(val, name: str) -> bool:
    if not isinstance(val, bool):
        raise TypeError(f"欄位 {name} 須為布林值（true/false）。")
    return val


def generate_flow_svg(title: str, steps: list) -> str:
    """生成服務流程向量 SVG 圖卡（示例尺寸 800x450，頁尾字採深色維護可讀對比 #34）。"""
    width = 800
    height = 450
    step_count = len(steps)
    step_width = (width - 100) / max(1, step_count)

    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        f'  <rect width="{width}" height="{height}" fill="{COLOR_RICE_WHITE}" rx="16"/>',
        f'  <text x="50" y="60" font-family="system-ui, sans-serif" font-size="28" font-weight="bold" fill="{COLOR_DEEP_BLUE}">{title}</text>',
        f'  <line x1="50" y1="80" x2="750" y2="80" stroke="{COLOR_GOLD}" stroke-width="3"/>',
    ]

    for i, step in enumerate(steps):
        center_x = 50 + (i * step_width) + (step_width / 2)
        center_y = 220
        if i < step_count - 1:
            next_x = 50 + ((i + 1) * step_width) + (step_width / 2)
            svg_lines.append(
                f'  <line x1="{center_x}" y1="{center_y}" x2="{next_x}" y2="{center_y}" stroke="{COLOR_DEEP_BLUE}" stroke-width="4" stroke-dasharray="6,6"/>'
            )
        svg_lines.append(
            f'  <circle cx="{center_x}" cy="{center_y}" r="32" fill="{COLOR_DEEP_BLUE}" stroke="{COLOR_GOLD}" stroke-width="4"/>'
        )
        svg_lines.append(
            f'  <text x="{center_x}" y="{center_y + 8}" font-family="system-ui, sans-serif" font-size="20" font-weight="bold" fill="{COLOR_RICE_WHITE}" text-anchor="middle">{i+1}</text>'
        )
        svg_lines.append(
            f'  <text x="{center_x}" y="{center_y + 70}" font-family="system-ui, sans-serif" font-size="16" font-weight="600" fill="{COLOR_CARBON_BLACK}" text-anchor="middle">{step}</text>'
        )

    svg_lines.append(
        f'  <text x="50" y="410" font-family="system-ui, sans-serif" font-size="13" fill="{COLOR_CARBON_BLACK}">生活管家，就醬點！· 生活管家服務體系</text>'
    )
    svg_lines.append("</svg>")
    return "\n".join(svg_lines)


def build_diagram(data: dict) -> dict:
    """只保留 steps 空檢與總墨量 > 250%（#33, #52）為硬擋；K100 建議（#52）列 advisory。"""
    if not isinstance(data, dict):
        return {"is_passed": False, "violations": ["輸入 JSON 頂層須為物件。"], "advisories": [], "checked_refs": []}

    title = data.get("title", "服務流程圖卡")
    steps = data.get("steps", [])
    output_path = data.get("output_svg")
    violations = []
    advisories = []
    checked_refs = []

    if not isinstance(steps, list) or not steps:
        violations.append("步驟清單 steps 不可為空。")

    try:
        has_k100 = "small_text_k100_only" in data and data["small_text_k100_only"] is not None
        k100_val = _parse_bool(data["small_text_k100_only"], "small_text_k100_only") if has_k100 else None
        tac = _parse_num(data["total_ink_coverage_pct"], "total_ink_coverage_pct") if data.get("total_ink_coverage_pct") is not None else None
    except (TypeError, ValueError) as e:
        return {"is_passed": False, "violations": [f"型別檢核錯誤：{str(e)}"], "advisories": [], "checked_refs": []}

    if has_k100:
        checked_refs.append("#52")
        if k100_val is False:  # #52 建議小字與細線設為單色黑 K100
            advisories.append("建議將印刷小字設為單色黑（C0 M0 Y0 K100），避免套色不準重影（依據 #52，建議項目）。")

    if tac is not None:
        for ref in ("#33", "#52"):
            if ref not in checked_refs:
                checked_refs.append(ref)
        if tac > 250:  # #33, #52 嚴禁超過 250%
            violations.append(f"四色總墨量 {tac:g}% 超過 250% 上限（依據 #33, #52）。")

    is_passed = len(violations) == 0
    if not is_passed:
        refs_note = f"實際檢核：{', '.join(checked_refs)}" if checked_refs else "尚未進入圖卡產出"
        return {
            "is_passed": False,
            "violations": violations,
            "advisories": advisories,
            "checked_refs": checked_refs,
            "title": title,
            "verdict": f"圖卡產生已阻斷：共 {len(violations)} 項違規（{refs_note}）。",
        }

    for ref in ("#4", "#16", "#18", "#34"):
        if ref not in checked_refs:
            checked_refs.append(ref)
    refs_str = ", ".join(checked_refs)

    svg_code = generate_flow_svg(title, steps)
    saved = False
    if output_path:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(svg_code)
            saved = True
        except Exception:
            saved = False

    return {
        "is_passed": True,
        "violations": [],
        "advisories": advisories,
        "checked_refs": checked_refs,
        "title": title,
        "step_count": len(steps),
        "steps": steps,
        "color_palette_applied": {
            "primary": COLOR_DEEP_BLUE,
            "accent_gold": COLOR_GOLD,
            "background": COLOR_RICE_WHITE,
            "text": COLOR_CARBON_BLACK,
        },
        "svg_file_saved": output_path if saved else "MEMORY_BUFFER",
        "svg_bytes_length": len(svg_code),
        "verdict": f"流程圖卡生成與檢核通過（實際檢核：{refs_str}）。",
    }


def main():
    parser = argparse.ArgumentParser(description="約瑟夫商業流程與圖卡視覺化引擎")
    parser.add_argument("--flow-diagram", type=str, required=True, help="流程資料與印前檢核欄位 (JSON 字串)")
    args = parser.parse_args()

    try:
        data = json.loads(args.flow_diagram)
    except Exception as e:
        print(json.dumps({"is_passed": False, "violations": [f"JSON 解析失敗: {str(e)}"]}, ensure_ascii=False))
        sys.exit(1)

    res = build_diagram(data)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["is_passed"] else 1)


if __name__ == "__main__":
    main()
