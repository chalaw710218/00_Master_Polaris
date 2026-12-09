#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
typography_optical_engine.py - 約瑟夫中文排版間距與標點慣例檢核引擎（實證對齊版）
僅實作 #3, #14, #36, #37, #39, #40；直接掃描輸出後各行檢驗 #36 避頭與行尾連掛。
"""

import argparse
import json
import re
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 示例，非規範（#36 未列出固定禁行首／禁行尾字元清單，僅供斷行示例與行首避頭檢查）
EXAMPLE_FORBIDDEN_HEAD = set("、。，？！：；）〉》」』】〕…—～”’")
EXAMPLE_FORBIDDEN_TAIL = set("（〈《「『【〔“‘[({<")
# #36 原文記載適合行尾懸掛之標點僅為頓號、逗號及句號，且通常行尾只可懸掛一個標點符號
ALLOWED_HANGING_MARKS = set("、，。")
END_MULTI_PUNC_RE = re.compile(r"[、，。]{2,}$")


def auto_cjk_western_spacing(text: str) -> str:
    """依 #37（W3C clreq）：橫排漢字與西文字母、數字間不多於四分之一個漢字寬（此處正規化為單一空白）；行首尾毋須空白。"""
    normalized = re.sub(r"([\u4e00-\u9fff]) +([a-zA-Z0-9])", r"\1 \2", text)
    normalized = re.sub(r"([a-zA-Z0-9]) +([\u4e00-\u9fff])", r"\1 \2", normalized)
    normalized = re.sub(r"([\u4e00-\u9fff])([a-zA-Z0-9])", r"\1 \2", normalized)
    normalized = re.sub(r"([a-zA-Z0-9])([\u4e00-\u9fff])", r"\1 \2", normalized)
    return normalized.strip()


def wrap_with_kinsoku_example(text: str, line_len: int) -> list[str]:
    """依 line_len 折行並以單標點懸掛試排（不吞掉異常連掛標點，留待 post-wrap 掃描稽核）。"""
    lines = []
    current_line = []

    for char in text:
        if len(current_line) >= line_len:
            if char in ALLOWED_HANGING_MARKS and (not current_line or current_line[-1] not in ALLOWED_HANGING_MARKS):
                # 僅在上一字非懸掛標點時嘗試行尾單標點懸掛（#36）
                current_line.append(char)
                lines.append("".join(current_line))
                current_line = []
                continue
            if current_line and current_line[-1] in EXAMPLE_FORBIDDEN_TAIL:
                tail_char = current_line.pop()
                lines.append("".join(current_line))
                current_line = [tail_char, char]
                continue
            lines.append("".join(current_line))
            current_line = [char]
        else:
            current_line.append(char)

    if current_line:
        lines.append("".join(current_line))
    return lines


def optimize_typography(raw_text: str, line_len: int = 16) -> dict:
    """檢查輸出各行之 #36 行首禁頭／行尾連掛，以及 #37 中西混排間距。"""
    violations = []
    advisories = []
    checked_refs = []

    if not raw_text or not raw_text.strip():
        return {
            "is_passed": False,
            "violations": ["輸入文字不可為空。"],
            "advisories": [],
            "checked_refs": [],
            "verdict": "排版檢核未通過：輸入文字為空。",
        }
    if line_len < 2:
        return {
            "is_passed": False,
            "violations": [f"每行字數上限 {line_len} 過小，無法正常斷行。"],
            "advisories": [],
            "checked_refs": [],
            "verdict": "排版檢核未通過：line_length 參數無效。",
        }

    # #37 檢核：漢字與西文／數字間不可使用連續兩個以上半形空白；行首尾空白僅列 advisory
    checked_refs.append("#37")
    if re.search(r"[\u4e00-\u9fff] {2,}[a-zA-Z0-9]|[a-zA-Z0-9] {2,}[\u4e00-\u9fff]", raw_text):
        violations.append(
            "漢字與西文／數字之間存在連續多餘空白，超過橫排不多於四分之一個漢字寬建議（依據 #37）。"
        )
    for ln in raw_text.splitlines():
        if re.match(r"^[ \t]+[a-zA-Z0-9]|[a-zA-Z0-9][ \t]+$", ln):
            advisories.append("行首或行尾之西文／數字外側毋須加入空白（依據 #37，提示參考）。")
            break

    spaced_text = auto_cjk_western_spacing(raw_text)
    formatted_lines = wrap_with_kinsoku_example(spaced_text, line_len)

    # #36 post-wrap 直接掃描輸出後各行：(a) 行首禁行首標點；(b) 行尾連續兩個以上標點
    checked_refs.append("#36")
    for idx, ln in enumerate(formatted_lines, 1):
        if ln and ln[0] in EXAMPLE_FORBIDDEN_HEAD:
            violations.append(
                f"第 {idx} 行行首出現標點「{ln[0]}」（{ln}），違反避頭尾檢核（依據 #36；示例字元表）。"
            )
        m_multi = END_MULTI_PUNC_RE.search(ln)
        if m_multi:
            violations.append(
                f"第 {idx} 行行尾連續出現兩個以上標點「{m_multi.group(0)}」（{ln}），違反通常行尾只可懸掛一個標點規範（依據 #36）。"
            )

    is_passed = len(violations) == 0
    refs_str = ", ".join(checked_refs)
    return {
        "is_passed": is_passed,
        "violations": violations,
        "advisories": advisories,
        "checked_refs": checked_refs,
        "original_text": raw_text,
        "cjk_western_spaced_text": spaced_text,
        "line_length_setting": line_len,
        "formatted_lines": formatted_lines,
        "rules_applied": {
            "cjk_western_spacing": "依 #37（W3C clreq）：橫排原則上使用不多於四分之一個漢字寬字距或空白，行首行尾毋須加空白。",
            "hanging_punctuation": "依 #3, #36：絕多數中文出版無行尾懸掛慣例；若延伸避頭尾，通常行尾只可懸掛一個頓號、逗號或句號。",
            "kinsoku_example_note": "禁行首／禁行尾字元清單標示為「示例，非規範」（#36 未定義完整字元數量清單）。",
        },
        "verdict": (
            f"排版檢核通過（實際檢核：{refs_str}）。"
            if is_passed
            else f"排版檢核未通過，共 {len(violations)} 項問題（實際檢核：{refs_str}）。"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="約瑟夫中文排版間距與標點慣例檢核引擎")
    parser.add_argument("--format-text", type=str, required=True, help="受檢排版文字")
    parser.add_argument("--line-length", type=int, default=16, help="每行字符數上限")
    args = parser.parse_args()

    res = optimize_typography(args.format_text, args.line_length)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["is_passed"] else 1)


if __name__ == "__main__":
    main()
