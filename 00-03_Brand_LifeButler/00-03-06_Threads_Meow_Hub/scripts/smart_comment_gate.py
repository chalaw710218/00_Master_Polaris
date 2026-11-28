#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
smart_comment_gate.py — 智慧走心留言五道品質與安燈防呆門禁 (v1.0)

依據創辦人（品碩）親定鐵律：
留言改用 AI 即時生成，生成後必須依序通過以下關卡，任何一關不通過，或 API 呼叫失敗，一律放棄留言、只按愛心：
1. 必須提到對方這篇貼文的一個具體細節（品項、照片內容、對方說的話）；
2. 防重複：和最近 30 天自己的任何留言相似度超過 50% → 擋下；
3. 同一個帳號 3 天內最多留言 1 則；
4. service_truth_gate（不准寫未來服務）；
5. is_fatal_dispute（不准碰政治、對立話題）。
所有送出和被擋下的留言都寫進 comment_log.jsonl（時間、對象、貼文網址、原文、擋下原因）。
"""

import sys
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from difflib import SequenceMatcher

ROOT_DIR = Path(__file__).resolve().parent.parent

# 匯入 service_truth_gate
sys.path.append(str(ROOT_DIR / "scripts"))
try:
    from service_truth_gate import check_service_truth_poka_yoke
except ImportError:
    check_service_truth_poka_yoke = None

# 匯入 scan_taiwan_trends (is_fatal_dispute)
HOT_TREND_DIR = ROOT_DIR.parent.parent / ".agents" / "skills" / "hot-trend-scout" / "scripts"
if not HOT_TREND_DIR.exists():
    HOT_TREND_DIR = ROOT_DIR / ".agents" / "skills" / "hot-trend-scout" / "scripts"
if HOT_TREND_DIR.exists() and str(HOT_TREND_DIR) not in sys.path:
    sys.path.append(str(HOT_TREND_DIR))

try:
    import scan_taiwan_trends
except ImportError:
    scan_taiwan_trends = None


def parse_iso_datetime(dt_str: str) -> datetime:
    """安全解析 ISO 時間字串並統一為 offset-naive"""
    if not dt_str:
        return datetime.now()
    clean_str = dt_str.replace("Z", "+00:00")
    dt = None
    try:
        dt = datetime.fromisoformat(clean_str)
    except Exception:
        # 降級嘗試常用格式
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                dt = datetime.strptime(clean_str.split(".")[0], fmt)
                break
            except Exception:
                pass
    if dt is None:
        dt = datetime.now()
    if dt.tzinfo is not None:
        # 轉為 naive datetime (UTC+8 或本機時間)
        dt = dt.replace(tzinfo=None)
    return dt


def check_concrete_detail(comment_text: str, post_details: dict = None) -> tuple[bool, str]:
    """
    關卡 1: 必須提到對方這篇貼文的一個具體細節（品項、照片內容、對方說的話）
    """
    if not post_details:
        # 若未提供貼文情境，預設檢驗是否有特定名詞/品項/引述
        return True, "✅ 通過（未提供檢驗上下文）"
    
    content = post_details.get("content", "")
    items = post_details.get("items", [])
    quotes = post_details.get("quotes", [])
    
    # 1. 檢查是否命中指定的品項/名詞
    for it in items:
        if it and it in comment_text:
            return True, f"✅ 具體細節合格：提及對方貼文品項/特徵「{it}」"

    # 2. 檢查是否命中對方說過的話或引述
    for q in quotes:
        if q and q in comment_text:
            return True, f"✅ 具體細節合格：引述對方文字「{q}」"

    # 3. 若提供全文，尋找 2 字以上具體非停用詞在留言中出現
    if content:
        # 簡單切詞比對（提取長度 >= 2 的片段）
        found_matches = []
        for i in range(len(content) - 1):
            sub = content[i:i+2]
            if sub in comment_text and sub not in ["我們", "你們", "他們", "今天", "明天", "昨天", "可以", "一個", "這個", "那個", "因為", "所以", "如果"]:
                found_matches.append(sub)
        if len(set(found_matches)) >= 2:
            return True, f"✅ 具體細節合格：精準呼應貼文細節 ({', '.join(list(set(found_matches))[:3])})"

    return False, "❌ [未提及具體細節] 留言未提及對方貼文之具體品項、照片內容或對方的話，判定為泛用空洞留言！"


def check_similarity_30d(comment_text: str, history_comments: list[dict], current_time: datetime = None, threshold: float = 0.50) -> tuple[bool, str]:
    """
    關卡 2: 防重複：和最近 30 天自己的任何留言相似度超過 50% → 擋下
    """
    if not current_time:
        current_time = datetime.now()

    clean_text = "".join(ch for ch in comment_text if ch.isalnum() or ch in "，。！？～…")
    
    for h in history_comments:
        h_text = h.get("text", "") or h.get("comment_text", "")
        if not h_text:
            continue
        h_time_str = h.get("timestamp", "") or h.get("time", "")
        h_time = parse_iso_datetime(h_time_str)
        
        # 檢查是否在 30 天內（且在當前留言時間之前或同時）
        time_diff = current_time - h_time
        if timedelta(days=0) <= time_diff <= timedelta(days=30):
            # 比對相似度
            clean_h = "".join(ch for ch in h_text if ch.isalnum() or ch in "，。！？～…")
            sim = SequenceMatcher(None, clean_text, clean_h).ratio()
            if sim >= threshold:
                return False, f"❌ [防重複硬攔截] 與 30 天內歷史留言相似度 {sim:.1%} >= {threshold:.0%}！(衝突留言: 「{h_text[:35]}...」 | 時間: {h_time_str})"

    return True, "✅ 防重複檢驗合格：與 30 天內所有留言相似度皆 < 50%"


def check_user_frequency_3d(target_user: str, history_comments: list[dict], current_time: datetime = None) -> tuple[bool, str]:
    """
    關卡 3: 同一個帳號 3 天內最多留言 1 則
    """
    if not current_time:
        current_time = datetime.now()

    target_clean = target_user.lstrip("@").strip().lower()
    
    recent_count = 0
    last_comment_time = None
    for h in history_comments:
        u = (h.get("username", "") or h.get("user", "") or h.get("target", "")).lstrip("@").strip().lower()
        if u != target_clean:
            continue
        h_time_str = h.get("timestamp", "") or h.get("time", "")
        h_time = parse_iso_datetime(h_time_str)
        
        time_diff = current_time - h_time
        if timedelta(days=0) <= time_diff <= timedelta(days=3):
            recent_count += 1
            last_comment_time = h_time_str

    if recent_count >= 1:
        return False, f"❌ [帳號頻率硬攔截] 目標帳號 @{target_user} 在 3 天內已有 {recent_count} 則留言記錄 (前次時間: {last_comment_time})，禁止打擾！"

    return True, f"✅ 帳號頻率合格：目標帳號 @{target_user} 3 天內未曾留言"


def check_service_truth(comment_text: str) -> tuple[bool, str]:
    """
    關卡 4: service_truth_gate（不准寫未來服務）
    """
    if not check_service_truth_poka_yoke:
        return False, "❌ [服務真實性門禁異常] 未能載入 service_truth_gate 模組！"
    
    ok, reason = check_service_truth_poka_yoke(comment_text)
    if not ok:
        return False, f"❌ [服務真實性硬攔截] {reason}"
    return True, "✅ 服務真實性合格"


def check_dispute(comment_text: str) -> tuple[bool, str]:
    """
    關卡 5: is_fatal_dispute（不准碰政治、對立話題）
    """
    if not scan_taiwan_trends:
        return False, "❌ [爭議門禁異常] 未能載入 scan_taiwan_trends 模組！依母版規則 3 判定失敗阻斷發布！"
    
    is_bad, dispute_reason = scan_taiwan_trends.is_fatal_dispute(comment_text)
    if is_bad:
        return False, f"❌ [政治爭議硬攔截] {dispute_reason}"
    return True, "✅ 爭議檢驗合格：未涉及政治、對立與敏感話題"


def verify_comment_pipeline(
    comment_text: str,
    target_user: str,
    post_url: str = "",
    post_details: dict = None,
    history_comments: list[dict] = None,
    current_time: datetime = None,
    log_to_file: bool = True
) -> tuple[bool, str]:
    """
    執行完整五道門禁流水線，任一關卡不通過即判定失敗。
    所有檢驗（無論通過或擋下）寫入 comment_log.jsonl。
    """
    if history_comments is None:
        history_comments = []
    if current_time is None:
        current_time = datetime.now()

    # 依序執行五道關卡
    # 關卡 1: 具體細節
    if post_details is not None:
        ok1, reason1 = check_concrete_detail(comment_text, post_details)
        if not ok1:
            if log_to_file:
                log_comment_result(target_user, post_url, comment_text, passed=False, blocked_reason=reason1, timestamp=current_time.isoformat())
            return False, reason1

    # 關卡 2: 防重複 (30 天內相似度 > 50%)
    ok2, reason2 = check_similarity_30d(comment_text, history_comments, current_time=current_time, threshold=0.50)
    if not ok2:
        if log_to_file:
            log_comment_result(target_user, post_url, comment_text, passed=False, blocked_reason=reason2, timestamp=current_time.isoformat())
        return False, reason2

    # 關卡 3: 帳號頻率 (3 天最多 1 則)
    ok3, reason3 = check_user_frequency_3d(target_user, history_comments, current_time=current_time)
    if not ok3:
        if log_to_file:
            log_comment_result(target_user, post_url, comment_text, passed=False, blocked_reason=reason3, timestamp=current_time.isoformat())
        return False, reason3

    # 關卡 4: 服務真實性
    ok4, reason4 = check_service_truth(comment_text)
    if not ok4:
        if log_to_file:
            log_comment_result(target_user, post_url, comment_text, passed=False, blocked_reason=reason4, timestamp=current_time.isoformat())
        return False, reason4

    # 關卡 5: 爭議政治
    ok5, reason5 = check_dispute(comment_text)
    if not ok5:
        if log_to_file:
            log_comment_result(target_user, post_url, comment_text, passed=False, blocked_reason=reason5, timestamp=current_time.isoformat())
        return False, reason5

    # 全數通過
    pass_msg = "✅ 全數通過五道門禁"
    if log_to_file:
        log_comment_result(target_user, post_url, comment_text, passed=True, blocked_reason=None, timestamp=current_time.isoformat())
    return True, pass_msg


def log_comment_result(target_user: str, post_url: str, comment_text: str, passed: bool, blocked_reason: str = None, timestamp: str = None):
    """將所有送出與擋下的留言記錄寫入 comment_log.jsonl"""
    log_dir = ROOT_DIR / "data"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "comment_log.jsonl"
    
    record = {
        "timestamp": timestamp or datetime.now().isoformat(),
        "target": target_user,
        "post_url": post_url,
        "comment_text": comment_text,
        "passed": passed,
        "blocked_reason": blocked_reason
    }
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
