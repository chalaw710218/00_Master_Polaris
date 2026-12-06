"""scan_b2_lawall.py — 補查表 B2 中全國法規資料庫法規之 LawAll 頁首施行狀態"""

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bionic_knowledge_gate as gate


def extract_law_name(header_snippet: str) -> str:
    m = re.search(r"法規名稱[：:]\s*(.+?)(?:\s+EN|\s+修正日期[：:]|\s+發布日期[：:]|\s+公布日期[：:]|\s+生效狀態[：:])", header_snippet)
    return m.group(1).strip() if m else "未知"


def main() -> None:
    snap_dir = HERE / "snapshots"
    before_count = len([p for p in snap_dir.iterdir() if p.is_file()])
    print(f"SNAP_COUNT_BEFORE={before_count}")

    pcode_entries: dict[str, list[dict]] = {}
    non_lawmoj: list[dict] = []

    for loc, path in [("事實庫", gate.FACT_BANK_PATH), ("待簽章區", gate.PENDING_BANK_PATH)]:
        if not path.exists():
            continue
        for e in gate.parse_entries_from_markdown(path.read_text(encoding="utf-8")):
            ref = gate.parse_law_ref(e["source"]) or gate.parse_law_ref(e["title"])
            if not ref:
                continue
            snap = gate.get_snapshot_path(e["url"])
            if not snap.exists():
                continue
            page_text = snap.read_text(encoding="utf-8")
            has_header, _, _ = gate.extract_header_effective_status(page_text)
            if has_header:
                continue
            # 屬 B2
            m_pcode = re.search(r"pcode=([^&\s]+)", e["url"])
            if "law.moj.gov.tw" in e["url"] and m_pcode:
                pc = m_pcode.group(1)
                pcode_entries.setdefault(pc, []).append({
                    "loc": loc,
                    "line": e["title_line"],
                    "title": e["title"],
                    "art_no": ref[1],
                    "url": e["url"],
                })
            else:
                non_lawmoj.append({
                    "loc": loc,
                    "line": e["title_line"],
                    "title": e["title"],
                    "url": e["url"],
                })

    print(f"UNIQUE_PCODES_COUNT={len(pcode_entries)}")
    print("UNIQUE_PCODES=" + ", ".join(sorted(pcode_entries.keys())))
    print(f"\n=== 非全國法規資料庫（需人工，共 {len(non_lawmoj)} 條）===")
    for i, r in enumerate(non_lawmoj, 1):
        print(f"  {i} | {r['loc']} | 第{r['line']}行 | {r['title']} | {r['url']} | 非全國法規資料庫，需人工")

    print("\n=== 各 pcode LawAll 頁首施行狀態檢查表 ===")
    print("pcode | 法規名稱 | 頁首讀得到 | 含尚未生效 | 頁首尚未施行條號 | B2引用條數 | 落在清單內條數")

    unreadable_pcodes = 0
    pending_pcodes = 0
    in_list_hits: list[dict] = []

    for pc in sorted(pcode_entries.keys()):
        entries = pcode_entries[pc]
        lawall_url = f"https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode={pc}"
        has_header, has_pending, header_snippet, tag = gate.get_header_status_with_fallback(
            lawall_url, "", allow_network=True
        )
        if not has_header:
            unreadable_pcodes += 1
            print(f"{pc} | 無法檢查({tag}) | 否(無法檢查) | 不確定 | - | {len(entries)} | 0")
            continue

        law_name = extract_law_name(header_snippet)
        if has_pending:
            pending_pcodes += 1
            mentioned = gate.extract_header_mentioned_pending_articles(header_snippet)
            sorted_arts = sorted(mentioned, key=lambda x: [int(p) for p in x.split("-")])
            arts_str = "、".join(f"第{a}條" for a in sorted_arts) if sorted_arts else "（無列舉條號）"
            hits = [item for item in entries if item["art_no"] in mentioned]
            for h in hits:
                in_list_hits.append({**h, "pcode": pc, "law_name": law_name})
            print(f"{pc} | {law_name} | 是 | 是 | {arts_str} | {len(entries)} | {len(hits)}")
        else:
            print(f"{pc} | {law_name} | 是 | 否 | 無 | {len(entries)} | 0")

    after_count = len([p for p in snap_dir.iterdir() if p.is_file()])
    print(f"\nSNAP_COUNT_AFTER={after_count}")
    print(f"SNAP_ADDED={after_count - before_count}")

    print("\n=== 統計 ===")
    print(f"不重複 pcode 數: {len(pcode_entries)}")
    print(f"頁首讀不到數: {unreadable_pcodes}")
    print(f"含尚未生效數: {pending_pcodes}")
    print(f"落在清單內的條目數: {len(in_list_hits)}")
    for i, h in enumerate(in_list_hits, 1):
        print(f"  命中-{i} | {h['loc']} | 第{h['line']}行 | {h['pcode']} | {h['law_name']} | 第{h['art_no']}條 | {h['title']}")


if __name__ == "__main__":
    main()
