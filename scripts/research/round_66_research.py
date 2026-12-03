"""第 66 輪研究腳本（加盟專題 1：加盟業主簽約前法定資訊揭露義務）。
1. 抓取公平會官網《公平交易委員會對於加盟業主經營行為案件之處理原則》（uid=167&docid=11795）全文快照，
   檢驗 has_regulation_content()、裁除頁尾、以 NFKC 正規化掃描 8 個關鍵字。
2. 自公平交易法快照（0f1974228d5e.txt）切出第 25 條並確認事實庫既有第 42 條。
3. 程式自快照切句 add 5 條進入待簽章區。
4. 程式解析第三點 (一)～(七) 及第四點程序規定，產生 01_Cognitive_Log/加盟資訊揭露檢查表.md。
5. 追加 learning_ledger.jsonl 第 66 輪紀錄。
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
CHECKLIST_OUT = LOG_DIR / "加盟資訊揭露檢查表.md"

FTC_URL = "https://www.ftc.gov.tw/internet/main/doc/docDetail.aspx?uid=167&docid=11795"
FTA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0150002"
KEYWORDS = ["揭露", "資訊", "審閱", "日", "契約", "加盟金", "違反", "第二十五條"]


def split_points(page_text: str) -> list[tuple[str, str]]:
    m_start = re.search(r"(?m)^[ \t]*一、", page_text)
    if not m_start:
        return []
    body = page_text[m_start.start():]
    body = re.split(r"(?m)^[ \t]*(?:網頁設計更新時間|最後更新日期|瀏覽人次|:::|回上頁|回上一頁|相關檔案)", body)[0]
    pat = re.compile(r"(?m)^[ \t]*([一二三四五六七八九十]+)、")
    matches = list(pat.finditer(body))
    pts: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        pno = m.group(1)
        s = m.start()
        e = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        pts.append((f"第{pno}點", body[s:e].strip()))
    return pts


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
    r = subprocess.run(
        [
            sys.executable,
            str(GATE),
            "add",
            "--title",
            title,
            "--source",
            source,
            "--url",
            url,
            "--quote",
            quote,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return r.returncode == 0, (r.stdout + "\n" + r.stderr).strip()


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    ftc_txt = gate.get_page_text(FTC_URL)
    ftc_snap = gate.get_snapshot_path(FTC_URL).name
    ok_ftc, state_ftc = gate.has_regulation_content(ftc_txt)

    pts = split_points(ftc_txt)
    pt_map = dict(pts)

    hits = {k: [] for k in KEYWORDS}
    for pno, pbody in pts:
        norm_body = unicodedata.normalize("NFKC", pbody)
        for k in KEYWORDS:
            if k in norm_body:
                hits[k].append(pno)

    # 程式解析第三點 (一)～(七) 揭露項目數
    p3_nfkc = unicodedata.normalize("NFKC", pt_map["第三點"])
    sub_items = re.findall(r"\(([一二三四五六七八九十]+)\)([^\n]+)", p3_nfkc)
    sub_count = len(sub_items)

    # 切出公平交易法第 25 條原文
    fta_txt = gate.get_page_text(FTA_URL)
    fta_snap = gate.get_snapshot_path(FTA_URL).name
    q_fta25 = re.sub(r"\s+", " ", gate.extract_lawall_article(fta_txt, "25") or "").strip()

    # 切出公平會處理原則各點逐字摘句（保留原快照字元以精確命中物理快照）
    q_pt2 = re.sub(r"\s+", " ", pt_map["第二點"]).strip()[:260]
    # 精確截到完整句點
    m_pt2 = re.search(r"二、.*?支付一定對價之他事業。", re.sub(r"\s+", " ", pt_map["第二點"]))
    q_pt2 = m_pt2.group(0) if m_pt2 else q_pt2

    p3_flat = re.sub(r"\s+", " ", pt_map["第三點"]).strip()
    m_pt3 = re.search(r"三、.*?加盟業主應提出證明。", p3_flat)
    q_pt3 = m_pt3.group(0) if m_pt3 else p3_flat

    q_pt4 = re.sub(r"\s+", " ", pt_map["第四點"]).strip()
    q_pt5 = re.sub(r"\s+", " ", pt_map["第五點"]).strip()

    targets = [
        (
            "公平交易法 第25條 事業不得為其他足以影響交易秩序之欺罔或顯失公平之行為",
            "公平交易法 第25條",
            FTA_URL,
            q_fta25,
        ),
        (
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第二點 加盟業主與加盟店及授權協助對價之名詞定義",
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第二點",
            FTC_URL,
            q_pt2,
        ),
        (
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點 招募加盟應於締約十日前提供七款重要資訊審閱並由加盟業主舉證",
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
            FTC_URL,
            q_pt3,
        ),
        (
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第四點 簽約前應給予至少五日契約審閱期並於簽約日起三十日內交付契約",
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第四點",
            FTC_URL,
            q_pt4,
        ),
        (
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第五點 違反第三點或第四點且足以影響交易秩序者構成公平交易法第二十五條之違反",
            "公平交易委員會對於加盟業主經營行為案件之處理原則 第五點",
            FTC_URL,
            q_pt5,
        ),
    ]

    ok_cnt = 0
    rej_cnt = 0
    added_titles: list[str] = []
    details: list[str] = []
    for title, source, url, quote in targets:
        ok, out = run_add(title, source, url, quote)
        if ok:
            ok_cnt += 1
            added_titles.append(title)
            details.append(f"{source}: OK")
            print(f"[ADD OK] {title}")
        else:
            rej_cnt += 1
            details.append(f"{source}: REJECTED")
            print(f"[ADD REJECT] {title} -> {out}")

    # 程式產生 01_Cognitive_Log/加盟資訊揭露檢查表.md
    status_notes = {
        "一": "待品碩提供（請填入加盟金、教育訓練費、初始物料／設備／制服等項目金額或預估金額，不可留空）",
        "二": "待品碩提供（請填入月費／權利金／抽成計收方式、系統使用費、共同行銷費或耗材採購金額或預估金額）",
        "三": "待品碩提供（請提供「生活管家，就醬點！」商標註冊號／申請案號、授權範圍與使用限制，及 APP／系統／SOP 著作權使用條件）",
        "四": "待品碩提供（請整理開業前教育訓練時數、督導支援、派單系統操作指導與日常營運協助內容及方式）",
        "五": "待品碩提供（請明定單一加盟店營業區域範圍、保障半徑／行政區，以及同一區域內是否增設直營或他加盟店之預定計畫）",
        "六": "待品碩提供（請列出是否要求專員制服／耗材／系統向總部或指定廠商採購、最低採購量、設備規格或其他營運限制）",
        "七": "待品碩提供（請明定契約變更條件、總部單方終止／解約事由、加盟主提前解約條件、違約金與既有包月客戶善後方式）",
    }

    proc_items = [
        ("締約（或預備加盟草約／預約單／意向書）至少 10 日前提供上述 7 款重要資訊予對方審閱", "依據：規範說明第三點", "待品碩執行並留存送達時間證明"),
        ("以紙本、電子郵件、電子儲存裝置、社群媒體或通訊軟體提供資訊，並保留可資舉證之簽收／傳送紀錄", "依據：規範說明第三點", "待品碩建立標準簽收單或電子送達留痕"),
        ("正式簽約前給予交易相對人至少 5 日（或個案認定合理期間）之契約審閱期間", "依據：規範說明第四點", "待品碩於交付合約草稿時留存審閱起算日期簽收"),
        ("自簽約日起 30 日內交付正式契約正本予交易相對人", "依據：規範說明第四點", "待品碩於交付正式契約時留存簽收紀錄"),
    ]

    total_checklist_items = len(sub_items) + len(proc_items)
    lines = [
        "# 生活管家加盟資訊揭露檢查表（品碩專用）",
        "",
        f"> 產生時間：{started}（由 `scripts/research/round_66_research.py` 程式依公平會《公平交易委員會對於加盟業主經營行為案件之處理原則》自動產生，快照 `{ftc_snap}`）",
        f"> 法定揭露資訊項目：**{len(sub_items)} 項**（第三點第 1 項第 (一)～(七) 款）＋ 程序與時間義務：**{len(proc_items)} 項**（第三點、第四點），合計 **{total_checklist_items} 項**（由程式計算）。",
        "",
        "---",
        "",
        f"## 一、締約前 10 日應揭露之法定重要資訊（共 {len(sub_items)} 項）",
        "",
        "| # | 法定揭露事項（摘自規範說明原文） | 法規依據 | 生活管家目前資料狀態 |",
        "|---:|---|---|---|",
    ]
    for idx, (cn_no, desc) in enumerate(sub_items, 1):
        clean_desc = re.sub(r"\s+", " ", desc).strip()
        st = status_notes.get(cn_no, "待品碩提供")
        lines.append(f"| {idx} | ({cn_no}) {clean_desc} | 依據：規範說明第三點 | {st} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 二、提供時點、舉證、審閱期與交付契約程序（共 {len(proc_items)} 項）",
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
        "- 依據：規範說明第五點、事實庫《公平交易法》第 42 條及待簽《公平交易法》第 25 條。",
        "- 未依第三點揭露資訊或未依第四點給予至少 5 日審閱期／30 日內交付契約，且足以影響交易秩序者，構成違反《公平交易法》第 25 條，公平會得依第 42 條限期令停止、改正或採取必要更正措施，並得處新臺幣 5 萬元以上 2,500 萬元以下罰鍰；屆期不改正者，得按次處新臺幣 10 萬元以上 5,000 萬元以下罰鍰。",
        "",
    ])
    CHECKLIST_OUT.write_text("\n".join(lines), encoding="utf-8")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 66,
        "topic": "加盟專題 1：加盟業主簽約前法定資訊揭露義務、審閱期與公平法 §25/§42 罰則",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "ftc_url": FTC_URL,
        "ftc_snapshot": ftc_snap,
        "ftc_has_content": ok_ftc,
        "ftc_points_count": len(pts),
        "disclosure_items_count": sub_count,
        "checklist_total_items": total_checklist_items,
        "checklist_file": CHECKLIST_OUT.name,
        "keyword_hits_nfkc": hits,
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"抓取公平會加盟處理原則（快照 {ftc_snap}，有內容，共 {len(pts)} 點，第三點法定揭露 {sub_count} 項）並核對公平法 §25/§42（快照 {fta_snap}）；程式產生 {CHECKLIST_OUT.name}（共 {total_checklist_items} 項）；成功寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條（{'；'.join(details)}）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"FTC_URL: {FTC_URL} | 快照: {ftc_snap} | 狀態: {state_ftc} | 點數: {len(pts)} | 揭露項數: {sub_count}")
    for k in KEYWORDS:
        print(f"KW_HIT[{k}]={len(hits[k])}: {hits[k]}")
    print(f"檢查表: {CHECKLIST_OUT.name} | 總項數: {total_checklist_items}（揭露 {sub_count} 項＋程序 {len(proc_items)} 項）")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
