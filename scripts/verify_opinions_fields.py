"""驗證 04_看法帳本.md 全部看法之五欄位完整性，並檢查看法帳本與審查報告是否出現過度斷言字詞。
過度斷言字詞清單：絕對、完全合規、嚴重違法、致命、高度可能、極可能。
"""
import pathlib
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
OPINIONS_PATH = LOG_DIR / "04_看法帳本.md"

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


def verify_all() -> int:
    txt = OPINIONS_PATH.read_text(encoding="utf-8")
    blocks = [b for b in re.split(r"(?=^### 看法\s+\d+)", txt, flags=re.M) if b.strip().startswith("### 看法")]

    missing_issues = []
    overclaim_issues = []
    for b in blocks:
        title = b.splitlines()[0].strip()
        miss = [r for r in REQUIRED_FIELDS if r not in b]
        if miss:
            missing_issues.append((title, miss))
        ok_w, hits = check_overclaim_words(b)
        if not ok_w:
            overclaim_issues.append((title, hits))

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
        f"OUTLINE_ISSUES={len(outline_issues)}"
    )
    for t, m in missing_issues:
        print(f"  [MISSING] {t}: {m}")
    for t, h in overclaim_issues:
        print(f"  [OVERCLAIM_OPINION] {t}: {h}")
    for fn, h in report_issues:
        print(f"  [OVERCLAIM_REPORT] {fn}: {h}")
    for fn, h in outline_issues:
        print(f"  [OUTLINE_ISSUE] {fn}: {h}")

    if missing_issues or overclaim_issues or report_issues or outline_issues:
        return 1
    print("ALL_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(verify_all())
