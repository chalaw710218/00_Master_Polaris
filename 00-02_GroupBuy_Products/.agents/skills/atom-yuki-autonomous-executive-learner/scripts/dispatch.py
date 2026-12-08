"""雪的派工帳本 (dispatch.py · Master v6.5 中性信任錨與反盲簽版 + 第一期閣員信箱迴圈)

雪每次分派由程式寫入帳本並投遞任務信至被指派閣員信箱；
第一期（單線）流程：派工 → 閣員交件至戴明信箱 → 戴明四道審查（過轉雪候簽收／退回原作者信箱）→ 處理完信件移至各自 _done/。
結果訊號依然只有「創辦人以口令簽章的簽收詞」：
收 / 退 / 改派:<閣員代號>

設計重點
  1. 信任錨中性化：金鑰推導與公鑰存儲統一採用母版中性之 `bionic_core/vaults/founder_vault.meta.json`。
  2. 帳本 Append-Only，每筆帶 prev/hash（雜湊鏈），中途竄改會被偵測。
  3. 簽收以 HMAC-SHA256 簽章，金鑰由創辦人口令推導；口令不落地、不進環境變數。
  4. init / signoff / stats / export-verified 一律要求真實終端機；agent 的非互動環境會被拒絕。
  5. export-verified：印出待匯出結案明細（反盲簽），由創辦人簽署附帶 Schnorr+HMAC 之 `founder_sig` 供母版 route 驗算。
  6. status 命令若偵測雜湊鏈斷裂或竄改，立即回傳 Exit Code 1。
  7. 閣員信箱迴圈（第一期單線）：所有信件採 UTF-8、符合《00-00 格式規範》檔頭，每封信寫入帳本帶同一 task_id，處理完移至 _done/ 絕不刪除。
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import hmac
import importlib.util
import json
import re
import secrets
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

VAULT_DIR = Path(__file__).resolve().parent.parent / "vaults"
META_PATH: Path | None = None
INBOX_DIR: Path | None = None
BIONIC_CORE_DIR = Path(__file__).resolve().parent.parent.parent / "bionic-learning-system" / "bionic_core"
if str(BIONIC_CORE_DIR) not in sys.path:
    sys.path.insert(0, str(BIONIC_CORE_DIR))
import founder_auth  # noqa: E402

ROSTER = {"kage", "taylor", "josef", "deming", "abacus", "falcon",
          "linus", "neo", "ada", "raven", "meow"}
MAILBOXES = ROSTER | {"yuki"}
SIGN_RE = re.compile(r"^(收|退|改派:([a-z]+))$")
PBKDF2_ITER = 200_000
MIN_N = 5
ZERO = "0" * 64


def _find_workspace_root() -> Path:
    cur = Path(__file__).resolve()
    for p in [cur] + list(cur.parents):
        if (p / "AGENTS.md").exists() or (p / "00-01_Master_Polaris_Map.md").exists():
            return p
    return Path(__file__).resolve().parents[4]


def _inbox_root() -> Path:
    return INBOX_DIR or (_find_workspace_root() / "inbox")


def _deming_auditor_path() -> Path:
    return (
        _find_workspace_root()
        / "00-00_Gamification_Engine"
        / "Office_of_the_CQO_Deming"
        / "scripts"
        / "three_gates_auditor.py"
    )


def _ledger() -> Path:
    return VAULT_DIR / "yuki_dispatch.jsonl"


def _meta() -> Path:
    return META_PATH or founder_auth.DEFAULT_META_PATH


def _verified_samples_path() -> Path:
    return VAULT_DIR / "yuki_verified_route_samples.jsonl"


def _lessons_path() -> Path:
    return VAULT_DIR / "lessons.jsonl"


def read_lessons() -> list[dict]:
    p = _lessons_path()
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _write_lessons(rows: list[dict]) -> None:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    with open(_lessons_path(), "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _record_lesson_on_reject(task_id: str, round_no: int, author: str, category: str, reason: str) -> dict:
    rows = read_lessons()
    today = datetime.now().strftime("%Y-%m-%d")
    prefix = f"L-{datetime.now().strftime('%Y%m%d')}-"
    seq = sum(1 for r in rows if str(r.get("lesson_id", "")).startswith(prefix)) + 1
    entry = {
        "lesson_id": f"{prefix}{seq:03d}",
        "task_id": task_id,
        "round": round_no,
        "author": author,
        "category": category,
        "reason": reason.strip(),
        "date": today,
        "status": "待解決",
        "fix_note": "",
        "resolved_date": "",
        "resolved_round": None,
    }
    rows.append(entry)
    _write_lessons(rows)
    return entry


def _resolve_lessons_on_pass(task_id: str, resolved_round: int, fix_note: str) -> list[str]:
    rows = read_lessons()
    today = datetime.now().strftime("%Y-%m-%d")
    resolved_ids: list[str] = []
    changed = False
    for r in rows:
        if r.get("task_id") == task_id and r.get("status") == "待解決":
            r["status"] = "已解決"
            r["fix_note"] = fix_note.strip()
            r["resolved_date"] = today
            r["resolved_round"] = resolved_round
            resolved_ids.append(r.get("lesson_id", ""))
            changed = True
    if changed:
        _write_lessons(rows)
    return resolved_ids


def _canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _rel_path(p: Path) -> str:
    root = _find_workspace_root()
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(p)


def read_events() -> list[dict]:
    p = _ledger()
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def append_event(ev: dict) -> dict:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    events = read_events()
    prev = events[-1]["hash"] if events else ZERO
    body = {"ts": _now(), **ev, "prev": prev}
    body["hash"] = _h(_canon(body))
    with open(_ledger(), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def verify_chain(events: list[dict] | None = None) -> tuple[bool, str]:
    events = read_events() if events is None else events
    prev = ZERO
    for i, e in enumerate(events):
        body = {k: v for k, v in e.items() if k != "hash"}
        if body.get("prev") != prev:
            return False, f"第 {i + 1} 筆 prev 不連續"
        if _h(_canon(body)) != e.get("hash"):
            return False, f"第 {i + 1} 筆內容與雜湊不符"
        prev = e["hash"]
    return True, f"鏈完整（{len(events)} 筆）"


def init_vault(passphrase: str, meta_target: Path | None = None) -> None:
    mp = meta_target or _meta()
    if mp.exists() or _ledger().exists():
        raise ValueError("已初始化，拒絕覆蓋")
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    meta_dict = founder_auth.init_meta_file(passphrase, meta_path=mp)
    append_event({"type": "genesis", "kcv": meta_dict["kcv"], "pub_y": meta_dict["pub_y"], "fingerprint": meta_dict["fingerprint"]})


def _ensure_ledger_genesis() -> None:
    """若主金鑰 meta 已存在但帳本尚未寫入創世紀錄，補齊第 1 筆 genesis。"""
    mp = _meta()
    if not mp.exists():
        raise ValueError("尚未 init，拒絕派工")
    events = read_events()
    if events:
        ok_chain, msg_chain = verify_chain(events)
        if not ok_chain:
            raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕操作")
        return
    meta_dict = json.loads(mp.read_text(encoding="utf-8"))
    fg = meta_dict.get("fingerprint") or founder_auth.compute_fingerprint(meta_dict["pub_y"])
    if META_PATH is None:
        pinned = founder_auth.read_pinned_fingerprint()
        if pinned and pinned != fg:
            raise ValueError(f"meta 指紋 ({fg}) 與釘選指紋 ({pinned}) 不符")
    append_event({"type": "genesis", "kcv": meta_dict["kcv"], "pub_y": meta_dict["pub_y"], "fingerprint": fg})


def load_key(passphrase: str, meta_target: Path | None = None) -> bytes:
    mp = meta_target or _meta()
    key, meta = founder_auth.load_verified_key(passphrase, meta_path=mp)
    events = read_events()
    genesis = events[0] if events else {}
    if genesis.get("type") != "genesis" or genesis.get("kcv") != meta.get("kcv"):
        raise ValueError("meta 與帳本創世紀錄不符，可能被替換")
    return key


def init_inboxes() -> list[Path]:
    """為所有名冊閣員與雪建立 inbox/<代號>/ 與 _done/ 目錄。"""
    root = _inbox_root()
    created: list[Path] = []
    for member in sorted(MAILBOXES):
        box = root / member
        done_dir = box / "_done"
        box.mkdir(parents=True, exist_ok=True)
        done_dir.mkdir(parents=True, exist_ok=True)
        created.append(box)
    return created


def _move_to_done(letter_path: Path) -> Path:
    """將處理完的信件移至所屬信箱的 _done/，不刪除、不覆蓋。"""
    done_dir = letter_path.parent / "_done"
    done_dir.mkdir(parents=True, exist_ok=True)
    dest = done_dir / letter_path.name
    if dest.exists():
        idx = 1
        while True:
            cand = done_dir / f"{letter_path.stem}_dup{idx}{letter_path.suffix}"
            if not cand.exists():
                dest = cand
                break
            idx += 1
    shutil.move(str(letter_path), str(dest))
    return dest


def _write_letter(
    to_agent: str,
    filename: str,
    stage_title: str,
    task_id: str,
    category: str,
    summary: str,
    status: str,
    mail_type: str,
    from_agent: str,
    round_no: int,
    body_sections: str,
    deliverable: str = "",
    audit_record: str = "",
) -> tuple[Path, str]:
    """依《00-00 格式規範》第二條產出 UTF-8 信件檔，回傳 (路徑, sha256)。"""
    init_inboxes()
    box = _inbox_root() / to_agent
    target = box / filename
    lines = [
        f"# [{stage_title}] {task_id}｜{category}",
        f"> 摘要：{summary}",
        f"> 狀態：{status}",
        "",
        "---",
        "",
        "| 欄位 | 內容 |",
        "| :--- | :--- |",
        f"| 任務編號 | `{task_id}` |",
        f"| 信件類型 | `{mail_type}` |",
        f"| 寄件人 | `{from_agent}` |",
        f"| 收件人 | `{to_agent}` |",
        f"| 審查輪次 | 第 {round_no} 輪 |",
        f"| 任務類別 | {category} |",
        f"| 寄件時間 | {_now()} |",
    ]
    if deliverable:
        lines.append(f"| 交付物路徑 | `{deliverable}` |")
    if audit_record:
        lines.append(f"| 審查紀錄單 | `{audit_record}` |")
    lines.extend(["", "---", "", body_sections.rstrip(), ""])
    content = "\n".join(lines)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return target, _h(content)


def _find_task_letters(agent: str, task_id: str) -> list[Path]:
    box = _inbox_root() / agent
    if not box.exists():
        return []
    matches = [
        p for p in box.iterdir()
        if p.is_file() and p.suffix.lower() == ".md"
        and (p.name == f"{task_id}.md" or p.name.startswith(f"{task_id}_"))
    ]
    return sorted(matches, key=lambda p: p.name)


def _load_field_notes(path_str: str) -> tuple[str, str]:
    if not path_str.strip():
        return "", ""
    p = Path(path_str.strip())
    if not p.is_absolute():
        p = _find_workspace_root() / p
    if not p.is_file():
        raise ValueError(f"找不到 FIELD_NOTES 檔案：{path_str}")
    return _rel_path(p), f"\n## 專案現場紅線清單（FIELD_NOTES）\n\n{p.read_text(encoding='utf-8').strip()}\n"


def dispatch(category: str, assigned: list[str], mode: str, note: str = "", parent: str = "", field_notes: str = "") -> str:
    _ensure_ledger_genesis()
    if not category.strip():
        raise ValueError("category 不可為空")
    bad = [a for a in assigned if a not in ROSTER]
    if not assigned or bad:
        raise ValueError(f"派工對象不在名冊：{bad or '未指定'}")
    if mode not in ("serial", "parallel"):
        raise ValueError("mode 須為 serial 或 parallel")
    rel_fn, fn_block = _load_field_notes(field_notes)
    tid = "T-" + datetime.now().strftime("%Y%m%d") + "-" + secrets.token_hex(3)
    cat = category.strip()
    sorted_assigned = sorted(assigned)
    ev = {"type": "dispatch", "task_id": tid, "category": cat,
          "assigned": sorted_assigned, "mode": mode, "note": note,
          "parent": parent, "by": "yuki"}
    if rel_fn:
        ev["field_notes"] = rel_fn
    append_event(ev)

    init_inboxes()
    for assignee in sorted_assigned:
        body = (
            "## 任務說明\n\n"
            f"- 派工模式：`{mode}`（第一期單線模式）\n"
            f"- 任務備註：{note or '（無）'}\n"
            f"- 關聯母任務：{parent or '（無）'}\n\n"
            "## 下一步動作\n\n"
            f"1. 完成交付物後，交件至 `inbox/deming/`（執行 `dispatch.py submit --task {tid} --from {assignee} --deliverable <檔案路徑>`）。\n"
            "2. 交件後就停止，不可代替戴明執行審查。\n"
            "3. 本任務信會在交件時自動移至 `inbox/" + assignee + "/_done/`。\n"
        ) + fn_block
        lp, lsha = _write_letter(
            to_agent=assignee,
            filename=f"{tid}.md",
            stage_title="派工任務信",
            task_id=tid,
            category=cat,
            summary=f"雪指派「{cat}」任務給 {assignee}，請完成後交件送戴明審查。",
            status="待驗證（已派工，待閣員執行）",
            mail_type="dispatch",
            from_agent="yuki",
            round_no=1,
            body_sections=body,
        )
        append_event({
            "type": "mail",
            "task_id": tid,
            "mail_type": "dispatch",
            "from": "yuki",
            "to": assignee,
            "round": 1,
            "letter_path": _rel_path(lp),
            "letter_sha256": lsha,
        })
    return tid


def _find_dispatch(events: list[dict], task_id: str) -> dict | None:
    for e in events:
        if e.get("type") == "dispatch" and e.get("task_id") == task_id:
            return e
    return None


def _is_assigned_or_reassigned(events: list[dict], d: dict, agent: str) -> bool:
    if agent in d.get("assigned", []):
        return True
    tid = d.get("task_id")
    for e in events:
        if e.get("type") == "signoff" and e.get("task_id") == tid and e.get("word") == f"改派:{agent}":
            return True
    return False


def list_inbox(agent: str) -> list[dict]:
    """列出閣員信箱內待處理信件，退件信（_reject_）置於最前方。"""
    if agent not in MAILBOXES:
        raise ValueError(f"收件人不在名冊：{agent}")
    box = _inbox_root() / agent
    if not box.exists():
        return []
    files = [p for p in box.iterdir() if p.is_file() and p.suffix.lower() == ".md"]
    files.sort(key=lambda p: (0 if "_reject_" in p.name else 1, p.name))
    items: list[dict] = []
    for p in files:
        lines = p.read_text(encoding="utf-8").splitlines()
        title = lines[0].lstrip("# ").strip() if len(lines) > 0 else p.name
        summary = lines[1].replace("> 摘要：", "").strip() if len(lines) > 1 else ""
        status = lines[2].replace("> 狀態：", "").strip() if len(lines) > 2 else ""
        items.append({
            "filename": p.name,
            "is_reject": "_reject_" in p.name,
            "title": title,
            "summary": summary,
            "status": status,
            "path": _rel_path(p),
        })
    return items


def submit_work(task_id: str, from_agent: str, deliverable: Path, note: str = "", fix_note: str = "") -> dict:
    """閣員交件：把待處理任務/退件信移入自己 _done/，寄送交件信給 inbox/deming/ 並入帳。"""
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕交件")
    if from_agent not in ROSTER:
        raise ValueError(f"交件閣員不在名冊：{from_agent}")
    if from_agent == "deming":
        raise ValueError("防自審攔截：戴明不可作為一般交件作者送件自審")
    d = _find_dispatch(events, task_id)
    if not d:
        raise ValueError(f"找不到該任務：{task_id}")
    if not _is_assigned_or_reassigned(events, d, from_agent):
        raise ValueError(f"{from_agent} 非任務 {task_id} 之指派或改派對象")

    deliv_path = Path(deliverable)
    if not deliv_path.is_absolute():
        cand = _find_workspace_root() / deliv_path
        if cand.exists():
            deliv_path = cand
    if not deliv_path.exists() or not deliv_path.is_file():
        raise ValueError(f"交付物檔案不存在：{deliverable}")
    deliv_sha = hashlib.sha256(deliv_path.read_bytes()).hexdigest()

    incoming = _find_task_letters(from_agent, task_id)
    candidates = [p for p in incoming if p.name == f"{task_id}.md" or "_reject_" in p.name]
    if not candidates:
        raise ValueError(f"在 inbox/{from_agent}/ 找不到任務 {task_id} 的待處理派工信或退件信")
    reject_first = sorted(candidates, key=lambda p: (0 if "_reject_" in p.name else 1, p.name), reverse=False)
    src_letter = reject_first[-1] if any("_reject_" in p.name for p in candidates) else reject_first[0]

    round_no = sum(
        1 for e in events
        if e.get("type") == "mail" and e.get("task_id") == task_id and e.get("mail_type") == "submit"
    ) + 1

    is_rework = (round_no > 1) or ("_reject_" in src_letter.name)
    clean_fix_note = fix_note.strip()
    if is_rework and not clean_fix_note:
        raise ValueError("退件後重新交件必須附 --fix-note「我改了什麼」（一句話）")

    archived_to = _move_to_done(src_letter)
    rel_deliv = _rel_path(deliv_path)
    _, fn_block = _load_field_notes(d.get("field_notes", ""))
    fix_line = f"- 修正說明（fix-note）：{clean_fix_note}\n" if clean_fix_note else ""
    body = (
        "## 交件送審資訊\n\n"
        f"- 交付作者：`{from_agent}`\n"
        f"- 交付物檔案：`{rel_deliv}`\n"
        f"- 交付物 SHA256：`{deliv_sha}`\n"
        f"{fix_line}"
        f"- 交件說明：{note or '（無）'}\n\n"
        "## 戴明審查指令\n\n"
        f"執行 `dispatch.py review --task {task_id}` 進行四道審查把關。\n"
    ) + fn_block
    lp, lsha = _write_letter(
        to_agent="deming",
        filename=f"{task_id}_submit_r{round_no}.md",
        stage_title=f"交件送審 R{round_no}",
        task_id=task_id,
        category=d["category"],
        summary=f"{from_agent} 提交第 {round_no} 輪交付物，請戴明審查。",
        status="待驗證（已交件，待戴明審查）",
        mail_type="submit",
        from_agent=from_agent,
        round_no=round_no,
        body_sections=body,
        deliverable=rel_deliv,
    )
    append_event({
        "type": "mail",
        "task_id": task_id,
        "mail_type": "submit",
        "from": from_agent,
        "to": "deming",
        "round": round_no,
        "letter_path": _rel_path(lp),
        "letter_sha256": lsha,
        "deliverable": rel_deliv,
        "deliverable_sha256": deliv_sha,
        "archived_from": _rel_path(src_letter),
        "archived_to": _rel_path(archived_to),
        "fix_note": clean_fix_note,
        "note": note,
    })
    return {
        "task_id": task_id,
        "round": round_no,
        "from": from_agent,
        "to": "deming",
        "deliverable": rel_deliv,
        "fix_note": clean_fix_note,
        "letter_path": _rel_path(lp),
        "archived_to": _rel_path(archived_to),
    }


def _load_three_gates_module():
    auditor_path = _deming_auditor_path()
    spec = importlib.util.spec_from_file_location("three_gates_auditor", auditor_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"無法載入戴明審查程式：{auditor_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def review_submission(task_id: str, audit_log_dir: Path | None = None, reject_reason: str = "") -> dict:
    """戴明收件審查：呼叫 ThreeGatesAuditor（可附人工安燈退件事由）；過則寄雪候簽收，退則把審查紀錄單寄回原作者。"""
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕審查")
    d = _find_dispatch(events, task_id)
    if not d:
        raise ValueError(f"找不到該任務：{task_id}")

    deming_letters = _find_task_letters("deming", task_id)
    if not deming_letters:
        raise ValueError(f"在 inbox/deming/ 找不到任務 {task_id} 的待審信件")
    src_letter = deming_letters[-1]

    submit_events = [
        e for e in events
        if e.get("type") == "mail" and e.get("task_id") == task_id and e.get("mail_type") == "submit"
    ]
    if not submit_events:
        raise ValueError(f"帳本找不到任務 {task_id} 的交件紀錄")
    last_sub = submit_events[-1]
    author = last_sub["from"]
    round_no = int(last_sub["round"])
    deliv_str = last_sub["deliverable"]
    if author == "deming":
        raise ValueError("防自審攔截：戴明不可審查自己的作品")

    deliv_path = Path(deliv_str)
    if not deliv_path.is_absolute():
        deliv_path = _find_workspace_root() / deliv_path

    mod = _load_three_gates_module()
    orig_audit_dir = mod.AUDIT_LOG_DIR
    if audit_log_dir is not None:
        mod.AUDIT_LOG_DIR = Path(audit_log_dir)
    try:
        auditor = mod.ThreeGatesAuditor(str(deliv_path))
        verdict, record_path = auditor.audit_all()
    finally:
        mod.AUDIT_LOG_DIR = orig_audit_dir

    record_text = Path(record_path).read_text(encoding="utf-8")
    rel_record = _rel_path(Path(record_path))
    archived_to = _move_to_done(src_letter)

    manual_reject = reject_reason.strip()
    passed = ("PASSED" in verdict) and (not manual_reject)
    if manual_reject and "PASSED" in verdict:
        verdict = "REJECTED (戴明人工安燈退回)"
    if passed:
        body = (
            "## 戴明審查通過通知（候創辦人簽收）\n\n"
            f"- 交付作者：`{author}`\n"
            f"- 審查輪次：第 {round_no} 輪\n"
            f"- 審查判定：**{verdict}**\n"
            f"- 交付物：`{deliv_str}`\n"
            f"- 審查紀錄單：`{rel_record}`\n\n"
            "## 創辦人簽收指令（須於真實終端機執行）\n\n"
            f"- 核准結案：`python .agents/skills/atom-yuki-autonomous-executive-learner/scripts/dispatch.py signoff --task {task_id} --word 收`\n"
            f"- 退回重做：`python .agents/skills/atom-yuki-autonomous-executive-learner/scripts/dispatch.py signoff --task {task_id} --word 退`\n\n"
            "## 戴明審查紀錄單摘要\n\n"
            f"{record_text}\n"
        )
        lp, lsha = _write_letter(
            to_agent="yuki",
            filename=f"{task_id}_approved_r{round_no}.md",
            stage_title=f"審查通過候簽收 R{round_no}",
            task_id=task_id,
            category=d["category"],
            summary=f"{author} 第 {round_no} 輪交付物已通過戴明四道審查，呈雪轉呈創辦人簽收。",
            status="已驗證（戴明審查通過，待創辦人簽收）",
            mail_type="approve",
            from_agent="deming",
            round_no=round_no,
            body_sections=body,
            deliverable=deliv_str,
            audit_record=rel_record,
        )
        mail_type = "approve"
        to_agent = "yuki"
        verdict_code = "PASSED"
        try:
            tg_mod_dir = _find_workspace_root() / "scripts"
            if str(tg_mod_dir) not in sys.path:
                sys.path.insert(0, str(tg_mod_dir))
            import tg_approval  # noqa: E402
            tg_approval.create_pending_item(
                item_type="dispatch_signoff",
                title=f"{d['category']}（{author} 第 {round_no} 輪）",
                summary=f"任務 {task_id} 已通過戴明審查，交付物：{deliv_str}",
                approval_id=task_id,
            )
            tg_approval.send_telegram_card(task_id)
        except Exception:
            pass
    else:
        manual_block = f"- 戴明人工複核退件事由：{manual_reject}\n" if manual_reject else ""
        body = (
            "## 戴明退件通知（請原作者修正後重送）\n\n"
            f"- 退回對象：`{author}`\n"
            f"- 審查輪次：第 {round_no} 輪\n"
            f"- 審查判定：**{verdict}**\n"
            f"{manual_block}"
            f"- 退回交付物：`{deliv_str}`\n"
            f"- 審查紀錄單：`{rel_record}`\n\n"
            "## 修改後重送交件指令\n\n"
            f"修正完成後執行：`dispatch.py submit --task {task_id} --from {author} --deliverable <修正後檔案路徑>`\n\n"
            "## 戴明完整審查紀錄單\n\n"
            f"{record_text}\n"
        )
        lp, lsha = _write_letter(
            to_agent=author,
            filename=f"{task_id}_reject_r{round_no}.md",
            stage_title=f"戴明審查退件 R{round_no}",
            task_id=task_id,
            category=d["category"],
            summary=f"{author} 第 {round_no} 輪交付物未通過戴明審查，請依審查紀錄單修正後重送。",
            status="待驗證（戴明退件，待原作者修改重送）",
            mail_type="reject",
            from_agent="deming",
            round_no=round_no,
            body_sections=body,
            deliverable=deliv_str,
            audit_record=rel_record,
        )
        mail_type = "reject"
        to_agent = author
        verdict_code = "REJECTED"

    append_event({
        "type": "mail",
        "task_id": task_id,
        "mail_type": mail_type,
        "from": "deming",
        "to": to_agent,
        "round": round_no,
        "verdict": verdict_code,
        "letter_path": _rel_path(lp),
        "letter_sha256": lsha,
        "deliverable": deliv_str,
        "audit_record": rel_record,
        "archived_from": _rel_path(src_letter),
        "archived_to": _rel_path(archived_to),
    })

    lesson_id = ""
    resolved_lessons: list[str] = []
    if passed:
        resolved_lessons = _resolve_lessons_on_pass(task_id, round_no, str(last_sub.get("fix_note", "")).strip())
    else:
        reasons_list = list(auditor.records.get("reasons", []))
        if manual_reject:
            reasons_list.append(f"戴明人工複核退回：{manual_reject}")
        reason_summary = "；".join(reasons_list) or verdict
        lesson_entry = _record_lesson_on_reject(task_id, round_no, author, d["category"], reason_summary)
        lesson_id = lesson_entry["lesson_id"]

    res = {
        "task_id": task_id,
        "round": round_no,
        "verdict": verdict,
        "verdict_code": verdict_code,
        "to": to_agent,
        "record_path": rel_record,
        "letter_path": _rel_path(lp),
        "archived_to": _rel_path(archived_to),
    }
    if lesson_id:
        res["lesson_id"] = lesson_id
    if resolved_lessons:
        res["resolved_lessons"] = resolved_lessons
    return res


def mark_done(task_id: str, agent: str, note: str = "") -> dict:
    """將指定信箱內屬於該 task_id 的處理完信件移至 _done/，不可刪除。"""
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕操作")
    if agent not in MAILBOXES:
        raise ValueError(f"對象不在名冊：{agent}")
    letters = _find_task_letters(agent, task_id)
    if not letters:
        raise ValueError(f"在 inbox/{agent}/ 找不到任務 {task_id} 的信件")
    archived: list[dict] = []
    for lp in letters:
        dest = _move_to_done(lp)
        append_event({
            "type": "mail_done",
            "task_id": task_id,
            "owner": agent,
            "archived_from": _rel_path(lp),
            "archived_to": _rel_path(dest),
            "note": note,
        })
        archived.append({"from": _rel_path(lp), "to": _rel_path(dest)})
    return {"task_id": task_id, "owner": agent, "archived": archived}


def void_approval(task_id: str, reason: str) -> dict:
    """作廢原審查通過信件：從 inbox/yuki/ 移回 inbox/deming/，狀態改為「待戴明審查」並寫入帳本。"""
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕操作")
    clean_reason = reason.strip()
    if not clean_reason:
        raise ValueError("作廢原因不可為空")
    yuki_letters = _find_task_letters("yuki", task_id)
    if not yuki_letters:
        raise ValueError(f"在 inbox/yuki/ 找不到任務 {task_id} 的信件")
    src = yuki_letters[-1]
    raw_lines = src.read_text(encoding="utf-8").splitlines()
    new_lines: list[str] = []
    status_updated = False
    for idx, line in enumerate(raw_lines):
        if idx == 2 and line.startswith("> 狀態："):
            new_lines.append("> 狀態：待戴明審查")
            status_updated = True
        else:
            new_lines.append(line)
    if not status_updated:
        new_lines.insert(2 if len(new_lines) >= 2 else len(new_lines), "> 狀態：待戴明審查")

    void_notice = [
        "",
        "## ⚠️ 原審查通過作廢通知",
        "",
        f"- 作廢時間：{_now()}",
        "- 新狀態：`待戴明審查`",
        f"- 作廢原因：{clean_reason}",
        "",
    ]
    insert_at = next((i for i, l in enumerate(new_lines) if l.startswith("## ")), len(new_lines))
    final_lines = new_lines[:insert_at] + void_notice + new_lines[insert_at:]
    updated_content = "\n".join(final_lines).rstrip() + "\n"

    deming_dir = _inbox_root() / "deming"
    deming_dir.mkdir(parents=True, exist_ok=True)
    dest = deming_dir / src.name
    if dest.exists():
        idx = 1
        while True:
            cand = deming_dir / f"{src.stem}_void{idx}{src.suffix}"
            if not cand.exists():
                dest = cand
                break
            idx += 1
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        f.write(updated_content)
    src.unlink()
    lsha = _h(updated_content)
    append_event({
        "type": "mail_void",
        "task_id": task_id,
        "from": "yuki",
        "to": "deming",
        "moved_from": _rel_path(src),
        "moved_to": _rel_path(dest),
        "new_status": "待戴明審查",
        "reason": clean_reason,
        "letter_sha256": lsha,
    })
    return {
        "task_id": task_id,
        "moved_from": _rel_path(src),
        "moved_to": _rel_path(dest),
        "new_status": "待戴明審查",
        "reason": clean_reason,
    }


def trace_task(task_id: str) -> list[dict]:
    events = read_events()
    return [e for e in events if e.get("task_id") == task_id]


def signoff(task_id: str, word: str, passphrase: str, meta_target: Path | None = None) -> dict:
    m = SIGN_RE.match(word)
    if not m:
        raise ValueError("簽收詞僅限：收 / 退 / 改派:<閣員代號>")
    if word.startswith("改派") and m.group(2) not in ROSTER:
        raise ValueError(f"改派對象不在名冊：{m.group(2)}")
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"帳本雜湊鏈損毀 ({msg_chain})，拒絕簽收")
    key = load_key(passphrase, meta_target=meta_target)
    d = _find_dispatch(events, task_id)
    if not d:
        raise ValueError("找不到該任務")
    payload = {"type": "signoff", "task_id": task_id, "word": word,
               "dispatch_hash": d["hash"], "nonce": secrets.token_hex(4)}
    sig = hmac.new(key, _canon(payload).encode("utf-8"), hashlib.sha256).hexdigest()
    return append_event({**payload, "sig": sig})


def verified_signoffs(events: list[dict], key: bytes) -> list[dict]:
    disp = {e["task_id"]: e for e in events if e.get("type") == "dispatch"}
    seen: set[str] = set()
    ok: list[dict] = []
    for e in events:
        if e.get("type") != "signoff":
            continue
        payload = {k: e[k] for k in ("type", "task_id", "word", "dispatch_hash", "nonce") if k in e}
        exp = hmac.new(key, _canon(payload).encode("utf-8"), hashlib.sha256).hexdigest()
        sig = str(e.get("sig", ""))
        d = disp.get(e.get("task_id"))
        if (hmac.compare_digest(exp, sig) and sig not in seen
                and d is not None and d["hash"] == e.get("dispatch_hash")):
            seen.add(sig)
            ok.append(e)
    return ok


def export_verified_samples(
    passphrase: str,
    out_path: Path | None = None,
    meta_target: Path | None = None,
    _allow_test: bool = False,
) -> Path:
    events = read_events()
    ok_chain, msg_chain = verify_chain(events)
    if not ok_chain:
        raise ValueError(f"派工帳本雜湊鏈損毀：{msg_chain}")
    mp = meta_target or _meta()
    key = load_key(passphrase, meta_target=mp)
    vs = verified_signoffs(events, key)
    disp = {e["task_id"]: e for e in events if e.get("type") == "dispatch"}
    by_task: dict[str, list[dict]] = {}
    for s in vs:
        by_task.setdefault(s["task_id"], []).append(s)

    samples: list[dict] = []
    for tid in sorted(by_task.keys()):
        ss = by_task[tid]
        last = ss[-1]
        if last["word"] == "退":
            continue
        d = disp[tid]
        rework = sum(1 for s in ss if s["word"] == "退")
        first_pass_pct = 100.0 if (last["word"] == "收" and rework == 0) else 0.0
        samples.append({
            "id": tid,
            "category": d["category"],
            "assigned": d["assigned"],
            "metric": first_pass_pct,
            "ts": last.get("ts", d.get("ts", "")),
        })

    samples_sha = _h(_canon(samples))
    sig_payload = {"action": "route_samples", "samples_sha256": samples_sha, "count": len(samples)}
    sig_bundle = founder_auth.sign_founder_action(
        sig_payload,
        meta_path=mp,
        _test_passphrase=passphrase if _allow_test else None,
    )
    target = out_path or _verified_samples_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    envelope = {
        "kind": "verified_route_samples",
        "samples_sha256": samples_sha,
        "count": len(samples),
        "founder_sig": sig_bundle,
        "samples": samples,
    }
    target.write_text(json.dumps(envelope, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def compute_stats(events: list[dict], signoffs: list[dict]) -> dict:
    disp = {e["task_id"]: e for e in events if e.get("type") == "dispatch"}
    by_task: dict[str, list[dict]] = {}
    for s in signoffs:
        by_task.setdefault(s["task_id"], []).append(s)
    rows: dict = {}
    for tid, ss in by_task.items():
        last = ss[-1]
        if last["word"] == "退":
            continue
        d = disp[tid]
        rework = sum(1 for s in ss if s["word"] == "退")
        for a in d["assigned"]:
            r = rows.setdefault((d["category"], a),
                                {"closed": 0, "accepted": 0, "first_pass": 0, "reassigned": 0})
            r["closed"] += 1
            if last["word"] == "收":
                r["accepted"] += 1
                if rework == 0:
                    r["first_pass"] += 1
            else:
                r["reassigned"] += 1
    return rows


def format_stats(rows: dict, min_n: int) -> list[str]:
    lines = []
    for (cat, a), r in sorted(rows.items()):
        n = r["closed"]
        if n < min_n:
            lines.append(f"{cat} x {a}：資料不足（已結案 {n} < {min_n}）")
        else:
            lines.append(f"{cat} x {a}：已結案 {n}，一次過 {r['first_pass'] / n:.0%}，"
                         f"收 {r['accepted']}，被改派 {r['reassigned']}")
    return lines or ["（尚無已驗證且結案的簽收）"]


def _require_tty() -> None:
    founder_auth.require_tty()


def selftest() -> None:
    global VAULT_DIR, META_PATH, INBOX_DIR
    orig_vault, orig_meta, orig_inbox = VAULT_DIR, META_PATH, INBOX_DIR
    temp_dir = Path(tempfile.mkdtemp(prefix="yuki_dispatch_test_v65_"))
    VAULT_DIR = temp_dir / "vault"
    meta_p = VAULT_DIR / "test_founder.meta.json"
    META_PATH = meta_p
    INBOX_DIR = temp_dir / "inbox"
    audit_tmp = temp_dir / "audit_certs"
    fails: list[str] = []

    def check(name: str, cond: bool) -> None:
        print(("OK   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    def raises(fn) -> bool:
        try:
            fn()
        except (ValueError, PermissionError):
            return True
        return False

    try:
        pw = "correct horse battery staple founder v65"
        check("未 init 不得派工", raises(lambda: dispatch("文案", ["taylor"], "serial")))
        init_vault(pw, meta_target=meta_p)
        check("重複 init 被拒", raises(lambda: init_vault(pw, meta_target=meta_p)))
        t1 = dispatch("文案", ["taylor"], "serial")
        t2 = dispatch("文案", ["taylor"], "serial")
        check("不在名冊不得派工", raises(lambda: dispatch("文案", ["nobody"], "serial")))
        check("非法簽收詞被拒", raises(lambda: signoff(t1, "好", pw, meta_target=meta_p)))
        check("改派對象不在名冊被拒", raises(lambda: signoff(t1, "改派:nobody", pw, meta_target=meta_p)))
        check("錯誤口令被拒", raises(lambda: signoff(t1, "收", "wrong passphrase 123", meta_target=meta_p)))

        signoff(t1, "收", pw, meta_target=meta_p)
        signoff(t2, "退", pw, meta_target=meta_p)
        signoff(t2, "收", pw, meta_target=meta_p)
        # 偽造與重放
        append_event({"type": "signoff", "task_id": t1, "word": "收",
                      "dispatch_hash": "x", "nonce": "aa", "sig": "0" * 64})
        last = [e for e in read_events() if e.get("type") == "signoff" and e["task_id"] == t2][-1]
        append_event({k: v for k, v in last.items() if k not in ("ts", "prev", "hash")})

        events = read_events()
        vs = verified_signoffs(events, load_key(pw, meta_target=meta_p))
        check("偽造與重放不計入（有效簽收應為 3）", len(vs) == 3)
        rows = compute_stats(events, vs)
        r = rows[("文案", "taylor")]
        check("結案 2、一次過 1", r["closed"] == 2 and r["first_pass"] == 1)
        check("雜湊鏈完整", verify_chain(events)[0])

        exp_file = export_verified_samples(pw, meta_target=meta_p, _allow_test=True)
        exp_obj = json.loads(exp_file.read_text(encoding="utf-8"))
        check("匯出標準路由樣本列只含有效結案 2 筆並附帶創辦人 Schnorr 簽章", exp_obj["count"] == 2 and "founder_sig" in exp_obj)

        # 第一期閣員信箱迴圈全鏈測試（隔離暫存目錄）
        boxes = init_inboxes()
        check("建立 12 個信箱與各自 _done/", len(boxes) == 12 and all((b / "_done").is_dir() for b in boxes))

        t_loop = dispatch("防區A報價審查", ["abacus"], "serial", note="盲測單線迴圈")
        t_extra = dispatch("一般行政", ["abacus"], "serial", note="置頂排序對照")
        l_disp = INBOX_DIR / "abacus" / f"{t_loop}.md"
        l_text = l_disp.read_text(encoding="utf-8")
        l_lines = l_text.splitlines()
        check("派工任務信檔名與 UTF-8 檔頭合規且含禁止自審守則", l_disp.exists() and l_lines[1].startswith("> 摘要：") and l_lines[2].startswith("> 狀態：") and "交件後就停止，不可代替戴明執行審查。" in l_text)

        bad_doc = temp_dir / "bad_v1.md"
        bad_doc.write_text(
            "# 盲測報價單 v1\n> 摘要：含多項瑕疵\n> 狀態：待驗證\n\n"
            "- 業務防區：防區 A\n- 顧客知情確認：否\n\n"
            "| 項目 | 金額 |\n| :--- | :--- |\n| 勞務服務費 | 300.00 |\n| 代墊款 | 4,200.00 |\n| 合計 | 4,800.00 |\n\n"
            "備註：保證無風險。\n",
            encoding="utf-8",
        )
        sub1 = submit_work(t_loop, "abacus", bad_doc, note="第1輪送審")
        check("第1輪交件後原信移入 abacus/_done/ 並送達 deming/", (INBOX_DIR / "abacus" / "_done" / f"{t_loop}.md").exists() and not l_disp.exists() and Path(sub1["letter_path"]).exists())

        rev1 = review_submission(t_loop, audit_log_dir=audit_tmp)
        rej_letter = INBOX_DIR / "abacus" / f"{t_loop}_reject_r1.md"
        lessons_r1 = read_lessons()
        check("第1輪戴明退件並將第4關明細寄回原作者", rev1["verdict_code"] == "REJECTED" and rej_letter.exists() and (INBOX_DIR / "deming" / "_done" / f"{t_loop}_submit_r1.md").exists() and "防區 A 5D 報價風控關" in rej_letter.read_text(encoding="utf-8"))
        check("退件自動寫入教訓帳本 (待解決)", len(lessons_r1) == 1 and lessons_r1[0]["task_id"] == t_loop and lessons_r1[0]["status"] == "待解決" and lessons_r1[0]["author"] == "abacus")

        abacus_list = list_inbox("abacus")
        check("list_inbox 退件信優先於一般派工信", len(abacus_list) == 2 and abacus_list[0]["is_reject"] and abacus_list[0]["filename"] == f"{t_loop}_reject_r1.md")

        good_doc = temp_dir / "good_v2.md"
        good_doc.write_text(
            "# 盲測報價單 v2\n> 摘要：已修正全部瑕疵\n> 狀態：待驗證\n\n"
            "- 業務防區：防區 A\n- 顧客知情確認：是\n- 預付定金：NT$ 2,000.00\n- 基礎成本：NT$ 150.00\n\n"
            "| 項目 | 金額 |\n| :--- | :--- |\n| 勞務服務費 | 300.00 |\n| 代墊款 | 4,200.00 |\n| 合計 | 4,500.00 |\n\n"
            "備註：各項金額經複核一致，淨代墊 NT$ 2,200.00 未逾上限。\n",
            encoding="utf-8",
        )
        check("退件後重送未附 --fix-note 被拒", raises(lambda: submit_work(t_loop, "abacus", good_doc, note="漏寫fix_note")))
        fix_msg = "修正表格加總、移除禁語並補齊預付定金與顧客知情確認"
        sub2 = submit_work(t_loop, "abacus", good_doc, note="第2輪修正重送", fix_note=fix_msg)
        check("第2輪交件後退件信移入 abacus/_done/（保留兩封）", (INBOX_DIR / "abacus" / "_done" / f"{t_loop}_reject_r1.md").exists() and (INBOX_DIR / "abacus" / "_done" / f"{t_loop}.md").exists() and Path(sub2["letter_path"]).exists())

        rev2 = review_submission(t_loop, audit_log_dir=audit_tmp)
        app_letter = INBOX_DIR / "yuki" / f"{t_loop}_approved_r2.md"
        lessons_r2 = read_lessons()
        check("第2輪戴明審查通過並轉寄 inbox/yuki/ 等創辦人簽收", rev2["verdict_code"] == "PASSED" and app_letter.exists() and (INBOX_DIR / "deming" / "_done" / f"{t_loop}_submit_r2.md").exists())
        check("再審通過後教訓自動標記已解決並記下解法", lessons_r2[0]["status"] == "已解決" and lessons_r2[0]["fix_note"] == fix_msg)

        vd = void_approval(t_loop, "測試作廢原審查通過並轉回戴明人工複核")
        voided_in_deming = INBOX_DIR / "deming" / f"{t_loop}_approved_r2.md"
        check("作廢後信件由 yuki 移回 deming 且狀態改為待戴明審查", voided_in_deming.exists() and not app_letter.exists() and vd["new_status"] == "待戴明審查" and "> 狀態：待戴明審查" in voided_in_deming.read_text(encoding="utf-8").splitlines())

        rev3 = review_submission(t_loop, audit_log_dir=audit_tmp, reject_reason="人工複核抓到錯字")
        rej_r2 = INBOX_DIR / "abacus" / f"{t_loop}_reject_r2.md"
        check("作廢重審可附人工安燈理由退回原作者並歸檔 deming", rev3["verdict_code"] == "REJECTED" and rej_r2.exists() and (INBOX_DIR / "deming" / "_done" / f"{t_loop}_approved_r2.md").exists() and "人工複核抓到錯字" in rej_r2.read_text(encoding="utf-8"))

        mark_done(t_loop, "abacus", note="測試收尾")
        mark_done(t_extra, "abacus", note="清理對照信")
        check("處理完信件移入 abacus/_done/ 並完成追蹤", (INBOX_DIR / "abacus" / "_done" / f"{t_loop}_reject_r2.md").exists() and not rej_r2.exists())

        tr = trace_task(t_loop)
        check("帳本紀錄完整帶同一個 task_id (dispatch + 6 mail + 1 mail_void + 1 mail_done = 9 筆)", len(tr) == 9 and all(e["task_id"] == t_loop for e in tr))
        check("無待處理信件硬送被拒", raises(lambda: submit_work(t_loop, "abacus", good_doc)))
        check("戴明不可送件自審", raises(lambda: submit_work(t_loop, "deming", good_doc)))
        check("雜湊鏈仍完整", verify_chain()[0])

        p = _ledger()
        p.write_text(p.read_text(encoding="utf-8").replace("文案", "定價", 1), encoding="utf-8")
        check("竄改派工內容被偵測", not verify_chain()[0])
        check("雜湊鏈損毀時拒絕匯出路由樣本", raises(lambda: export_verified_samples(pw, meta_target=meta_p, _allow_test=True)))

        print("結果：" + ("全數通過" if not fails else f"失敗 {len(fails)} 項"))
        sys.exit(1 if fails else 0)
    finally:
        VAULT_DIR, META_PATH, INBOX_DIR = orig_vault, orig_meta, orig_inbox


def main() -> None:
    ap = argparse.ArgumentParser(description="雪的派工帳本與閣員信箱迴圈 (v6.5)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("init-inbox")

    d = sub.add_parser("dispatch")
    d.add_argument("--category", required=True)
    d.add_argument("--assign", required=True)
    d.add_argument("--mode", default="serial", choices=["serial", "parallel"])
    d.add_argument("--note", default="")
    d.add_argument("--parent", default="")
    d.add_argument("--field-notes", default="")

    ib = sub.add_parser("inbox")
    ib.add_argument("--agent", required=True)

    sm = sub.add_parser("submit")
    sm.add_argument("--task", required=True)
    sm.add_argument("--from", dest="from_agent", required=True)
    sm.add_argument("--deliverable", required=True)
    sm.add_argument("--note", default="")
    sm.add_argument("--fix-note", default="", help="退件後重送必填：一句話說明我改了什麼")

    rv = sub.add_parser("review")
    rv.add_argument("--task", required=True)
    rv.add_argument("--reject-reason", default="", help="選填：戴明人工複核退件事由")

    va = sub.add_parser("void-approval")
    va.add_argument("--task", required=True)
    va.add_argument("--reason", required=True, help="作廢原因")

    dn = sub.add_parser("done")
    dn.add_argument("--task", required=True)
    dn.add_argument("--agent", required=True)
    dn.add_argument("--note", default="")

    tr = sub.add_parser("trace")
    tr.add_argument("--task", required=True)

    s = sub.add_parser("signoff")
    s.add_argument("--task", required=True)
    s.add_argument("--word", required=True)
    st = sub.add_parser("stats")
    st.add_argument("--min-n", type=int, default=MIN_N)
    ev_cmd = sub.add_parser("export-verified")
    ev_cmd.add_argument("--out", help="選填：輸出路徑")
    sub.add_parser("status")
    sub.add_parser("selftest")
    a = ap.parse_args()

    try:
        if a.cmd == "init":
            _require_tty()
            p1 = getpass.getpass("設定創辦人簽收口令（建議 4 個以上隨機詞）：")
            if p1 != getpass.getpass("再輸入一次：") or len(p1) < 12:
                raise ValueError("兩次不一致，或少於 12 字元")
            init_vault(p1)
            print("已初始化。口令請自行保管，不要告訴任何 agent。")
        elif a.cmd == "init-inbox":
            boxes = init_inboxes()
            print(f"已建立 {len(boxes)} 個閣員信箱與 _done/ 目錄（根目錄：{_inbox_root()}）")
        elif a.cmd == "dispatch":
            print(dispatch(a.category, [x.strip() for x in a.assign.split(",") if x.strip()],
                           a.mode, a.note, a.parent, a.field_notes))
        elif a.cmd == "inbox":
            items = list_inbox(a.agent)
            if not items:
                print(f"inbox/{a.agent}/ 目前無待處理信件。")
            else:
                print(f"inbox/{a.agent}/ 待處理信件（共 {len(items)} 封，退件置頂）：")
                for it in items:
                    tag = "【退件優先】" if it["is_reject"] else "【任務信】"
                    print(f"  {tag} {it['filename']} | {it['status']} | {it['summary']}")
        elif a.cmd == "submit":
            res = submit_work(a.task, a.from_agent, Path(a.deliverable), a.note, fix_note=a.fix_note)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif a.cmd == "review":
            res = review_submission(a.task, reject_reason=a.reject_reason)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif a.cmd == "void-approval":
            res = void_approval(a.task, a.reason)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif a.cmd == "done":
            res = mark_done(a.task, a.agent, a.note)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif a.cmd == "trace":
            evs = trace_task(a.task)
            print(f"任務 {a.task} 帳本全紀錄（共 {len(evs)} 筆）：")
            for idx, e in enumerate(evs, 1):
                print(f"  [{idx}] {json.dumps(e, ensure_ascii=False)}")
        elif a.cmd == "signoff":
            _require_tty()
            d0 = _find_dispatch(read_events(), a.task)
            if not d0:
                raise ValueError("找不到該任務")
            print(f"任務 {a.task}：{d0['category']} -> {','.join(d0['assigned'])}（{d0['mode']}）{d0['note']}")
            signoff(a.task, a.word, getpass.getpass("創辦人簽收口令："))
            print(f"已簽收：{a.word}")
            # 雙軌同步：自動將 inbox/yuki/ 對應待簽收信件移入 _done/，並同步 tg_approval 狀態
            yuki_inbox = _inbox_root() / "yuki"
            if yuki_inbox.exists():
                for f in yuki_inbox.glob(f"{a.task}_approved_*.md"):
                    _move_to_done(f)
            if a.word in ("收", "退"):
                try:
                    tg_mod_dir = _find_workspace_root() / "scripts"
                    if str(tg_mod_dir) not in sys.path:
                        sys.path.insert(0, str(tg_mod_dir))
                    import tg_approval  # noqa: E402
                    tg_approval.decide_atomic(
                        approval_id=a.task,
                        decision="approved" if a.word == "收" else "rejected",
                        channel="tty",
                    )
                except Exception:
                    pass
        elif a.cmd == "stats":
            _require_tty()
            events = read_events()
            ok, msg = verify_chain(events)
            print("鏈檢查：" + msg)
            if not ok:
                sys.exit(1)
            vs = verified_signoffs(events, load_key(getpass.getpass("創辦人簽收口令：")))
            claimed = sum(1 for e in events if e.get("type") == "signoff")
            print(f"簽收：帳上 {claimed} 筆，簽章有效 {len(vs)} 筆")
            for line in format_stats(compute_stats(events, vs), a.min_n):
                print(line)
            print("鏈頭雜湊：" + events[-1]["hash"][:16])
        elif a.cmd == "export-verified":
            _require_tty()
            pw = getpass.getpass("創辦人簽收口令（匯出已驗簽路由樣本）：")
            out_p = export_verified_samples(pw, Path(a.out) if a.out else None)
            print(f"已驗簽並匯出標準路由樣本：{out_p}")
        elif a.cmd == "status":
            events = read_events()
            ok, msg = verify_chain(events)
            print("鏈檢查：" + msg)
            mail_cnt = sum(1 for e in events if e.get("type") == "mail")
            done_cnt = sum(1 for e in events if e.get("type") == "mail_done")
            print(f"派工 {sum(1 for e in events if e.get('type') == 'dispatch')} 筆；"
                  f"信件流轉 {mail_cnt} 筆（手動歸檔 {done_cnt} 筆）；"
                  f"帳上簽收 {sum(1 for e in events if e.get('type') == 'signoff')} 筆（未驗證）")
            if not ok:
                sys.exit(1)
        elif a.cmd == "selftest":
            selftest()
    except (ValueError, PermissionError, OSError, FileNotFoundError) as e:
        print(f"阻斷：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
