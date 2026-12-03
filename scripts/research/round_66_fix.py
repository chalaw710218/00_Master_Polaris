"""第 66 輪修正腳本：
1. 從快照 ce6c845d1378.txt 完整跨行切出第三點 (一)～(七)（含第 (六) 款 5 個例子），
   重新產生 01_Cognitive_Log/加盟資訊揭露檢查表.md，並全面改用「處理原則」取代「規範說明」。
2. 標明第 3 項「生活管家，就醬點！」來源檔案路徑：AGENTS.md（規則 4）。
3. 程式統計並替換審查報告與舊版檢查表中「規範說明」→「處理原則」之處數。
4. 提供 check_checklist_completeness(md_text) 函式供 run_cases.py (case_065/066) 呼叫。
"""
import datetime
import pathlib
import re
import sys
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
CHECKLIST_OUT = LOG_DIR / "加盟資訊揭露檢查表.md"
REPORT_66 = LOG_DIR / "審查_20261203_加盟業主簽約前資訊揭露.md"
FTC_URL = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795"


def check_checklist_completeness(md_text: str) -> tuple[bool, str]:
    """檢查加盟資訊揭露檢查表每一款原文是否完整，不可在「例如：」「如下：」等冒號處被截斷。"""
    rows = [
        line.strip()
        for line in md_text.splitlines()
        if re.match(r"^\|\s*\d+\s*\|", line.strip())
    ]
    if not rows:
        return False, "找不到任何表格列"
    for r in rows:
        cols = [c.strip() for c in r.strip("|").split("|")]
        if len(cols) < 2:
            continue
        item_text = cols[1]
        if re.search(r"(?:例如|如下)[：:]\s*$", item_text):
            return False, f"第 {cols[0]} 項原文在「例如：／如下：」處被截斷：{item_text}"
        if item_text.startswith("(六)"):
            for kw in ["商品或原物料", "最低數量", "資本設備", "裝潢工程", "其他加盟經營關係之限制事項"]:
                if kw not in item_text:
                    return False, f"第 {cols[0]} 項 (六) 缺少法定舉例「{kw}」"
    return True, f"共檢查 {len(rows)} 列，所有條款原文均完整未截斷"


def parse_point3_subitems(p3_nfkc: str) -> list[tuple[str, str]]:
    """跨行完整切出第三點第 1 項 (一)～(七) 各款全文（包含 (六) 底下的 5 個例子）。"""
    body = re.split(r"前項各款資訊", p3_nfkc)[0]
    pat = re.compile(r"\(([一二三四五六七八九十]+)\)")
    matches = list(pat.finditer(body))
    items: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        cn_no = m.group(1)
        s = m.end()
        e = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[s:e].strip()
        # 把多行項目用「；」或空白乾淨串起，保留完整逐字內容
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in chunk.splitlines() if ln.strip()]
        if len(lines) > 1 and lines[0].endswith(("：", ":")):
            full_text = lines[0] + " " + " / ".join(lines[1:])
        else:
            full_text = " ".join(lines)
        items.append((cn_no, full_text))
    return items


def generate_checklist(
    extra_item3_basis: str = "商標法 第2條、第35條、第39條、第40條、第41條",
    extra_item7_basis: str = "營業秘密法 第2條、第10條、第11條、第12條、第13條；民法 第247-1條",
) -> tuple[int, int, int]:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    ftc_txt = gate.get_page_text(FTC_URL)
    ftc_snap = gate.get_snapshot_path(FTC_URL).name

    m_start = re.search(r"(?m)^[ \t]*三、", ftc_txt)
    m_end = re.search(r"(?m)^[ \t]*四、", ftc_txt)
    p3_nfkc = unicodedata.normalize("NFKC", ftc_txt[m_start.start():m_end.start()])
    sub_items = parse_point3_subitems(p3_nfkc)

    # 先統計舊版檢查表中的「規範說明」處數
    old_cl_cnt = CHECKLIST_OUT.read_text(encoding="utf-8").count("規範說明") if CHECKLIST_OUT.exists() else 0

    status_notes = {
        "一": "待品碩提供（請填入加盟金、教育訓練費、初始物料／設備／制服等項目金額或預估金額，不可留空）",
        "二": "待品碩提供（請填入月費／權利金／抽成計收方式、系統使用費、共同行銷費或耗材採購金額或預估金額）",
        "三": "品牌全稱「生活管家，就醬點！」（來源：`AGENTS.md` 規則 4）；商標註冊號／申請案號、授權範圍與限制、APP／SOP 著作權使用條件：**待品碩提供**",
        "四": "待品碩提供（請整理開業前教育訓練時數、督導支援、派單系統操作指導與日常營運協助內容及方式）",
        "五": "待品碩提供（請明定單一加盟店營業區域範圍、保障半徑／行政區，以及同一區域內是否增設直營或他加盟店之預定計畫）",
        "六": "待品碩提供（請列出是否要求專員制服／耗材／系統向總部或指定廠商採購、最低採購量、設備規格或其他營運限制）",
        "七": "待品碩提供（請明定契約變更條件、總部單方終止／解約事由、加盟主提前解約條件、違約金、既有包月客戶善後，以及解約後派單系統／SOP／客戶名單等營業秘密返還刪除義務與合理期間區域之競業禁止約定）",
    }

    proc_items = [
        (
            "於締結加盟經營關係或預備加盟經營關係之「十日前、個案認定合理期間或雙方約定期間」提供上述 7 款重要資訊予對方審閱（有三種正當理由者除外：原有加盟經營關係之繼續或擴展、加盟業主客觀上欠缺該款資訊、其他未具資訊不對稱關係之情形）",
            "依據：處理原則第三點",
            "待品碩執行並留存送達時間證明",
        ),
        (
            "以紙本、電子郵件、電子儲存裝置、社群媒體或通訊軟體提供資訊，並保留可資舉證之簽收／傳送紀錄（由加盟業主負舉證責任）",
            "依據：處理原則第三點",
            "待品碩建立標準簽收單或電子送達留痕",
        ),
        (
            "正式簽約前給予交易相對人至少五日或個案認定之合理契約審閱期間",
            "依據：處理原則第四點",
            "待品碩於交付合約草稿時留存審閱起算日期簽收",
        ),
        (
            "自簽約日起三十日內交付正式契約予交易相對人（不可歸責加盟業主之事由致遲延者除外）",
            "依據：處理原則第四點",
            "待品碩於交付正式契約時留存簽收紀錄",
        ),
        (
            "加盟店對外標示獨立經營（於接單頁面、報價單、收據／發票與社群頁清楚載明「某某加盟店獨立經營」及加盟店營業名稱／統編，具體標示方式：無，經驗判斷）",
            "依據：處理原則第三點(六)；民法 第103條、第169條、第188條",
            "待品碩納入加盟合約與門市對外標示規範（降低表見代理風險）",
        ),
    ]

    total_items = len(sub_items) + len(proc_items)
    lines = [
        "# 生活管家加盟資訊揭露檢查表（品碩專用）",
        "",
        f"> 產生時間：{started}（由 `scripts/research/round_66_fix.py` 程式依公平會《公平交易委員會對於加盟業主經營行為案件之處理原則》自動產生，快照 `{ftc_snap}`）",
        f"> 法定揭露資訊項目：**{len(sub_items)} 項**（第三點第 1 項第 (一)～(七) 款）＋ 程序與時間義務：**{len(proc_items)} 項**（第三點、第四點），合計 **{total_items} 項**（由程式計算）。",
        "",
        "---",
        "",
        f"## 一、締約前應提供審閱之法定重要資訊（共 {len(sub_items)} 項）",
        "",
        "| # | 法定揭露事項（自快照逐字切出） | 法規依據 | 生活管家目前資料狀態 |",
        "|---:|---|---|---|",
    ]
    for idx, (cn_no, desc) in enumerate(sub_items, 1):
        basis = "依據：處理原則第三點"
        if cn_no == "三" and extra_item3_basis:
            basis = f"{basis}；{extra_item3_basis}"
        if cn_no == "七" and extra_item7_basis:
            basis = f"{basis}；{extra_item7_basis}"
        st = status_notes.get(cn_no, "待品碩提供")
        lines.append(f"| {idx} | ({cn_no}) {desc} | {basis} | {st} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 二、提供時點、正當理由、舉證、審閱期與交付契約程序（共 {len(proc_items)} 項）",
        "",
        "| # | 法定程序要求 | 法規依據 | 執行與留證狀態 |",
        "|---:|---|---|---|",
    ])
    for idx, (desc, basis, st) in enumerate(proc_items, len(sub_items) + 1):
        lines.append(f"| {idx} | {desc} | {basis} | {st} |")

    lines.extend([
        "",
        "---",
        "",
        "## 三、違反之法律效果提醒",
        "",
        "- 依據：處理原則第五點、事實庫《公平交易法》第 42 條及待簽《公平交易法》第 25 條。",
        "- 未依第三點提供資訊或未依第四點給予至少五日（或個案認定合理期間）審閱期／三十日內交付契約，且足以影響交易秩序者，構成違反《公平交易法》第 25 條，公平會得依第 42 條限期令停止、改正或採取必要更正措施，並得處新臺幣 5 萬元以上 2,500 萬元以下罰鍰；屆期不改正者，得按次處新臺幣 10 萬元以上 5,000 萬元以下罰鍰。",
        "",
    ])
    out_text = "\n".join(lines)
    CHECKLIST_OUT.write_text(out_text, encoding="utf-8")

    # 替換報告中「規範說明」→「處理原則」
    rep_txt = REPORT_66.read_text(encoding="utf-8")
    rep_cnt = rep_txt.count("規範說明")
    if rep_cnt > 0:
        REPORT_66.write_text(rep_txt.replace("規範說明", "處理原則"), encoding="utf-8")

    ok_c, msg_c = check_checklist_completeness(out_text)
    print(f"檢查表已更新: {CHECKLIST_OUT.name} | 總項數={total_items} | 完整性檢驗={ok_c} ({msg_c})")
    print(f"「規範說明」→「處理原則」替換處數：加盟資訊揭露檢查表.md={old_cl_cnt} 處、審查_20261203_加盟業主簽約前資訊揭露.md={rep_cnt} 處（合計 {old_cl_cnt + rep_cnt} 處）")
    return total_items, old_cl_cnt, rep_cnt


if __name__ == "__main__":
    generate_checklist()
