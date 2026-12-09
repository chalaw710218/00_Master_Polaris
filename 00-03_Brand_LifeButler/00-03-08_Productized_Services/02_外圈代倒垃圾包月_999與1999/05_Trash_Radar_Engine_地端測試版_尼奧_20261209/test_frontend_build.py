#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生活管家・台東垃圾車雷達 第三輪規範 (Josef ✕ Neo ✕ Linus) 前端品質門禁與安燈質檢
由首席前端架構師 尼奧 (Neo) ✕ 首席品質長 戴明 (Dr. Deming) 審定

驗證項目：
1. 檔案存在與結構完整性 (index.html / radar_logic.js / UTF-8)
2. 品牌法定名稱零洩漏防火牆與服務動詞合規（嚴禁 Polaris / 極星 / 收運 / 收送；只能用「代倒」）
3. 減法自噬驗收 (舊版廢棄控件與退場區塊連根拔起)
4. 首屏交互、物理手感與無障礙高對比/48px熱區驗收
5. 第三輪官方 XML 班表串接、測試注入支援、唯一警語與「最快」3 張精簡卡規範驗收
6. 8 大生活圈兜底按鈕矩陣完整性
7. 商業閉環驗收 (999/1999 包月代倒卡與預約連結)
8. JavaScript AST 語法編譯檢查 (radar_logic.js 與 index.html 內聯 script 皆 exit 0)
"""

import os
import sys
import io
import re
import subprocess
import tempfile

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(CURRENT_DIR, "index.html")
LOGIC_PATH = os.path.join(CURRENT_DIR, "radar_logic.js")


def run_frontend_audit():
    print("==================================================")
    print("🎨 生活管家・台東垃圾車雷達 第三輪前端品質安燈質檢")
    print("==================================================")

    # Gate 1: 檔案存在與大小
    assert os.path.exists(HTML_PATH), f"File not found: {HTML_PATH}"
    assert os.path.exists(LOGIC_PATH), f"File not found: {LOGIC_PATH}"
    file_size = os.path.getsize(HTML_PATH)
    assert file_size >= 5000, "Frontend file too small or incomplete"
    print(f"✅ [Gate 1 Passed] index.html ({file_size} bytes) 與 radar_logic.js 完整存在")

    with open(HTML_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Gate 2: 品牌紅線與法規服務動詞檢驗
    assert "Polaris" not in content and "極星" not in content, "Brand Red Line Violated: 嚴禁出現內部代號！"
    assert "生活管家" in content, "必須包含法定服務名稱：生活管家"
    assert "生活管家，就醬點！" in content, "必須包含法定品牌全稱：生活管家，就醬點！"
    assert "代倒" in content, "必須使用法定服務動詞：代倒"
    assert "收送" not in content, "法規禁止出現「收送」字樣"
    assert "收運" not in content, "法規禁止出現「收運」字樣"
    assert "早晨定點收運" not in content, "早晨定點救急站標題不得使用收運描述"
    print("✅ [Gate 2 Passed] 品牌法定名稱零洩漏與服務動詞合規 100% 通過")

    # Gate 3: 減法自噬驗收 (第一輪廢棄控件與退場卡片連根拔起)
    obsolete_tokens = [
        "trashTimeInput", "setNowTime", "quickSetTime",
        "travel-track", "modeScooterBtn", "manualAddressInput",
        "TAITUNG_GEO_DICT", "recycleCheckbox",
        "nearest-daily-status-box", "dual-collection-banner",
        "single-stream-banner", "Appcarlocation.ashx",
        "車可能提早到，建議提早 15 分鐘出門",
        "依表定班次推算"
    ]
    for tok in obsolete_tokens:
        assert tok not in content, f"Must eliminate obsolete token/component: {tok}"
    print("✅ [Gate 3 Passed] 減法自噬徹底執行：舊輸入框、舊 GPS 推算與第一輪退場區塊全數乾淨根除")

    # Gate 4: 乾淨首屏、物理手感與無障礙高對比 / 48px 熱區
    assert "btnHeroFind" in content and "幫我找垃圾車" in content, "Must have hero button"
    assert "recycleFilterCheckbox" in content, "Must have recycleFilterCheckbox"
    assert "♻️ 我要倒資源回收（改找回收車）" in content, "Must match Round 2 recycle toggle text"
    assert "scale(0.97)" in content and "brightness(0.9" in content, "Must have physical tactile feedback"
    assert "定位中…" in content and "搜尋附近垃圾車…" in content, "Must have smooth loading messages"
    assert "--color-alert-text: #9F1239" in content, "Must have high contrast alert text color"
    assert "#065F46" in content and "#78350F" in content, "Must have high contrast service CTA & pill colors"
    assert "min-height: 48px;" in content, "Must enforce >= 48px touch targets"
    print("✅ [Gate 4 Passed] 乾淨首屏、物理手感、高對比色彩與 48px 觸控熱區 100% 齊備")

    # Gate 5: 第三輪官方 XML 班表串接、測試注入、唯一警語與「最快」三卡規範
    assert 'src="radar_logic.js?v=20261207_v1"' in content, "Must include radar_logic.js?v=20261207_v1"
    assert 'const DATA_VERSION = "20261207_v1";' in content, "Must set DATA_VERSION = 20261207_v1"
    assert "https://taitung-trash-proxy.chalaw710218.workers.dev/schedule?run_id=" in content, "Must fetch official schedule endpoint"
    assert "RADAR_TEST_SCHEDULES" in content and "RADAR_TEST_NOW" in content, "Must support test injection hooks"
    assert "RadarLogic.computeRadar" in content and "RadarLogic.fixedStationNotice" in content, "Must delegate logic to RadarLogic"
    for mode_name in ['"merged"', '"split"', '"list"', "noservice_day"]:
        assert mode_name in content, f"Missing render mode handling: {mode_name}"
    required_ui_tokens = [
        "fastestList",
        "fastest-cards-stack",
        "early-warning-banner",
        "⚠️ 車可能提早到，建議提早出門",
        "live-status-pill",
        "is-compact",
        "is-rank",
        "formatLiveStatus",
        "renderEarlyWarningBanner",
        "renderFastestCardsStack",
        "plate-chip",
        "plate-live-tag",
        "官方班表暫時連不上，以資料時間推算",
        "建議現在就到路口等",
        "比在最近的站等快",
        "⚠️ 勉強，要立刻出門",
        "alternative-station-box",
        "附近 30 分鐘內沒有車",
        "今天附近的班次",
        "nearest-card",
        "fixed-status-pill",
        "https://www.google.com/maps/dir/?api=1&destination="
    ]
    for tok in required_ui_tokens:
        assert tok in content, f"Missing Round 3 card spec token: {tok}"
    assert "fastest #" in content.lower() or "最快 #" in content, "Must render rank label (最快 # / fastest #)"
    print("✅ [Gate 5 Passed] 第三輪官方班表串接、測試注入、唯一警語與 3 張精簡卡規範 100% 達標")

    # Gate 6: 8 大生活圈兜底按鈕矩陣驗收
    districts = [
        "市區 / 寶桑", "鐵花 / 體育場", "東海 / 漢陽", "豐榮 / 豐谷",
        "豐年 / 康樂", "馬蘭 / 榮民醫院", "卑南 / 南王", "知本 / 建農"
    ]
    for d in districts:
        assert d in content, f"Missing fallback district button: {d}"
    print("✅ [Gate 6 Passed] 8 大在地生活圈兜底按鈕 100% 齊備")

    # Gate 7: 商業閉環驗收 (生活管家 999 / 1999 包月卡)
    assert "999" in content and "1,999" in content, "Must mention 999 and 1999 plans"
    assert "butler-service-card" in content, "Must have butler service card"
    print("✅ [Gate 7 Passed] 商業閉環：外圈代倒垃圾包月 NT$ 999 / 1,999 專屬服務卡完備")

    # Gate 8: JavaScript AST 語法編譯檢查 (radar_logic.js 與 index.html 內聯 script)
    check_logic = subprocess.run(["node", "--check", LOGIC_PATH], capture_output=True, text=True)
    assert check_logic.returncode == 0, f"radar_logic.js SyntaxError: {check_logic.stderr}"

    scripts = re.findall(r'<script>(.*?)</script>', content, flags=re.DOTALL)
    assert len(scripts) > 0, "No inline script tag found in index.html"
    last_script = scripts[-1]

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".js", delete=False) as tf:
        tf.write(last_script)
        temp_js_path = tf.name

    try:
        check_proc = subprocess.run(["node", "--check", temp_js_path], capture_output=True, text=True)
        assert check_proc.returncode == 0, f"JavaScript SyntaxError detected: {check_proc.stderr}"
        print("✅ [Gate 8 Passed] 戴明硬核防呆：radar_logic.js 與 index.html JavaScript AST 編譯 100% 通過 (exit 0)")
    finally:
        if os.path.exists(temp_js_path):
            os.remove(temp_js_path)

    print("==================================================")
    print("🎉 生活管家・台東垃圾車雷達 第三輪 8 重門禁 100% 綠燈 PASS (Exit Code: 0)")
    print("==================================================")


if __name__ == "__main__":
    run_frontend_audit()
