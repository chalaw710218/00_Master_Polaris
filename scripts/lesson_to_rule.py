#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/lesson_to_rule.py
# 摘要：讀取教訓帳本 (lessons.jsonl)，將同因且已解決累積 2 次以上的教訓自動彙整為經驗規則草案至 _proposed/rules/；單一閣員且單一任務類別寫入對應 SKILL.md，跨 2 位以上閣員或 2 種以上任務類別則改寫入全員守則 AGENTS.md，並支援創辦人核准後純追加寫入。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def find_workspace_root() -> Path:
    cur = Path(__file__).resolve()
    for p in [cur] + list(cur.parents):
        if (p / "AGENTS.md").exists() or (p / "00-01_Master_Polaris_Map.md").exists():
            return p
    return Path.cwd()


ROOT = find_workspace_root()
DEFAULT_LESSONS = ROOT / ".agents" / "skills" / "atom-yuki-autonomous-executive-learner" / "vaults" / "lessons.jsonl"
DEFAULT_OUT_DIR = ROOT / "_proposed" / "rules"
DEFAULT_SKILLS_ROOT = ROOT / ".agents" / "skills"
DEFAULT_AGENTS_FILE = ROOT / "AGENTS.md"

REVIEW_PREFIX_RE = re.compile(
    r"^(?:戴明人工複核退回|重算關退回|禁語關退回|出處關退回|防區\s*A\s*退回)\s*[：:]\s*"
)

CATEGORY_SKILL_RULES = [
    (r"(Threads|脆|貼文)", "threads-publisher"),
    (r"(臉書|FB|粉專)", "facebook-publisher"),
    (r"(報價|5D|防區\s*A|定價|代墊)", "polaris-5d-pricing-engine"),
    (r"(海報|視覺|圖卡)", "polaris-poster-artisan"),
    (r"(團購|選品)", "sharp-groupbuy-analyzer"),
    (r"(收工|日結)", "daily-closing-sop"),
    (r"(交付物|格式|品質|審查)", "bionic-learning-deming"),
]


def load_lessons(lessons_path: Path) -> list[dict]:
    if not lessons_path.exists():
        return []
    rows: list[dict] = []
    for line in lessons_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _strip_review_prefix(text: str) -> str:
    return REVIEW_PREFIX_RE.sub("", text.strip(), count=1).strip()


def _normalize_reason(text: str) -> tuple[str, str]:
    """回傳 (核心前綴, 正規化全文)，剝離審核前綴並消除行號、金額與標點差異以利同因分群。"""
    s = _strip_review_prefix(text)
    s = re.sub(r"T-\d{8}-[0-9a-fA-F]+", "", s)
    s = re.sub(r"第\s*\d+\s*行", "", s)
    s = re.sub(r"NT\$\s*[\d,]+(?:\.\d+)?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\d+(?:\.\d+)?", "", s)
    prefix_raw = re.split(r"[：:（(]", s, maxsplit=1)[0]
    prefix = re.sub(r"[\s\W_]+", "", prefix_raw).lower()
    norm = re.sub(r"[\s\W_]+", "", s).lower()
    return prefix, norm


def _char_bigrams(s: str) -> set[str]:
    if len(s) < 2:
        return {s} if s else set()
    return {s[i:i + 2] for i in range(len(s) - 1)}


def reasons_similar(r1: str, r2: str) -> bool:
    p1, n1 = _normalize_reason(r1)
    p2, n2 = _normalize_reason(r2)
    if not n1 or not n2:
        return False
    if p1 and p1 == p2 and len(p1) >= 3:
        return True
    if n1 == n2:
        return True
    b1, b2 = _char_bigrams(n1), _char_bigrams(n2)
    union = b1 | b2
    jaccard = (len(b1 & b2) / len(union)) if union else 0.0
    if jaccard >= 0.35:
        return True
    if SequenceMatcher(None, n1, n2).ratio() >= 0.45:
        return True
    return False


def cluster_resolved_lessons(lessons: list[dict], min_count: int = 2) -> list[list[dict]]:
    """跨任務類別與跨閣員彙整已解決教訓，使同類問題能正確偵測跨類別/跨閣員出現。"""
    resolved = [r for r in lessons if r.get("status") == "已解決"]
    clusters: list[list[dict]] = []
    for item in resolved:
        placed = False
        for cl in clusters:
            if any(reasons_similar(item.get("reason", ""), prev.get("reason", "")) for prev in cl):
                cl.append(item)
                placed = True
                break
        if not placed:
            clusters.append([item])
    return [cl for cl in clusters if len(cl) >= min_count]


def resolve_target_skill(cluster: list[dict], skills_root: Path) -> str:
    explicit = [str(x.get("target_skill", "")).strip() for x in cluster if str(x.get("target_skill", "")).strip()]
    if explicit:
        return max(set(explicit), key=explicit.count)

    cat = str(cluster[0].get("category", ""))
    combined_reason = " ".join(str(x.get("reason", "")) for x in cluster)
    for pat, skill_name in CATEGORY_SKILL_RULES:
        if re.search(pat, cat, flags=re.IGNORECASE):
            return skill_name
    for pat, skill_name in CATEGORY_SKILL_RULES:
        if re.search(pat, combined_reason, flags=re.IGNORECASE):
            return skill_name

    authors = [str(x.get("author", "")).strip() for x in cluster if str(x.get("author", "")).strip()]
    if authors:
        top_author = max(set(authors), key=authors.count)
        cand = f"bionic-learning-{top_author}"
        if (skills_root / cand / "SKILL.md").exists():
            return cand
    return "bionic-learning-deming"


def resolve_target(
    cluster: list[dict],
    skills_root: Path,
    agents_file: Path = DEFAULT_AGENTS_FILE,
) -> dict:
    """
    判斷規則建議寫入位置：
    - 同類問題出現在 2 個以上不同閣員或不同任務類別 -> 全員守則 AGENTS.md
    - 只出現在單一閣員且單一任務類別 -> 寫入對應單一技能 SKILL.md
    """
    authors = sorted({str(x.get("author", "")).strip() for x in cluster if str(x.get("author", "")).strip()})
    categories = sorted({str(x.get("category", "")).strip() or "未分類" for x in cluster})

    if len(authors) >= 2 or len(categories) >= 2:
        return {
            "target_type": "agents_md",
            "target_key": "AGENTS",
            "target_label": "全員守則 AGENTS.md",
            "target_file": agents_file,
            "draft_filename": "AGENTS.md",
            "authors": authors,
            "categories": categories,
            "cross_scope": True,
        }

    skill_name = resolve_target_skill(cluster, skills_root)
    return {
        "target_type": "skill",
        "target_key": skill_name,
        "target_label": skill_name,
        "target_file": skills_root / skill_name / "SKILL.md",
        "draft_filename": f"{skill_name}.md",
        "authors": authors,
        "categories": categories,
        "cross_scope": False,
    }


def _target_already_covers_tasks(target_file: Path, task_ids: list[str]) -> bool:
    if not target_file.exists() or not task_ids:
        return False
    text = target_file.read_text(encoding="utf-8")
    if "## 經驗規則" not in text:
        return False
    return all(tid in text for tid in task_ids)


def _summarize_rule_text(cluster: list[dict], target_info: dict | None = None) -> str:
    cats: list[str] = []
    for x in cluster:
        c = str(x.get("category", "")).strip() or "未分類"
        if c not in cats:
            cats.append(c)

    stripped_first = _strip_review_prefix(str(cluster[0].get("reason", "")))
    raw_prefix = re.split(r"[：:（(]", stripped_first, maxsplit=1)[0].strip()
    issue_label = raw_prefix if raw_prefix else stripped_first

    fixes: list[str] = []
    for x in cluster:
        fn = str(x.get("fix_note", "")).strip()
        if fn and fn not in fixes:
            fixes.append(fn)
    fix_text = "；".join(fixes) if fixes else "依退件原因檢查並修正後方可送審"

    if target_info and target_info.get("cross_scope"):
        if len(cats) >= 2:
            scope = f"全員守則｜跨類別（{'、'.join(cats)}）"
        else:
            authors = "、".join(target_info.get("authors", []))
            scope = f"全員守則｜跨閣員（{authors}／{cats[0]}）"
    else:
        scope = cats[0]

    return f"【{scope}｜防範：{issue_label}】交件審查前必須確保：{fix_text}。"


def propose_rules(
    lessons_path: Path = DEFAULT_LESSONS,
    out_dir: Path = DEFAULT_OUT_DIR,
    min_count: int = 2,
    skills_root: Path = DEFAULT_SKILLS_ROOT,
    agents_file: Path = DEFAULT_AGENTS_FILE,
) -> list[dict]:
    lessons = load_lessons(lessons_path)
    clusters = cluster_resolved_lessons(lessons, min_count=min_count)
    grouped: dict[str, list[dict]] = {}

    for cl in clusters:
        task_ids = sorted({str(x.get("task_id", "")).strip() for x in cl if str(x.get("task_id", "")).strip()})
        target_info = resolve_target(cl, skills_root, agents_file=agents_file)
        target_file = target_info["target_file"]
        if _target_already_covers_tasks(target_file, task_ids):
            continue
        rule_text = _summarize_rule_text(cl, target_info=target_info)
        grouped.setdefault(target_info["target_key"], []).append({
            "target_type": target_info["target_type"],
            "target_key": target_info["target_key"],
            "target_label": target_info["target_label"],
            "skill_name": target_info["target_key"],
            "target_file": target_file,
            "draft_filename": target_info["draft_filename"],
            "authors": target_info["authors"],
            "categories": target_info["categories"],
            "cross_scope": target_info["cross_scope"],
            "rule_text": rule_text,
            "task_ids": task_ids,
            "lessons": cl,
        })

    if not grouped:
        return []

    out_dir.mkdir(parents=True, exist_ok=True)
    generated: list[dict] = []
    today_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for target_key, entries in sorted(grouped.items()):
        head = entries[0]
        draft_path = out_dir / head["draft_filename"]
        try:
            rel_target = head["target_file"].relative_to(ROOT).as_posix()
        except ValueError:
            rel_target = str(head["target_file"])

        target_desc = (
            f"全員守則 `{rel_target}`"
            if head["target_type"] == "agents_md"
            else f"`{head['target_label']}`（`{rel_target}`）"
        )
        scope_note = (
            "跨閣員或跨任務類別累積"
            if head["cross_scope"]
            else "單一任務類別累積"
        )

        lines = [
            f"# [經驗規則草案] {head['target_label']}",
            f"> 摘要：依教訓帳本{scope_note} {min_count} 次以上且已解決之同類問題，建議寫入 {head['target_label']} 的經驗規則草案（待品碩收／退）。",
            "> 狀態：草稿（待品碩審批「收／退」）",
            "",
            f"- 產生時間：{today_str}",
            f"- 建議寫入位置：{target_desc}",
            "",
            "---",
            "",
        ]
        for idx, ent in enumerate(entries, 1):
            tids_str = "、".join(ent["task_ids"])
            authors_str = "、".join(ent["authors"]) or "-"
            cats_str = "、".join(ent["categories"]) or "-"
            scope_detail = (
                f"跨閣員（{authors_str}）／跨類別（{cats_str}）→ 升級全員守則"
                if ent["cross_scope"]
                else f"單一閣員（{authors_str}）／單一類別（{cats_str}）→ 單一技能"
            )
            lines.extend([
                f"## 提案規則 {idx}",
                "",
                f"- **規則內容**：{ent['rule_text']}",
                f"- **依據的任務編號**：{tids_str}",
                f"- **觸發範圍判斷**：{scope_detail}",
                f"- **建議寫入位置**：{target_desc}",
                "",
                "### 來源教訓明細",
                "",
                "| 教訓編號 | 任務編號 | 原作者 | 任務類別 | 退件日期 | 退件原因 | 已驗證解法 (`fix_note`) |",
                "| :--- | :--- | :---: | :--- | :---: | :--- | :--- |",
            ])
            for ls in ent["lessons"]:
                lines.append(
                    f"| `{ls.get('lesson_id', '')}` | `{ls.get('task_id', '')}` | `{ls.get('author', '')}` "
                    f"| {ls.get('category', '')} | {ls.get('date', '')} | {ls.get('reason', '')} | {ls.get('fix_note', '')} |"
                )
            lines.append("")

        lines.extend([
            "---",
            "## 創辦人審批欄（品碩決定「收／退」）",
            "",
            "- 核准「收」後追加執行指令：",
            f"  `python scripts/lesson_to_rule.py apply --proposal {draft_path.as_posix()} --target-file {rel_target}`",
            "",
        ])
        draft_path.write_text("\n".join(lines), encoding="utf-8")
        generated.append({
            "target_type": head["target_type"],
            "target_key": target_key,
            "target_label": head["target_label"],
            "skill_name": target_key,
            "draft_path": draft_path,
            "entries": entries,
        })
    return generated


def parse_proposal_entries(proposal_path: Path) -> list[dict]:
    text = proposal_path.read_text(encoding="utf-8")
    sections = re.split(r"^## 提案規則 \d+\s*$", text, flags=re.M)[1:]
    parsed: list[dict] = []
    for sec in sections:
        m_rule = re.search(r"^- \*\*規則內容\*\*：(.+)$", sec, flags=re.M)
        m_tids = re.search(r"^- \*\*依據的任務編號\*\*：(.+)$", sec, flags=re.M)
        if m_rule and m_tids:
            parsed.append({
                "rule_text": m_rule.group(1).strip(),
                "task_ids_str": m_tids.group(1).strip(),
            })
    return parsed


def apply_proposal_to_target(proposal_path: Path, target_file: Path) -> dict:
    """僅於品碩明確「收」之後呼叫：嚴格只做檔尾追加，絕不修改原內容（支援 SKILL.md 與 AGENTS.md）。"""
    if not proposal_path.exists():
        raise FileNotFoundError(f"找不到草案檔案：{proposal_path}")
    if not target_file.exists():
        raise FileNotFoundError(f"找不到目標檔案：{target_file}")

    entries = parse_proposal_entries(proposal_path)
    if not entries:
        raise ValueError(f"草案檔案內找不到有效提案規則：{proposal_path}")

    orig_text = target_file.read_text(encoding="utf-8")
    base = orig_text.rstrip("\n")
    to_append: list[str] = []
    for ent in entries:
        tids = [t.strip() for t in re.split(r"[、,，\s]+", ent["task_ids_str"]) if t.strip()]
        if tids and all(tid in orig_text for tid in tids):
            continue
        to_append.append(f"- {ent['rule_text']}（依據：{ent['task_ids_str']}）")

    if not to_append:
        return {"target_file": str(target_file), "added": 0, "message": "目標檔案已包含全部依據任務編號，略過追加"}

    if "## 經驗規則" in base:
        new_text = base + "\n" + "\n".join(to_append) + "\n"
    elif target_file.name == "AGENTS.md":
        new_text = base + "\n\n---\n\n## 經驗規則\n\n" + "\n".join(to_append) + "\n"
    else:
        new_text = base + "\n\n## 經驗規則\n\n" + "\n".join(to_append) + "\n"

    assert new_text.startswith(base), "安全斷言失敗：拒絕修改原檔案既有內容"
    with open(target_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_text)
    return {"target_file": str(target_file), "added": len(to_append), "lines": to_append}


def apply_proposal_to_skill(proposal_path: Path, skill_file: Path) -> dict:
    """相容舊介面別名。"""
    return apply_proposal_to_target(proposal_path, skill_file)


def selftest() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="lesson_to_rule_test_"))
    fails: list[str] = []

    def check(name: str, cond: bool) -> None:
        print(("OK   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    skills_dir = tmp / "skills"
    (skills_dir / "polaris-5d-pricing-engine").mkdir(parents=True)
    skill_md = skills_dir / "polaris-5d-pricing-engine" / "SKILL.md"
    orig_skill_body = "---\nname: polaris-5d-pricing-engine\ndescription: test\n---\n\n# 5D 定價\n\n既有規則不變。\n"
    skill_md.write_text(orig_skill_body, encoding="utf-8")

    temp_agents = tmp / "AGENTS.md"
    orig_agents_body = "# AGENTS 測試副本\n\n## 規則 6\n1. 既有規則。\n"
    temp_agents.write_text(orig_agents_body, encoding="utf-8")

    # 情境 A：單一閣員 + 單一任務類別 -> 維持寫入單一技能 SKILL.md
    lessons_a = tmp / "lessons_a.jsonl"
    rows_a = [
        {"lesson_id": "L-1", "task_id": "T-1", "author": "kage", "category": "Threads草稿", "reason": "缺少標籤", "date": "2026-11-29", "status": "已解決", "fix_note": "補上標籤"},
        {"lesson_id": "L-2", "task_id": "T-2", "author": "abacus", "category": "一般行政", "reason": "檔名錯誤", "date": "2026-11-29", "status": "待解決", "fix_note": ""},
        {"lesson_id": "L-3", "task_id": "T-3", "author": "abacus", "category": "一般行政", "reason": "檔名格式錯誤", "date": "2026-11-29", "status": "待解決", "fix_note": ""},
        {"lesson_id": "L-4", "task_id": "T-4", "author": "abacus", "category": "防區A報價審查", "reason": "戴明人工複核退回：交付物缺少檔頭（缺標題與摘要）", "date": "2026-11-29", "status": "已解決", "fix_note": "補齊前三行標題與摘要檔頭"},
        {"lesson_id": "L-5", "task_id": "T-5", "author": "abacus", "category": "防區A報價審查", "reason": "交付物缺少檔頭：未附摘要與狀態", "date": "2026-11-29", "status": "已解決", "fix_note": "依格式規範補寫前三行檔頭"},
        {"lesson_id": "L-6", "task_id": "T-6", "author": "abacus", "category": "防區A報價審查", "reason": "戴明人工複核退回：淨代墊款超過三千元風控紅線", "date": "2026-11-29", "status": "已解決", "fix_note": "補收預付定金"},
    ]
    with open(lessons_a, "w", encoding="utf-8", newline="\n") as f:
        for r in rows_a:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    out_a = tmp / "rules_a"
    gen_a = propose_rules(lessons_path=lessons_a, out_dir=out_a, min_count=2, skills_root=skills_dir, agents_file=temp_agents)
    check("情境A：單一閣員且單一類別維持產出單一技能草案", len(gen_a) == 1 and gen_a[0]["target_key"] == "polaris-5d-pricing-engine" and gen_a[0]["target_type"] == "skill")
    draft_a_text = gen_a[0]["draft_path"].read_text(encoding="utf-8")
    check("情境A：含 T-4/T-5、剝離審核前綴且未誤併同前綴之 T-6", "T-4" in draft_a_text and "T-5" in draft_a_text and "T-6" not in draft_a_text and "防範：交付物缺少檔頭" in draft_a_text)

    app_a = apply_proposal_to_target(gen_a[0]["draft_path"], skill_md)
    new_skill_text = skill_md.read_text(encoding="utf-8")
    check("情境A：apply 純追加 SKILL.md 且原內容 100% 不變", app_a["added"] == 1 and new_skill_text.startswith(orig_skill_body.rstrip("\n")) and "## 經驗規則" in new_skill_text)

    gen_a_after = propose_rules(lessons_path=lessons_a, out_dir=out_a, min_count=2, skills_root=skills_dir, agents_file=temp_agents)
    check("情境A：套用進 SKILL.md 後不再重複提案", len(gen_a_after) == 0)

    # 情境 B1：不同閣員同類別 -> 升級寫入 AGENTS.md
    lessons_b1 = tmp / "lessons_b1.jsonl"
    rows_b1 = [
        {"lesson_id": "L-11", "task_id": "T-11", "author": "kage", "category": "Threads草稿撰寫", "reason": "戴明人工複核退回：正文出現內部代號", "date": "2026-11-29", "status": "已解決", "fix_note": "改為法定名稱生活管家"},
        {"lesson_id": "L-12", "task_id": "T-12", "author": "taylor", "category": "Threads草稿撰寫", "reason": "戴明人工複核退回：正文出現內部代號（外洩風險）", "date": "2026-11-29", "status": "已解決", "fix_note": "發布前全面掃描禁用代號"},
    ]
    with open(lessons_b1, "w", encoding="utf-8", newline="\n") as f:
        for r in rows_b1:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    out_b1 = tmp / "rules_b1"
    gen_b1 = propose_rules(lessons_path=lessons_b1, out_dir=out_b1, min_count=2, skills_root=skills_dir, agents_file=temp_agents)
    check("情境B1：跨 2 位閣員同類別升級為 AGENTS.md 草案", len(gen_b1) == 1 and gen_b1[0]["target_type"] == "agents_md" and gen_b1[0]["draft_path"].name == "AGENTS.md")

    # 情境 B2：同閣員或不同閣員跨不同任務類別 -> 升級寫入 AGENTS.md 並測 apply
    lessons_b2 = tmp / "lessons_b2.jsonl"
    rows_b2 = [
        {"lesson_id": "L-21", "task_id": "T-21", "author": "abacus", "category": "防區A報價審查", "reason": "交付物缺少檔頭（未附摘要）", "date": "2026-11-29", "status": "已解決", "fix_note": "補寫標題與摘要檔頭"},
        {"lesson_id": "L-22", "task_id": "T-22", "author": "kage", "category": "Threads草稿撰寫", "reason": "交付物缺少檔頭：缺狀態與摘要行", "date": "2026-11-29", "status": "已解決", "fix_note": "依規範補齊前三行檔頭"},
    ]
    with open(lessons_b2, "w", encoding="utf-8", newline="\n") as f:
        for r in rows_b2:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    out_b2 = tmp / "rules_b2"
    gen_b2 = propose_rules(lessons_path=lessons_b2, out_dir=out_b2, min_count=2, skills_root=skills_dir, agents_file=temp_agents)
    check("情境B2：跨任務類別升級為全員守則 AGENTS.md 草案", len(gen_b2) == 1 and gen_b2[0]["target_type"] == "agents_md" and "全員守則 AGENTS.md" in gen_b2[0]["draft_path"].read_text(encoding="utf-8"))

    app_b2 = apply_proposal_to_target(gen_b2[0]["draft_path"], temp_agents)
    new_agents_text = temp_agents.read_text(encoding="utf-8")
    check("情境B2：apply 純追加 AGENTS.md 副本且原內容 100% 不變", app_b2["added"] == 1 and new_agents_text.startswith(orig_agents_body.rstrip("\n")) and "## 經驗規則" in new_agents_text and "T-21" in new_agents_text)

    gen_b2_after = propose_rules(lessons_path=lessons_b2, out_dir=out_b2, min_count=2, skills_root=skills_dir, agents_file=temp_agents)
    check("情境B2：套用進 AGENTS.md 後不再重複提案", len(gen_b2_after) == 0)

    print("結果：" + ("全數通過" if not fails else f"失敗 {len(fails)} 項"))
    sys.exit(1 if fails else 0)


def main() -> None:
    ap = argparse.ArgumentParser(description="解決過的問題自動轉經驗規則草案工具 (v1.1)")
    sub = ap.add_subparsers(dest="cmd")

    p_prop = sub.add_parser("propose", help="掃描 lessons.jsonl 產出規則草案（預設）")
    p_prop.add_argument("--lessons", default=str(DEFAULT_LESSONS))
    p_prop.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    p_prop.add_argument("--min-count", type=int, default=2)
    p_prop.add_argument("--skills-root", default=str(DEFAULT_SKILLS_ROOT))
    p_prop.add_argument("--agents-file", default=str(DEFAULT_AGENTS_FILE))

    p_app = sub.add_parser("apply", help="創辦人核准收件後，純追加寫入目標 SKILL.md 或 AGENTS.md")
    p_app.add_argument("--proposal", required=True)
    target_grp = p_app.add_mutually_exclusive_group(required=True)
    target_grp.add_argument("--target-file", help="目標檔案路徑（SKILL.md 或 AGENTS.md）")
    target_grp.add_argument("--skill-file", help="目標技能檔路徑（--target-file 別名）")

    sub.add_parser("selftest", help="執行隔離自我測試")

    if len(sys.argv) == 1 or sys.argv[1].startswith("--"):
        ap.set_defaults(
            cmd="propose",
            lessons=str(DEFAULT_LESSONS),
            out_dir=str(DEFAULT_OUT_DIR),
            min_count=2,
            skills_root=str(DEFAULT_SKILLS_ROOT),
            agents_file=str(DEFAULT_AGENTS_FILE),
        )
        ap.add_argument("--lessons", default=str(DEFAULT_LESSONS))
        ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
        ap.add_argument("--min-count", type=int, default=2)
        ap.add_argument("--skills-root", default=str(DEFAULT_SKILLS_ROOT))
        ap.add_argument("--agents-file", default=str(DEFAULT_AGENTS_FILE))

    a = ap.parse_args()
    try:
        if a.cmd == "selftest":
            selftest()
        elif a.cmd == "apply":
            target_path = Path(a.target_file or a.skill_file)
            res = apply_proposal_to_target(Path(a.proposal), target_path)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            gen = propose_rules(
                lessons_path=Path(a.lessons),
                out_dir=Path(a.out_dir),
                min_count=a.min_count,
                skills_root=Path(a.skills_root),
                agents_file=Path(a.agents_file),
            )
            if not gen:
                print(f"無符合條件（同因且已解決 >= {a.min_count} 次）之新規則草案。（教訓來源：{a.lessons}）")
            else:
                print(f"共產出 {len(gen)} 份經驗規則草案（待品碩「收／退」）：")
                try:
                    import tg_approval
                    for g in gen:
                        aid = f"LESSON-{g['target_key']}"
                        tg_approval.create_pending_item(
                            item_type="lesson_rule",
                            title=f"教訓規則草案：{g['target_label']}",
                            summary=f"草案 {g['draft_path'].name}（含 {len(g['entries'])} 條規則），待裁示收／退。",
                            approval_id=aid,
                        )
                        tg_approval.send_telegram_card(aid)
                except Exception:
                    pass
                for g in gen:
                    print(f"  - 草案檔案：{g['draft_path']}")
                    for ent in g["entries"]:
                        print(f"    • 建議寫入：{ent['target_label']} | 依據：{','.join(ent['task_ids'])} | 規則：{ent['rule_text']}")
    except (ValueError, FileNotFoundError, AssertionError) as e:
        print(f"阻斷：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
