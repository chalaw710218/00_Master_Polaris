#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/cabinet_inventory.py
# 摘要：唯讀盤點 00-00_Gamification_Engine/ 下所有閣員辦公室之雙系統（A 知識入庫門禁 ＋ B 母版 v6.5 規則引擎）現況，輸出 00-00_Gamification_Engine/_cabinet_inventory.csv 與總結統計。
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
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
ENGINE_DIR = ROOT / "00-00_Gamification_Engine"
CSV_OUT = ENGINE_DIR / "_cabinet_inventory.csv"
SKILLS_DIR = ROOT / ".agents" / "skills"
BIONIC_CORE = SKILLS_DIR / "bionic-learning-system" / "bionic_core"
VAULTS_DIR = BIONIC_CORE / "vaults"
REGISTRY_PATH = BIONIC_CORE / "verifier_registry.json"

OFFICE_ROLE_MAP = {
    "Office_of_the_Architect_Neo": ("neo", "尼奧"),
    "Office_of_the_CEO_Yuki": ("yuki", "雪"),
    "Office_of_the_CFO_Abacus": ("abacus", "芒格"),
    "Office_of_the_CIO_Falcon": ("falcon", "雪柔"),
    "Office_of_the_CMO_Taylor": ("taylor", "泰勒絲"),
    "Office_of_the_CQO_Deming": ("deming", "戴明"),
    "Office_of_the_CTO_Linus": ("linus", "林納斯"),
    "Office_of_the_CVO_Josef": ("josef", "約瑟夫"),
    "Office_of_the_Forensic_Raven": ("raven", "渡鴉"),
    "Office_of_the_Operative_Kage": ("kage", "影"),
    "Office_of_the_Scout_Ada": ("ada", "艾達"),
}

NON_CABINET_OFFICES = {"Office_of_the_Founder_Boss"}

# 明寫每位有知識門禁閣員之 (門禁腳本路徑, 事實庫路徑)，未列於此者一律視為無門禁
GATE_MAP: dict[str, tuple[str, str]] = {
    "yuki": (
        "00-00_Gamification_Engine/Office_of_the_CEO_Yuki/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CEO_Yuki/01_Cognitive_Log/01_Experiences_and_Evidence.md",
    ),
    "linus": (
        "00-00_Gamification_Engine/Office_of_the_CTO_Linus/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CTO_Linus/01_Cognitive_Log/01_Experiences_and_Evidence.md",
    ),
    "falcon": (
        "scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CIO_Falcon/01_Cognitive_Log/01_事實庫.md",
    ),
    "ada": (
        "00-00_Gamification_Engine/Office_of_the_Scout_Ada/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_Scout_Ada/01_Cognitive_Log/01_事實庫.md",
    ),
    "kage": (
        "00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/scripts/bionic_knowledge_gate.py",
        "00-03_Brand_LifeButler/00-03-06_Threads_Meow_Hub/data/fact_bank.md",
    ),
    "deming": (
        "00-00_Gamification_Engine/Office_of_the_CQO_Deming/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CQO_Deming/01_Cognitive_Log/01_Experiences_and_Evidence.md",
    ),
    "neo": (
        "00-00_Gamification_Engine/Office_of_the_Architect_Neo/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_Architect_Neo/01_Cognitive_Log/01_事實庫.md",
    ),
    "taylor": (
        "00-00_Gamification_Engine/Office_of_the_CMO_Taylor/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CMO_Taylor/01_Cognitive_Log/01_事實庫.md",
    ),
    "abacus": (
        "00-00_Gamification_Engine/Office_of_the_CFO_Abacus/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CFO_Abacus/01_Cognitive_Log/01_事實庫.md",
    ),
    "josef": (
        "00-00_Gamification_Engine/Office_of_the_CVO_Josef/scripts/bionic_knowledge_gate.py",
        "00-00_Gamification_Engine/Office_of_the_CVO_Josef/01_Cognitive_Log/01_事實庫.md",
    ),
}

HEADERS = [
    "閣員",
    "子版技能路徑",
    "子版 base_master 版本",
    "子版 status",
    "【A 知識門禁】有無 bionic_knowledge_gate.py",
    "門禁版本",
    "add/prepare 是否強制 --url --quote",
    "事實庫條目數",
    "含網址條目數",
    "有無 ingest_signatures.jsonl",
    "門禁 check 的 Exit Code",
    "【B 規則引擎】有無 Adapter",
    "標準樣本筆數",
    "cycle_ledger 輪數",
    "cycle_ledger 有無停機鎖",
    "active 規則數",
]


def _extract_frontmatter(text: str) -> str:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[1]
    return ""


def _extract_base_master_version(fm_text: str) -> str:
    m = re.search(r"^\s*base_master\s*:\s*(.+)$", fm_text, re.M | re.I)
    if not m:
        return ""
    raw = m.group(1).strip().strip('"').strip("'")
    m_ver = re.search(r"(v\d+\.\d+(?:-MASTER)?)", raw, re.I)
    return m_ver.group(1) if m_ver else raw


def read_skill_meta(role: str) -> tuple[str, str, str]:
    skill_path = SKILLS_DIR / f"bionic-learning-{role}" / "SKILL.md"
    if not skill_path.is_file():
        return "讀不到", "讀不到", "讀不到"

    skill_rel = skill_path.relative_to(ROOT).as_posix()
    txt = skill_path.read_text(encoding="utf-8", errors="replace")
    fm = _extract_frontmatter(txt)
    m_st = re.search(r"^\s*status\s*:\s*(.+)$", fm, re.M | re.I)
    status_val = m_st.group(1).strip().strip('"').strip("'") if m_st else "讀不到"
    bm_ver = _extract_base_master_version(fm)
    return skill_rel, (bm_ver if bm_ver else "讀不到"), status_val


def resolve_gate_and_fact(office_dir: Path, role: str) -> tuple[str, Path | None, Path | None]:
    if role in GATE_MAP:
        gate_rel, fact_rel = GATE_MAP[role]
        gate_path = ROOT / gate_rel
        fact_path = ROOT / fact_rel
        if gate_path.is_file():
            has_gate = "有"
        else:
            has_gate = "無"
            gate_path = None
        return has_gate, gate_path, (fact_path if fact_path.is_file() else None)

    candidates = [
        office_dir / "01_Cognitive_Log" / "01_事實庫.md",
        office_dir / "01_Cognitive_Log" / "01_Experiences_and_Evidence.md",
        office_dir / "ledgers" / "01_Hard_Data_Ledger.md",
        office_dir / "01_Raven_Cognitive_Ledger.md",
    ]
    fact_path = next((c for c in candidates if c.is_file()), None)
    return "無", None, fact_path


def inspect_gate_meta(gate_path: Path | None) -> tuple[str, str]:
    if not gate_path or not gate_path.is_file():
        return "無門禁", "無門禁"

    src = gate_path.read_text(encoding="utf-8", errors="replace")
    head5 = "\n".join(src.splitlines()[:5])
    m_ver = re.search(r"v\d+\.\d+", head5, re.I)
    gate_ver = m_ver.group(0) if m_ver else "讀不到"

    if re.search(r"if\s+url\s+is\s+not\s+None\s+or\s+quote\s+is\s+not\s+None", src):
        strict_url_quote = "否"
    elif re.search(r"if\s+not\s+url\b", src) and re.search(r"if\s+not\s+quote\b", src):
        strict_url_quote = "是"
    else:
        strict_url_quote = "讀不到"

    return gate_ver, strict_url_quote


def count_fact_entries(fact_path: Path | None) -> tuple[str, str]:
    if not fact_path or not fact_path.is_file():
        return "讀不到", "讀不到"

    text = fact_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    url_re = re.compile(r"https?://\S+", re.I)

    def count_blocks(start_pat: re.Pattern[str], stop_pat: re.Pattern[str]) -> tuple[int, int]:
        blocks: list[list[str]] = []
        cur: list[str] | None = None
        for ln in lines:
            if start_pat.match(ln):
                if cur is not None:
                    blocks.append(cur)
                cur = [ln]
            elif cur is not None:
                if stop_pat.match(ln) or ln.strip() == "---":
                    blocks.append(cur)
                    cur = None
                else:
                    cur.append(ln)
        if cur is not None:
            blocks.append(cur)
        total = len(blocks)
        with_url = sum(1 for blk in blocks if url_re.search("\n".join(blk)))
        return total, with_url

    num_start = re.compile(r"^\d+\.\s+\*\*")
    h3_start = re.compile(r"^###\s+")
    heading_stop = re.compile(r"^#{1,3}\s+")

    if any(num_start.match(ln) for ln in lines):
        tot, u_cnt = count_blocks(num_start, heading_stop)
        return str(tot), str(u_cnt)

    if any(h3_start.match(ln) for ln in lines):
        tot, u_cnt = count_blocks(h3_start, heading_stop)
        return str(tot), str(u_cnt)

    table_rows: list[str] = []
    in_table = False
    passed_sep = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            if re.match(r"^\|\s*:?-{2,}", s):
                in_table = True
                passed_sep = True
                continue
            if in_table and passed_sep:
                table_rows.append(s)
        else:
            in_table = False
            passed_sep = False
    if table_rows:
        tot = len(table_rows)
        u_cnt = sum(1 for r in table_rows if url_re.search(r))
        return str(tot), str(u_cnt)

    return "0", "0"


def check_signatures(office_dir: Path, gate_path: Path | None) -> str:
    if gate_path and gate_path.is_file():
        gate_sig = gate_path.parent.parent / "logs" / "ingest_signatures.jsonl"
        if gate_sig.is_file():
            return "有"
    std_sig = office_dir / "logs" / "ingest_signatures.jsonl"
    if std_sig.is_file():
        return "有"
    falcon_sig = office_dir / "01_Cognitive_Log" / "01_事實庫.sigs.jsonl"
    if falcon_sig.is_file():
        return "有 (01_事實庫.sigs.jsonl)"
    return "無"


def run_gate_check(gate_path: Path | None) -> str:
    if not gate_path or not gate_path.is_file():
        return "無門禁"
    try:
        proc = subprocess.run(
            [sys.executable, str(gate_path), "check"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
            cwd=str(ROOT),
        )
        return str(proc.returncode)
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception:
        return "讀不到"


def read_bionic_engine(role: str, registry: dict[str, dict]) -> tuple[str, str, str, str, str]:
    cfg = registry.get(role, {})
    adapter_rel = str(cfg.get("adapter_script", "")).strip()
    has_adapter = "有" if (adapter_rel and (ROOT / adapter_rel).is_file()) else "無"

    dataset_rel = str(cfg.get("dataset_path", "")).strip()
    if dataset_rel and (ROOT / dataset_rel).is_file():
        ds_lines = [ln for ln in (ROOT / dataset_rel).read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        sample_count = str(len(ds_lines))
    else:
        sample_count = "讀不到"

    cycles_file = VAULTS_DIR / f"{role}_cycles.jsonl"
    if not cycles_file.is_file():
        ledger_rounds = "0"
        ledger_locked = "無"
    else:
        try:
            proc = subprocess.run(
                [sys.executable, str(BIONIC_CORE / "cycle_ledger.py"), "status", "--office", role],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                cwd=str(ROOT),
            )
            out = (proc.stdout + "\n" + proc.stderr).strip()
            m_rnd = re.search(r"已完成\s*(\d+)\s*輪", out)
            m_lck = re.search(r"停機鎖=(是|否)", out)
            ledger_rounds = m_rnd.group(1) if m_rnd else "讀不到"
            ledger_locked = m_lck.group(1) if m_lck else "讀不到"
        except Exception:
            ledger_rounds = "讀不到"
            ledger_locked = "讀不到"

    rules_file = VAULTS_DIR / f"{role}_rules.jsonl"
    if not rules_file.is_file():
        active_count = "0"
    else:
        try:
            proc = subprocess.run(
                [sys.executable, str(BIONIC_CORE / "rule_store.py"), "list", "--office", role],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                cwd=str(ROOT),
            )
            if proc.returncode != 0:
                active_count = "讀不到"
            else:
                active_count = str(sum(1 for ln in proc.stdout.splitlines() if "[active]" in ln))
        except Exception:
            active_count = "讀不到"

    return has_adapter, sample_count, ledger_rounds, ledger_locked, active_count


def main() -> None:
    if REGISTRY_PATH.is_file():
        registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8")).get("registry", {})
    else:
        registry = {}

    office_dirs = sorted(d for d in ENGINE_DIR.glob("Office_of_the_*") if d.is_dir())
    rows: list[list[str]] = []

    for office_dir in office_dirs:
        if office_dir.name in NON_CABINET_OFFICES:
            print(f"（略過非閣員目錄：{office_dir.name}）")
            continue

        if office_dir.name in OFFICE_ROLE_MAP:
            role, zh_name = OFFICE_ROLE_MAP[office_dir.name]
            member_label = f"{zh_name} ({role})"
        else:
            role = office_dir.name.split("_")[-1].lower()
            member_label = office_dir.name

        print(f"正在盤點：{member_label} ...")
        skill_rel, bm_ver, status_val = read_skill_meta(role)
        has_gate, gate_path, fact_path = resolve_gate_and_fact(office_dir, role)
        gate_ver, strict_url_quote = inspect_gate_meta(gate_path)
        fact_total, fact_url = count_fact_entries(fact_path)
        has_sig = check_signatures(office_dir, gate_path)
        gate_exit = run_gate_check(gate_path)
        has_adapter, sample_count, ledger_rounds, ledger_locked, active_count = read_bionic_engine(role, registry)

        rows.append([
            member_label,
            skill_rel,
            bm_ver,
            status_val,
            has_gate,
            gate_ver,
            strict_url_quote,
            fact_total,
            fact_url,
            has_sig,
            gate_exit,
            has_adapter,
            sample_count,
            ledger_rounds,
            ledger_locked,
            active_count,
        ])

    with open(CSV_OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(rows)

    total = len(rows)
    a_online = sum(1 for r in rows if r[4].startswith("有"))
    b_adapter = sum(1 for r in rows if r[11] == "有")
    a_failed = sum(1 for r in rows if r[10] not in ("0", "無門禁"))
    b_locked = sum(1 for r in rows if r[14] == "是")

    print("=" * 60)
    print("【全內閣雙系統盤點總結（程式計算）】")
    print(f"- 輸出檔案：{CSV_OUT.relative_to(ROOT).as_posix()}")
    print(f"- 閣員總數：{total}")
    print(f"- A 已上線幾位：{a_online}")
    print(f"- B 已接 Adapter 幾位：{b_adapter}")
    print(f"- A 的 check 失敗幾位：{a_failed}")
    print(f"- B 的帳本停機鎖幾位：{b_locked}")
    print("=" * 60)


if __name__ == "__main__":
    main()
