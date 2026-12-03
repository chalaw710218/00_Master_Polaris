"""第 70 輪腳本：
1. 補入《消費者保護法》第 7 條（自快照 f052ff34ba62.txt 切出）至待簽章區。
2. 第十輪審計（第 61～70 輪）：以程式產生 01_Cognitive_Log/品碩簽章清單_20261203.md，
   全部條數、輪次、引用關係（呼叫 round_60_audit.entry_mentioned_in）、重複／重疊組數與
   加盟資訊揭露檢查表「待品碩提供」項數均由程式計算。
3. 追加 learning_ledger.jsonl 第 70 輪紀錄。
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import bionic_knowledge_gate as gate  # noqa: E402
import round_60_audit as r60  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
PENDING = LOG_DIR / "00_待簽章區.md"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
CHECKLIST_FRANCHISE = LOG_DIR / "加盟資訊揭露檢查表.md"
OUT_MD = LOG_DIR / "品碩簽章清單_20261203.md"
CPA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0170001"


def infer_round_70(entry: dict, t_map: dict, s_map: dict) -> str:
    if entry["title"] in t_map:
        return t_map[entry["title"]]
    if entry["source"] in s_map:
        return s_map[entry["source"]]
    src = entry["source"]
    if "公平交易法 第25條" in src or "加盟業主經營行為" in src:
        return "第 66 輪"
    if "商標法" in src:
        return "第 67 輪"
    if "營業秘密法" in src or "民法 第247-1條" in src:
        return "第 68 輪"
    if "民法 第169條" in src or "民法 第103條" in src:
        return "第 69 輪"
    if "消費者保護法 第7條" in src:
        return "第 70 輪 (修第 69 輪)"
    return "未歸類"


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()

    # 1. 補入消費者保護法第 7 條（若待簽區尚無）
    pb_raw = PENDING.read_text(encoding="utf-8") if PENDING.exists() else ""
    cpa7_title = "消費者保護法 第7條 提供服務之企業經營者應確保服務具合理期待安全性違反致生損害負連帶賠償責任"
    add_cpa7_status = "ALREADY_IN_PENDING"
    if cpa7_title not in pb_raw:
        cpa_txt = gate.get_page_text(CPA_URL)
        q_cpa7 = re.sub(r"\s+", " ", gate.extract_lawall_article(cpa_txt, "7") or "").strip()
        r = subprocess.run(
            [
                sys.executable,
                str(GATE),
                "add",
                "--title",
                cpa7_title,
                "--source",
                "消費者保護法 第7條",
                "--url",
                CPA_URL,
                "--quote",
                q_cpa7,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        add_cpa7_status = "OK" if r.returncode == 0 else f"REJECTED: {(r.stdout + r.stderr).strip()}"
        print(f"[ADD 消保法§7] {add_cpa7_status}")

    # 2. 統計待簽章區全部條目與引用關係
    pb_entries = gate.parse_entries_from_markdown(PENDING.read_text(encoding="utf-8"))
    t_map, s_map = r60.build_round_map()
    opinions = r60.load_opinions()
    reports = r60.load_reports()
    dups, overlaps = gate.find_overlaps_and_duplicates()

    cited_rows = []
    uncited_rows = []
    for idx, e in enumerate(pb_entries, 1):
        rd = infer_round_70(e, t_map, s_map)
        refs = []
        for rname, rtxt in reports:
            if r60.entry_mentioned_in(e, rtxt):
                refs.append(rname)
        for oname, otxt in opinions:
            if r60.entry_mentioned_in(e, otxt):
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

    # 3. 程式統計 加盟資訊揭露檢查表.md 中「待品碩提供」的項目
    cl_lines = CHECKLIST_FRANCHISE.read_text(encoding="utf-8").splitlines()
    tbd_rows = []
    for ln in cl_lines:
        if re.match(r"^\|\s*\d+\s*\|", ln.strip()) and "待品碩提供" in ln:
            cols = [c.strip() for c in ln.strip().strip("|").split("|")]
            tbd_rows.append((cols[0], cols[1], cols[2], cols[3]))

    # 4. 產出 01_Cognitive_Log/品碩簽章清單_20261203.md
    lines = [
        "# 品碩簽章清單（2026-12-03｜第 61～70 輪十輪審計＋加盟專題 1～4）",
        "",
        f"> 產生時間：{started}（全部條數、引用關係、重複／重疊組數與「待品碩提供」項數均由 `scripts/research/round_70_audit.py` 程式計算）",
        "",
        "## 一、待簽章區統計摘要",
        "",
        f"- **待簽章區總條數**：{len(pb_entries)} 條",
        f"- **已被審查報告或看法引用**：{len(cited_rows)} 條",
        f"- **尚未被任何審查報告或看法引用**：{len(uncited_rows)} 條",
        f"- **門禁 `check` 重複／重疊統計**：完全重複 {len(dups)} 組、重疊警告 {len(overlaps)} 組",
        "- **規則 B 候選規則（另以 `rule_store.py promote` 簽章）**：",
        "  - `R-20261203-305598`（藥品新版草稿 002b，已補入藥事法 §24、§70，可轉正）",
        "  - `R-20261202-4f0d24`（藥品舊版草稿 002，已被 002b 取代，不需轉正）",
        "",
        "---",
        "",
        f"## 二、待簽章區逐條明細（已引用：{len(cited_rows)} 條）",
        "",
        "| # | 輪次 | 標題 | 出處網址 | 引用之審查報告／看法 |",
        "|---:|---|---|---|---|",
    ]
    for r in cited_rows:
        lines.append(f"| {r['index']} | {r['round']} | {r['title']} | {r['url']} | {'、'.join(r['refs'])} |")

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
        "## 四、看法 025～028（加盟專題）彼此及與舊看法之衝突清單（交由品碩決定，未自行解耦）",
        "",
        "1. **看法 025／028 ✕ 看法 015（規則 B `R-20261202-47af2e`）**：看法 015 係就生活管家單一主體討論食品販售業與物流業登錄；開放加盟後加盟店為獨立事業主體（看法 028），須各自辦理營業登記與食品業者登錄，且相關限制須依看法 025（處理原則第三點(六)）於締約前揭露，原看法 015 尚未區分總部與加盟店之各自登錄責任。",
        "2. **看法 025／027 ✕ 看法 016（個資與門鎖密碼保管）**：看法 016 假設由生活管家單一主體保管客戶地址、鑰匙與門鎖密碼；開放加盟後若總部與加盟店共用派單系統或客戶名單（看法 027），涉及跨獨立事業主體之個資蒐集、處理、利用與授權告知，原看法 016 尚未涵蓋總部與加盟店間個資責任切分。",
        "3. **看法 028 ✕ 看法 003／020（包月費 7 日解約與退費清算）**：看法 003／020 假設由生活管家收受包月費並負責 15 日內全額退費或未履約清算；若由加盟店獨立接單收款（看法 028），加盟店倒閉或解約退場時，既有包月客戶未履約退費或由總部／他店承接之善後責任歸屬尚未於看法 003 規範。",
        "",
        "---",
        "",
        f"## 五、《加盟資訊揭露檢查表》中「待品碩提供」項目清單（共 {len(tbd_rows)} 項，由程式計算）",
        "",
        "| 檢查表 # | 法定揭露事項 | 法規依據 | 待品碩提供內容 |",
        "|---:|---|---|---|",
    ])
    for no, item, basis, st in tbd_rows:
        lines.append(f"| {no} | {item} | {basis} | {st} |")

    lines.extend([
        "",
        "---",
        "",
        "## 六、2026-12-03 門禁與測試修補清單（真實事故 ✕ 成對測試案例）",
        "",
        "1. **測試案例依賴真實事實庫致簽章後誤報失敗**（真實事故：昨晚 `民法 第188條第3項` 簽入事實庫後，`case_056` 比對實庫誤觸重複退回）→ `run_cases.py` 新增 `門禁add_同條不同項` 改用獨立 seed 測試庫隔離實庫變動（`case_056_同條不同項_應通過並警告.md` 與 `case_055_同條重複入庫_應退回.md`）。",
        "2. **檢查表跨行條款於「例如：」處被截斷漏列舉例**（真實事故：第 66 輪產出之 `加盟資訊揭露檢查表.md` 第 6 項只切到「例如：」漏掉第 (六) 款底下 5 個舉例）→ `round_66_fix.py` 改跨行切段並新增 `check_checklist_completeness()`，成對測試：`case_065_檢查表截斷至例如_應退回.md`、`case_066_檢查表原文完整_應通過.md`。",
        "3. **網頁導覽選單字詞被算進規章內文關鍵字次數**（真實事故：第 69 輪掃描公平會快照 `ce6c845d1378.txt` 整頁，將選單「熱門：不實廣告 加盟」「加盟資訊專區」算進計數致「加盟」誤算為 64 次，內文實為 57 次）→ 改以 `round_66_research.split_points()` 僅掃描第一點至第六點內文，成對測試：`case_067_選單字詞不計入_應判0.md`、`case_068_內文字詞計入_應判命中.md`。",
        "",
    ])

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 70,
        "topic": "第十輪審計（第 61～70 輪）＋修第 69 輪（內文計數防選單干擾、消保法 §7/§8/§23 判斷與 §7 入庫）",
        "started": started,
        "ended": ended,
        "status": "completed",
        "cpa7_add_status": add_cpa7_status,
        "pending_total": len(pb_entries),
        "pending_cited": len(cited_rows),
        "pending_uncited": len(uncited_rows),
        "duplicates_count": len(dups),
        "overlaps_count": len(overlaps),
        "tbd_items_count": len(tbd_rows),
        "checklist_file": OUT_MD.name,
        "note": f"補入消保法 §7（{add_cpa7_status}）；新增 case_067/068 驗證選單字詞不計入內文；程式產生 {OUT_MD.name}：待簽區 {len(pb_entries)} 條（已引用 {len(cited_rows)}、未引用 {len(uncited_rows)}），完全重複 {len(dups)} 組、重疊 {len(overlaps)} 組，檢查表「待品碩提供」{len(tbd_rows)} 項。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"簽章清單: {OUT_MD.name}")
    print(f"待簽區總條數: {len(pb_entries)} | 已引用: {len(cited_rows)} | 未引用: {len(uncited_rows)}")
    print(f"完全重複: {len(dups)} 組 | 重疊警告: {len(overlaps)} 組")
    print(f"加盟資訊揭露檢查表「待品碩提供」項數: {len(tbd_rows)} 項")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
