"""scan_effective_status.py — 純只讀掃描事實庫與待簽章區條目之施行狀態（三表守恆版）"""

import datetime
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bionic_knowledge_gate as gate


def snapshot_dir_stats(snap_dir: Path) -> tuple[int, str]:
    files = [p for p in snap_dir.iterdir() if p.is_file()]
    if not files:
        return 0, "N/A"
    max_mtime = max(p.stat().st_mtime for p in files)
    dt = datetime.datetime.fromtimestamp(max_mtime, tz=datetime.timezone(datetime.timedelta(hours=8)))
    return len(files), f"{dt.isoformat()} (mtime={max_mtime:.6f})"


def load_snapshot_only(url: str, cache: dict[str, str | None]) -> str | None:
    if url in cache:
        return cache[url]
    snap = gate.get_snapshot_path(url)
    if not snap.exists():
        cache[url] = None
        return None
    text = snap.read_text(encoding="utf-8")
    cache[url] = text
    return text


def extract_law_name(header_snippet: str) -> str:
    m = re.search(r"法規名稱[：:]\s*(.+?)(?:\s+EN|\s+修正日期[：:]|\s+發布日期[：:]|\s+公布日期[：:]|\s+生效狀態[：:])", header_snippet)
    return m.group(1).strip() if m else "未知"


def classify_no_header_reason(url: str, page_text: str) -> str:
    if url.lower().endswith(".pdf") or "law.moj.gov.tw" not in url:
        return "頁面是 PDF 或非全國法規資料庫"
    if "法規名稱" not in page_text:
        return "頁面沒有「法規名稱：」"
    return "頁面缺少修正日期/發布日期/生效狀態頁首結構"


def main() -> None:
    snap_dir = HERE / "snapshots"
    before_cnt, before_mtime = snapshot_dir_stats(snap_dir)
    print(f"SNAP_BEFORE: count={before_cnt}, max_mtime={before_mtime}")

    sources = [
        ("事實庫", gate.FACT_BANK_PATH),
        ("待簽章區", gate.PENDING_BANK_PATH),
    ]

    page_cache: dict[str, str | None] = {}
    table_a: dict[str, dict] = {}
    b1_rows: list[dict] = []
    b2_rows: list[dict] = []
    b3_rows: list[dict] = []
    table_c_count = 0
    total_scanned = 0

    for loc, path in sources:
        if not path.exists():
            continue
        entries = gate.parse_entries_from_markdown(path.read_text(encoding="utf-8"))
        for e in entries:
            total_scanned += 1
            title = e["title"]
            source = e["source"]
            url = e["url"]
            line_no = e["title_line"]
            has_eff_note = bool(e.get("effective_note"))

            ref = gate.parse_law_ref(source) or gate.parse_law_ref(title)
            if not ref:
                b1_rows.append({"loc": loc, "line": line_no, "title": title, "source": source})
                continue

            art_no = ref[1]
            page_text = load_snapshot_only(url, page_cache)
            if page_text is None:
                b3_rows.append({"loc": loc, "line": line_no, "title": title, "url": url, "reason": "快照不存在"})
                continue

            has_header, has_pending, header_snippet, _ = gate.get_header_status_with_fallback(
                url, page_text, allow_network=False
            )
            if not has_header:
                b2_rows.append({
                    "loc": loc,
                    "line": line_no,
                    "title": title,
                    "url": url,
                    "reason": classify_no_header_reason(url, page_text),
                })
                continue

            if has_pending:
                mentioned = gate.extract_header_mentioned_pending_articles(header_snippet)
                if url not in table_a:
                    sorted_arts = sorted(mentioned, key=lambda x: [int(p) for p in x.split("-")])
                    arts_str = "、".join(f"第{a}條" for a in sorted_arts) if sorted_arts else "（無列舉條號）"
                    table_a[url] = {
                        "url": url,
                        "law_name": extract_law_name(header_snippet),
                        "pending_arts": arts_str,
                        "fact_refs": 0,
                        "pending_refs": 0,
                        "in_list_count": 0,
                        "has_note_count": 0,
                    }
                rec = table_a[url]
                if loc == "事實庫":
                    rec["fact_refs"] += 1
                else:
                    rec["pending_refs"] += 1
                if art_no in mentioned:
                    rec["in_list_count"] += 1
                    if has_eff_note:
                        rec["has_note_count"] += 1
            else:
                table_c_count += 1

    after_cnt, after_mtime = snapshot_dir_stats(snap_dir)
    print(f"SNAP_AFTER:  count={after_cnt}, max_mtime={after_mtime}")

    table_a_total_refs = sum(r["fact_refs"] + r["pending_refs"] for r in table_a.values())
    b_total = len(b1_rows) + len(b2_rows) + len(b3_rows)
    sum_abc = table_a_total_refs + b_total + table_c_count

    print("\n=== 表 A：頁首含尚未生效字樣之來源 ===")
    print(f"表 A 來源數={len(table_a)}, 涵蓋條數={table_a_total_refs}")
    print("來源網址 | 法規名稱 | 頁首列出的尚未施行條號 | 事實庫引用數 | 待簽章區引用數 | 落在清單內條數 | 其中有施行註記數")
    for r in sorted(table_a.values(), key=lambda x: x["url"]):
        print(f"{r['url']} | {r['law_name']} | {r['pending_arts']} | {r['fact_refs']} | {r['pending_refs']} | {r['in_list_count']} | {r['has_note_count']}")

    print(f"\n=== 表 B：無法檢查（共 {b_total} 條）===")
    print(f"B1（讀不出條號：函釋/新聞/行政規則）條數={len(b1_rows)}")
    print(f"B2（有條號但讀不出頁首）條數={len(b2_rows)}")
    for idx, r in enumerate(b2_rows, 1):
        print(f"  B2-{idx} | {r['loc']} | 第{r['line']}行 | {r['title']} | {r['url']} | {r['reason']}")
    print(f"B3（有條號但快照/網頁讀不到）條數={len(b3_rows)}")
    for idx, r in enumerate(b3_rows, 1):
        print(f"  B3-{idx} | {r['loc']} | 第{r['line']}行 | {r['title']} | {r['url']} | {r['reason']}")

    print(f"\n=== 表 C：已讀到頁首且無尚未生效字樣（條號可讀）條數 ===")
    print(f"表 C 條數={table_c_count}")

    print("\n=== 總數守恆檢查 ===")
    print(f"掃描總條數={total_scanned}")
    print(f"三表加總={table_a_total_refs} + {b_total} + {table_c_count} = {sum_abc}")
    print(f"差額={total_scanned - sum_abc}")


if __name__ == "__main__":
    main()
