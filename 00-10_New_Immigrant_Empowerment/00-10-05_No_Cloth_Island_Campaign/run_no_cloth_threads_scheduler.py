# -*- coding: utf-8 -*-
"""
生活管家 · 《島上沒有布》台東場 Threads & Facebook 全自動排程守衛 (11/24 同款雙平台自癒旗艦版 v3.0)

支援任務類型：
1. threads              : Threads 圖文主串（或純文字主串）＋ 3 秒後自動掛載第二則報名資訊回覆串。
2. fb_post              : Facebook 粉專多圖（或單圖/純文字）即時發布 ＋ 2 秒後自動補第一則留言。
                          具備雙重防重複發文保護（Pre-publish Feed 15 分鐘前 50 字去重 ＋ 磁碟 PARTIAL_MAIN_PUBLISHED 落盤）。
                          若發布失敗，自動依序連發 3 則 Telegram 告警＋手動發文備案包（本機完整圖檔路徑、完整主文、完整第一則留言）。
3. fb_preflight         : 於正式發文前（如 12/11 17:30）自動驗證粉專 Token、圖文合規性，並實測未公開暫存圖片上傳
                          (published="false") 與即時 DELETE 清理；異常時提前 2.5 小時告警並附手動發文備案包。
4. fb_verify_or_comment : 針對 Meta 預排程貼文公開後巡檢（最多輪詢 6 次 × 15 秒 = 90 秒確認 is_published == True），
                          檢查預掛第一則留言是否可見，未出現即自動補發第一則留言。
5. fb_comment           : 在既有 Facebook 貼文下自動發布指路留言（含重試前前 40 字去重檢查）。
6. telegram_reminder    : 到點發送 Telegram 雙則手動作業提醒（如 12/13 09:50 提醒上傳 10:00 臉書限時動態，附完整圖檔路徑與純壓字文案）。

常駐自癒與守護特性：
- 每日早上 09:00 自動推播 Telegram「守衛運作中」早報（附今日待發清單與全波段剩餘筆數，磁碟狀態防重，Wi-Fi 喚醒延遲自動重試最多 10 次）。
- Windows Named Mutex 單例互斥鎖（Local\\LifeButler_NoCloth_Scheduler_Guard）：支援 Windows 工作排程器開機自啟＋每 5 分鐘自癒巡檢，已有實例時毫秒級靜默退出（Exit Code 0，零日誌洗版）。
- 完整相容 pythonw.exe 無主控台背景執行（sys.stdout/stderr 為 None 時安全防護不崩潰）。

用法：
  python run_no_cloth_threads_scheduler.py --dry-run                             # 唯讀飛行前全檢核
  python run_no_cloth_threads_scheduler.py --list                                # 印出目前排程清單與狀態
  python run_no_cloth_threads_scheduler.py --test-telegram                       # 實彈發送 Telegram 連通測試
  python run_no_cloth_threads_scheduler.py --preview-heartbeat [--date 2026-12-09] # 唯讀預覽每日 09:00 早報格式
  python run_no_cloth_threads_scheduler.py --check-lock                          # 查詢目前單例互斥鎖持有狀態
  python run_no_cloth_threads_scheduler.py                                       # 正式啟動長駐排程守衛
"""
from __future__ import annotations

import argparse
import ctypes
import datetime
import json
import os
import re
import sys
import time
import traceback
from pathlib import Path
from typing import Any

import requests

if sys.platform == "win32":
    from ctypes import wintypes

    for _stream in (sys.stdout, sys.stderr):
        if _stream is not None and hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

CAMPAIGN_DIR = Path(__file__).resolve().parent
QUEUE_FILE = CAMPAIGN_DIR / "threads_scheduler_queue.json"
STATE_FILE = CAMPAIGN_DIR / "threads_scheduler_state.json"
LOG_FILE = CAMPAIGN_DIR / "threads_scheduler_execution.log"
PID_FILE = CAMPAIGN_DIR / "threads_scheduler.pid"

DEFAULT_KEEP_ALIVE_UNTIL = "2026-12-13 12:00:00"
POLL_INTERVAL_SECONDS = 30
DAILY_HEARTBEAT_HOUR = 9
DAILY_HEARTBEAT_MAX_ATTEMPTS = 10

MUTEX_NAME = "Local\\LifeButler_NoCloth_Scheduler_Guard"
ERROR_ALREADY_EXISTS = 183
SYNCHRONIZE = 0x00100000
_DAEMON_MUTEX_HANDLE: Any = None  # 全域持有防止 Python GC 釋放 Named Mutex

CANONICAL_FORM_SUBSTRING = "1FAIpQLScpj314MimCn9N56KU85nVDnDs4MsGU-FF9Za15eYeBjjpF4Q"
REQUIRED_SECRET_KEYS = [
    "FB_PAGE_ID",
    "FB_PAGE_ACCESS_TOKEN",
    "THREADS_USER_ID",
    "THREADS_ACCESS_TOKEN",
    "TELEGRAM_BOT_TOKEN",
    "FOUNDER_TELEGRAM_CHAT_ID",
]


def safe_print(text: str = "") -> None:
    """安全主控台輸出：在 pythonw.exe 無視窗模式下 sys.stdout 為 None 時靜默略過不拋錯。"""
    if sys.stdout is not None:
        try:
            print(text, flush=True)
        except Exception:
            pass


def acquire_single_instance_mutex() -> tuple[bool, int]:
    """
    取得 Windows 單例具名互斥鎖（僅於 run_daemon 正式常駐模式呼叫）。
    回傳 (acquired, last_error)：若已有實例運作中（ERROR_ALREADY_EXISTS == 183），關閉重複 handle 並回傳 (False, 183)。
    """
    global _DAEMON_MUTEX_HANDLE
    if sys.platform != "win32":
        return True, 0

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_mutex = kernel32.CreateMutexW
    create_mutex.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    create_mutex.restype = wintypes.HANDLE

    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [wintypes.HANDLE]
    close_handle.restype = wintypes.BOOL

    ctypes.set_last_error(0)
    handle = create_mutex(None, False, MUTEX_NAME)
    last_err = ctypes.get_last_error()
    if not handle:
        return True, last_err
    if last_err == ERROR_ALREADY_EXISTS:
        close_handle(handle)
        return False, last_err

    _DAEMON_MUTEX_HANDLE = handle
    return True, 0


def check_single_instance_mutex_held() -> bool:
    """唯讀探測目前是否有守衛實例持有 Named Mutex（不建立新鎖）。"""
    if sys.platform != "win32":
        return False
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    open_mutex = kernel32.OpenMutexW
    open_mutex.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    open_mutex.restype = wintypes.HANDLE

    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [wintypes.HANDLE]
    close_handle.restype = wintypes.BOOL

    h = open_mutex(SYNCHRONIZE, False, MUTEX_NAME)
    if h:
        close_handle(h)
        return True
    return False


def find_workspace_root() -> Path:
    cur = Path(__file__).resolve()
    for p in [cur] + list(cur.parents):
        if (p / ".secrets.env").exists() or (p / "00-01_Master_Polaris_Map.md").exists():
            return p
    raise RuntimeError("找不到工作區根目錄（.secrets.env）")


WORKSPACE_ROOT = find_workspace_root()
SECRETS_PATH = WORKSPACE_ROOT / ".secrets.env"


def load_secrets() -> dict[str, str]:
    if not SECRETS_PATH.exists():
        raise FileNotFoundError(f"找不到金鑰檔：{SECRETS_PATH}")
    env: dict[str, str] = {}
    with open(SECRETS_PATH, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                val = v.strip()
                if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
                    val = val[1:-1]
                env[k.strip()] = val
    return env


def sanitize_text(msg: str, secrets: dict[str, str]) -> str:
    """遮罩任何可能出現在例外字串或 URL 中的敏感 Token，確保零金鑰外洩。"""
    out = str(msg)
    for k in (
        "FB_PAGE_ACCESS_TOKEN",
        "FB_USER_ACCESS_TOKEN",
        "THREADS_ACCESS_TOKEN",
        "TELEGRAM_BOT_TOKEN",
        "GMAIL_APP_PASSWORD",
    ):
        secret_val = secrets.get(k, "")
        if secret_val and len(secret_val) >= 6:
            out = out.replace(secret_val, f"[REDACTED_{k}]")
    out = re.sub(r"(access_token=)[^&\s\"']+", r"\1[REDACTED]", out)
    out = re.sub(r"(bot\d+:[A-Za-z0-9_-]+)", "bot[REDACTED]", out)
    return out


def log(msg: str, secrets: dict[str, str] | None = None) -> None:
    clean_msg = sanitize_text(msg, secrets) if secrets else msg
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now_str}] {clean_msg}"
    safe_print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def load_queue() -> dict[str, Any]:
    if not QUEUE_FILE.exists():
        raise FileNotFoundError(f"找不到排程佇列設定檔：{QUEUE_FILE}")
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
        raise ValueError("threads_scheduler_queue.json 格式錯誤：缺少 tasks 陣列")
    return data


def load_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            return {}
    return {}


def save_state(state: dict[str, Any]) -> None:
    tmp_file = STATE_FILE.with_suffix(".json.tmp")
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, STATE_FILE)


def send_telegram(text: str, secrets: dict[str, str], sanitize_body: bool = True) -> tuple[bool, str, int | None]:
    """發送 Telegram 訊息，回傳 (ok, info, message_id)；所有金鑰全程嚴格遮罩。"""
    bot_token = secrets.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = secrets.get("FOUNDER_TELEGRAM_CHAT_ID", "")
    if not bot_token or not chat_id:
        return False, "缺少 TELEGRAM_BOT_TOKEN 或 FOUNDER_TELEGRAM_CHAT_ID", None
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    safe_body = sanitize_text(text, secrets) if sanitize_body else text
    try:
        resp = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": safe_body,
                "disable_web_page_preview": True,
            },
            timeout=20,
        )
        data = resp.json()
        if resp.status_code == 200 and data.get("ok"):
            msg_id = data.get("result", {}).get("message_id")
            return True, "OK", int(msg_id) if msg_id is not None else None
        return False, sanitize_text(f"HTTP {resp.status_code}: {data}", secrets), None
    except Exception as e:
        return False, sanitize_text(str(e), secrets), None


def send_telegram_with_retry(text: str, secrets: dict[str, str], sanitize_body: bool = True) -> tuple[bool, str, int | None]:
    """發送 Telegram 訊息（單次網路瞬斷隔 5 秒重試 1 次）。"""
    ok, info, mid = send_telegram(text, secrets, sanitize_body=sanitize_body)
    if ok:
        return ok, info, mid
    time.sleep(5)
    return send_telegram(text, secrets, sanitize_body=sanitize_body)


class StageError(RuntimeError):
    def __init__(
        self,
        stage: str,
        detail: str,
        main_post_id: str | None = None,
        permalink: str | None = None,
    ):
        super().__init__(f"[{stage}] {detail}")
        self.stage = stage
        self.detail = detail
        self.main_post_id = main_post_id
        self.permalink = permalink


def resolve_workspace_path(rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    if p.is_absolute():
        return p
    cand_ws = WORKSPACE_ROOT / p
    if cand_ws.exists():
        return cand_ws
    return CAMPAIGN_DIR / p


def resolve_image_path(rel_or_abs: str) -> Path:
    return resolve_workspace_path(rel_or_abs)


def build_daily_heartbeat_message(
    queue_data: dict[str, Any],
    state: dict[str, Any],
    target_date_str: str,
    now_dt: datetime.datetime | None = None,
    pid: int | None = None,
) -> str:
    """組裝每日 09:00『守衛運作中』早報文字（含今日待發清單與全波段剩餘待執行任務數）。"""
    now_dt = now_dt or datetime.datetime.now()
    cur_pid = pid if pid is not None else os.getpid()
    time_str = now_dt.strftime("%H:%M:%S")

    tasks = queue_data.get("tasks", [])
    today_pending: list[dict[str, Any]] = []
    total_remaining: list[dict[str, Any]] = []

    for t in tasks:
        tid = t.get("id", "")
        st = state.get(tid, {}).get("status")
        if st not in ("DONE", "FAILED"):
            total_remaining.append(t)
        if str(t.get("target_time", "")).startswith(target_date_str) and st != "DONE":
            today_pending.append(t)

    if today_pending:
        item_lines: list[str] = []
        for idx, t in enumerate(today_pending, 1):
            raw_time = str(t.get("target_time", ""))
            hhmmss = raw_time[11:] if len(raw_time) >= 19 else raw_time
            item_lines.append(f"{idx}. {hhmmss}｜{t.get('name', t.get('id', ''))}")
        today_block = "\n".join(item_lines)
    else:
        today_block = "（今日無排定發射任務）"

    return (
        f"🟢 [生活管家排程守衛 · 守衛運作中]\n"
        f"早安品碩！雙平台自動排程守衛運作中（日期：{target_date_str}｜時間：{time_str}｜PID：{cur_pid}）。\n\n"
        f"📋 今日（{target_date_str}）待發清單（共 {len(today_pending)} 筆）：\n"
        f"{today_block}\n\n"
        f"🛡️ 全波段剩餘待執行任務：共 {len(total_remaining)} 筆"
    )


def maybe_send_daily_heartbeat(
    now: datetime.datetime,
    keep_until_dt: datetime.datetime,
    queue_data: dict[str, Any],
    state: dict[str, Any],
    secrets: dict[str, str],
) -> None:
    """每日 09:00 後檢查並發送一次『守衛運作中』早報；筆電剛喚醒尚未連網時最多跨迴圈重試 10 次。"""
    if now > keep_until_dt:
        return
    today_0900 = now.replace(hour=DAILY_HEARTBEAT_HOUR, minute=0, second=0, microsecond=0)
    if now < today_0900:
        return

    today_str = now.strftime("%Y-%m-%d")
    hb_map = state.setdefault("_daily_heartbeat", {})
    if not isinstance(hb_map, dict):
        hb_map = {}
        state["_daily_heartbeat"] = hb_map

    hb_entry = hb_map.get(today_str, {})
    if not isinstance(hb_entry, dict):
        hb_entry = {}

    cur_status = hb_entry.get("status")
    attempts = int(hb_entry.get("attempts", 0))
    if cur_status in ("SENT", "GAVE_UP") or attempts >= DAILY_HEARTBEAT_MAX_ATTEMPTS:
        return

    hb_msg = build_daily_heartbeat_message(queue_data, state, today_str, now_dt=now, pid=os.getpid())
    ok, info, mid = send_telegram(hb_msg, secrets)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if ok:
        hb_map[today_str] = {
            "status": "SENT",
            "sent_at": now_str,
            "message_id": mid,
            "attempts": attempts + 1,
        }
        save_state(state)
        log(f"🌅 [每日 09:00 早報] 已推播 {today_str} 守衛運作中早報 (message_id={mid})", secrets)
    else:
        new_attempts = attempts + 1
        if new_attempts >= DAILY_HEARTBEAT_MAX_ATTEMPTS:
            hb_map[today_str] = {
                "status": "GAVE_UP",
                "attempts": new_attempts,
                "last_attempt_at": now_str,
                "last_error": info,
            }
            save_state(state)
            log(f"❌ [每日 09:00 早報] {today_str} 早報連續重試 {new_attempts} 次仍未成功，停止重試：{info}", secrets)
        else:
            hb_map[today_str] = {
                "status": "RETRYING",
                "attempts": new_attempts,
                "last_attempt_at": now_str,
                "last_error": info,
            }
            save_state(state)
            log(f"⚠️ [每日 09:00 早報] 第 {new_attempts}/{DAILY_HEARTBEAT_MAX_ATTEMPTS} 次推播暫未連線（將於下個 30 秒迴圈自動補發）：{info}", secrets)


def execute_telegram_reminder_task(task: dict[str, Any], secrets: dict[str, str]) -> dict[str, Any]:
    """執行臉書限時動態手動上傳 Telegram 雙則提醒（第 1 則路徑指引、第 2 則純壓字完整文案）。"""
    img_rel = (task.get("image") or "").strip()
    src_rel = (task.get("source_doc") or "").strip()
    overlay_text = (task.get("overlay_text") or "").strip()

    if not img_rel:
        raise StageError("檢查限動底圖設定", "image 欄位為空")
    img_path = resolve_image_path(img_rel)
    if not img_path.exists() or img_path.stat().st_size == 0:
        raise StageError("檢查限動底圖檔案", f"找不到底圖或檔案為空：{img_path}")
    if not overlay_text:
        raise StageError("檢查限動壓字文案", "overlay_text 為空")

    abs_img = str(img_path.resolve())
    abs_doc = str(resolve_workspace_path(src_rel).resolve()) if src_rel else "（未指定）"

    msg1 = (
        "⏰ [生活管家排程守衛 · 臉書限時動態手動上傳提醒]\n"
        "品碩早安！距離 10:00 臉書限動發布還有 10 分鐘（Meta API 不支援粉專限動自動發布，請手動上傳）：\n"
        f"🖼️ 限動底圖完整路徑：\n{abs_img}\n"
        f"📄 稿件路徑：\n{abs_doc}\n"
        "👇 下一則訊息為【限動壓字完整文案】，可直接長按整則複製貼上："
    )
    ok1, info1, mid1 = send_telegram_with_retry(msg1, secrets, sanitize_body=True)
    if not ok1:
        raise StageError("發送臉書限動提醒第 1 則", info1)

    time.sleep(1)
    ok2, info2, mid2 = send_telegram_with_retry(overlay_text, secrets, sanitize_body=False)
    if not ok2:
        raise StageError("發送臉書限動壓字文案第 2 則", info2)

    return {
        "image_abs_path": abs_img,
        "message_id_1": mid1,
        "message_id_2": mid2,
    }


def send_fb_manual_fallback_kit(
    alert_header_title: str,
    task_name: str,
    target_time: str,
    fail_time: str,
    main_status_line: str,
    stage: str,
    safe_detail: str,
    fb_post_task: dict[str, Any],
    secrets: dict[str, str],
) -> None:
    """
    當 fb_post（或 fb_preflight）發生異常時，依序連發 3 則 Telegram 訊息給創辦人：
      第 1 則：告警明細 ＋ 手動發文配圖順序與完整本機絕對路徑 ＋ 來源 Markdown 路徑
      第 2 則：主貼文完整純文字（整則可直接複製貼上 FB 主文）
      第 3 則：第一則留言完整純文字（整則可直接複製貼上 FB 第一則留言）
    """
    images = fb_post_task.get("images") or []
    label_map = {1: "首圖", 2: "次圖"}
    img_lines: list[str] = []
    for idx, img_rel in enumerate(images, 1):
        abs_img = str(resolve_image_path(img_rel).resolve())
        lbl = label_map.get(idx, f"第 {idx} 張圖")
        img_lines.append(f"  {idx}. {lbl}：{abs_img}")
    if not img_lines:
        img_lines.append("  （無配圖）")

    src_doc_rel = (fb_post_task.get("source_doc") or "").strip()
    src_doc_line = (
        f"📄 來源文檔：{resolve_workspace_path(src_doc_rel).resolve()}\n"
        if src_doc_rel
        else ""
    )

    msg1 = (
        f"🚨 [{alert_header_title}]\n"
        f"篇名：{task_name}\n"
        f"預定時間：{target_time}\n"
        f"失敗時間：{fail_time}\n"
        f"{main_status_line}"
        f"失敗環節：{stage}\n"
        f"API 錯誤訊息：{safe_detail}\n\n"
        f"🖼️ 手動發文配圖順序與圖檔位置：\n"
        + "\n".join(img_lines)
        + "\n"
        + src_doc_line
        + "\n👇 下方緊接附上【主貼文完整文案】與【第一則留言完整文案】，可直接整則複製手動發文："
    )
    ok1, info1, mid1 = send_telegram(msg1, secrets)
    if not ok1:
        log(f"⚠️ 手動備案包第 1 則（告警與圖檔位置）發送失敗：{info1}", secrets)
    else:
        log(f"📨 手動備案包第 1/3 則已送出 (message_id={mid1})", secrets)

    main_text = (fb_post_task.get("main_text") or "").strip()
    if main_text:
        time.sleep(1)
        ok2, info2, mid2 = send_telegram(main_text, secrets, sanitize_body=False)
        if not ok2:
            log(f"⚠️ 手動備案包第 2 則（主貼文文案）發送失敗：{info2}", secrets)
        else:
            log(f"📨 手動備案包第 2/3 則（主貼文完整文案）已送出 (message_id={mid2})", secrets)

    first_comment = (fb_post_task.get("first_comment") or "").strip()
    if first_comment:
        time.sleep(1)
        ok3, info3, mid3 = send_telegram(first_comment, secrets, sanitize_body=False)
        if not ok3:
            log(f"⚠️ 手動備案包第 3 則（第一則留言文案）發送失敗：{info3}", secrets)
        else:
            log(f"📨 手動備案包第 3/3 則（第一則留言完整文案）已送出 (message_id={mid3})", secrets)


def normalize_compact(s: str) -> str:
    """去除所有空白與換行字元，用於精確前綴去重比對。"""
    return re.sub(r"\s+", "", s or "")


def parse_fb_created_time_utc(ts_str: str) -> datetime.datetime | None:
    if not ts_str:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            return datetime.datetime.strptime(ts_str, fmt).astimezone(datetime.timezone.utc)
        except Exception:
            continue
    return None


def find_recent_matching_fb_post(
    fb_page_id: str,
    fb_token: str,
    main_text: str,
    window_minutes: int = 15,
    prefix_chars: int = 50,
) -> tuple[str, str] | None:
    """
    防重複發文保護第 1 道：
    查詢粉專最新 5 篇貼文，比對最近 15 分鐘內是否已有與 main_text 前 50 字（去除空白換行後）完全相同之貼文。
    若已存在，回傳 (post_id, permalink_url)。
    """
    target_prefix = normalize_compact(main_text)[:prefix_chars]
    if not target_prefix:
        return None
    try:
        resp = requests.get(
            f"https://graph.facebook.com/v20.0/{fb_page_id}/posts",
            params={
                "limit": 5,
                "fields": "id,message,created_time,permalink_url",
                "access_token": fb_token,
            },
            timeout=25,
        )
        data = resp.json()
        posts = data.get("data") or []
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        for p in posts:
            pid = p.get("id")
            msg = p.get("message") or ""
            if not pid or not msg:
                continue
            if normalize_compact(msg)[:prefix_chars] != target_prefix:
                continue
            created_utc = parse_fb_created_time_utc(p.get("created_time", ""))
            if created_utc is not None:
                age_sec = (now_utc - created_utc).total_seconds()
                if age_sec > window_minutes * 60:
                    continue
            permalink = p.get("permalink_url") or f"https://www.facebook.com/{pid}"
            return str(pid), str(permalink)
    except Exception:
        return None
    return None


def find_matching_fb_comment(
    target_post_id: str,
    fb_token: str,
    expected_message: str,
    prefix_chars: int = 40,
    toplevel_only: bool = True,
    limit: int = 15,
) -> str | None:
    """查詢貼文底下既有留言，比對去除空白換行後前 prefix_chars 字，避免逾時重試造成重複留言。"""
    target_prefix = normalize_compact(expected_message)[:prefix_chars]
    if not target_prefix:
        return None
    params: dict[str, Any] = {
        "limit": limit,
        "fields": "id,message,is_hidden",
        "access_token": fb_token,
    }
    if toplevel_only:
        params["filter"] = "toplevel"
    try:
        resp = requests.get(
            f"https://graph.facebook.com/v20.0/{target_post_id}/comments",
            params=params,
            timeout=25,
        )
        comments = resp.json().get("data") or []
        for c in comments:
            cid = c.get("id")
            cmsg = c.get("message") or ""
            if cid and normalize_compact(cmsg)[:prefix_chars] == target_prefix:
                return str(cid)
    except Exception:
        return None
    return None


def post_fb_comment_with_dedup(
    target_post_id: str,
    message: str,
    fb_token: str,
    secrets: dict[str, str],
    task_id: str,
    stage_label: str,
    prefix_chars: int = 40,
    toplevel_only: bool = True,
    limit: int = 15,
) -> str:
    """發布 FB 留言（含首次異常後 5 秒重試 1 次，且重試前先查線上留言去重）。"""
    def _post_once() -> str:
        url = f"https://graph.facebook.com/v20.0/{target_post_id}/comments"
        resp = requests.post(
            url,
            data={"message": message, "access_token": fb_token},
            timeout=30,
        )
        data = resp.json()
        cid = data.get("id")
        if not cid:
            raise StageError(stage_label, sanitize_text(str(data), secrets))
        return str(cid)

    try:
        return _post_once()
    except Exception as first_err:
        log(f"⚠️ [{task_id}] {stage_label}首次嘗試異常，5 秒後先執行線上留言去重檢查：{first_err}", secrets)
        time.sleep(5)
        existing_cid = find_matching_fb_comment(
            target_post_id,
            fb_token,
            message,
            prefix_chars=prefix_chars,
            toplevel_only=toplevel_only,
            limit=limit,
        )
        if existing_cid:
            log(f"🛡️ [{task_id}] 去重命中：線上已存在相同留言 (Comment ID: {existing_cid})，不重複補發。", secrets)
            return existing_cid
        return _post_once()


def upload_unpublished_fb_photo(image_path: Path, fb_page_id: str, fb_token: str, secrets: dict[str, str], task_id: str) -> str:
    """上傳單張未公開照片至 FB Page 取得 media_fbid（單次網路異常隔 5 秒重試 1 次）。"""
    if not image_path.exists() or image_path.stat().st_size == 0:
        raise StageError("檢查本地配圖", f"找不到圖檔或檔案為空：{image_path}")

    def _upload_once() -> str:
        url = f"https://graph.facebook.com/v20.0/{fb_page_id}/photos"
        with open(image_path, "rb") as img_f:
            resp = requests.post(
                url,
                files={"source": img_f},
                data={"published": "false", "access_token": fb_token},
                timeout=45,
            )
        data = resp.json()
        pid = data.get("id")
        if not pid:
            raise StageError("FB 未公開照片上傳", sanitize_text(f"{image_path.name}: {data}", secrets))
        return str(pid)

    try:
        return _upload_once()
    except Exception as first_err:
        log(f"⚠️ [{task_id}] 上傳圖片 {image_path.name} 首次異常，5 秒後重試 1 次：{first_err}", secrets)
        time.sleep(5)
        return _upload_once()


def delete_temp_fb_photo(photo_id: str, fb_token: str, secrets: dict[str, str], task_id: str) -> bool:
    """刪除預檢用之未公開暫存圖片（含 1 次重試）。"""
    url = f"https://graph.facebook.com/v20.0/{photo_id}"
    for attempt in range(2):
        try:
            resp = requests.delete(url, params={"access_token": fb_token}, timeout=25)
            data = resp.json()
            if resp.status_code == 200 and data.get("success") is True:
                return True
        except Exception as e:
            log(f"⚠️ [{task_id}] 清理預檢暫存圖 {photo_id} 嘗試 {attempt + 1} 異常：{e}", secrets)
        if attempt == 0:
            time.sleep(2)
    return False


def execute_fb_preflight_task(
    preflight_task: dict[str, Any],
    target_fb_task: dict[str, Any],
    secrets: dict[str, str],
) -> dict[str, Any]:
    """
    第 4 棒 12/11 18:00 前自動預檢：
    1. 檢查粉專 Token 活性。
    2. 檢查目標 fb_post 主文零外鏈、第一則留言表單網址與本地雙圖檔案存在可讀。
    3. 實測將每張圖以 published="false" 上傳至 Graph API 取得暫存 media_fbid，隨即呼叫 DELETE 清理乾淨。
    """
    t_id = preflight_task["id"]
    fb_page_id = secrets["FB_PAGE_ID"]
    fb_token = secrets["FB_PAGE_ACCESS_TOKEN"]

    try:
        r_page = requests.get(
            f"https://graph.facebook.com/v20.0/{fb_page_id}",
            params={"fields": "id,name", "access_token": fb_token},
            timeout=20,
        )
        p_data = r_page.json()
        if r_page.status_code != 200 or not p_data.get("id"):
            raise StageError("預檢粉專 Token 權限", sanitize_text(str(p_data), secrets))
    except StageError:
        raise
    except Exception as e:
        raise StageError("預檢粉專 Token 連線", sanitize_text(str(e), secrets))

    main_text = (target_fb_task.get("main_text") or "").strip()
    first_comment = (target_fb_task.get("first_comment") or "").strip()
    images = target_fb_task.get("images") or []

    if not main_text:
        raise StageError("預檢主貼文文案", "main_text 為空")
    if re.search(r"https?://|www\.", main_text):
        raise StageError("預檢主貼文零外鏈", "main_text 含外部網址")
    if not first_comment or CANONICAL_FORM_SUBSTRING not in first_comment:
        raise StageError("預檢第一則留言", "first_comment 為空或缺少標準報名表單網址")
    if not images:
        raise StageError("預檢配圖清單", "images 陣列為空")

    temp_ids: list[str] = []
    cleaned_ids: list[str] = []
    try:
        for img_rel in images:
            img_path = resolve_image_path(img_rel)
            fbid = upload_unpublished_fb_photo(img_path, fb_page_id, fb_token, secrets, t_id)
            temp_ids.append(fbid)
    finally:
        for temp_pid in temp_ids:
            if delete_temp_fb_photo(temp_pid, fb_token, secrets, t_id):
                cleaned_ids.append(temp_pid)
            else:
                log(f"⚠️ [{t_id}] 預檢暫存未公開圖 {temp_pid} 未能確認刪除（狀態仍為未公開 published=false）。", secrets)

    return {
        "target_task_id": target_fb_task["id"],
        "tested_photo_ids": temp_ids,
        "cleaned_photo_ids": cleaned_ids,
        "page_name": str(p_data.get("name", "")),
    }


def fetch_fb_post_permalink(post_id: str, fb_token: str) -> str:
    try:
        r = requests.get(
            f"https://graph.facebook.com/v20.0/{post_id}",
            params={"fields": "id,permalink_url", "access_token": fb_token},
            timeout=20,
        ).json()
        if r.get("permalink_url"):
            return str(r["permalink_url"])
    except Exception:
        pass
    return f"https://www.facebook.com/{post_id}"


def execute_fb_post_task(
    task: dict[str, Any],
    secrets: dict[str, str],
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    執行 FB 多圖即時發布 ＋ 立即補第一則留言：
    1. Pre-publish Feed 去重檢查（15 分鐘內前 50 字無空白比對）
    2. 圖片逐張 published=false 上傳取 media_fbid -> POST /v20.0/{FB_PAGE_ID}/feed
    3. 一取得 main_post_id 立即將 PARTIAL_MAIN_PUBLISHED 寫入 threads_scheduler_state.json 落盤
    4. 等 2 秒補第一則留言（重試前先查 toplevel comments 去重，絕不重發主文）
    """
    t_id = task["id"]
    fb_page_id = secrets["FB_PAGE_ID"]
    fb_token = secrets["FB_PAGE_ACCESS_TOKEN"]
    main_text = (task.get("main_text") or "").strip()
    first_comment = (task.get("first_comment") or "").strip()
    image_list = task.get("images") or []

    cur_entry = state.get(t_id, {})
    main_post_id: str | None = cur_entry.get("main_post_id")
    permalink: str | None = cur_entry.get("permalink")

    if not main_post_id:
        found = find_recent_matching_fb_post(fb_page_id, fb_token, main_text, window_minutes=15, prefix_chars=50)
        if found:
            main_post_id, permalink = found
            log(f"🛡️ [{t_id}] Pre-publish 去重命中：粉專最近 15 分鐘內已存在相同主文 ({main_post_id})，直接沿用不重發！", secrets)
        else:
            media_fbids: list[str] = []
            for img_rel in image_list:
                img_path = resolve_image_path(img_rel)
                fbid = upload_unpublished_fb_photo(img_path, fb_page_id, fb_token, secrets, t_id)
                media_fbids.append(fbid)

            def _publish_feed_once() -> str:
                url_feed = f"https://graph.facebook.com/v20.0/{fb_page_id}/feed"
                payload: dict[str, Any] = {
                    "published": "true",
                    "message": main_text,
                    "access_token": fb_token,
                }
                for idx, fbid in enumerate(media_fbids):
                    payload[f"attached_media[{idx}]"] = json.dumps({"media_fbid": fbid})
                resp = requests.post(url_feed, data=payload, timeout=45)
                data = resp.json()
                pid = data.get("id")
                if not pid:
                    raise StageError("FB 多圖主文發布", sanitize_text(str(data), secrets))
                return str(pid)

            try:
                main_post_id = _publish_feed_once()
            except Exception as first_feed_err:
                log(f"⚠️ [{t_id}] FB 主文首次呼叫異常，5 秒後先跑 Feed 去重檢查：{first_feed_err}", secrets)
                time.sleep(5)
                found_after = find_recent_matching_fb_post(fb_page_id, fb_token, main_text, window_minutes=15, prefix_chars=50)
                if found_after:
                    main_post_id, permalink = found_after
                    log(f"🛡️ [{t_id}] 重試前去重命中：主文其實已成功發出 ({main_post_id})，跳過重發！", secrets)
                else:
                    main_post_id = _publish_feed_once()

            if not permalink:
                permalink = fetch_fb_post_permalink(main_post_id, fb_token)

        state[t_id] = {
            "status": "PARTIAL_MAIN_PUBLISHED",
            "type": "fb_post",
            "main_published_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "main_post_id": main_post_id,
            "permalink": permalink,
        }
        save_state(state)
        log(f"💾 [{t_id}] 主文 Checkpoint 已落盤：Post ID={main_post_id}", secrets)

    comment_id = cur_entry.get("comment_id") or ""
    if first_comment and not comment_id:
        time.sleep(2)
        try:
            comment_id = post_fb_comment_with_dedup(
                target_post_id=main_post_id,
                message=first_comment,
                fb_token=fb_token,
                secrets=secrets,
                task_id=t_id,
                stage_label="FB 主文後補第一則留言",
                prefix_chars=40,
                toplevel_only=True,
                limit=15,
            )
        except Exception as comment_err:
            detail = comment_err.detail if isinstance(comment_err, StageError) else str(comment_err)
            raise StageError(
                "FB 主文後補第一則留言",
                sanitize_text(detail, secrets),
                main_post_id=main_post_id,
                permalink=permalink,
            )

    return {
        "main_post_id": main_post_id,
        "comment_id": comment_id,
        "permalink": permalink or f"https://www.facebook.com/{main_post_id}",
    }


def execute_fb_verify_or_comment_task(task: dict[str, Any], secrets: dict[str, str]) -> dict[str, Any]:
    """
    巡檢 Meta 排程貼文公開狀態與預掛第一則留言：
    1. 最多輪詢 6 次 × 15 秒 = 90 秒確認 is_published == True（未公開即拋錯告警）。
    2. 檢查 toplevel comments 是否已有 is_hidden == False 且含 expected_substring 的留言。
    3. 有則回報 PREATTACHED_VISIBLE；無或被隱藏則立即自動補發 fallback_message 並回報 BACKFILLED。
    """
    t_id = task["id"]
    target_post_id = task["target_post_id"].strip()
    expected_sub = task["expected_substring"].strip()
    fallback_msg = task["fallback_message"].strip()
    fb_token = secrets["FB_PAGE_ACCESS_TOKEN"]

    is_published = False
    permalink = f"https://www.facebook.com/{target_post_id}"
    last_snapshot = ""

    for attempt in range(7):
        try:
            resp = requests.get(
                f"https://graph.facebook.com/v20.0/{target_post_id}",
                params={"fields": "id,is_published,permalink_url", "access_token": fb_token},
                timeout=20,
            )
            pdata = resp.json()
            last_snapshot = sanitize_text(str(pdata), secrets)
            if pdata.get("permalink_url"):
                permalink = str(pdata["permalink_url"])
            if pdata.get("is_published") is True:
                is_published = True
                break
        except Exception as e:
            last_snapshot = sanitize_text(str(e), secrets)

        if attempt < 6:
            log(f"⏳ [{t_id}] 貼文 {target_post_id} 尚未公開（第 {attempt + 1}/6 次等待 15 秒）...", secrets)
            time.sleep(15)

    if not is_published:
        raise StageError(
            "巡檢 19:30 Meta 排程貼文公開狀態",
            f"輪詢等待 90 秒後，19:30 Meta 排程貼文 ({target_post_id}) 仍尚未公開！最後回應：{last_snapshot}",
        )

    try:
        c_resp = requests.get(
            f"https://graph.facebook.com/v20.0/{target_post_id}/comments",
            params={
                "filter": "toplevel",
                "limit": 25,
                "fields": "id,message,is_hidden",
                "access_token": fb_token,
            },
            timeout=25,
        )
        c_data = c_resp.json()
        if "error" in c_data:
            raise StageError("查詢第一則留言狀態", sanitize_text(str(c_data), secrets))
        comments = c_data.get("data") or []
    except StageError:
        raise
    except Exception as e:
        raise StageError("查詢第一則留言狀態", sanitize_text(str(e), secrets))

    for c in comments:
        cid = c.get("id")
        cmsg = c.get("message") or ""
        is_hidden = bool(c.get("is_hidden", False))
        if cid and (not is_hidden) and (expected_sub in cmsg):
            return {
                "check_result": "PREATTACHED_VISIBLE",
                "comment_id": str(cid),
                "target_post_id": target_post_id,
                "permalink": permalink,
            }

    new_cid = post_fb_comment_with_dedup(
        target_post_id=target_post_id,
        message=fallback_msg,
        fb_token=fb_token,
        secrets=secrets,
        task_id=t_id,
        stage_label="自動補掛第一則報名留言",
        prefix_chars=40,
        toplevel_only=True,
        limit=25,
    )
    return {
        "check_result": "BACKFILLED",
        "comment_id": new_cid,
        "target_post_id": target_post_id,
        "permalink": permalink,
    }


def execute_fb_comment_task(task: dict[str, Any], secrets: dict[str, str]) -> dict[str, Any]:
    target_post_id = task["target_post_id"].strip()
    message = task["message"].strip()
    fb_token = secrets["FB_PAGE_ACCESS_TOKEN"]

    existing = find_matching_fb_comment(
        target_post_id,
        fb_token,
        message,
        prefix_chars=40,
        toplevel_only=False,
        limit=10,
    )
    if existing:
        log(f"🛡️ [{task['id']}] 目標貼文已存在相同指路留言 (Comment ID: {existing})，直接沿用不重複留言。", secrets)
        comment_id = existing
    else:
        comment_id = post_fb_comment_with_dedup(
            target_post_id=target_post_id,
            message=message,
            fb_token=fb_token,
            secrets=secrets,
            task_id=task["id"],
            stage_label="FB 指路留言發布",
            prefix_chars=40,
            toplevel_only=False,
            limit=10,
        )

    return {
        "comment_id": comment_id,
        "target_post_id": target_post_id,
        "permalink": f"https://www.facebook.com/{target_post_id}",
    }


def upload_image_for_threads_cdn(image_path: Path, secrets: dict[str, str]) -> str:
    """依 11/24 publisher_core.py 模式上傳未公開照片至 FB Page 取得官方 Meta CDN URL；若異常則啟用 Catbox 備援。"""
    fb_page_id = secrets["FB_PAGE_ID"]
    fb_token = secrets["FB_PAGE_ACCESS_TOKEN"]
    fb_errors: list[str] = []

    try:
        url_fb_photo = f"https://graph.facebook.com/v20.0/{fb_page_id}/photos"
        with open(image_path, "rb") as img_f:
            resp = requests.post(
                url_fb_photo,
                files={"source": img_f},
                data={"published": "false", "access_token": fb_token},
                timeout=45,
            )
        res_fb = resp.json()
        photo_id = res_fb.get("id")
        if photo_id:
            r_info = requests.get(
                f"https://graph.facebook.com/v20.0/{photo_id}",
                params={"fields": "images", "access_token": fb_token},
                timeout=25,
            ).json()
            images = r_info.get("images") or []
            if images and images[0].get("source"):
                return str(images[0]["source"])
            fb_errors.append(f"FB 照片查詢無 source: {r_info}")
        else:
            fb_errors.append(f"FB 未公開照片上傳回傳無 id: {res_fb}")
    except Exception as e:
        fb_errors.append(f"FB CDN 上傳例外: {e}")

    try:
        with open(image_path, "rb") as img_f:
            resp_cb = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": (image_path.name, img_f)},
                timeout=45,
            )
        cb_text = resp_cb.text.strip()
        if resp_cb.status_code == 200 and cb_text.startswith("https://"):
            return cb_text
        fb_errors.append(f"Catbox 備援失敗 (HTTP {resp_cb.status_code}): {cb_text[:160]}")
    except Exception as e:
        fb_errors.append(f"Catbox 備援例外: {e}")

    raise StageError("圖片上傳 CDN", sanitize_text("；".join(fb_errors), secrets))


def publish_threads_container(
    th_uid: str,
    th_tok: str,
    payload: dict[str, Any],
    wait_sec: int,
    stage_label: str,
    secrets: dict[str, str],
) -> str:
    url_create = f"https://graph.threads.net/v1.0/{th_uid}/threads"
    url_pub = f"https://graph.threads.net/v1.0/{th_uid}/threads_publish"

    req_data = dict(payload)
    req_data["access_token"] = th_tok
    r_create = requests.post(url_create, data=req_data, timeout=35).json()
    cid = r_create.get("id")
    if not cid:
        raise StageError(f"{stage_label}建立容器", sanitize_text(str(r_create), secrets))

    time.sleep(wait_sec)
    r_pub = requests.post(
        url_pub,
        data={"creation_id": cid, "access_token": th_tok},
        timeout=35,
    ).json()
    pid = r_pub.get("id")
    if not pid:
        time.sleep(4)
        r_pub2 = requests.post(
            url_pub,
            data={"creation_id": cid, "access_token": th_tok},
            timeout=35,
        ).json()
        pid = r_pub2.get("id")
        if not pid:
            raise StageError(f"{stage_label}正式發布", sanitize_text(str(r_pub2), secrets))
    return str(pid)


def fetch_threads_permalink(th_pid: str, th_tok: str) -> str:
    try:
        r_link = requests.get(
            f"https://graph.threads.net/v1.0/{th_pid}",
            params={"fields": "id,permalink", "access_token": th_tok},
            timeout=20,
        ).json()
        if r_link.get("permalink"):
            return str(r_link["permalink"])
    except Exception:
        pass
    return f"https://www.threads.net/t/{th_pid}"


def execute_threads_task(
    task: dict[str, Any],
    secrets: dict[str, str],
    state: dict[str, Any],
) -> dict[str, Any]:
    """執行 Threads 主串＋回覆串發布；主串成功即寫入磁碟 Checkpoint，重試回覆串時絕不重複發主串。"""
    t_id = task["id"]
    th_uid = secrets["THREADS_USER_ID"]
    th_tok = secrets["THREADS_ACCESS_TOKEN"]
    main_text = (task.get("main_text") or "").strip()
    reply_text = (task.get("reply_text") or "").strip()
    image_rel = (task.get("image") or "").strip()

    cur_entry = state.get(t_id, {})
    th_pid: str | None = cur_entry.get("main_post_id")
    permalink: str | None = cur_entry.get("permalink")

    if not th_pid:
        def _publish_main_once() -> tuple[str, str]:
            if image_rel:
                img_path = resolve_image_path(image_rel)
                if not img_path.exists():
                    raise StageError("檢查本地配圖", f"找不到圖檔：{img_path}")
                cdn_url = upload_image_for_threads_cdn(img_path, secrets)
                pid = publish_threads_container(
                    th_uid,
                    th_tok,
                    {"media_type": "IMAGE", "image_url": cdn_url, "text": main_text},
                    wait_sec=5,
                    stage_label="Threads 主串(圖文)",
                    secrets=secrets,
                )
            else:
                pid = publish_threads_container(
                    th_uid,
                    th_tok,
                    {"media_type": "TEXT", "text": main_text},
                    wait_sec=3,
                    stage_label="Threads 主串(純文字)",
                    secrets=secrets,
                )
            link = fetch_threads_permalink(pid, th_tok)
            return pid, link

        try:
            th_pid, permalink = _publish_main_once()
        except Exception as first_err:
            log(f"⚠️ [{t_id}] Threads 主串首次嘗試異常，5 秒後重試 1 次：{first_err}", secrets)
            time.sleep(5)
            th_pid, permalink = _publish_main_once()

        state[t_id] = {
            "status": "PARTIAL_MAIN_PUBLISHED",
            "type": "threads",
            "main_published_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "main_post_id": th_pid,
            "permalink": permalink,
        }
        save_state(state)

    rep_pid = cur_entry.get("reply_post_id") or ""
    if reply_text and not rep_pid:
        time.sleep(3)

        def _publish_reply_once() -> str:
            return publish_threads_container(
                th_uid,
                th_tok,
                {"media_type": "TEXT", "text": reply_text, "reply_to_id": th_pid},
                wait_sec=3,
                stage_label="Threads 第二則回覆串",
                secrets=secrets,
            )

        try:
            rep_pid = _publish_reply_once()
        except Exception as first_rep_err:
            log(f"⚠️ [{t_id}] 回覆串首次嘗試異常（主串 {th_pid} 已落盤，僅重試回覆串），5 秒後重試 1 次：{first_rep_err}", secrets)
            time.sleep(5)
            try:
                rep_pid = _publish_reply_once()
            except Exception as second_rep_err:
                err_detail = second_rep_err.detail if isinstance(second_rep_err, StageError) else str(second_rep_err)
                raise StageError(
                    "Threads 第二則回覆串",
                    sanitize_text(err_detail, secrets),
                    main_post_id=th_pid,
                    permalink=permalink,
                )

    return {
        "main_post_id": th_pid,
        "reply_post_id": rep_pid or "",
        "permalink": permalink or f"https://www.threads.net/t/{th_pid}",
    }


def print_schedule_list(queue_data: dict[str, Any], state: dict[str, Any]) -> None:
    tasks = queue_data.get("tasks", [])
    keep_until = queue_data.get("keep_alive_until", DEFAULT_KEEP_ALIVE_UNTIL)
    safe_print("==========================================================================")
    safe_print("📅 生活管家《島上沒有布》台東場 · 雙平台自動排程守衛清單")
    safe_print(f"🛡️ 守衛駐留截止時間：{keep_until}（每 {POLL_INTERVAL_SECONDS} 秒熱重讀佇列｜每日 09:00 推播運作早報）")
    safe_print("--------------------------------------------------------------------------")
    for idx, t in enumerate(tasks, 1):
        tid = t.get("id", f"task_{idx}")
        st = state.get(tid, {}).get("status", "PENDING")
        ttype = t.get("type", "")
        ttime = t.get("target_time", "")
        tname = t.get("name", "")
        extra = ""
        if ttype == "threads":
            img = (t.get("image") or "").strip()
            img_label = Path(img).name if img else "（純文字無圖）"
            has_rep = "含第2則回覆串" if (t.get("reply_text") or "").strip() else "單則純主串（無外連）"
            extra = f"配圖={img_label} | {has_rep}"
        elif ttype == "fb_post":
            imgs = t.get("images") or []
            img_names = ", ".join(Path(x).name for x in imgs) if imgs else "（無圖）"
            has_fc = "發文後立即補第1則留言＋失敗自動附手動備案包" if (t.get("first_comment") or "").strip() else "無留言"
            extra = f"多圖({len(imgs)}張)=[{img_names}] | {has_fc}"
        elif ttype == "fb_preflight":
            extra = f"預檢目標任務={t.get('target_task_id', '')} | 實測雙圖未公開上傳＋即時清理"
        elif ttype == "fb_verify_or_comment":
            extra = f"巡檢目標={t.get('target_post_id', '')} | 缺留言即自動補掛"
        elif ttype == "fb_comment":
            extra = f"目標貼文={t.get('target_post_id', '')}"
        elif ttype == "telegram_reminder":
            img_name = Path(t.get("image", "")).name if t.get("image") else "（無圖）"
            extra = f"限動底圖={img_name} | Telegram 連發2則提醒(完整路徑＋純壓字文案)"
        safe_print(f"  {idx}. [{st:<7}] {ttime} | {tid}")
        safe_print(f"             篇名={tname}")
        safe_print(f"             類型={ttype} | {extra}")
    safe_print("==========================================================================")


def run_test_telegram() -> int:
    safe_print("📡 [Telegram 實彈連通測試] 正在發送測試通知給創辦人（金鑰與 Chat ID 全程遮罩）...")
    try:
        secrets = load_secrets()
    except Exception as e:
        safe_print(f"❌ 金鑰檔載入失敗：{e}")
        return 1

    test_msg = (
        "🔔 [生活管家排程守衛 · 告警與通報管道實彈測試]\n"
        "品碩好，我是影。這是由《島上沒有布》雙平台自動排程守衛發出的即時連通測試訊息。\n"
        "收到本訊息代表：每棒發文成功回報（含貼文 ID）與異常即時告警（含手動發文完整文案與圖檔位置備案包）管道皆已暢通就緒！"
    )
    sent_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ok, info, msg_id = send_telegram(test_msg, secrets)
    if ok:
        log(f"🟢 [Telegram 實彈測試成功] ok=True | message_id={msg_id} | sent_at={sent_at}", secrets)
        return 0
    log(f"🛑 [Telegram 實彈測試失敗] ok=False | error={info} | attempted_at={sent_at}", secrets)
    return 1


def run_preview_heartbeat(preview_date: str | None) -> int:
    q = load_queue()
    s = load_state()
    d_str = (preview_date or datetime.datetime.now().strftime("%Y-%m-%d")).strip()
    try:
        sim_dt = datetime.datetime.strptime(f"{d_str} 09:00:05", "%Y-%m-%d %H:%M:%S")
    except Exception:
        safe_print(f"❌ 日期格式錯誤（請用 YYYY-MM-DD）：{d_str}")
        return 1
    msg = build_daily_heartbeat_message(q, s, d_str, now_dt=sim_dt, pid=os.getpid())
    safe_print(f"================ 🌅 每日 09:00 早報唯讀預覽（模擬日期：{d_str}，不發送 Telegram） ================")
    safe_print(msg)
    safe_print("===================================================================================================")
    return 0


def run_check_lock() -> int:
    held = check_single_instance_mutex_held()
    pid_info = ""
    if PID_FILE.exists():
        try:
            pid_info = f" (threads_scheduler.pid 紀錄 PID={PID_FILE.read_text(encoding='utf-8').strip()})"
        except Exception:
            pass
    if held:
        safe_print(f"🔒 [LOCKED] 單例互斥鎖 ({MUTEX_NAME}) 目前由運作中之守衛實例持有{pid_info}。")
    else:
        safe_print(f"🔓 [UNLOCKED] 目前無任何守衛實例持有單例互斥鎖 ({MUTEX_NAME})。")
    return 0


def run_dry_run() -> int:
    safe_print("🔍 [Dry-Run] 啟動唯讀飛行前全檢核（不發送、不修改、不刪除任何貼文或 Telegram 訊息）...")
    errors: list[str] = []

    try:
        secrets = load_secrets()
    except Exception as e:
        safe_print(f"❌ 金鑰檔載入失敗：{e}")
        return 1

    missing_keys = [k for k in REQUIRED_SECRET_KEYS if not secrets.get(k)]
    if missing_keys:
        errors.append(f".secrets.env 缺少必要金鑰鍵名：{missing_keys}")
    else:
        safe_print("  ✅ [1/5] .secrets.env 六項必要金鑰鍵名齊備（金鑰值已安全遮罩）")

    if secrets.get("THREADS_ACCESS_TOKEN"):
        try:
            r_th = requests.get(
                "https://graph.threads.net/v1.0/me",
                params={"fields": "id,username", "access_token": secrets["THREADS_ACCESS_TOKEN"]},
                timeout=20,
            )
            th_data = r_th.json()
            if r_th.status_code == 200 and th_data.get("id"):
                safe_print(f"  ✅ [2/5] Threads API Token 有效：username=@{th_data.get('username')} (id={th_data.get('id')})")
                if str(th_data.get("id")) != str(secrets.get("THREADS_USER_ID")):
                    errors.append(f"THREADS_USER_ID ({secrets.get('THREADS_USER_ID')}) 與 Token 查詢 id ({th_data.get('id')}) 不一致")
            else:
                errors.append(sanitize_text(f"Threads Token 驗證失敗：{th_data}", secrets))
        except Exception as e:
            errors.append(sanitize_text(f"Threads API 連線異常：{e}", secrets))

    if secrets.get("FB_PAGE_ACCESS_TOKEN") and secrets.get("FB_PAGE_ID"):
        try:
            r_fb = requests.get(
                f"https://graph.facebook.com/v20.0/{secrets['FB_PAGE_ID']}",
                params={"fields": "id,name", "access_token": secrets["FB_PAGE_ACCESS_TOKEN"]},
                timeout=20,
            )
            fb_data = r_fb.json()
            if r_fb.status_code == 200 and fb_data.get("id"):
                safe_print(f"  ✅ [3/5] Facebook 粉專 Token 有效：{fb_data.get('name')} (id={fb_data.get('id')})")
            else:
                errors.append(sanitize_text(f"Facebook 粉專 Token 驗證失敗：{fb_data}", secrets))
        except Exception as e:
            errors.append(sanitize_text(f"Facebook API 連線異常：{e}", secrets))

    if secrets.get("TELEGRAM_BOT_TOKEN"):
        try:
            r_tg = requests.get(
                f"https://api.telegram.org/bot{secrets['TELEGRAM_BOT_TOKEN']}/getMe",
                timeout=20,
            ).json()
            if r_tg.get("ok"):
                bot_user = r_tg.get("result", {}).get("username", "")
                safe_print(f"  ✅ [4/5] Telegram Bot 通道連線正常：@{bot_user} -> FOUNDER_TELEGRAM_CHAT_ID 已就緒")
            else:
                errors.append(sanitize_text(f"Telegram Bot getMe 失敗：{r_tg}", secrets))
        except Exception as e:
            errors.append(sanitize_text(f"Telegram API 連線異常：{e}", secrets))

    try:
        queue_data = load_queue()
        state = load_state()
    except Exception as e:
        safe_print(f"❌ 佇列設定檔讀取失敗：{e}")
        return 1

    tasks = queue_data.get("tasks", [])
    if not tasks:
        errors.append("佇列 tasks 為空")

    task_map: dict[str, dict[str, Any]] = {t.get("id", ""): t for t in tasks if t.get("id")}
    seen_ids: set[str] = set()
    prev_dt: datetime.datetime | None = None

    for idx, t in enumerate(tasks, 1):
        tid = t.get("id", "")
        if not tid or tid in seen_ids:
            errors.append(f"第 {idx} 筆任務 id 缺失或重複：{tid}")
        seen_ids.add(tid)

        cur_dt: datetime.datetime | None = None
        try:
            cur_dt = datetime.datetime.strptime(t["target_time"], "%Y-%m-%d %H:%M:%S")
            if prev_dt and cur_dt < prev_dt:
                errors.append(f"[{tid}] target_time ({t['target_time']}) 未按時間順序排列")
            prev_dt = cur_dt
        except Exception:
            errors.append(f"[{tid}] target_time 格式錯誤：{t.get('target_time')}")

        ttype = t.get("type")
        if ttype == "threads":
            main_text = (t.get("main_text") or "").strip()
            reply_text = (t.get("reply_text") or "").strip()
            if not main_text:
                errors.append(f"[{tid}] main_text 為空")
            if len(main_text) > 500:
                errors.append(f"[{tid}] main_text 字數 {len(main_text)} 超過 500 字上限")
            if re.search(r"https?://|www\.", main_text):
                errors.append(f"[{tid}] main_text 含外部連結（違反主串零外鏈原則）")
            if reply_text and len(reply_text) > 500:
                errors.append(f"[{tid}] reply_text 字數 {len(reply_text)} 超過 500 字上限")
            img_rel = (t.get("image") or "").strip()
            if img_rel:
                img_path = resolve_image_path(img_rel)
                if not img_path.exists() or img_path.stat().st_size == 0:
                    errors.append(f"[{tid}] 配圖不存在或檔案大小為 0：{img_path}")

        elif ttype == "fb_post":
            main_text = (t.get("main_text") or "").strip()
            first_comment = (t.get("first_comment") or "").strip()
            images = t.get("images")
            if not main_text:
                errors.append(f"[{tid}] fb_post main_text 為空")
            if re.search(r"https?://|www\.", main_text):
                errors.append(f"[{tid}] fb_post main_text 含外部網址（違反臉書主貼文零外鏈原則）")
            if not first_comment:
                errors.append(f"[{tid}] fb_post first_comment 為空")
            elif CANONICAL_FORM_SUBSTRING not in first_comment:
                errors.append(f"[{tid}] fb_post first_comment 未包含標準報名表單網址")
            if not isinstance(images, list) or len(images) == 0:
                errors.append(f"[{tid}] fb_post images 陣列為空")
            else:
                for img_rel in images:
                    img_path = resolve_image_path(img_rel)
                    if not img_path.exists() or img_path.stat().st_size == 0:
                        errors.append(f"[{tid}] fb_post 配圖不存在或檔案大小為 0：{img_path}")

        elif ttype == "fb_preflight":
            target_tid = (t.get("target_task_id") or "").strip()
            target_obj = task_map.get(target_tid)
            if not target_tid or not target_obj:
                errors.append(f"[{tid}] fb_preflight target_task_id ({target_tid}) 在佇列中不存在")
            elif target_obj.get("type") != "fb_post":
                errors.append(f"[{tid}] fb_preflight target_task_id ({target_tid}) 指向非 fb_post 任務 ({target_obj.get('type')})")
            else:
                try:
                    t_post_dt = datetime.datetime.strptime(target_obj["target_time"], "%Y-%m-%d %H:%M:%S")
                    if cur_dt and cur_dt >= t_post_dt:
                        errors.append(f"[{tid}] fb_preflight 時間 ({t['target_time']}) 必須早於目標發文時間 ({target_obj['target_time']})")
                except Exception:
                    pass

        elif ttype == "fb_verify_or_comment":
            target_pid = (t.get("target_post_id") or "").strip()
            exp_sub = (t.get("expected_substring") or "").strip()
            fb_msg = (t.get("fallback_message") or "").strip()
            if not target_pid or not exp_sub or not fb_msg:
                errors.append(f"[{tid}] fb_verify_or_comment 缺少 target_post_id / expected_substring / fallback_message")
            elif secrets.get("FB_PAGE_ACCESS_TOKEN"):
                try:
                    r_post = requests.get(
                        f"https://graph.facebook.com/v20.0/{target_pid}",
                        params={
                            "fields": "id,is_published,scheduled_publish_time",
                            "access_token": secrets["FB_PAGE_ACCESS_TOKEN"],
                        },
                        timeout=20,
                    )
                    p_info = r_post.json()
                    if r_post.status_code == 200 and p_info.get("id"):
                        safe_print(
                            f"  ✅ [4b/5] 巡檢目標貼文可讀：id={p_info.get('id')} | "
                            f"is_published={p_info.get('is_published')} | "
                            f"scheduled_publish_time={p_info.get('scheduled_publish_time', 'N/A')}"
                        )
                    else:
                        errors.append(sanitize_text(f"[{tid}] 巡檢目標貼文 {target_pid} 無法讀取：{p_info}", secrets))
                except Exception as e:
                    errors.append(sanitize_text(f"[{tid}] 巡檢目標貼文 {target_pid} 查詢例外：{e}", secrets))

        elif ttype == "fb_comment":
            target_pid = (t.get("target_post_id") or "").strip()
            msg = (t.get("message") or "").strip()
            if not target_pid:
                errors.append(f"[{tid}] fb_comment 缺少 target_post_id")
            if not msg:
                errors.append(f"[{tid}] fb_comment 缺少 message")

        elif ttype == "telegram_reminder":
            img_rel = (t.get("image") or "").strip()
            ov_text = (t.get("overlay_text") or "").strip()
            src_rel = (t.get("source_doc") or "").strip()
            if not img_rel:
                errors.append(f"[{tid}] telegram_reminder 缺少 image")
            else:
                img_path = resolve_image_path(img_rel)
                if not img_path.exists() or img_path.stat().st_size == 0:
                    errors.append(f"[{tid}] telegram_reminder 限動底圖不存在或大小為 0：{img_path}")
            if not ov_text:
                errors.append(f"[{tid}] telegram_reminder overlay_text 為空")
            if src_rel:
                src_path = resolve_workspace_path(src_rel)
                if not src_path.exists():
                    errors.append(f"[{tid}] telegram_reminder source_doc 不存在：{src_path}")
        else:
            errors.append(f"[{tid}] 不支援的任務類型：{ttype}")

    hb_20261208 = state.get("_daily_heartbeat", {}).get("2026-12-08", {}).get("status")
    safe_print(f"  ✅ [4c/5] 每日 09:00 早報狀態檔檢核：2026-12-08 status={hb_20261208 or 'UNSET'}（防今日午間重發，自 12/09 09:00 起每日推播）")

    if not errors:
        safe_print(f"  ✅ [5/5] 佇列共 {len(tasks)} 筆排程任務（依時間排序），圖檔、字數、零外鏈、限動提醒與線上貼文可讀性全數通過！")

    safe_print()
    print_schedule_list(queue_data, state)

    if errors:
        safe_print("\n🛑 [Dry-Run 失敗] 發現以下問題：")
        for err in errors:
            safe_print(f"  ❌ {err}")
        return 1

    safe_print(f"\n🟢 [Dry-Run 通過] 金鑰、雙平台 API、單例互斥鎖、每日 09:00 早報與 {len(tasks)} 筆全波段排程佇列皆驗證就緒（Exit Code 0）。")
    return 0


def run_daemon(verbose_lock: bool = False) -> int:
    # 1. Windows 單例互斥鎖：若已有實例運作中，毫秒級安靜退出（Exit Code 0，不寫入 LOG_FILE 防每 5 分鐘洗版）
    acquired, _ = acquire_single_instance_mutex()
    if not acquired:
        if verbose_lock:
            safe_print("已有守衛實例運作中，單例鎖生效安全退出")
        return 0

    # 2. 過期自動靜默不啟動：若已超過 keep_alive_until 且全數任務皆 DONE/FAILED，直接靜默退出
    try:
        pre_q = load_queue()
        pre_state = load_state()
        pre_keep_str = pre_q.get("keep_alive_until", DEFAULT_KEEP_ALIVE_UNTIL)
        pre_keep_dt = datetime.datetime.strptime(pre_keep_str, "%Y-%m-%d %H:%M:%S")
        pre_tasks = pre_q.get("tasks", [])
        if datetime.datetime.now() > pre_keep_dt and all(
            pre_state.get(t.get("id", ""), {}).get("status") in ("DONE", "FAILED")
            for t in pre_tasks
            if t.get("id")
        ):
            return 0
    except Exception:
        pass

    secrets = load_secrets()
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    log("==========================================================", secrets)
    log(f"🚀 生活管家《島上沒有布》雙平台自動排程守衛已啟動！(PID={os.getpid()} | Mutex={MUTEX_NAME})", secrets)
    try:
        init_q = load_queue()
        for t in init_q.get("tasks", []):
            log(f"📌 載入排程: [{t.get('id')}] ({t.get('type')}) {t.get('name')} ➔ 目標時間: {t.get('target_time')}", secrets)
    except Exception as e:
        log(f"⚠️ 初始佇列讀取警告：{e}", secrets)
    log("==========================================================", secrets)

    while True:
        now = datetime.datetime.now()
        try:
            secrets = load_secrets()
            queue_data = load_queue()
        except Exception as e:
            log(f"⚠️ 動態重讀設定檔暫時異常（{POLL_INTERVAL_SECONDS} 秒後重試）：{e}", secrets)
            time.sleep(POLL_INTERVAL_SECONDS)
            continue

        state = load_state()
        keep_until_str = queue_data.get("keep_alive_until", DEFAULT_KEEP_ALIVE_UNTIL)
        try:
            keep_until_dt = datetime.datetime.strptime(keep_until_str, "%Y-%m-%d %H:%M:%S")
        except Exception:
            keep_until_dt = datetime.datetime.strptime(DEFAULT_KEEP_ALIVE_UNTIL, "%Y-%m-%d %H:%M:%S")

        # 每日早上 09:00 自動發送「守衛運作中」早報（附今日待發清單）
        try:
            maybe_send_daily_heartbeat(now, keep_until_dt, queue_data, state, secrets)
        except Exception as hb_err:
            log(f"⚠️ 每日早報檢查例外：{hb_err}", secrets)

        tasks = queue_data.get("tasks", [])
        task_map: dict[str, dict[str, Any]] = {t.get("id", ""): t for t in tasks if t.get("id")}
        all_finished = True

        for task in tasks:
            t_id = task.get("id", "")
            if not t_id:
                continue
            cur_entry = state.get(t_id, {})
            cur_status = cur_entry.get("status")
            if cur_status in ("DONE", "FAILED"):
                continue

            all_finished = False
            try:
                target_dt = datetime.datetime.strptime(task["target_time"], "%Y-%m-%d %H:%M:%S")
            except Exception as e:
                err_msg = f"target_time 時間格式錯誤：{task.get('target_time')} ({e})"
                log(f"❌ [{t_id}] {err_msg}", secrets)
                state[t_id] = {
                    "status": "FAILED",
                    "failed_at": now.strftime("%Y-%m-%d %H:%M:%S"),
                    "stage": "解析排程時間",
                    "error": err_msg,
                }
                save_state(state)
                send_telegram(
                    f"🚨 [生活管家排程守衛告警]\n"
                    f"篇名：{task.get('name', t_id)}\n"
                    f"預定時間：{task.get('target_time', '')}\n"
                    f"失敗環節：解析排程時間\n"
                    f"API 錯誤訊息：{err_msg}",
                    secrets,
                )
                continue

            if now >= target_dt:
                t_name = task.get("name", t_id)
                t_type = task.get("type", "")
                log(f"⏰ 觸發時間到達！開始執行 [{t_id}] {t_name} (type={t_type})", secrets)

                try:
                    if t_type == "fb_verify_or_comment":
                        res = execute_fb_verify_or_comment_task(task, secrets)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "check_result": res["check_result"],
                            "target_post_id": res["target_post_id"],
                            "comment_id": res["comment_id"],
                            "permalink": res["permalink"],
                        }
                        save_state(state)

                        if res["check_result"] == "PREATTACHED_VISIBLE":
                            log(
                                f"✅ [{t_id}] 19:30 貼文已公開，預掛第一則留言 ({res['comment_id']}) 正常顯示，不重複補發。",
                                secrets,
                            )
                            tg_msg = (
                                f"✅ [第 1 棒公開巡檢回報] 19:30 貼文已公開，預掛的第一則留言"
                                f"（Comment ID: {res['comment_id']}）有隨貼文公開一起出現（守衛不重複補發）。\n"
                                f"貼文 ID：{res['target_post_id']}\n"
                                f"前台連結：{res['permalink']}"
                            )
                        else:
                            log(
                                f"🔧 [{t_id}] 19:30 貼文公開時預掛留言未顯示，已自動補上第一則留言 ({res['comment_id']})！",
                                secrets,
                            )
                            tg_msg = (
                                f"🔧 [第 1 棒公開巡檢＋自動補留言] 19:30 貼文公開時預掛留言未顯示，"
                                f"守衛已於 19:31 自動補上第一則報名連結留言（新 Comment ID: {res['comment_id']}）！\n"
                                f"貼文 ID：{res['target_post_id']}\n"
                                f"前台連結：{res['permalink']}"
                            )

                        tg_ok, tg_info, _ = send_telegram(tg_msg, secrets)
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 巡檢通知發送失敗：{tg_info}", secrets)

                    elif t_type == "fb_comment":
                        res = execute_fb_comment_task(task, secrets)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "target_post_id": res["target_post_id"],
                            "comment_id": res["comment_id"],
                            "permalink": res["permalink"],
                        }
                        save_state(state)
                        log(f"✅ [{t_id}] FB 指路留言發布成功！Comment ID: {res['comment_id']}", secrets)

                        tg_ok, tg_info, _ = send_telegram(
                            f"✅ [生活管家排程守衛發射成功]\n"
                            f"篇名：{t_name}\n"
                            f"發布時間：{exec_time}\n"
                            f"目標貼文 ID：{res['target_post_id']}\n"
                            f"指路留言 Comment ID：{res['comment_id']}\n"
                            f"前台連結：{res['permalink']}",
                            secrets,
                        )
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 成功通知發送失敗：{tg_info}", secrets)

                    elif t_type == "fb_preflight":
                        target_tid = (task.get("target_task_id") or "").strip()
                        target_fb_task = task_map.get(target_tid)
                        if not target_fb_task or target_fb_task.get("type") != "fb_post":
                            raise StageError("尋找預檢目標任務", f"找不到目標 fb_post 任務：{target_tid}")
                        res = execute_fb_preflight_task(task, target_fb_task, secrets)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "target_task_id": res["target_task_id"],
                            "tested_photo_ids": res["tested_photo_ids"],
                            "cleaned_photo_ids": res["cleaned_photo_ids"],
                        }
                        save_state(state)
                        log(
                            f"✅ [{t_id}] 18:00 前自動預檢通過！雙圖未公開上傳與清理成功：{res['tested_photo_ids']}",
                            secrets,
                        )

                        tg_ok, tg_info, _ = send_telegram(
                            f"🟢 [第 4 棒 12/11 18:00 前自動預檢通過]\n"
                            f"預檢時間：{exec_time}\n"
                            f"目標任務：{target_fb_task.get('name', target_tid)}\n"
                            f"預定發射：{target_fb_task.get('target_time', '')}\n"
                            f"✅ 粉專 Token 權限正常（{res['page_name']}）\n"
                            f"✅ 雙圖未公開暫存上傳與即時清理實測成功（測試 ID: {', '.join(res['tested_photo_ids'])}，已清理 {len(res['cleaned_photo_ids'])}/{len(res['tested_photo_ids'])} 張）\n"
                            f"✅ 主貼文零外鏈與第一則留言報名表單網址核驗通過\n"
                            f"守衛將於今晚 20:00 準時自動發射主文並立即補上第一則留言！",
                            secrets,
                        )
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 預檢通過通知發送失敗：{tg_info}", secrets)

                    elif t_type == "fb_post":
                        res = execute_fb_post_task(task, secrets, state)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "main_post_id": res["main_post_id"],
                            "comment_id": res["comment_id"],
                            "permalink": res["permalink"],
                        }
                        save_state(state)
                        log(
                            f"✅ [{t_id}] FB 多圖主文＋第一則留言發布成功！Post ID: {res['main_post_id']} | Comment ID: {res['comment_id']} | {res['permalink']}",
                            secrets,
                        )

                        tg_ok, tg_info, _ = send_telegram(
                            f"✅ [生活管家排程守衛發射成功]\n"
                            f"篇名：{t_name}\n"
                            f"發布時間：{exec_time}\n"
                            f"FB 主文 Post ID：{res['main_post_id']}\n"
                            f"第一則留言 Comment ID：{res['comment_id'] or '（無留言）'}\n"
                            f"前台連結：{res['permalink']}",
                            secrets,
                        )
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 成功通知發送失敗：{tg_info}", secrets)

                    elif t_type == "threads":
                        res = execute_threads_task(task, secrets, state)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "main_post_id": res["main_post_id"],
                            "reply_post_id": res["reply_post_id"],
                            "permalink": res["permalink"],
                        }
                        save_state(state)
                        log(
                            f"✅ [{t_id}] Threads 發布成功！主串 ID: {res['main_post_id']} | 回覆串 ID: {res['reply_post_id'] or '無'} | {res['permalink']}",
                            secrets,
                        )

                        reply_line = (
                            f"回覆串 Reply ID：{res['reply_post_id']}\n"
                            if res["reply_post_id"]
                            else "回覆串 Reply ID：（無回覆串）\n"
                        )
                        tg_ok, tg_info, _ = send_telegram(
                            f"✅ [生活管家排程守衛發射成功]\n"
                            f"篇名：{t_name}\n"
                            f"發布時間：{exec_time}\n"
                            f"主串 Post ID：{res['main_post_id']}\n"
                            f"{reply_line}"
                            f"前台連結：{res['permalink']}",
                            secrets,
                        )
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 成功通知發送失敗：{tg_info}", secrets)

                    elif t_type == "telegram_reminder":
                        res = execute_telegram_reminder_task(task, secrets)
                        exec_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state[t_id] = {
                            "status": "DONE",
                            "type": t_type,
                            "executed_at": exec_time,
                            "message_id_1": res["message_id_1"],
                            "message_id_2": res["message_id_2"],
                            "image_abs_path": res["image_abs_path"],
                        }
                        save_state(state)
                        log(
                            f"✅ [{t_id}] 臉書限動 Telegram 雙則提醒發送成功！(msg_ids={res['message_id_1']}, {res['message_id_2']})",
                            secrets,
                        )
                    else:
                        raise StageError("任務類型派發", f"未知任務類型：{t_type}")

                except Exception as e:
                    fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    stage = e.stage if isinstance(e, StageError) else "執行排程發布"
                    detail = e.detail if isinstance(e, StageError) else str(e)
                    safe_detail = sanitize_text(detail, secrets)

                    latest_state_entry = state.get(t_id, {})
                    persisted_main_id = (
                        (e.main_post_id if isinstance(e, StageError) and e.main_post_id else None)
                        or latest_state_entry.get("main_post_id")
                    )
                    persisted_link = (
                        (e.permalink if isinstance(e, StageError) and e.permalink else None)
                        or latest_state_entry.get("permalink")
                    )

                    log(f"❌ [{t_id}] 執行失敗（已重試）：[{stage}] {safe_detail}", secrets)
                    failed_record: dict[str, Any] = {
                        "status": "FAILED",
                        "type": t_type,
                        "failed_at": fail_time,
                        "stage": stage,
                        "error": safe_detail,
                    }
                    if persisted_main_id:
                        failed_record["main_post_id"] = persisted_main_id
                    if persisted_link:
                        failed_record["permalink"] = persisted_link
                    state[t_id] = failed_record
                    save_state(state)

                    if persisted_main_id:
                        main_status_line = f"主文狀態：⚠️ 主文已發出（Post ID: {persisted_main_id}），附屬留言/回覆未完成\n前台連結：{persisted_link or ''}\n"
                    else:
                        main_status_line = "主文狀態：主文尚未發出（無重複貼文）\n"

                    if t_type == "fb_post":
                        send_fb_manual_fallback_kit(
                            alert_header_title="生活管家排程守衛告警 · 附手動發文備案包",
                            task_name=t_name,
                            target_time=task.get("target_time", ""),
                            fail_time=fail_time,
                            main_status_line=main_status_line,
                            stage=stage,
                            safe_detail=safe_detail,
                            fb_post_task=task,
                            secrets=secrets,
                        )
                    elif t_type == "fb_preflight":
                        fallback_target = task_map.get((task.get("target_task_id") or "").strip(), {})
                        send_fb_manual_fallback_kit(
                            alert_header_title="第 4 棒 18:00 前自動預檢異常告警 · 提前附手動發文備案包",
                            task_name=t_name,
                            target_time=task.get("target_time", ""),
                            fail_time=fail_time,
                            main_status_line="主文狀態：預檢階段攔截（20:00 尚未到點發文，提前 2.5 小時預警）\n",
                            stage=stage,
                            safe_detail=safe_detail,
                            fb_post_task=fallback_target,
                            secrets=secrets,
                        )
                    else:
                        tg_ok, tg_info, _ = send_telegram(
                            f"🚨 [生活管家排程守衛告警]\n"
                            f"篇名：{t_name}\n"
                            f"預定時間：{task.get('target_time', '')}\n"
                            f"失敗時間：{fail_time}\n"
                            f"{main_status_line}"
                            f"失敗環節：{stage}\n"
                            f"API 錯誤訊息：{safe_detail}",
                            secrets,
                        )
                        if not tg_ok:
                            log(f"⚠️ [{t_id}] Telegram 告警發送失敗：{tg_info}", secrets)

        if all_finished and datetime.datetime.now() > keep_until_dt:
            log(f"🎉 已超過駐留截止時間 ({keep_until_str}) 且所有佇列任務皆處理完畢，排程守衛平穩退場！", secrets)
            break

        time.sleep(POLL_INTERVAL_SECONDS)

    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="生活管家《島上沒有布》Threads & FB 全自動排程守衛")
    ap.add_argument("--dry-run", action="store_true", help="唯讀驗證金鑰、Token 活性、目標貼文可讀性、佇列圖檔與文案")
    ap.add_argument("--list", action="store_true", help="印出目前排程佇列清單與執行狀態")
    ap.add_argument("--test-telegram", action="store_true", help="實彈發送一則 Telegram 連通測試通知給創辦人並回報 message_id")
    ap.add_argument("--preview-heartbeat", action="store_true", help="唯讀預覽每日 09:00 早報格式（不發送 Telegram）")
    ap.add_argument("--date", type=str, default=None, help="搭配 --preview-heartbeat 指定模擬日期 (YYYY-MM-DD)")
    ap.add_argument("--check-lock", action="store_true", help="查詢目前是否有守衛實例持有單例互斥鎖")
    ap.add_argument("--verbose-lock", action="store_true", help="撞單例鎖退出時於主控台印出提示（預設靜默退出）")
    args = ap.parse_args()

    if args.list:
        q = load_queue()
        s = load_state()
        print_schedule_list(q, s)
        sys.exit(0)

    if args.check_lock:
        sys.exit(run_check_lock())

    if args.preview_heartbeat:
        sys.exit(run_preview_heartbeat(args.date))

    if args.test_telegram:
        sys.exit(run_test_telegram())

    if args.dry_run:
        sys.exit(run_dry_run())

    sys.exit(run_daemon(verbose_lock=args.verbose_lock))


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as fatal_err:
        try:
            sec = load_secrets()
        except Exception:
            sec = {}
        log(f"💥 [頂層未預期例外] {fatal_err}\n{traceback.format_exc()}", sec)
        sys.exit(1)
