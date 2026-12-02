"""第 65 輪腳本：
1. 依品碩裁決第 4 點（留新移舊），只處理「完全重複」（法規、條、項相同且原文實質重複）的舊格式條目，
   先於暫存複本驗證 cmd_check 簽章通過，再將舊條目移至 01_Cognitive_Log/_舊條目封存.md。
2. 列出「舊條目有新版但新版未完全涵蓋（如舊整條 vs 新第 N 項）」之清單供品碩決定，不改動。
3. 以程式更新 04_看法帳本.md 與 審查_*.md 中引用舊標題之處為新標題，輸出變動明細。
4. 核對 B規則草稿_002b.md 全部 11 條依據與事實庫標題一致後，呼叫 propose_b_draft.py 提交。
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
FACT_BANK = LOG_DIR / "01_事實庫.md"
ARCHIVE_FILE = LOG_DIR / "_舊條目封存.md"
OPINIONS = LOG_DIR / "04_看法帳本.md"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
DRAFT_002B = LOG_DIR / "B規則草稿_002b.md"


def is_old_format(title: str) -> bool:
    return bool(re.match(r"^\d+\.\s+", title.strip()))


def split_markdown_blocks(md_text: str) -> tuple[str, list[tuple[str, str]]]:
    """回傳 (標頭文字, [(entry_title, raw_block), ...])，保留原始文字精確不變。"""
    parts = re.split(r"(?m)(?=^### )", md_text)
    header = parts[0]
    blocks: list[tuple[str, str]] = []
    for p in parts[1:]:
        first_line = p.splitlines()[0]
        title = first_line[4:].strip()
        blocks.append((title, p))
    return header, blocks


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    fb_text = FACT_BANK.read_text(encoding="utf-8")
    entries = gate.parse_entries_from_markdown(fb_text)

    # 1. 找出完全重複組（同法規、條、項且原文包含重複）中的「舊格式 -> 新格式」對應
    exact_groups: dict[tuple[str, str, str], list[dict]] = {}
    law_art_groups: dict[tuple[str, str], list[dict]] = {}
    for e in entries:
        ref = gate._entry_law_ref(e)
        if not ref:
            continue
        law, art, para = ref
        exact_groups.setdefault((law, art, para), []).append(e)
        law_art_groups.setdefault((law, art), []).append(e)

    to_archive: dict[str, str] = {}  # old_title -> new_title
    for (law, art, para), grp in sorted(exact_groups.items()):
        if len(grp) < 2:
            continue
        olds = [x for x in grp if is_old_format(x["title"])]
        news = [x for x in grp if not is_old_format(x["title"])]
        for o in olds:
            for n in news:
                if gate._quotes_overlap_contain(o["quote"], n["quote"]):
                    to_archive[o["title"]] = n["title"]
                    break

    # 2. 找出「舊格式條目有同條新版，但新版未完全涵蓋（如舊整條 vs 新特定項）」供品碩決定
    partial_for_founder: list[tuple[str, list[str]]] = []
    for (law, art), grp in sorted(law_art_groups.items()):
        olds = [x for x in grp if is_old_format(x["title"]) and x["title"] not in to_archive]
        news = [x for x in grp if not is_old_format(x["title"])]
        if olds and news:
            for o in olds:
                partial_for_founder.append((o["title"], [n["title"] for n in news]))

    print("=== 一、偵測結果 ===")
    print(f"完全重複需移至封存（舊 -> 新）：{len(to_archive)} 筆")
    for o, n in to_archive.items():
        print(f"  [封存] {o}")
        print(f"    -> [保留] {n}")

    print(f"\n留給品碩決定的清單（舊條目有新版但新版未完全涵蓋，不動）：{len(partial_for_founder)} 筆")
    for o, ns in partial_for_founder:
        print(f"  - 舊: {o}")
        for n in ns:
            print(f"    新: {n}")

    # 3. 切分區塊並在暫存複本先測試簽章驗證
    header, blocks = split_markdown_blocks(fb_text)
    kept_blocks: list[str] = []
    archived_blocks: list[tuple[str, str]] = []
    for t, raw in blocks:
        if t in to_archive:
            archived_blocks.append((t, raw))
        else:
            kept_blocks.append(raw)

    new_fb_text = header + "".join(kept_blocks)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False, suffix=".md") as tf:
        tmp_path = pathlib.Path(tf.name)
        tf.write(new_fb_text)

    try:
        ok_sig, cnt, illegals = gate.cmd_check(fact_bank_path=tmp_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    print(f"\n=== 二、暫存複本簽章相容性預檢 ===")
    print(f"ok={ok_sig} | remaining_entries={cnt} | illegals={len(illegals)}")
    if not ok_sig or illegals:
        print("❌ 移動將導致簽章失效，停止寫入！需要品碩簽章！")
        for ln, why in illegals[:10]:
            print(f"  L{ln}: {why}")
        return 2

    # 4. 寫入 _舊條目封存.md 並更新 01_事實庫.md
    if archived_blocks:
        archive_header = (
            "# 事實庫舊格式重複條目封存檔（封存後不可再引用）\n\n"
            f"> 封存時間：{started}（依創辦人品碩 2026-12-02 裁決第 4 點「留新移舊」，由 `scripts/research/round_65_dedup_and_002b.py` 程式移出）\n\n---\n\n"
        )
        existing_archive = ARCHIVE_FILE.read_text(encoding="utf-8") if ARCHIVE_FILE.exists() else archive_header
        add_chunks = []
        for t, raw in archived_blocks:
            note = f"> 封存說明（{started}）：因與新版標準條目「{to_archive[t]}」完全重複，依品碩裁決移出封存；封存後不可再引用。\n\n"
            add_chunks.append(note + raw.strip() + "\n\n---\n\n")
        ARCHIVE_FILE.write_text(existing_archive + "".join(add_chunks), encoding="utf-8")
        FACT_BANK.write_text(new_fb_text, encoding="utf-8")
        print(f"✅ 已將 {len(archived_blocks)} 筆舊條目移至 {ARCHIVE_FILE.name} 並更新 {FACT_BANK.name}")

    # 5. 更新看法帳本與審查報告中引用舊標題之處
    print("\n=== 三、更新看法帳本與審查報告引用 ===")
    target_files = [OPINIONS] + sorted(LOG_DIR.glob("審查_*.md"))
    replaced_summary: list[tuple[str, int]] = []
    for fpath in target_files:
        txt = fpath.read_text(encoding="utf-8")
        total_n = 0
        new_txt = txt
        for old_t, new_t in to_archive.items():
            c = new_txt.count(old_t)
            if c > 0:
                new_txt = new_txt.replace(old_t, new_t)
                total_n += c
        if total_n > 0:
            fpath.write_text(new_txt, encoding="utf-8")
            replaced_summary.append((fpath.name, total_n))
            print(f"  [更新] {fpath.name}: {total_n} 處")
    if not replaced_summary:
        print("  （無任何檔案引用到封存之舊標題）")

    # 6. 核對 B規則草稿_002b.md 全部 11 條依據是否與事實庫完全一致
    print("\n=== 四、核對 B規則草稿_002b.md 依據與提交 ===")
    latest_titles = {e["title"] for e in gate.parse_entries_from_markdown(FACT_BANK.read_text(encoding="utf-8"))}
    draft_lines = DRAFT_002B.read_text(encoding="utf-8").splitlines()
    basis_list = [l[2:].strip() for l in draft_lines if l.strip().startswith("- ")]
    missing = [b for b in basis_list if b not in latest_titles]
    print(f"草稿 002b 依據數: {len(basis_list)} 條 | 與事實庫不符: {len(missing)} 條")
    for m in missing:
        print("  [缺漏/不符]", m)
    if missing:
        return 3

    # 呼叫 propose_b_draft.py 提交 002b
    p_prop = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "research" / "propose_b_draft.py"), DRAFT_002B.name],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    print(p_prop.stdout.strip())
    if p_prop.stderr.strip():
        print("STDERR:", p_prop.stderr.strip())

    # 7. 追加 ledger 第 65 輪紀錄
    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 65,
        "topic": "執行品碩裁決第 4 點（完全重複舊條目留新移舊封存）並提交藥品規則草稿 002b",
        "started": started,
        "ended": ended,
        "status": "completed" if p_prop.returncode == 0 else "partial",
        "archived_titles": list(to_archive.keys()),
        "partial_left_for_founder_count": len(partial_for_founder),
        "replaced_files": replaced_summary,
        "propose_002b_exit": p_prop.returncode,
        "note": f"移出 {len(archived_blocks)} 筆完全重複舊條目至 _舊條目封存.md；保留 {len(partial_for_founder)} 筆未完全涵蓋舊條目待品碩決定；更新引用 {len(replaced_summary)} 檔；提交 B規則草稿_002b.md (exit={p_prop.returncode})。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return p_prop.returncode


if __name__ == "__main__":
    raise SystemExit(main())
