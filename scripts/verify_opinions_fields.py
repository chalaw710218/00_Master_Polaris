"""驗證 04_看法帳本.md 全部看法之五欄位完整性，並檢查看法帳本與審查報告是否出現過度斷言字詞。
過度斷言字詞清單：絕對、完全合規、嚴重違法、致命、高度可能、極可能。
"""
import argparse
import difflib
import pathlib
import re
import sys
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
OPINIONS_PATH = LOG_DIR / "04_看法帳本.md"
FACT_VAULT_PATH = LOG_DIR / "01_事實庫.md"
PENDING_VAULT_PATH = LOG_DIR / "00_待簽章區.md"

REQUIRED_FIELDS = ["【把握】", "【看法】", "【根據】", "【什麼情況代表我錯了】", "【結果】"]
OVERCLAIM_WORDS = ["絕對", "完全合規", "嚴重違法", "致命", "高度可能", "極可能", "將落入"]
OVERCLAIM_PATTERNS = [
    re.compile(r"明確(?:準用|適用|違法|合法|構成|屬於|禁止|違反|不構成|無效|有效|排除)"),
]
OUTLINE_FORBIDDEN_PHRASES = ["法定日數（10 日）", "法定日數（10日）", "至少 10 日", "至少10日"]
OUTLINE_PATH = LOG_DIR / "加盟合約條款大綱_草稿.md"


def check_overclaim_words(text: str, words: list[str] | None = None, check_patterns: bool = True) -> tuple[bool, list[str]]:
    """檢查文字中是否包含過度斷言字詞或斷言語境（如「明確準用」「明確適用」，但不誤擋「明確標示」「明確區分」）。"""
    target_words = words if words is not None else OVERCLAIM_WORDS
    hits = [w for w in target_words if w in text]
    if check_patterns:
        for pat in OVERCLAIM_PATTERNS:
            for m in pat.findall(text):
                if m not in hits:
                    hits.append(m)
    return (len(hits) == 0), hits


def check_outline_text(text: str) -> tuple[bool, list[str]]:
    """檢查加盟合約條款大綱是否含過度斷言字詞、明確斷言語境或已修正卻復活之錯誤用語。"""
    ok_oc, hits = check_overclaim_words(text, OVERCLAIM_WORDS + OUTLINE_FORBIDDEN_PHRASES, check_patterns=True)
    return ok_oc, hits


def load_vault_entries() -> list[tuple[str, str]]:
    """讀取事實庫與待簽章區全部 (標題, 原文) 清單。"""
    entries: list[tuple[str, str]] = []
    for p in (FACT_VAULT_PATH, PENDING_VAULT_PATH):
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        for b in re.split(r"(?=^### )", txt, flags=re.M):
            if not b.strip().startswith("### "):
                continue
            lines = b.splitlines()
            t = lines[0][4:].strip()
            m_q = re.search(r"^原文：「([\s\S]*?)」\s*$", b, flags=re.M)
            if m_q:
                entries.append((t, m_q.group(1).strip()))
    return entries


def normalize_quote_text(text: str) -> str:
    """以 NFKC 正規化相容漢字與全形半形括號，並移除全部空白。"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def _best_matching_fragment(q_cmp: str, aq_cmp: str) -> tuple[float, str]:
    """在較長條文原文中尋找與引文最相近之子片段與相似度。"""
    if len(aq_cmp) <= len(q_cmp):
        return difflib.SequenceMatcher(None, q_cmp, aq_cmp).ratio(), aq_cmp
    w = len(q_cmp)
    best_r = 0.0
    best_seg = aq_cmp[:w]
    step = max(1, w // 4)
    for i in range(0, len(aq_cmp) - w + 1, step):
        seg = aq_cmp[i : i + w]
        r = difflib.SequenceMatcher(None, q_cmp, seg).ratio()
        if r > best_r:
            best_r = r
            best_seg = seg
    # 微調邊界精算
    return best_r, best_seg


def classify_quote_issue(q_cmp: str, vault_entries: list[tuple[str, str]]) -> dict:
    """將未逐字命中的引文依相似度分類為 A 類 (>=0.8) 或 B 類 (<0.8)。"""
    best_ratio = 0.0
    best_seg = ""
    for _, q in vault_entries:
        aq_cmp = normalize_quote_text(q)
        r, seg = _best_matching_fragment(q_cmp, aq_cmp)
        if r > best_ratio:
            best_ratio = r
            best_seg = seg
    if best_ratio >= 0.8:
        diffs = []
        sm = difflib.SequenceMatcher(None, q_cmp, best_seg)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != "equal":
                diffs.append(f"{tag}: 引文「{q_cmp[i1:i2]}」 vs 原文「{best_seg[j1:j2]}」")
        return {
            "category": "A",
            "ratio": best_ratio,
            "nearest": best_seg,
            "diffs": "；".join(diffs),
        }
    return {"category": "B", "ratio": best_ratio, "nearest": "", "diffs": ""}


def check_opinion_quotes(block: str, vault_entries: list[tuple[str, str]]) -> list[dict]:
    """檢查單則看法引號「」內是否含省略號，及超過 15 字之引文是否逐字出現在根據條目或全庫原文中（緊接特定標註者除外）。"""
    issues: list[dict] = []
    m_view = re.search(r"-\s*\*\*【看法】\*\*[：:]([\s\S]*?)(?=-\s*\*\*【根據】\*\*|\Z)", block)
    view_text = m_view.group(1) if m_view else block

    m_acc = re.search(r"-\s*\*\*【根據】\*\*[：:]([\s\S]*?)(?=-\s*\*\*【什麼情況代表我錯了】\*\*|\Z)", block)
    acc_text = m_acc.group(1) if m_acc else ""
    cited_compact = [
        normalize_quote_text(q)
        for t, q in vault_entries
        if t in acc_text
    ]
    all_compact = [normalize_quote_text(q) for _, q in vault_entries]

    for m in re.finditer(r"「([^「」]+)」", view_text):
        q_raw = m.group(1)
        if "..." in q_raw or "…" in q_raw:
            issues.append({
                "reason": "引號內含省略號",
                "excerpt": q_raw,
                "category": "B",
                "nearest": "",
                "diffs": "",
                "field": "看法",
                "sentence": _extract_sentence(view_text, m.start(), m.end()),
                "cited_titles": [t for t, _ in vault_entries if t in acc_text],
                "clues": _extract_clues(view_text, m.start(), m.end(), q_raw, vault_entries),
            })
            continue
        after = view_text[m.end():]
        if after.startswith("（名稱，本次未取得原文）") or after.startswith("（摘要，非逐字）"):
            continue
        q_cmp = normalize_quote_text(q_raw)
        if len(q_cmp) > 15:
            in_cited = any(q_cmp in cq for cq in cited_compact)
            if not in_cited:
                in_all = any(q_cmp in aq for aq in all_compact)
                if not in_all:
                    cls = classify_quote_issue(q_cmp, vault_entries)
                    issues.append({
                        "reason": "超過15字引文未逐字出現於事實庫或待簽章區原文",
                        "excerpt": q_raw,
                        "category": cls["category"],
                        "nearest": cls["nearest"],
                        "diffs": cls["diffs"],
                        "field": "看法",
                        "sentence": _extract_sentence(view_text, m.start(), m.end()),
                        "cited_titles": [t for t, _ in vault_entries if t in acc_text],
                        "clues": _extract_clues(view_text, m.start(), m.end(), q_raw, vault_entries),
                    })
    return issues


def _extract_sentence(text: str, start: int, end: int) -> str:
    """從前一個句號、分號或項目符號，到後一個句號、分號或換行，取出所在整句。"""
    left = text[:start]
    right = text[end:]
    m_l = list(re.finditer(r"[。；\n]|(?:^|\s)\d+\.\s|\([a-zA-Z0-9一二三]+\)\s", left))
    s_idx = m_l[-1].end() if m_l else 0
    m_r = re.search(r"[。；\n]", right)
    e_idx = end + (m_r.end() if m_r else len(right))
    return text[s_idx:e_idx].strip()


def _extract_clues(text: str, start: int, end: int, q_raw: str, vault_entries: list[tuple[str, str]]) -> dict:
    """萃取引文前後 6 字線索及標題比對線索。"""
    pre6 = text[max(0, start - 6):start]
    post6 = text[end:min(len(text), end + 6)]
    pre_hits = [w for w in ("依據", "依", "原文", "條文", "規定", "明文") if w in pre6]
    post_hits = [w for w in ("等", "之", "（", "(") if w in post6]
    q_cmp = normalize_quote_text(q_raw)
    title_hits = [t for t, _ in vault_entries if q_cmp in normalize_quote_text(t)]
    return {
        "pre6": pre6,
        "pre_hits": pre_hits,
        "post6": post6,
        "post_hits": post_hits,
        "in_titles": title_hits,
    }


def verify_all(opinions_path: pathlib.Path | None = None, show_context: bool = False) -> int:
    target_path = opinions_path or OPINIONS_PATH
    txt = target_path.read_text(encoding="utf-8")
    blocks = [b for b in re.split(r"(?=^### 看法\s+\d+)", txt, flags=re.M) if b.strip().startswith("### 看法")]
    vault_entries = load_vault_entries()

    missing_issues = []
    overclaim_issues = []
    quote_issues = []
    for b in blocks:
        title = b.splitlines()[0].strip()
        miss = [r for r in REQUIRED_FIELDS if r not in b]
        if miss:
            missing_issues.append((title, miss))
        ok_w, hits = check_overclaim_words(b)
        if not ok_w:
            overclaim_issues.append((title, hits))
        q_errs = check_opinion_quotes(b, vault_entries)
        for item in q_errs:
            quote_issues.append((title, item))

    report_issues = []
    for rp in sorted(LOG_DIR.glob("審查_*.md")):
        rtxt = rp.read_text(encoding="utf-8")
        ok_r, rhits = check_overclaim_words(rtxt, ["高度可能", "極可能", "將落入"])
        if not ok_r:
            report_issues.append((rp.name, rhits))

    outline_issues = []
    if OUTLINE_PATH.exists():
        otxt = OUTLINE_PATH.read_text(encoding="utf-8")
        ok_o, ohits = check_outline_text(otxt)
        if not ok_o:
            outline_issues.append((OUTLINE_PATH.name, ohits))

    print(
        f"OPINIONS_COUNT={len(blocks)} MISSING={len(missing_issues)} "
        f"OVERCLAIM_OPINIONS={len(overclaim_issues)} OVERCLAIM_REPORTS={len(report_issues)} "
        f"OUTLINE_ISSUES={len(outline_issues)} QUOTE_ISSUES={len(quote_issues)}"
    )
    for t, m in missing_issues:
        print(f"  [MISSING] {t}: {m}")
    for t, h in overclaim_issues:
        print(f"  [OVERCLAIM_OPINION] {t}: {h}")
    for fn, h in report_issues:
        print(f"  [OVERCLAIM_REPORT] {fn}: {h}")
    for fn, h in outline_issues:
        print(f"  [OUTLINE_ISSUE] {fn}: {h}")
    if quote_issues:
        if show_context:
            print(f"=== 引文問題上下文明細（共 {len(quote_issues)} 項）===")
            for idx, (t, item) in enumerate(quote_issues, 1):
                c = item["clues"]
                print(f"--- [{idx:02d}] {t} ---")
                print(f"類別：{item['category']} | 引號內文字：「{item['excerpt']}」")
                print(f"所在欄位：{item['field']}欄")
                print(f"所在整句：{item['sentence']}")
                print(f"根據欄列出的條目標題（{len(item['cited_titles'])} 條）：{item['cited_titles']}")
                print(
                    f"線索(a)前6字({repr(c['pre6'])})命中：{c['pre_hits'] or '無'} | "
                    f"(b)後6字({repr(c['post6'])})命中：{c['post_hits'] or '無'} | "
                    f"(c)出現於庫內標題：{'是 ' + str(c['in_titles']) if c['in_titles'] else '否'}"
                )
                if item["category"] == "A":
                    print(f"A類最相近原文：「{item['nearest']}」 | 差異：{item['diffs']}")
        else:
            print("=== 引文問題分類表（看法編號 | 引號內文字 | 類別 | A類最相近原文片段與差異字）===")
            for t, item in quote_issues:
                m_no = re.search(r"看法\s+\d+", t)
                op_no = m_no.group(0) if m_no else t
                if item["category"] == "A":
                    print(f"  [A類] {op_no} | 「{item['excerpt']}」 | 最相近原文：「{item['nearest']}」 | 差異：{item['diffs']}")
                else:
                    print(f"  [B類] {op_no} | 「{item['excerpt']}」 | 原因：{item['reason']}")

    if missing_issues or overclaim_issues or report_issues or outline_issues or quote_issues:
        return 1
    print("ALL_PASS")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=None, help="指定看法帳本測試檔案路徑")
    ap.add_argument("--context", action="store_true", help="印出每一項引文問題的上下文與線索")
    args = ap.parse_args()
    raise SystemExit(verify_all(pathlib.Path(args.file) if args.file else None, show_context=args.context))
