"""第 60 輪第十輪審計（第 51～60 輪）：
用程式產生 01_Cognitive_Log/品碩今晚簽章清單_20261202.md，
全部條數、輪次歸屬、審查報告／看法引用比對、完全重複與重疊組數均由程式計算。
"""
import datetime
import json
import pathlib
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
PENDING = LOG_DIR / "00_待簽章區.md"
OPINIONS = LOG_DIR / "04_看法帳本.md"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
OUT_MD = LOG_DIR / "品碩今晚簽章清單_20261202.md"


def build_round_map() -> dict[str, str]:
    """從 learning_ledger.jsonl 反查每條標題／來源對應的輪次"""
    recs = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    title_to_round: dict[str, str] = {}
    source_to_round: dict[str, str] = {}
    for r in recs:
        rd = f"第 {r.get('round')} 輪" + (f" ({r.get('sub_action')})" if r.get("sub_action") else "")
        for t in r.get("added_titles", []):
            title_to_round[t] = rd
        note = r.get("note", "")
        # 從 note 的「法規 第N條: OK」反查
        for m in re.finditer(r"([\u4e00-\u9fff()（）]+(?:\s+第[0-9\-]+條(?:第[0-9]+項|第[0-9]+款)?|(?:\s+第[一二三四五六七八九十]+點))):\s*OK", note):
            source_to_round[m.group(1).strip()] = rd
    return title_to_round, source_to_round


def load_opinions() -> list[tuple[str, str]]:
    txt = OPINIONS.read_text(encoding="utf-8")
    blocks = re.split(r"(?=^### 看法\s+\d+)", txt, flags=re.M)
    res = []
    for b in blocks:
        m = re.match(r"^### (看法\s+\d+[^\n]*)", b.strip())
        if m:
            label = re.match(r"看法\s+\d+", m.group(1)).group(0)
            res.append((label, b))
    return res


def load_reports() -> list[tuple[str, str]]:
    res = []
    for p in sorted(LOG_DIR.glob("審查_*.md")):
        res.append((p.name, p.read_text(encoding="utf-8")))
    return res


CIRCLED_PARA = {
    "1": "①", "2": "②", "3": "③", "4": "④", "5": "⑤",
    "6": "⑥", "7": "⑦", "8": "⑧", "9": "⑨", "10": "⑩",
}
REV_CIRCLED = {v: k for k, v in CIRCLED_PARA.items()}

_STRIP_RE = re.compile(r"[《》「」 \t\u3000]+")
_ART_TOK = r"(?:第[0-9]+(?:-[0-9]+)?條|§[0-9]+(?:-[0-9]+)?)"
_PARA_TOK = r"(?:第[0-9]+項|第[0-9]+款|[①②③④⑤⑥⑦⑧⑨⑩])"
_CHAIN_ITEM = rf"(?:{_ART_TOK}(?:{_PARA_TOK})*|{_PARA_TOK}+)"
_CHAIN_RE = re.compile(rf"({_CHAIN_ITEM}(?:[、,，/／及與或]{_CHAIN_ITEM})*)")


def _extract_chain_refs(chain: str) -> list[tuple[str, str]]:
    """從緊接法規名稱後的條號列舉字串拆出所有 (art, para) 對。"""
    results: list[tuple[str, str]] = []
    cur_art: str | None = None
    for part in re.split(r"[、,，/／及與或]+", chain):
        if not part:
            continue
        m_art = re.match(r"^(?:第([0-9]+(?:-[0-9]+)?)條|§([0-9]+(?:-[0-9]+)?))(.*)$", part)
        if m_art:
            cur_art = m_art.group(1) or m_art.group(2)
            rest = m_art.group(3)
        else:
            rest = part
        if not cur_art:
            continue
        if not rest:
            results.append((cur_art, ""))
            continue
        found_para = False
        for m_p in re.finditer(r"第([0-9]+)項|第([0-9]+)款|([①②③④⑤⑥⑦⑧⑨⑩])", rest):
            found_para = True
            if m_p.group(1):
                results.append((cur_art, m_p.group(1)))
            elif m_p.group(2):
                results.append((cur_art, "k" + m_p.group(2)))
            elif m_p.group(3):
                results.append((cur_art, REV_CIRCLED[m_p.group(3)]))
        if not found_para:
            results.append((cur_art, ""))
    return results


def entry_mentioned_in(entry: dict, doc_text: str) -> bool:
    """檢查條目是否被某份審查報告或看法引用：
    比對前先正規化去掉《》「」與行內空白。
    1. 出現條目完整標題；或
    2. 「法規全名＋條號（＋項／款）」緊接出現（支援「法規名稱 第3條、第4條」同法列舉）。
    只出現「第24條」而不緊接該法規全名者不算引用。
    """
    norm_doc = _STRIP_RE.sub("", doc_text)
    title = _STRIP_RE.sub("", (entry.get("title") or "").strip())
    if title and title in norm_doc:
        return True
    ref = gate._entry_law_ref(entry)
    if ref:
        law, art, para = ref
        norm_law = _STRIP_RE.sub("", law)
        start = 0
        while True:
            idx = norm_doc.find(norm_law, start)
            if idx == -1:
                break
            after = norm_doc[idx + len(norm_law):]
            m_chain = _CHAIN_RE.match(after)
            if m_chain:
                for c_art, c_para in _extract_chain_refs(m_chain.group(1)):
                    if c_art == art:
                        if not para or c_para == para:
                            return True
            start = idx + len(norm_law)
        return False
    src = _STRIP_RE.sub("", (entry.get("source") or "").strip())
    return bool(src and src in norm_doc)


def infer_round(entry: dict, t_map: dict, s_map: dict) -> str:
    if entry["title"] in t_map:
        return t_map[entry["title"]]
    if entry["source"] in s_map:
        return s_map[entry["source"]]
    src = entry["source"]
    if "藥事法" in src:
        return "第 48 輪"
    if "全民健康保險醫療辦法 第3條第3項" in src:
        return "第 49 輪 (supplement)"
    if "全民健康保險醫療辦法" in src:
        return "第 49 輪"
    if "郵件處理規則" in src or "郵政法 第25條" in src:
        return "第 62 輪"
    if "郵務營業規章" in src:
        return "第 63 輪"
    if "郵政法" in src:
        return "第 50 輪"
    if "公平交易法" in src or "薦證廣告" in src or ("消費者保護法 第22條" in src):
        return "第 51 輪"
    if "廢棄物清理法 第5條第4項" in src:
        return "第 53 輪"
    if "廢棄物清理法" in src:
        return "第 52 輪"
    if "臺東市公所" in src:
        return "第 53 輪 (supplement)"
    if "消費者保護法" in src:
        return "第 54 輪"
    if "營業稅" in src or "稅籍登記" in src or "起徵點" in src:
        return "第 55 輪"
    if "職業安全衛生法" in src or ("勞工職業災害保險及保護法" in src and "第十條規定" not in src and "第10條第3項" not in src):
        return "第 56 輪"
    if "第10條第3項" in src or "第十條規定參加保險辦法" in src:
        return "第 57 輪"
    if "民法 第227條" in src or "民法 第495條" in src:
        return "第 59 輪"
    if "民法" in src:
        return "第 58 輪"
    return "未歸類"


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    pb_entries = gate.parse_entries_from_markdown(PENDING.read_text(encoding="utf-8"))
    t_map, s_map = build_round_map()
    opinions = load_opinions()
    reports = load_reports()
    dups, overlaps = gate.find_overlaps_and_duplicates()

    cited_rows = []
    uncited_rows = []

    for idx, e in enumerate(pb_entries, 1):
        rd = infer_round(e, t_map, s_map)
        refs = []
        for rname, rtxt in reports:
            if entry_mentioned_in(e, rtxt):
                refs.append(rname)
        for oname, otxt in opinions:
            if entry_mentioned_in(e, otxt):
                refs.append(oname)
        row = {
            "index": idx,
            "title": e["title"],
            "source": e["source"],
            "url": e["url"],
            "round": rd,
            "refs": refs,
        }
        if refs:
            cited_rows.append(row)
        else:
            uncited_rows.append(row)

    lines = [
        "# 品碩今晚簽章清單（2026-12-02｜第 51～60 輪十輪審計）",
        "",
        f"> 產生時間：{started}（全清單條數、引用關係與重複／重疊組數均由 `scripts/research/round_60_audit.py` 程式計算）",
        "",
        "## 一、待簽章區統計摘要",
        "",
        f"- **待簽章區總條數**：{len(pb_entries)} 條",
        f"- **已被審查報告或看法引用**：{len(cited_rows)} 條",
        f"- **尚未被任何審查報告或看法引用**：{len(uncited_rows)} 條",
        f"- **門禁 `check` 重複／重疊統計**：完全重複 {len(dups)} 組、重疊警告 {len(overlaps)} 組",
        "- **規則 B 候選規則（另以 `rule_store.py promote` 簽章）**：",
        "  - `R-20261202-47af2e`（食品代購／配送業別分流，草稿 001，可轉正）",
        "  - `R-20261202-4f0d24`（藥品舊版草稿 002，建議先不簽，待藥事法 §24、§70 簽入事實庫後再提草稿 002b）",
        "",
        "---",
        "",
        f"## 二、待簽章區逐條明細（已引用：{len(cited_rows)} 條）",
        "",
        "| # | 輪次 | 標題 | 出處網址 | 引用之審查報告／看法 |",
        "|---:|---|---|---|---|",
    ]
    for r in cited_rows:
        refs_str = "、".join(r["refs"])
        lines.append(f"| {r['index']} | {r['round']} | {r['title']} | {r['url']} | {refs_str} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 三、尚未被任何審查報告或看法引用之條目（{len(uncited_rows)} 條）",
        "",
    ])
    if not uncited_rows:
        lines.append("- （無；待簽章區全部條目均已被審查報告或看法引用）")
    else:
        lines.append("| # | 輪次 | 標題 | 出處網址 |")
        lines.append("|---:|---|---|---|")
        for r in uncited_rows:
            lines.append(f"| {r['index']} | {r['round']} | {r['title']} | {r['url']} |")

    lines.extend([
        "",
        "---",
        "",
        "## 四、第 51～64 輪新增與修改之看法（看法 018～024）",
        "",
        "- **看法 018**：生活管家 Threads 文案構成不實廣告之法規界線與審稿重點（第 51 輪新增、補件修正）",
        "- **看法 019**：生活管家代倒家戶垃圾應嚴格區分「當場交清潔隊」與「自行載往他處」之清除許可紅線（第 52 輪新增、第 53 輪補查臺東縣市自治法規與市公所專車代清運替代方案）",
        "- **看法 020**：生活管家到府推銷包月方案構成訪問交易之 7 日解約權、書面提供義務與 4 個月延長風險（第 54 輪新增、修補）",
        "- **看法 021**：個人名義經營生活管家（勞務）應區分「營業稅起徵點」與「稅籍登記義務」，並待向臺東國稅局確認（第 55 輪新增、修正）",
        "- **看法 022**：承攬跑腿專員可透過職業工會或個人特別加保職災險，生活管家仍負職安法事前告知與連帶風險（第 56 輪新增、第 57 輪補查子法與施行日期註記）",
        "- **看法 023**：承攬制無法免除生活管家對客戶財物損壞或遺失之契約賠償責任，賠償後得依民法 §227 或 §495 向有過失之承攬專員求償（第 58 輪新增、第 59 輪補查 §227、§495）",
        "- **看法 024**：代客至郵局領取掛號信與包裹依法規命令與郵務營業規章允許代理人收領，須依郵件種類備妥招領通知單、委託書或印章與代領人身分證件，並排除親收國際掛號函件（第 62 輪新增、第 63 輪補查中華郵政官方《郵務營業規章》PDF）",
        "",
        "---",
        "",
        "## 五、看法之間的衝突清單（交由品碩決定，未自行解耦）",
        "",
        "1. **看法 003 ✕ 看法 020**：看法 003 僅依消保法 §12① 設計包月費退費清算，未納入看法 020 查出之訪問／通訊交易 7 日無條件解約（§19①）、書面／電子 6 款資訊提供義務（§18）及未提供解約資訊時解約期延長至 4 個月（§19③）。",
        "2. **看法 007 ✕ 看法 020**：看法 007 依通訊交易合理例外情事準則排除生鮮 7 日猶豫期，惟依消保法 §19① 但書該例外僅限「通訊交易」，若改為到府推銷生鮮（訪問交易）則不得援引看法 007 排除解約權。",
        "3. **看法 009 ✕ 看法 022**：看法 009 外圍跑腿專員採承攬制之風險評估，漏列專員未自行加保職災險致事故後反訴實質僱傭之風險，以及職安法 §26① 原事業單位事前風險評估與危害告知管理成本。",
        "4. **看法 009 ✕ 看法 023**：看法 009 採承攬制雖可降低勞動從屬性風險，但依民法 §224、§535、§544 無法免除生活管家對客戶財物損壞或遺失之契約賠償責任（§189 僅限定作人侵權責任原則免責）。",
        "",
        "---",
        "",
        "## 六、2026-12-02 門禁修補清單（真實事故 ✕ 成對測試案例）",
        "",
        "1. **全法掃描誤將下一行章名併入前條**（真實事故：郵政法第 18 條誤併入第三章章名命中「遞送」）→ 統一全法掃描呼叫 `bionic_knowledge_gate.extract_lawall_article`，成對測試：`case_044_章名併入前條_應退回.md`、`case_045_同章正常條文_應通過.md`。",
        "2. **單項全文少於 20 字被字數底線攔截**（真實事故：公平交易法第 21 條第 4 項全文僅 16 字）→ 增補出處載明第 N 項且該項全文 < 20 字須 100% 等於整項才放行例外，成對測試：`case_046_短項缺字截斷_應退回.md`、`case_047_短項完整摘錄_應通過.md`。",
        "3. **短項切段誤將款號當成項次**（真實事故：廢棄物清理法第 46 條第 1 項第 1 款 14 字可能被誤當第 2 項放行）→ 以「一、」「二、」「（一）」開頭之款／目一律併回前一段，成對測試：`case_048_款誤當項_應退回.md`、`case_047_短項完整摘錄_應通過.md`。",
        "4. **只有網站選單的空殼頁被算成掃描 0 筆**（真實事故：臺東市公所收費標準頁僅有選單＋PDF 連結，未讀到條文）→ 新增 `has_regulation_content()` 檢查條文編號，無編號判「未讀到內容」，成對測試：`case_049_只有選單頁_應判未讀到.md`、`case_050_有條文頁_應判有內容.md`。",
        "5. **全法最後一條切到網頁頁尾**（真實事故：消保法第 64 條併入頁尾「書面文字登打製作」誤命中「書面」）→ `extract_lawall_article` 遇 `:::` 即截斷，成對測試：`case_051_末條併入頁尾_應退回.md`、`case_052_末條正常_應通過.md`。",
        "6. **法規名稱本身含條號遭非貪婪正則誤截**（真實事故：《勞工職業災害保險及保護法第十條規定參加保險辦法》誤把法規名「第十條」當成條號）→ 改為貪婪匹配全名取末段條號，成對測試：`case_053_法規名含條號錯條_應退回.md`、`case_054_法規名含條號正常_應通過.md`。",
        "7. **同條重複入庫且避免誤擋同項本文／但書**（真實事故：民法 §224、公平法 §21/§42、廢清法 §41/§46 重複入庫，以及自來水法 §93② 本文／但書與郵政法 §6 誤判）→ 改以（法規, 條, 項）＋原文正規化包含比對，同條同項且內容重複退回、其餘同條放行並輸出重疊警告，成對測試：`case_055_同條重複入庫_應退回.md`、`case_056_同條不同項_應通過並警告.md`、`case_057_同項本文但書_應通過並警告.md`。",
        "8. **簽章清單引用比對誤把別部法同號條文算成引用，及書名號列舉漏算**（真實事故：藥事法 第24條被誤算為 `審查_20261202_慢箋代領.md` 引用；《臺東市公所一般(事業)廢棄物代清運代處理收費標準》第 3 條、第 4 條被漏算）→ `round_60_audit.py` 改以正規化去除書名號與空白並展開同法列舉判定，成對測試：`case_058_同號不同法_應判未引用.md`、`case_059_同法同號_應判已引用.md`、`case_060_書名號列舉_應判已引用.md`。",
        "9. **PDF 頁碼行干擾標題判讀與中文條號含「百零〇」及多條 PDF 跨條防呆**（真實事故：《中華郵政股份有限公司郵務營業規章》PDF 首行頁碼「1」、第一百六十四條下一行頁碼「39」與「百」字中文條號）→ `extract_page_title` 略過純頁碼行、中文條號正則擴充「百零〇」並對多條 PDF 切出指定條號區間核驗，成對測試：`case_061_條號後接頁碼行_應通過.md`、`case_062_頁碼冒充條文_應退回.md`、`case_063_中文條號百零_應通過.md`、`case_064_中文條號錯號_應退回.md`。",
        "",
        "---",
        "",
        f"## 七、`check` 最新完全重複（{len(dups)} 組）與重疊警告（{len(overlaps)} 組）",
        "",
        "### 完全重複",
    ])
    for d in dups:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("### 重疊警告")
    for ov in overlaps:
        lines.append(f"- {ov}")
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    if "--round64" in sys.argv:
        round_num = 64
        topic_str = "第 64 輪收尾：補齊 PDF 頁碼與中文條號百零成對測試（case_061～064）並重算品碩今晚簽章清單"
        note_str = f"新增 case_061～064 成對測試與多條 PDF 條文區間核驗；重算 {OUT_MD.name}（含第 62、63 輪新條目）：待簽區總條數 {len(pb_entries)} 條（已引用 {len(cited_rows)} 條、未引用 {len(uncited_rows)} 條），完全重複 {len(dups)} 組、重疊 {len(overlaps)} 組。"
    elif "--round61" in sys.argv:
        round_num = 61
        topic_str = "修正簽章清單引用比對（法規全名＋條號緊接出現）並重算品碩今晚簽章清單"
        note_str = f"修正 round_60_audit.py 引用比對為完整標題或「法規全名＋條號（＋項／款）」緊接出現（新增 case_058/059）；重算 {OUT_MD.name}：待簽區總條數 {len(pb_entries)} 條（已引用 {len(cited_rows)} 條、未引用 {len(uncited_rows)} 條），完全重複 {len(dups)} 組、重疊 {len(overlaps)} 組。"
    else:
        round_num = 60
        topic_str = "第十輪審計（第 51～60 輪）：修補重複檢查比對原文內容並產生品碩今晚簽章清單"
        note_str = f"修補門禁重複檢查加入原文包含比對（新增 case_057）；程式產生 {OUT_MD.name}：待簽區總條數 {len(pb_entries)} 條（已引用 {len(cited_rows)} 條、未引用 {len(uncited_rows)} 條），完全重複 {len(dups)} 組、重疊 {len(overlaps)} 組。"
    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": round_num,
        "topic": topic_str,
        "started": started,
        "ended": ended,
        "status": "completed",
        "pending_total": len(pb_entries),
        "pending_cited": len(cited_rows),
        "pending_uncited": len(uncited_rows),
        "duplicates_count": len(dups),
        "overlaps_count": len(overlaps),
        "checklist_file": OUT_MD.name,
        "note": note_str,
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"簽章清單已產生: {OUT_MD}")
    print(f"待簽區總條數: {len(pb_entries)} | 已引用: {len(cited_rows)} | 未引用: {len(uncited_rows)}")
    print(f"完全重複: {len(dups)} 組 | 重疊警告: {len(overlaps)} 組")
    for d in dups:
        print(" ", d)
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
