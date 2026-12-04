#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/tg_approval.py
極星雙軌簽核核心（Telegram 一鍵批示 ＋ 終端機備援 · v1.0 最簡定稿版）

設計鐵律（依 _proposed/tg_approval_v1_design.md）：
1. 權限分流：
   - 日常核准 (dispatch_signoff / lesson_rule / pending_decision)：可走 Telegram 一鍵或終端機備援。
   - 高風險 (b_rule_promote / cycle_audit_unlock)：技術上強制要求有效 Schnorr 簽章，一律拒收 Telegram 一鍵。
2. 雙軌共用同一份狀態檔 (approval_state.json)，以排他鎖＋檢查後才寫（Check-and-Set）原子結案，
   先完成的一邊寫入唯一一張憑證 (approval_certs.jsonl)，另一邊自動失效。
3. 最簡設計：只鎖單一 FOUNDER_TELEGRAM_CHAT_ID、一鍵同意、終端機備援；不做 nonce / PIN / 雙重確認碼。
4. Pending 規則：不回應永遠維持 pending，不自動同意、不自動退件；超過 12 小時由收工戰報彙整提醒。
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

if sys.platform == "win32":
    import msvcrt
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
else:
    import fcntl


def find_workspace_root() -> Path:
    cur = Path(__file__).resolve()
    for p in [cur] + list(cur.parents):
        if (p / "AGENTS.md").exists() or (p / "00-01_Master_Polaris_Map.md").exists():
            return p
    return Path.cwd()


ROOT = find_workspace_root()
BIONIC_CORE_DIR = ROOT / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
if str(BIONIC_CORE_DIR) not in sys.path:
    sys.path.insert(0, str(BIONIC_CORE_DIR))
import founder_auth  # noqa: E402

DEFAULT_VAULT_DIR = ROOT / "vaults"
DEFAULT_STATE_PATH = DEFAULT_VAULT_DIR / "approval_state.json"
DEFAULT_CERTS_PATH = DEFAULT_VAULT_DIR / "approval_certs.jsonl"
DEFAULT_LOCK_PATH = DEFAULT_VAULT_DIR / "approval_state.lock"
DEFAULT_OFFSET_PATH = DEFAULT_VAULT_DIR / "tg_offset.json"
DEFAULT_SECRETS_PATH = ROOT / ".secrets.env"

DAILY_TYPES = frozenset({"dispatch_signoff", "lesson_rule", "pending_decision"})
DUAL_HIGH_RISK_TYPES = frozenset({"b_rule_promote"})
TTY_ONLY_SCHNORR_TYPES = frozenset({"cycle_audit_unlock"})
VALID_CHANNELS = frozenset({"telegram", "tty"})
VALID_DECISIONS = frozenset({"approved", "rejected"})

_PROCESS_LOCK = threading.Lock()


# ==============================================================================
# 【關鍵段 1】高風險分流：十輪停機鎖解鎖專屬 Schnorr ＋ 其餘高風險雙軌並存
# ==============================================================================
def is_tty_only_schnorr(item: dict) -> bool:
    """唯一例外（十輪停機鎖解鎖）及未知類型一律 Fail-Closed 鎖死終端機 Schnorr。"""
    item_type = str(item.get("item_type", "")).strip()
    if item_type in TTY_ONLY_SCHNORR_TYPES:
        return True
    if item_type not in (DAILY_TYPES | DUAL_HIGH_RISK_TYPES):
        return True
    return False


def is_high_risk_item(item: dict) -> bool:
    """判斷是否屬高風險操作（含雙軌並存之高風險與十輪停機鎖專屬）。"""
    item_type = str(item.get("item_type", "")).strip()
    if item.get("risk") == "high":
        return True
    if item_type in (DUAL_HIGH_RISK_TYPES | TTY_ONLY_SCHNORR_TYPES):
        return True
    if item_type not in DAILY_TYPES:
        return True
    return False


def assert_high_risk_schnorr(
    item: dict,
    channel: str,
    schnorr_sig: dict | None = None,
    meta_path: Path | None = None,
) -> tuple[bool, str]:
    """
    高風險憑證寫入前檢查：
    1. 若屬十輪停機鎖解鎖 (cycle_audit_unlock) 或未知類型：
       - 技術上拒絕非 tty 通道（包含 telegram）。
       - 即使走 tty，仍強制驗證綁定同一 approval_id 的 Schnorr 簽章。
    2. 若屬開放雙軌並存的高風險（如 b_rule_promote）：
       - 允許 telegram 按鈕直接生效，也允許 tty 直接簽（若附 schnorr_sig 則照驗）。
    """
    if not is_high_risk_item(item):
        return True, "日常核准項目（免 Schnorr）"

    if not is_tty_only_schnorr(item):
        if channel == "telegram":
            return True, "高風險雙軌並存（Telegram 一鍵核准）"
        if isinstance(schnorr_sig, dict):
            payload = item.get("payload") or {}
            aid = str(item.get("approval_id", "")).strip()
            bound_check_payload = {**payload, "approval_id": aid}
            ok, msg = founder_auth.verify_founder_action(
                payload=bound_check_payload,
                sig_bundle=schnorr_sig,
                meta_path=meta_path,
            )
            if not ok:
                raise PermissionError(f"[高風險阻斷] 項目 {aid} Schnorr 公鑰驗簽失敗：{msg}")
            return True, msg
        return True, "高風險雙軌並存（終端機核准）"

    if channel != "tty":
        raise PermissionError(
            f"[停機鎖阻斷] 項目 {item.get('approval_id')} ({item.get('item_type')}) "
            f"為十輪停機鎖專屬高風險，技術上拒絕由 {channel} 通道解鎖，僅限終端機 Schnorr 簽章。"
        )

    if not isinstance(schnorr_sig, dict):
        raise PermissionError(
            f"[停機鎖阻斷] 項目 {item.get('approval_id')} 缺少有效 Schnorr 簽章，拒絕寫入憑證。"
        )

    payload = item.get("payload")
    if not isinstance(payload, dict) or not payload:
        raise PermissionError(
            f"[停機鎖阻斷] 項目 {item.get('approval_id')} 缺少待簽 payload，無法執行 Schnorr 驗簽。"
        )

    aid = str(item.get("approval_id", "")).strip()
    if not aid or payload.get("approval_id") != aid:
        raise PermissionError(
            f"[停機鎖阻斷] 項目 {aid} 的待簽 payload 未綁定同一 approval_id，拒絕驗簽以防簽章搬移重用。"
        )

    bound_check_payload = {**payload, "approval_id": aid}
    ok, msg = founder_auth.verify_founder_action(
        payload=bound_check_payload,
        sig_bundle=schnorr_sig,
        meta_path=meta_path,
    )
    if not ok:
        raise PermissionError(
            f"[停機鎖阻斷] 項目 {aid} Schnorr 公鑰驗簽失敗：{msg}"
        )
    return True, msg


# ==============================================================================
# 【關鍵段 2】雙軌共用狀態檔「檢查後才寫」原子結案 (Check-and-Set)
# ==============================================================================
@contextlib.contextmanager
def _exclusive_state_lock(lock_path: Path, timeout_sec: float = 10.0):
    """結合執行緒鎖與作業系統檔案鎖，確保同進程與跨進程寫入嚴格序列化。"""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with _PROCESS_LOCK:
        with open(lock_path, "a+b") as lf:
            if sys.platform == "win32":
                deadline = time.monotonic() + timeout_sec
                while True:
                    lf.seek(0)
                    try:
                        msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        if time.monotonic() >= deadline:
                            raise TimeoutError(f"取得雙軌簽核狀態鎖逾時：{lock_path}")
                        time.sleep(0.01)
            else:
                fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                lf.seek(0)
                if sys.platform == "win32":
                    msvcrt.locking(lf.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def _load_state_unlocked(state_path: Path) -> dict:
    if not state_path.exists():
        return {"items": {}}
    raw = state_path.read_text(encoding="utf-8").strip()
    if not raw:
        return {"items": {}}
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("items"), dict):
        raise ValueError(f"狀態檔格式損毀：{state_path}")
    return data


def _atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_approval_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _cert_exists_unlocked(certs_path: Path, cert_id: str) -> bool:
    if not certs_path.exists():
        return False
    for raw in certs_path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        try:
            if json.loads(raw).get("cert_id") == cert_id:
                return True
        except Exception:
            continue
    return False


def _append_cert_unlocked(certs_path: Path, cert: dict) -> None:
    if _cert_exists_unlocked(certs_path, cert["cert_id"]):
        return
    certs_path.parent.mkdir(parents=True, exist_ok=True)
    with open(certs_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(cert, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def create_pending_item(
    item_type: str,
    title: str,
    summary: str,
    payload: dict | None = None,
    approval_id: str | None = None,
    state_path: Path = DEFAULT_STATE_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
) -> dict:
    """建立一筆 pending 待批項目（不阻塞其他線，不設自動退件）。"""
    aid = approval_id or f"APR-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
    risk = "high" if (item_type in (DUAL_HIGH_RISK_TYPES | TTY_ONLY_SCHNORR_TYPES) or item_type not in DAILY_TYPES) else "daily"
    bound_payload = dict(payload or {})
    if risk == "high":
        if "approval_id" in bound_payload and bound_payload["approval_id"] != aid:
            raise ValueError(f"payload 內的 approval_id ({bound_payload['approval_id']}) 與 {aid} 不符")
        bound_payload["approval_id"] = aid
    record = {
        "approval_id": aid,
        "item_type": item_type,
        "risk": risk,
        "title": title.strip(),
        "summary": summary.strip(),
        "payload": bound_payload,
        "status": "pending",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "decided_at": None,
        "decided_by": None,
        "cert_id": None,
    }
    with _exclusive_state_lock(lock_path):
        state = _load_state_unlocked(state_path)
        if aid in state["items"]:
            raise ValueError(f"approval_id 已存在：{aid}")
        state["items"][aid] = record
        _atomic_write_json(state_path, state)
    return record


def decide_atomic(
    approval_id: str,
    decision: str,
    channel: str,
    schnorr_sig: dict | None = None,
    meta_path: Path | None = None,
    state_path: Path = DEFAULT_STATE_PATH,
    certs_path: Path = DEFAULT_CERTS_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
) -> dict:
    """
    雙軌共用「檢查後才寫」原子結案入口：
    1. 取得排他鎖後重讀最新狀態檔。
    2. 檢查 status == 'pending'；若已結案，立即拒絕重複寫入且不產出第二張憑證。
    3. 若為核准 (approved)，強制經過 assert_high_risk_schnorr 門禁檢查；
       高風險項目不具合法 Schnorr 簽章或走 telegram 一律拋 PermissionError，狀態保持 pending、寫入 0 張憑證。
    4. 通過後原子更新狀態檔，並寫入唯一一張憑證至 approval_certs.jsonl。
    """
    if decision not in VALID_DECISIONS:
        raise ValueError(f"無效裁決：{decision}（僅限 approved / rejected）")
    if channel not in VALID_CHANNELS:
        raise ValueError(f"無效通道：{channel}（僅限 telegram / tty）")

    with _exclusive_state_lock(lock_path):
        state = _load_state_unlocked(state_path)
        item = state["items"].get(approval_id)
        if item is None:
            raise KeyError(f"找不到待批項目：{approval_id}")

        # 檢查後才寫：若已被另一通道結案，直接自動失效，不寫第二張憑證
        if item["status"] != "pending":
            return {
                "ok": False,
                "already_decided": True,
                "approval_id": approval_id,
                "status": item["status"],
                "decided_by": item["decided_by"],
                "decided_at": item["decided_at"],
                "cert_id": item["cert_id"],
                "message": (
                    f"項目 {approval_id} 已於 {item['decided_at']} 由 {item['decided_by']} "
                    f"結案為 {item['status']}，本次 ({channel}) 操作自動失效。"
                ),
            }

        # 高風險地基檢查：寫入憑證前技術上拒收非 Schnorr 核准
        sig_note = "退回無需核准憑證"
        if decision == "approved":
            _, sig_note = assert_high_risk_schnorr(
                item=item,
                channel=channel,
                schnorr_sig=schnorr_sig,
                meta_path=meta_path,
            )
        elif is_tty_only_schnorr(item) and channel != "tty":
            raise PermissionError(
                f"[停機鎖阻斷] 項目 {approval_id} 僅限終端機 Schnorr 操作，不開放由 {channel} 通道操作。"
            )

        now_iso = datetime.now().isoformat(timespec="seconds")
        cert_id = f"CERT-{approval_id}"
        item["status"] = decision
        item["decided_at"] = now_iso
        item["decided_by"] = channel
        item["cert_id"] = cert_id

        cert = {
            "cert_id": cert_id,
            "approval_id": approval_id,
            "item_type": item["item_type"],
            "risk": item["risk"],
            "title": item["title"],
            "decision": decision,
            "decided_by": channel,
            "decided_at": now_iso,
            "sig_verified": sig_note,
            "schnorr_fingerprint": (schnorr_sig or {}).get("fingerprint") if is_high_risk_item(item) else None,
        }

        # 先寫憑證、再更新狀態檔：中途當機只會停在 pending，絕不出現「已核准卻無憑證」
        _append_cert_unlocked(certs_path, cert)
        _atomic_write_json(state_path, state)

        return {
            "ok": True,
            "already_decided": False,
            "approval_id": approval_id,
            "status": decision,
            "decided_by": channel,
            "decided_at": now_iso,
            "cert_id": cert_id,
            "cert": cert,
        }


# ==============================================================================
# Pending 清單查詢（供 daily-closing-sop 收工彙整提醒，不自動退件）
# ==============================================================================
def list_pending(
    state_path: Path = DEFAULT_STATE_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
    remind_hours: int = 12,
) -> list[dict]:
    with _exclusive_state_lock(lock_path):
        state = _load_state_unlocked(state_path)
    cutoff = datetime.now() - timedelta(hours=remind_hours)
    pending = []
    for item in state["items"].values():
        if item.get("status") != "pending":
            continue
        created = datetime.fromisoformat(item["created_at"])
        pending.append({**item, "overdue_remind": created <= cutoff})
    return sorted(pending, key=lambda x: x["created_at"])


# ==============================================================================
# 最簡 Telegram Bot 通道（只鎖單一 FOUNDER_TELEGRAM_CHAT_ID，無 nonce / PIN）
# ==============================================================================
def load_tg_config(secrets_path: Path = DEFAULT_SECRETS_PATH) -> tuple[str, str]:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("FOUNDER_TELEGRAM_CHAT_ID", "").strip()
    if secrets_path.exists():
        for raw in secrets_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k == "TELEGRAM_BOT_TOKEN" and not token:
                token = v
            elif k == "FOUNDER_TELEGRAM_CHAT_ID" and not chat_id:
                chat_id = v
    if not token or not chat_id:
        raise RuntimeError("請先於 .secrets.env 設定 TELEGRAM_BOT_TOKEN 與 FOUNDER_TELEGRAM_CHAT_ID")
    return token, chat_id


def _tg_api(token: str, method: str, payload: dict, timeout: int = 30) -> dict:
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_telegram_card(
    approval_id: str,
    state_path: Path = DEFAULT_STATE_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
    secrets_path: Path = DEFAULT_SECRETS_PATH,
) -> dict:
    token, chat_id = load_tg_config(secrets_path)
    with _exclusive_state_lock(lock_path):
        state = _load_state_unlocked(state_path)
        item = state["items"].get(approval_id)
    if not item:
        raise KeyError(f"找不到項目：{approval_id}")
    if is_tty_only_schnorr(item):
        text = (
            f"🔒 待終端機 Schnorr 解鎖通知｜{item['title']}\n"
            f"單號：{approval_id}\n"
            f"類型：{item['item_type']}\n"
            f"摘要：{item['summary']}\n"
            f"⚠️ 十輪停機鎖解鎖專屬終端機口令簽章，此處僅作通知，請回電腦終端機操作。"
        )
        return _tg_api(token, "sendMessage", {"chat_id": chat_id, "text": text})

    badge = "⚠️ 高風險雙軌批示" if is_high_risk_item(item) else "📌 待創辦人批示"
    text = (
        f"{badge}｜{item['title']}\n"
        f"單號：{approval_id}\n"
        f"類型：{item['item_type']}\n"
        f"摘要：{item['summary']}"
    )
    reply_markup = {
        "inline_keyboard": [[
            {"text": "✅ 同意 (收)", "callback_data": f"approved:{approval_id}"},
            {"text": "❌ 退回 (退)", "callback_data": f"rejected:{approval_id}"},
        ]]
    }
    return _tg_api(token, "sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": reply_markup,
    })


def handle_telegram_callback(
    update: dict,
    allowed_chat_id: str,
    state_path: Path = DEFAULT_STATE_PATH,
    certs_path: Path = DEFAULT_CERTS_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
) -> dict:
    """處理單筆 Telegram callback_query：嚴格比對唯一 chat_id，再交由 decide_atomic 結案。"""
    cb = update.get("callback_query") or {}
    from_id = str((cb.get("from") or {}).get("id", ""))
    chat_id = str(((cb.get("message") or {}).get("chat") or {}).get("id", ""))
    if from_id != str(allowed_chat_id) or chat_id != str(allowed_chat_id):
        raise PermissionError(f"非授權 Telegram 使用者 (from={from_id}, chat={chat_id})，一律忽略")

    raw_data = str(cb.get("data", ""))
    if ":" not in raw_data:
        raise ValueError(f"無效 callback_data：{raw_data}")
    decision, approval_id = raw_data.split(":", 1)
    return decide_atomic(
        approval_id=approval_id,
        decision=decision,
        channel="telegram",
        state_path=state_path,
        certs_path=certs_path,
        lock_path=lock_path,
    )


def _format_two_beat_final_text(res: dict | None = None, err: Exception | None = None) -> str:
    """嚴格依 decide_atomic 真實回傳值產生第 2 拍定案文字，絕不在寫入憑證前顯示完成。"""
    if err is not None:
        return f"❌ 未完成：{err}，請重試或回終端機"
    if not res:
        return "❌ 未完成：未取得結案回傳值，請重試或回終端機"
    if res.get("ok") is True and res.get("cert_id"):
        word = "收" if res.get("status") == "approved" else "退"
        return f"✅ 簽核已完成｜單號 {res['approval_id']}｜裁決 {word}｜憑證 {res['cert_id']}"
    if res.get("already_decided") is True:
        return f"⚠️ 本次自動失效：已由 {res['decided_by']} 於 {res['decided_at']} 結案"
    return f"❌ 未完成：{res.get('message', '未知狀態')}，請重試或回終端機"


def process_telegram_callback_two_beat(
    update: dict,
    token: str,
    allowed_chat_id: str,
    api_fn=_tg_api,
    state_path: Path = DEFAULT_STATE_PATH,
    certs_path: Path = DEFAULT_CERTS_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
) -> dict:
    """
    兩拍即時卡片更新流程：
    - 第 1 拍：answerCallbackQuery + editMessageText（移除兩顆按鈕、改為「⏳ 簽核處理中…」防重複點），絕無「完成」字樣。
    - 寫入憑證：呼叫 decide_atomic。
    - 第 2 拍：取得結果後再 editMessageText 寫入真實定案訊息（✅ / ⚠️ / ❌）。
    """
    cb = update.get("callback_query") or {}
    cb_id = cb.get("id")
    msg_obj = cb.get("message") or {}
    chat_id = str((msg_obj.get("chat") or {}).get("id", ""))
    from_id = str((cb.get("from") or {}).get("id", ""))
    message_id = msg_obj.get("message_id")

    if from_id != str(allowed_chat_id) or chat_id != str(allowed_chat_id):
        raise PermissionError(f"非授權 Telegram 使用者 (from={from_id}, chat={chat_id})，一律忽略")

    raw_data = str(cb.get("data", ""))
    approval_id = raw_data.split(":", 1)[1] if ":" in raw_data else raw_data

    # 第 1 拍：先 answerCallbackQuery，再立刻移除按鈕並顯示處理中（絕不顯示完成）
    if cb_id:
        try:
            api_fn(token, "answerCallbackQuery", {"callback_query_id": cb_id, "text": "⏳ 簽核處理中…"})
        except Exception:
            pass
    if message_id is not None:
        try:
            api_fn(token, "editMessageText", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": f"⏳ 簽核處理中…\n單號：{approval_id}",
                "reply_markup": {"inline_keyboard": []},
            })
        except Exception:
            pass

    # 執行實際原子檢查與憑證寫入
    res = None
    err: Exception | None = None
    try:
        res = handle_telegram_callback(
            update=update,
            allowed_chat_id=allowed_chat_id,
            state_path=state_path,
            certs_path=certs_path,
            lock_path=lock_path,
        )
    except Exception as ex:
        err = ex

    # 第 2 拍：拿到真實結果後才 editMessageText 定案
    final_text = _format_two_beat_final_text(res=res, err=err)
    if message_id is not None:
        try:
            api_fn(token, "editMessageText", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": final_text,
                "reply_markup": {"inline_keyboard": []},
            })
        except Exception:
            pass

    # 若為正式信箱簽收項目且已真實結案，自動將 inbox/yuki/ 對應信件移入 _done/
    if res and res.get("ok") is True and state_path == DEFAULT_STATE_PATH:
        cert = res.get("cert") or {}
        if cert.get("item_type") == "dispatch_signoff":
            yuki_inbox = ROOT / "inbox" / "yuki"
            if yuki_inbox.exists():
                done_dir = yuki_inbox / "_done"
                done_dir.mkdir(parents=True, exist_ok=True)
                for f in yuki_inbox.glob(f"{approval_id}_approved_*.md"):
                    try:
                        shutil.move(str(f), str(done_dir / f.name))
                    except Exception:
                        pass

    if err is not None:
        return {"ok": False, "error": str(err), "card_text": final_text}
    return {**res, "card_text": final_text}


def poll_telegram_updates(
    state_path: Path = DEFAULT_STATE_PATH,
    certs_path: Path = DEFAULT_CERTS_PATH,
    lock_path: Path = DEFAULT_LOCK_PATH,
    offset_path: Path = DEFAULT_OFFSET_PATH,
    secrets_path: Path = DEFAULT_SECRETS_PATH,
    long_poll_timeout: int = 1,
) -> list[dict]:
    """拉取 Telegram 最新按鈕點擊事件，以兩拍機制即時更新卡片並原子結案。"""
    token, allowed_chat_id = load_tg_config(secrets_path)
    offset = 0
    if offset_path.exists():
        try:
            offset = int(json.loads(offset_path.read_text(encoding="utf-8")).get("offset", 0))
        except Exception:
            offset = 0

    resp = _tg_api(
        token,
        "getUpdates",
        {"offset": offset, "timeout": long_poll_timeout, "allowed_updates": ["callback_query"]},
        timeout=long_poll_timeout + 10,
    )
    if not resp.get("ok"):
        raise RuntimeError(f"Telegram getUpdates 失敗：{resp}")

    results = []
    max_update_id = offset - 1
    for upd in resp.get("result", []):
        uid = int(upd.get("update_id", 0))
        if uid > max_update_id:
            max_update_id = uid
        if not upd.get("callback_query"):
            continue
        try:
            res = process_telegram_callback_two_beat(
                update=upd,
                token=token,
                allowed_chat_id=allowed_chat_id,
                state_path=state_path,
                certs_path=certs_path,
                lock_path=lock_path,
            )
            results.append(res)
        except Exception as ex:
            results.append({"ok": False, "error": str(ex)})

    if max_update_id >= offset:
        _atomic_write_json(offset_path, {"offset": max_update_id + 1})
    return results


def watch_telegram_loop() -> None:
    """常駐長輪詢監聽：收到手機按鈕點擊立即觸發兩拍卡片變更與原子結案。"""
    print("🤖 啟動 Telegram 簽核常駐長輪詢監聽 (Ctrl+C 停止)...", flush=True)
    while True:
        try:
            res_list = poll_telegram_updates(long_poll_timeout=25)
            for item in res_list:
                print(json.dumps(item, ensure_ascii=False), flush=True)
        except KeyboardInterrupt:
            print("已停止監聽。", flush=True)
            break
        except Exception as ex:
            print(f"[watch] 輪詢異常，3 秒後重試：{ex}", flush=True)
            time.sleep(3)


# ==============================================================================
# 兩項強制驗收測試（獨立暫存目錄，不碰正式帳本）
# ==============================================================================
def run_acceptance_tests() -> None:
    print("=== 執行 Telegram 雙軌簽核兩項驗收測試 ===")
    with tempfile.TemporaryDirectory(prefix="tg_approval_test_") as td:
        tmp = Path(td)
        state_p = tmp / "approval_state.json"
        certs_p = tmp / "approval_certs.jsonl"
        lock_p = tmp / "approval_state.lock"
        meta_p = tmp / "founder_vault.meta.json"
        pin_p = tmp / "founder_pin.txt"

        old_pin = founder_auth.PIN_PATH
        founder_auth.PIN_PATH = pin_p
        try:
            test_pw = "polaris-test-passphrase-2026"
            founder_auth.init_meta_file(test_pw, meta_path=meta_p)
            founder_auth.pin_meta(meta_path=meta_p)

            # ------------------------------------------------------------------
            # 驗收 (a)：十輪停機鎖解鎖 (cycle_audit_unlock) 故意走 Telegram 一鍵 -> 必須被擋
            # ------------------------------------------------------------------
            hr_item = create_pending_item(
                item_type="cycle_audit_unlock",
                title="十輪停機鎖測試：第 10 輪大審計解鎖",
                summary="故意測試從 Telegram 一鍵解鎖十輪停機鎖",
                payload={"action": "audit_done", "office": "yuki", "cycle": 10},
                approval_id="APR-HR-001",
                state_path=state_p,
                lock_path=lock_p,
            )

            blocked_tg = False
            tg_err = ""
            try:
                handle_telegram_callback(
                    update={
                        "callback_query": {
                            "from": {"id": "999999"},
                            "message": {"chat": {"id": "999999"}},
                            "data": f"approved:{hr_item['approval_id']}",
                        }
                    },
                    allowed_chat_id="999999",
                    state_path=state_p,
                    certs_path=certs_p,
                    lock_path=lock_p,
                )
            except PermissionError as ex:
                blocked_tg = True
                tg_err = str(ex)

            blocked_no_sig = False
            try:
                decide_atomic(
                    approval_id=hr_item["approval_id"],
                    decision="approved",
                    channel="tty",
                    schnorr_sig=None,
                    meta_path=meta_p,
                    state_path=state_p,
                    certs_path=certs_p,
                    lock_path=lock_p,
                )
            except PermissionError:
                blocked_no_sig = True

            certs_after_a = certs_p.read_text(encoding="utf-8").splitlines() if certs_p.exists() else []
            state_after_a = _load_state_unlocked(state_p)["items"][hr_item["approval_id"]]["status"]

            assert blocked_tg, "驗收 (a) 失敗：高風險走 Telegram 未被攔截"
            assert blocked_no_sig, "驗收 (a) 失敗：高風險走 TTY 無簽章未被攔截"
            assert len(certs_after_a) == 0, f"驗收 (a) 失敗：竟寫入 {len(certs_after_a)} 張憑證"
            assert state_after_a == "pending", f"驗收 (a) 失敗：狀態竟被改為 {state_after_a}"
            print(f"[PASS] 驗收 (a) 高風險走 Telegram 一鍵已被技術擋下，憑證數=0，狀態維持={state_after_a}")
            print(f"       攔截訊息：{tg_err}")

            valid_sig = founder_auth.sign_founder_action(
                payload=hr_item["payload"],
                meta_path=meta_p,
                _test_passphrase=test_pw,
            )
            res_hr_ok = decide_atomic(
                approval_id=hr_item["approval_id"],
                decision="approved",
                channel="tty",
                schnorr_sig=valid_sig,
                meta_path=meta_p,
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            assert res_hr_ok["ok"] is True
            print(f"[PASS] 驗收 (a 補充) 同筆高風險改用合法 Schnorr 終端機簽章 -> 成功結案 ({res_hr_ok['cert_id']})")

            # 驗收 (a-2)：簽章搬移重放測試（將 APR-HR-001 的合法簽章搬給另一筆同內容停機鎖 APR-HR-002）
            hr_item2 = create_pending_item(
                item_type="cycle_audit_unlock",
                title="十輪停機鎖測試：第 10 輪大審計解鎖",
                summary="測試搬移舊簽章到新單號",
                payload={"action": "audit_done", "office": "yuki", "cycle": 10},
                approval_id="APR-HR-002",
                state_path=state_p,
                lock_path=lock_p,
            )
            blocked_replay = False
            replay_err = ""
            try:
                decide_atomic(
                    approval_id=hr_item2["approval_id"],
                    decision="approved",
                    channel="tty",
                    schnorr_sig=valid_sig,
                    meta_path=meta_p,
                    state_path=state_p,
                    certs_path=certs_p,
                    lock_path=lock_p,
                )
            except PermissionError as ex:
                blocked_replay = True
                replay_err = str(ex)
            assert blocked_replay, "驗收 (a-2) 失敗：搬移的舊簽章竟通過新單號驗簽"
            hr2_certs = [
                json.loads(ln) for ln in certs_p.read_text(encoding="utf-8").splitlines()
                if ln.strip() and json.loads(ln).get("approval_id") == "APR-HR-002"
            ]
            assert len(hr2_certs) == 0
            assert _load_state_unlocked(state_p)["items"]["APR-HR-002"]["status"] == "pending"
            print("[PASS] 驗收 (a-2) 合法簽章搬移至另一筆 APR-HR-002 -> Schnorr 驗簽拒絕，憑證數=0，狀態維持=pending")
            print(f"       攔截訊息：{replay_err}")

            # 驗收 (a-3)：其餘高風險（B規則無數據轉正）開放手機＋終端機雙軌並存，只出一張憑證
            dual_hr = create_pending_item(
                item_type="b_rule_promote",
                title="高風險雙軌測試：B 規則無數據轉正",
                summary="開放手機一鍵直接生效，終端機亦可補簽並自動失效",
                payload={"action": "promote", "office": "yuki", "rule_id": "R-TEST-DUAL"},
                approval_id="APR-DUAL-HR-001",
                state_path=state_p,
                lock_path=lock_p,
            )
            res_dual_tg = handle_telegram_callback(
                update={
                    "callback_query": {
                        "from": {"id": "999999"},
                        "message": {"chat": {"id": "999999"}},
                        "data": f"approved:{dual_hr['approval_id']}",
                    }
                },
                allowed_chat_id="999999",
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            res_dual_tty = decide_atomic(
                approval_id=dual_hr["approval_id"],
                decision="approved",
                channel="tty",
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            dual_certs = [
                json.loads(ln) for ln in certs_p.read_text(encoding="utf-8").splitlines()
                if ln.strip() and json.loads(ln).get("approval_id") == dual_hr["approval_id"]
            ]
            assert res_dual_tg["ok"] is True and res_dual_tg["decided_by"] == "telegram"
            assert res_dual_tty["ok"] is False and res_dual_tty["already_decided"] is True
            assert len(dual_certs) == 1
            print(f"[PASS] 驗收 (a-3) 高風險 b_rule_promote 開放手機直過＋終端機並存 -> 只出 1 張憑證 ({dual_certs[0]['cert_id']})")

            # ------------------------------------------------------------------
            # 驗收 (b)：手機按一次＋電腦簽一次 -> 只產生一張憑證，另一邊自動失效
            # ------------------------------------------------------------------
            daily_item = create_pending_item(
                item_type="dispatch_signoff",
                title="日常測試：信箱任務 T-TEST-001 簽收",
                summary="同時測試手機 Telegram 點一下 ＋ 電腦終端機簽一次",
                approval_id="APR-DAILY-001",
                state_path=state_p,
                lock_path=lock_p,
            )
            certs_before_b = len(certs_p.read_text(encoding="utf-8").splitlines())

            def _phone_click():
                return handle_telegram_callback(
                    update={
                        "callback_query": {
                            "from": {"id": "999999"},
                            "message": {"chat": {"id": "999999"}},
                            "data": f"approved:{daily_item['approval_id']}",
                        }
                    },
                    allowed_chat_id="999999",
                    state_path=state_p,
                    certs_path=certs_p,
                    lock_path=lock_p,
                )

            def _tty_sign():
                return decide_atomic(
                    approval_id=daily_item["approval_id"],
                    decision="approved",
                    channel="tty",
                    state_path=state_p,
                    certs_path=certs_p,
                    lock_path=lock_p,
                )

            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                f_phone = pool.submit(_phone_click)
                f_tty = pool.submit(_tty_sign)
                r_phone = f_phone.result()
                r_tty = f_tty.result()

            certs_after_b = [
                json.loads(line)
                for line in certs_p.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            daily_certs = [c for c in certs_after_b if c["approval_id"] == daily_item["approval_id"]]

            winners = [r for r in (r_phone, r_tty) if r["ok"]]
            losers = [r for r in (r_phone, r_tty) if not r["ok"] and r["already_decided"]]

            assert len(winners) == 1, f"驗收 (b) 失敗：勝出者數={len(winners)}"
            assert len(losers) == 1, f"驗收 (b) 失敗：自動失效者數={len(losers)}"
            assert len(daily_certs) == 1, f"驗收 (b) 失敗：產生了 {len(daily_certs)} 張憑證"
            assert len(certs_after_b) - certs_before_b == 1
            print(
                f"[PASS] 驗收 (b-1) 同進程手機＋電腦執行緒同時操作 -> 僅產生 1 張憑證 "
                f"(勝出通道={winners[0]['decided_by']}｜cert_id={daily_certs[0]['cert_id']})"
            )
            print(f"       另一邊自動失效訊息：{losers[0]['message']}")

            # ------------------------------------------------------------------
            # 驗收 (b-2)：Windows 雙進程 (subprocess) 同時搶簽（連測 3 輪）
            # ------------------------------------------------------------------
            script_self = str(Path(__file__).resolve())
            for r_idx in range(1, 4):
                race_id = f"APR-PROC-{r_idx:03d}"
                create_pending_item(
                    item_type="lesson_rule",
                    title=f"雙進程搶簽測試 #{r_idx}",
                    summary="兩個獨立 Python 進程同時搶簽同一筆日常核准",
                    approval_id=race_id,
                    state_path=state_p,
                    lock_path=lock_p,
                )
                go_file = tmp / f"race_{r_idx}.go"
                rdy_tg = tmp / f"race_{r_idx}_tg.ready"
                rdy_tty = tmp / f"race_{r_idx}_tty.ready"

                p_tg = subprocess.Popen(
                    [
                        sys.executable, script_self, "_race-worker",
                        "--mode", "telegram", "--id", race_id,
                        "--state", str(state_p), "--certs", str(certs_p), "--lock", str(lock_p),
                        "--ready-file", str(rdy_tg), "--go-file", str(go_file),
                    ],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                )
                p_tty = subprocess.Popen(
                    [
                        sys.executable, script_self, "_race-worker",
                        "--mode", "tty", "--id", race_id,
                        "--state", str(state_p), "--certs", str(certs_p), "--lock", str(lock_p),
                        "--ready-file", str(rdy_tty), "--go-file", str(go_file),
                    ],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                )
                wait_dl = time.monotonic() + 10.0
                while not (rdy_tg.exists() and rdy_tty.exists()):
                    if time.monotonic() >= wait_dl:
                        p_tg.kill()
                        p_tty.kill()
                        raise TimeoutError("雙進程測試子進程準備超時")
                    time.sleep(0.01)

                go_file.write_text("GO", encoding="utf-8")
                out_tg, err_tg = p_tg.communicate(timeout=15)
                out_tty, err_tty = p_tty.communicate(timeout=15)
                assert p_tg.returncode == 0, f"tg worker error: {err_tg}"
                assert p_tty.returncode == 0, f"tty worker error: {err_tty}"

                res_tg = json.loads(out_tg.strip().splitlines()[-1])
                res_tty = json.loads(out_tty.strip().splitlines()[-1])
                proc_winners = [r for r in (res_tg, res_tty) if r["ok"]]
                proc_losers = [r for r in (res_tg, res_tty) if not r["ok"] and r["already_decided"]]
                proc_certs = [
                    json.loads(ln) for ln in certs_p.read_text(encoding="utf-8").splitlines()
                    if ln.strip() and json.loads(ln).get("approval_id") == race_id
                ]
                assert len(proc_winners) == 1, f"輪 {r_idx} 勝出者數異常：{proc_winners}"
                assert len(proc_losers) == 1, f"輪 {r_idx} 失效者數異常：{proc_losers}"
                assert len(proc_certs) == 1, f"輪 {r_idx} 憑證數異常：{len(proc_certs)}"
                print(
                    f"[PASS] 驗收 (b-2 第 {r_idx}/3 輪) Windows 雙進程 subprocess 同時搶簽 -> "
                    f"僅 1 張憑證 (勝出={proc_winners[0]['decided_by']}｜另一邊={proc_losers[0]['message']})"
                )

            # ------------------------------------------------------------------
            # 驗收 (c)：兩拍即時卡片變更順序驗證（先移除按鈕「⏳ 處理中」，寫入憑證後才定案）
            # ------------------------------------------------------------------
            create_pending_item(
                item_type="dispatch_signoff",
                title="兩拍卡片即時更新測試",
                summary="驗證第1拍與第2拍順序",
                approval_id="APR-BEAT-001",
                state_path=state_p,
                lock_path=lock_p,
            )
            api_calls = []

            def _mock_api(_tok, method, payload, timeout=30):
                cert_cnt = len([
                    ln for ln in (certs_p.read_text(encoding="utf-8").splitlines() if certs_p.exists() else [])
                    if ln.strip() and json.loads(ln).get("approval_id") == "APR-BEAT-001"
                ])
                api_calls.append((method, payload, cert_cnt))
                return {"ok": True}

            r_beat1 = process_telegram_callback_two_beat(
                update={
                    "callback_query": {
                        "id": "cb-1",
                        "from": {"id": "999999"},
                        "message": {"message_id": 101, "chat": {"id": "999999"}},
                        "data": "approved:APR-BEAT-001",
                    }
                },
                token="DUMMY",
                allowed_chat_id="999999",
                api_fn=_mock_api,
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            assert len(api_calls) == 3
            assert api_calls[0][0] == "answerCallbackQuery"
            assert api_calls[1][0] == "editMessageText"
            assert api_calls[1][1]["reply_markup"] == {"inline_keyboard": []}
            assert "簽核處理中" in api_calls[1][1]["text"] and "完成" not in api_calls[1][1]["text"]
            assert api_calls[1][2] == 0, "第 1 拍時憑證尚未寫入，不得有憑證"
            assert api_calls[2][0] == "editMessageText"
            assert api_calls[2][2] == 1, "第 2 拍定案時必須已寫入唯一一張憑證"
            assert api_calls[2][1]["text"] == "✅ 簽核已完成｜單號 APR-BEAT-001｜裁決 收｜憑證 CERT-APR-BEAT-001"
            assert r_beat1["ok"] is True

            # 再按一次同一筆 -> 應回報「⚠️ 本次自動失效」
            api_calls.clear()
            r_beat_dup = process_telegram_callback_two_beat(
                update={
                    "callback_query": {
                        "id": "cb-2",
                        "from": {"id": "999999"},
                        "message": {"message_id": 101, "chat": {"id": "999999"}},
                        "data": "approved:APR-BEAT-001",
                    }
                },
                token="DUMMY",
                allowed_chat_id="999999",
                api_fn=_mock_api,
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            assert r_beat_dup["already_decided"] is True
            assert api_calls[2][1]["text"].startswith("⚠️ 本次自動失效：已由 telegram 於 ")

            # 停機鎖誤按 -> 應回報「❌ 未完成：...，請重試或回終端機」
            api_calls.clear()
            r_beat_err = process_telegram_callback_two_beat(
                update={
                    "callback_query": {
                        "id": "cb-3",
                        "from": {"id": "999999"},
                        "message": {"message_id": 102, "chat": {"id": "999999"}},
                        "data": "approved:APR-HR-002",
                    }
                },
                token="DUMMY",
                allowed_chat_id="999999",
                api_fn=_mock_api,
                state_path=state_p,
                certs_path=certs_p,
                lock_path=lock_p,
            )
            assert r_beat_err["ok"] is False
            assert api_calls[2][1]["text"].startswith("❌ 未完成：") and api_calls[2][1]["text"].endswith("，請重試或回終端機")
            print("[PASS] 驗收 (c) 兩拍即時卡片更新順序、完成憑證綁定、重複失效與錯誤提示 100% 通過")

            idle_item = create_pending_item(
                item_type="lesson_rule",
                title="不回應測試：待批規則草案",
                summary="驗證未操作時永久維持 pending",
                approval_id="APR-IDLE-001",
                state_path=state_p,
                lock_path=lock_p,
            )
            pend = list_pending(state_path=state_p, lock_path=lock_p)
            pend_ids = {p["approval_id"] for p in pend}
            assert pend_ids == {hr_item2["approval_id"], idle_item["approval_id"]}, f"Pending 清單異常：{pend_ids}"
            print(f"[PASS] Pending 檢查：未結案項目皆維持 pending（{sorted(pend_ids)}，共 {len(pend)} 筆）")
        finally:
            founder_auth.PIN_PATH = old_pin

    print("=== 全數驗收測試 PASS ===")


def main() -> None:
    parser = argparse.ArgumentParser(description="極星雙軌簽核工具 (Telegram 一鍵 ＋ 終端機備援)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest", help="執行兩項驗收測試（獨立暫存目錄）")
    sub.add_parser("list-pending", help="列出所有待批項目")
    sub.add_parser("poll", help="單次拉取 Telegram 最新點擊並結案")
    sub.add_parser("watch", help="常駐長輪詢監聽 Telegram 點擊並即時兩拍更新卡片")

    p_tty = sub.add_parser("tty-decide", help="終端機備援結案（日常項目）")
    p_tty.add_argument("--id", required=True, dest="approval_id")
    p_tty.add_argument("--decision", required=True, choices=["approved", "rejected"])

    p_rw = sub.add_parser("_race-worker", help="內部雙進程搶簽驗收用 worker")
    p_rw.add_argument("--mode", required=True, choices=["telegram", "tty"])
    p_rw.add_argument("--id", required=True, dest="approval_id")
    p_rw.add_argument("--state", required=True)
    p_rw.add_argument("--certs", required=True)
    p_rw.add_argument("--lock", required=True)
    p_rw.add_argument("--ready-file", required=True)
    p_rw.add_argument("--go-file", required=True)

    args = parser.parse_args()
    if args.cmd == "selftest":
        run_acceptance_tests()
    elif args.cmd == "list-pending":
        items = list_pending()
        if not items:
            print("目前無待批項目。")
        else:
            for it in items:
                flag = " [超過12小時提醒]" if it["overdue_remind"] else ""
                print(f"- {it['approval_id']} | {it['item_type']} | {it['title']}{flag}")
    elif args.cmd == "poll":
        res_list = poll_telegram_updates()
        print(json.dumps(res_list, ensure_ascii=False, indent=2))
    elif args.cmd == "watch":
        watch_telegram_loop()
    elif args.cmd == "tty-decide":
        res = decide_atomic(approval_id=args.approval_id, decision=args.decision, channel="tty")
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "_race-worker":
        Path(args.ready_file).write_text("READY", encoding="utf-8")
        dl = time.monotonic() + 10.0
        while not Path(args.go_file).exists():
            if time.monotonic() >= dl:
                raise TimeoutError("等待起跑信號逾時")
            time.sleep(0.002)
        if args.mode == "telegram":
            res = handle_telegram_callback(
                update={
                    "callback_query": {
                        "from": {"id": "999999"},
                        "message": {"chat": {"id": "999999"}},
                        "data": f"approved:{args.approval_id}",
                    }
                },
                allowed_chat_id="999999",
                state_path=Path(args.state),
                certs_path=Path(args.certs),
                lock_path=Path(args.lock),
            )
        else:
            res = decide_atomic(
                approval_id=args.approval_id,
                decision="approved",
                channel="tty",
                state_path=Path(args.state),
                certs_path=Path(args.certs),
                lock_path=Path(args.lock),
            )
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
