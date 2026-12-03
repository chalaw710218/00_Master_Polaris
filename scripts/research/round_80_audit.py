"""
round_80_audit.py — 第 80 輪：第十輪審計（第 71～80 輪，2026-12-03 最後一輪）
1. 以程式更新 01_Cognitive_Log/品碩簽章清單_20261203.md（含一般待簽條目、2 條取代案獨立專區、規則候選 R-20261203-305598、看法 029～034 衝突清單、12/03 全部門禁修補清單）。
2. 以程式從 加盟合約條款大綱_草稿.md、加盟資訊揭露檢查表.md、加盟店開業前登記檢查表.md 彙整全部「待品碩決定／待品碩提供」項目並去重，產出 01_Cognitive_Log/品碩加盟準備事項_20261203.md。
3. 追加 learning_ledger.jsonl 第 80 輪紀錄。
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
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import bionic_knowledge_gate as gate  # noqa: E402
import round_60_audit as r60  # noqa: E402

LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
PENDING = LOG_DIR / "00_待簽章區.md"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
OUTLINE = LOG_DIR / "加盟合約條款大綱_草稿.md"
CL_DISCLOSE = LOG_DIR / "加盟資訊揭露檢查表.md"
CL_REG = LOG_DIR / "加盟店開業前登記檢查表.md"
OUT_SIGN = LOG_DIR / "品碩簽章清單_20261203.md"
OUT_PREP = LOG_DIR / "品碩加盟準備事項_20261203.md"


def infer_round_80(entry: dict, t_map: dict, s_map: dict) -> str:
    if entry.get("replaces"):
        return "第 75～76 輪（取代案）"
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
        return "第 70 輪"
    if "個人資料保護法" in src:
        return "第 71～72 輪"
    if "多層次傳銷管理法" in src:
        return "第 72 輪"
    if any(k in src for k in ("民法 第294條", "民法 第300條", "民法 第301條")):
        return "第 73 輪"
    if any(k in src for k in ("民法 第226條", "民法 第254條", "民法 第256條", "民法 第259條")) or "商業登記法" in src:
        return "第 74 輪"
    if any(k in src for k in ("公平交易法 第19條", "公平交易法 第40條", "公平交易法施行細則 第25條")):
        return "第 78 輪"
    if any(k in src for k in ("公平交易法 第20條", "公平交易法施行細則 第28條")):
        return "第 79 輪"
    return "未歸類"


def build_prep_checklist() -> list[dict]:
    """從三份加盟文件程式擷取全部「待品碩決定／待品碩提供」項目並去重，回傳最終清單。"""
    items: list[dict] = []

    # 1. 從 加盟合約條款大綱_草稿.md 擷取全部【待品碩決定】
    cur_clause = ""
    for ln in OUTLINE.read_text(encoding="utf-8").splitlines():
        m_cl = re.match(r"^## (第[一二三四五六七八九十0-9]+條：.+)$", ln.strip())
        if m_cl:
            cur_clause = m_cl.group(1)
            continue
        m_tbd = re.match(r"^- 【待品碩決定】(.+)$", ln.strip())
        if m_tbd:
            items.append({
                "category": cur_clause,
                "content": m_tbd.group(1).strip(),
                "sources": ["加盟合約條款大綱_草稿.md"],
            })

    # 2. 從 加盟資訊揭露檢查表.md 擷取全部「待品碩提供」列，若與大綱主題重疊則合併來源，未重疊者新增
    # 對應大綱關鍵字映射（用於精準去重合併）
    disclose_merge_keywords = {
        "開始營運前之各項費用": "加盟金、權利金",
        "加盟營運期間之各項費用": "加盟金、權利金",
        "授權加盟店使用之智慧財產權": "商標申請／註冊狀態",
        "經營協助及訓練指導": None,  # 獨立項目，保留
        "加盟店營業區域所在市、縣（市）": "商圈保障／區域劃分",
        "契約存續期間，對於加盟經營關係之限制": "品牌識別物料清單",
        "加盟契約變更、終止及解除": "加盟店退場前",
    }
    for ln in CL_DISCLOSE.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\|\s*\d+\s*\|", ln.strip()) and "待品碩提供" in ln:
            cols = [c.strip() for c in ln.strip().strip("|").split("|")]
            no, item_name, _basis, status_txt = cols[0], cols[1], cols[2], cols[3]
            src_tag = f"加盟資訊揭露檢查表.md（第 {no} 項）"
            merged = False
            for k_prefix, target_kw in disclose_merge_keywords.items():
                if k_prefix in item_name and target_kw:
                    for it in items:
                        if target_kw in it["content"]:
                            if src_tag not in it["sources"]:
                                it["sources"].append(src_tag)
                            merged = True
                            break
                    break
            if not merged:
                items.append({
                    "category": "簽約前資訊揭露（待品碩提供）",
                    "content": f"{item_name}：{status_txt.replace('待品碩提供：', '').replace('待品碩提供', '').strip() or item_name}",
                    "sources": [src_tag],
                })

    # 3. 從 加盟店開業前登記檢查表.md 擷取 6 項開業前核對項目，與大綱重疊者合併來源，未重疊者保留
    reg_merge_keywords = {
        "商業登記": "商業／公司登記與稅籍登記",
        "稅籍登記": "商業／公司登記與稅籍登記",
        "網路銷售頁面揭露": "統一獨立經營標示",
        "食品業者登錄——販售業": "非登不可販售業",
        "食品業者登錄——物流業": "非登不可販售業",
        "對外獨立經營標示": "統一獨立經營標示",
    }
    for ln in CL_REG.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\|\s*\d+\s*\|", ln.strip()):
            cols = [c.strip() for c in ln.strip().strip("|").split("|")]
            no, item_name = cols[0], cols[1]
            src_tag = f"加盟店開業前登記檢查表.md（第 {no} 項）"
            merged = False
            for k_prefix, target_kw in reg_merge_keywords.items():
                if k_prefix in item_name:
                    for it in items:
                        if target_kw in it["content"]:
                            if src_tag not in it["sources"]:
                                it["sources"].append(src_tag)
                            merged = True
                            break
                    break
            if not merged:
                items.append({
                    "category": "加盟店開業前登記查核",
                    "content": f"開業前核對「{item_name}」完成狀態",
                    "sources": [src_tag],
                })

    return items


def main() -> int:
    tz = datetime.timezone(datetime.timedelta(hours=8))
    started = datetime.datetime.now(tz).isoformat()

    pb_entries = gate.parse_entries_from_markdown(PENDING.read_text(encoding="utf-8"))
    t_map, s_map = r60.build_round_map()
    opinions = r60.load_opinions()
    reports = r60.load_reports()
    dups, overlaps = gate.find_overlaps_and_duplicates()

    normal_rows = []
    replace_rows = []
    uncited_rows = []

    for idx, e in enumerate(pb_entries, 1):
        rd = infer_round_80(e, t_map, s_map)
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
            "replaces": e.get("replaces"),
        }
        if not refs:
            uncited_rows.append(row)
        if e.get("replaces"):
            replace_rows.append(row)
        else:
            normal_rows.append(row)

    # 第 71～80 輪看法（029～034）與舊看法衝突清單（交給品碩決定，未自行解耦）
    conflicts = [
        "看法 029 ✕ 看法 016（客戶個資與門鎖密碼保管）：看法 016 假設單一主體保管，加盟後須由品碩決定採「總部委託處理（§4＋細則§8）」或「獨立蒐集互享（§8＋§9①＋§20①）」架構與退出刪除機制。",
        "看法 031 ✕ 看法 003／020（包月客戶退費與退場善後）：看法 003／020 假設由生活管家單一主體收費並退費，加盟店獨立收款倒閉時之債務承擔同意（民法 §300、§301）與履約保證金／總部統收機制待品碩裁決。",
        "看法 032 ✕ 看法 015（營業登記與食品業者登錄）：看法 015 係針對總部單一主體，加盟店為獨立主體須各自辦理商工／稅籍與販售業／物流業食品登錄，開業前是否一律強制辦妥或允許未達 5 萬元起徵點暫免商業登記待品碩裁決。",
        "看法 033 ✕ 看法 006／020（服務定價原則）：既有定價規範以單一品牌統一收費為前提，開放加盟後強制固定售價涉公平法 §19（服務推論可能適用）與 §40① 罰鍰風險，改採建議售價或最高價上限待品碩裁決。",
        "看法 034 ✕ 看法 025（指定採購限制與事前揭露）：依處理原則第三點揭露採購限制僅處理公平法 §25 資訊不對稱，不豁免 §20 第 5 款限制競爭審查，品牌制服與通用清潔耗材之採購邊界待品碩裁決。",
    ]

    # 2026-12-03 全部門禁與測試修補清單（真實事故 ＋ 測試案例編號）
    gate_fixes_1203 = [
        "測試案例依賴真實事實庫致簽章後誤報失敗（真實事故：民法 §188③ 簽入事實庫後 case_056 比對實庫誤觸重複退回）→ 改用獨立 seed 測試庫隔離實庫（`case_055`、`case_056`）。",
        "檢查表跨行條款於「例如：」處截斷漏列舉例（真實事故：第 66 輪加盟資訊揭露檢查表第 6 項截斷漏列 5 個舉例）→ 改跨行切段並新增完整性檢查（`case_065`、`case_066`）。",
        "網頁導覽選單字詞計入規章內文關鍵字次數（真實事故：第 69 輪公平會快照把選單「加盟」計入致誤算 64 次，內文實為 57 次）→ 改為僅掃描第一～六點內文（`case_067`、`case_068`）。",
        "LawOldVer 舊版法規頁硬換行致摘句夾雜多餘空格（真實事故：第 71 輪個資法現行版舊頁切出摘句出現多餘空格）→ 新增 `join_lawoldver_wraps()` 直接接合硬換行（`case_069`、`case_070`）。",
        "過度斷言字詞未被程式攔截（真實事故：第 72 輪審查報告與看法再出現「高度可能」）→ 獨立建置 `verify_opinions_fields.py` 攔截過度斷言字詞清單（`case_071`、`case_072`）。",
        "已簽章舊條目核驗失敗缺乏合法取代途徑致 check 卡在 Exit 1（真實事故：第 72 輪加強 LawOldVer 檢查後事實庫既有個資法 §27①、§48② 含空格致 check 失敗）→ `add` 新增 `--replaces`、`sign` 原子移舊至封存區、`check` 轉「待品碩簽章取代」警告 Exit 0（`case_073`、`case_074`、`case_075`）。",
        "取代案標題加註修改過程字眼致污染事實庫永久標題（真實事故：第 75 輪取代案標題附加「（無空格修正版）」）→ 帶 `--replaces` 時允許新標題與被取代舊標題完全相同，未帶 `--replaces` 仍退回（`case_076`、`case_077`）。",
        "整合大綱重新改寫導致已修正舊錯誤復活（真實事故：第 76 輪大綱第一條改寫復活「法定日數（10 日）」、第六條出現「將落入」）→ 大綱改逐字引用看法且新增復活錯誤與過度斷言攔截（`case_078`、`case_079`）。",
        "「明確準用／明確適用」斷言語境未被攔截且須避免誤擋「明確標示」動作詞（真實事故：第 78 輪對加盟店自行提供服務寫出「明確準用第 19 條」）→ `verify_opinions_fields.py` 新增明確斷言語境正則檢查並區分動作詞（`case_080`、`case_081`）。",
    ]

    # 一、寫出 01_Cognitive_Log/品碩簽章清單_20261203.md
    sign_lines = [
        "# 品碩簽章清單（2026-12-03｜第 71～80 輪十輪審計＋加盟專題 1～10 最終版）",
        "",
        f"> 產生時間：{started}（全部條數、取代案條數、引用關係、重複／重疊組數與門禁修補項數均由 `scripts/research/round_80_audit.py` 程式計算）",
        "",
        "## 一、待簽章區統計摘要",
        "",
        f"- **待簽章區總條數**：{len(pb_entries)} 條（一般新增 {len(normal_rows)} 條 ＋ 取代案 {len(replace_rows)} 條）",
        f"- **已被審查報告或看法引用**：{len(pb_entries) - len(uncited_rows)} 條",
        f"- **尚未被任何審查報告或看法引用**：{len(uncited_rows)} 條",
        f"- **門禁 `check` 重複／重疊統計**：完全重複 {len(dups)} 組、重疊警告 {len(overlaps)} 組",
        "- **規則 B 候選規則（另由品碩決定是否執行 `rule_store.py promote` 轉正）**：",
        "  - `R-20261203-305598`（藥品新版草稿 `002b`，已補入藥事法 §24、§70，待品碩決定是否轉正）",
        "  - `R-20261202-4f0d24`（藥品舊版草稿 `002`，已被 `002b` 取代，不需轉正）",
        "",
        "---",
        "",
        f"## 二、一般新增待簽章條目明細（共 {len(normal_rows)} 條）",
        "",
        "| # | 輪次 | 標題 | 出處網址 | 引用之審查報告／看法 |",
        "|---:|---|---|---|---|",
    ]
    for r in normal_rows:
        refs_str = "、".join(r["refs"]) if r["refs"] else "（未引用）"
        sign_lines.append(f"| {r['index']} | {r['round']} | {r['title']} | {r['url']} | {refs_str} |")

    sign_lines.extend([
        "",
        "---",
        "",
        f"## 三、取代案專區（共 {len(replace_rows)} 條｜簽章時會自動把舊條目移到封存區）",
        "",
        "> **說明**：以下條目為針對事實庫既有含多餘空格之 `LawOldVer` 舊條目所提出之無空格修正取代案（與舊條目完全相同標題）。品碩執行 `bionic_knowledge_gate.py sign` 簽章入庫的同一步，程式會自動將事實庫中的舊條目移至 `01_Cognitive_Log/_舊條目封存.md`（任一步失敗則全部回滾）。",
        "",
        "| # | 輪次 | 標題（同舊標題） | 欲取代之舊條目 | 出處網址 | 引用之審查報告／看法 |",
        "|---:|---|---|---|---|---|",
    ])
    for r in replace_rows:
        refs_str = "、".join(r["refs"]) if r["refs"] else "（未引用）"
        sign_lines.append(f"| {r['index']} | {r['round']} | {r['title']} | {r['replaces']} | {r['url']} | {refs_str} |")

    sign_lines.extend([
        "",
        "---",
        "",
        f"## 四、尚未被任何審查報告或看法引用之條目（共 {len(uncited_rows)} 條）",
        "",
    ])
    if not uncited_rows:
        sign_lines.append("- （無；待簽章區全部條目均已被審查報告或看法引用）")
    else:
        for r in uncited_rows:
            sign_lines.append(f"- #{r['index']}｜{r['round']}｜{r['title']}｜{r['url']}")

    sign_lines.extend([
        "",
        "---",
        "",
        f"## 五、第 71～80 輪新增看法（029～034）與舊看法之衝突清單（共 {len(conflicts)} 條，交給品碩決定，未自行解耦）",
        "",
    ])
    for i, c in enumerate(conflicts, 1):
        sign_lines.append(f"{i}. {c}")

    sign_lines.extend([
        "",
        "---",
        "",
        f"## 六、2026-12-03 全部門禁與測試修補清單（共 {len(gate_fixes_1203)} 項，由程式計算）",
        "",
    ])
    for i, fx in enumerate(gate_fixes_1203, 1):
        sign_lines.append(f"{i}. {fx}")

    OUT_SIGN.write_text("\n".join(sign_lines) + "\n", encoding="utf-8")

    # 二、寫出 01_Cognitive_Log/品碩加盟準備事項_20261203.md
    prep_items = build_prep_checklist()
    prep_lines = [
        "# 品碩加盟準備事項（2026-12-03 彙整去重版）",
        "",
        f"> 產生時間：{started}（由 `scripts/research/round_80_audit.py` 程式自 `加盟合約條款大綱_草稿.md`、`加盟資訊揭露檢查表.md`、`加盟店開業前登記檢查表.md` 自動彙整並去重，合計 **{len(prep_items)} 項**）",
        "> 備註：本清單供創辦人（品碩）逐項決策與準備資料，定案後交由律師審閱並轉為正式加盟合約與締約前資訊揭露書。",
        "",
        "| # | 所屬條款／類別 | 待品碩決定／提供事項 | 來源文件（去重合併） |",
        "|---:|---|---|---|",
    ]
    for i, it in enumerate(prep_items, 1):
        prep_lines.append(f"| {i} | {it['category']} | {it['content']} | {'；'.join(it['sources'])} |")

    OUT_PREP.write_text("\n".join(prep_lines) + "\n", encoding="utf-8")

    # 三、追加第 80 輪 learning_ledger.jsonl
    ended = datetime.datetime.now(tz).isoformat()
    rec = {
        "round": 80,
        "topic": "第十輪審計（第 71～80 輪，2026-12-03 最後一輪）：更新品碩簽章清單＋產出品碩加盟準備事項去重清單",
        "started": started,
        "ended": ended,
        "status": "completed",
        "pending_total": len(pb_entries),
        "pending_normal": len(normal_rows),
        "pending_replaces": len(replace_rows),
        "pending_uncited": len(uncited_rows),
        "conflicts_count": len(conflicts),
        "gate_fixes_1203_count": len(gate_fixes_1203),
        "prep_items_count": len(prep_items),
        "sign_list_file": OUT_SIGN.name,
        "prep_list_file": OUT_PREP.name,
        "note": f"更新 {OUT_SIGN.name}（待簽 {len(pb_entries)} 條：一般 {len(normal_rows)}＋取代案 {len(replace_rows)}，未引用 {len(uncited_rows)} 條，衝突 {len(conflicts)} 條，12/03 門禁修補 {len(gate_fixes_1203)} 項）；產出 {OUT_PREP.name}（去重後 {len(prep_items)} 項）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"簽章清單: {OUT_SIGN.name}")
    print(f"待簽總條數: {len(pb_entries)} | 一般新增: {len(normal_rows)} | 取代案: {len(replace_rows)} | 未引用: {len(uncited_rows)}")
    print(f"衝突清單條數: {len(conflicts)}")
    for i, c in enumerate(conflicts, 1):
        print(f"  [CONFLICT {i}] {c}")
    print(f"12/03 門禁修補項數: {len(gate_fixes_1203)}")
    print(f"加盟準備事項: {OUT_PREP.name} | 項數: {len(prep_items)}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
