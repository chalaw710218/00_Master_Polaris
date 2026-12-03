"""
round_76_franchise_outline.py — 第 76 輪：
1. 將待簽章區兩條取代案去掉「（無空格修正版）」，改以與事實庫舊條目完全相同之標題重新 add --replaces。
2. 由程式解析看法 025～032 與對應審查報告，產生 01_Cognitive_Log/加盟合約條款大綱_草稿.md。
3. 程式核對大綱中每一筆法規依據之完整標題，確認皆存在於事實庫或待簽章區（找不到即判失敗）。
"""

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import bionic_knowledge_gate as gate
import round_75_replaces as r75
import verify_opinions_fields as vof

LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
OPINIONS_PATH = LOG_DIR / "04_看法帳本.md"
OUTLINE_PATH = LOG_DIR / "加盟合約條款大綱_草稿.md"
LEDGER_PATH = LOG_DIR / "learning_ledger.jsonl"
PDPA_URL = "https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=I0050021"


def fix_replaced_titles():
    """若待簽區仍有含「（無空格修正版）」之取代案，退回並以原標題重 add --replaces。"""
    pb = gate.parse_entries_from_markdown(gate.PENDING_BANK_PATH.read_text(encoding="utf-8"))
    idxs = [i + 1 for i, e in enumerate(pb) if "（無空格修正版）" in e["title"]]
    for ix in sorted(idxs, reverse=True):
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "bionic_knowledge_gate.py"),
                "reject",
                "--index", str(ix),
                "--reason", "第76輪依指示去掉（無空格修正版）改用與舊條目相同標題",
            ],
            check=True,
        )

    pb_now = gate.parse_entries_from_markdown(gate.PENDING_BANK_PATH.read_text(encoding="utf-8"))
    existing_replaces = {e.get("replaces") for e in pb_now if e.get("replaces")}

    t = gate.get_snapshot_path(PDPA_URL).read_text(encoding="utf-8")
    q27 = r75.split_paragraphs_lawoldver(gate.extract_lawall_article(t, "27"))[0]
    q48 = r75.split_paragraphs_lawoldver(gate.extract_lawall_article(t, "48"))[1]
    assert " " not in q27 and " " not in q48

    pairs = [
        (
            "個人資料保護法 第27條第1項 非公務機關保有個資檔案應採行適當安全措施防止竊取洩漏",
            "個人資料保護法 第27條第1項",
            q27,
        ),
        (
            "個人資料保護法 第48條第2項 違反第27條第1項安全措施規定處2萬至200萬元罰鍰",
            "個人資料保護法 第48條第2項",
            q48,
        ),
    ]
    for ttl, src, qt in pairs:
        if ttl in existing_replaces:
            continue
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "bionic_knowledge_gate.py"),
                "add",
                "--title", ttl,
                "--url", PDPA_URL,
                "--source", src,
                "--quote", qt,
                "--replaces", ttl,
            ],
            check=True,
        )


def parse_opinions_025_034() -> dict[str, dict]:
    """解析 04_看法帳本.md 中看法 025～034 的標題、看法、根據、結果。"""
    text = OPINIONS_PATH.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^### 看法 ", text)[1:]
    out = {}
    for blk in blocks:
        m = re.match(r"(\d{3})：([^\r\n]+)", blk)
        if not m:
            continue
        num = m.group(1)
        if not ("025" <= num <= "034"):
            continue
        title = m.group(2).strip()
        def _field(name: str) -> str:
            fm = re.search(rf"- \*\*【{name}】\*\*：([^\r\n]+)", blk)
            return fm.group(1).strip() if fm else ""
        out[num] = {
            "num": num,
            "title": title,
            "view": _field("看法"),
            "basis": _field("根據"),
            "result": _field("結果"),
        }
    return out


def resolve_citations(basis_text: str, fb_titles: list[str], pb_titles: list[str], extra_prefixes: list[str] | None = None) -> list[tuple[str, str]]:
    """從看法【根據】抽出條目標題並精確對應事實庫或待簽章區完整標題，回傳 [(完整標題, '事實庫'|'待簽'), ...]。"""
    fb_set = set(fb_titles)
    pb_set = set(pb_titles)
    results: list[tuple[str, str]] = []
    seen: set[str] = set()

    def _add_match(cand: str):
        # 優先精確匹配待簽章區或事實庫（若兩邊都有，以待簽章區優先於取代案？事實庫既有條目標事實庫，待簽區獨有條目標待簽）
        if cand in fb_set and cand not in pb_set:
            if cand not in seen:
                seen.add(cand)
                results.append((cand, "事實庫"))
            return True
        if cand in pb_set and cand not in fb_set:
            if cand not in seen:
                seen.add(cand)
                results.append((cand, "待簽"))
            return True
        if cand in fb_set and cand in pb_set:
            if cand not in seen:
                seen.add(cand)
                results.append((cand, "待簽"))
            return True
        # 前綴／法規條號比對
        for t in pb_titles:
            if t.startswith(cand):
                if t not in seen:
                    seen.add(t)
                    results.append((t, "待簽"))
                return True
        for t in fb_titles:
            if t.startswith(cand) or t.endswith(cand):
                if t not in seen:
                    seen.add(t)
                    results.append((t, "事實庫"))
                return True
        return False

    # 1. 從【根據】中擷取引號內標題
    for q in re.findall(r"「([^」]+)」", basis_text):
        _add_match(q.strip())

    # 2. 展開簡寫前綴（如看法中以「第X條、第Y條」合併書寫者，由對應清單補足精確標題）
    for pref in (extra_prefixes or []):
        _add_match(pref)

    return results


def verify_outline_citations(outline_path: Path) -> tuple[int, int, int, list[str]]:
    """檢查大綱中每一條法規依據是否皆精確存在於事實庫或待簽章區。
    回傳 (條款數, 待品碩決定項數, 依據總數, 找不到的依據清單)。
    """
    fb_set = {e["title"] for e in gate.parse_entries_from_markdown(gate.FACT_BANK_PATH.read_text(encoding="utf-8"))}
    pb_set = {e["title"] for e in gate.parse_entries_from_markdown(gate.PENDING_BANK_PATH.read_text(encoding="utf-8"))}

    text = outline_path.read_text(encoding="utf-8")
    clause_count = len(re.findall(r"(?m)^## 第[一二三四五六七八九十0-9]+條：", text))
    tbd_count = len(re.findall(r"(?m)^  - .*?【待品碩決定】", text))

    missing: list[str] = []
    cite_total = 0
    for m in re.finditer(r"(?m)^  - \[依據\] (.+?)(?:（(待簽|事實庫)）)$", text):
        title = m.group(1).strip()
        tag = m.group(2)
        cite_total += 1
        if tag == "待簽":
            if title not in pb_set:
                missing.append(f"{title}（標記待簽但待簽章區找不到）")
        else:
            if title not in fb_set:
                missing.append(f"{title}（標記事實庫但事實庫找不到）")

    return clause_count, tbd_count, cite_total, missing


def parse_existing_outline_citations(outline_path: Path) -> dict[str, list[str]]:
    """讀取既有大綱每一條條款（第一條～第八條）原本的依據標題清單，供程式比對被刪掉的依據。"""
    if not outline_path.exists():
        return {}
    text = outline_path.read_text(encoding="utf-8")
    out: dict[str, list[str]] = {}
    cur_no = ""
    for line in text.splitlines():
        m_hd = re.match(r"^## (第[一二三四五六七八九十0-9]+條)：", line)
        if m_hd:
            cur_no = m_hd.group(1)
            out[cur_no] = []
            continue
        m_ct = re.match(r"^  - \[依據\] (.+?)(?:（(?:待簽|事實庫)）)$", line)
        if m_ct and cur_no:
            out[cur_no].append(m_ct.group(1).strip())
    return out


def main():
    tz = datetime.timezone(datetime.timedelta(hours=8))
    started = datetime.datetime.now(tz).isoformat()

    # 讀取舊版大綱依據，供後續比對被刪掉的依據
    old_cites_by_clause = parse_existing_outline_citations(OUTLINE_PATH)

    # 一、確認待簽章區兩條取代案為同標題（冪等）
    fix_replaced_titles()

    fb_entries = gate.parse_entries_from_markdown(gate.FACT_BANK_PATH.read_text(encoding="utf-8"))
    pb_entries = gate.parse_entries_from_markdown(gate.PENDING_BANK_PATH.read_text(encoding="utf-8"))
    fb_titles = [e["title"] for e in fb_entries]
    pb_titles = [e["title"] for e in pb_entries]

    opinions = parse_opinions_025_034()
    assert len(opinions) == 10, f"預期解析看法 025～034 共 10 則，實際 {len(opinions)} 則"

    # 二、整合專題 1～10 條款結構（法規重點 100% 逐字引用看法【看法】，絕不改寫；依據限對應看法或報告實際引用過之條文）
    clauses = [
        {
            "no": "第一條",
            "topic": "簽約前資訊揭露與契約審閱期",
            "opinion_num": "025",
            "report": "審查_20261203_加盟業主簽約前資訊揭露.md",
            "extra_prefixes": [
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第二點",
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第四點",
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第五點",
                "公平交易法 第25條",
                "公平交易法 第42條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】加盟金、權利金、教育訓練費、系統使用費與保證金之各項收費標準、金額及退費條件。",
                "【待品碩決定】締約前書面揭露期限（十日前、個案認定合理期間或雙方約定期間之具體約定方式）與契約審閱期之實際天數。",
                "【待品碩決定】各分店之商圈保障／區域劃分原則及鄰近展店距離政策。",
            ],
        },
        {
            "no": "第二條",
            "topic": "「生活管家，就醬點！」商標授權範圍、再授權禁止與授權登記",
            "opinion_num": "026",
            "report": "審查_20261203_加盟商標授權.md",
            "extra_prefixes": [
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
                "商標法 第2條",
                "商標法 第35條第1項",
                "商標法 第35條第2項",
                "商標法 第39條第1項",
                "商標法 第39條第2項",
                "商標法 第39條第3項",
                "商標法 第39條第5項",
                "商標法 第40條第1項",
                "商標法 第40條第2項",
                "商標法 第40條第3項",
                "商標法 第41條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】「生活管家，就醬點！」於第 35、39、45 類之商標申請／註冊狀態確認與申請時程。",
                "【待品碩決定】授權性質採「非專屬授權」或「特定區域專屬授權」，以及授權地區範圍與授權年限。",
                "【待品碩決定】是否向智慧財產局辦理商標授權登記，以及授權登記規費由總部或加盟店負擔。",
            ],
        },
        {
            "no": "第三條",
            "topic": "營業秘密保護、合理保密措施與離場競業禁止約定",
            "opinion_num": "027",
            "report": "審查_20261203_加盟營業秘密與防單幹.md",
            "extra_prefixes": [
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
                "營業秘密法 第2條",
                "營業秘密法 第10條",
                "營業秘密法 第11條",
                "營業秘密法 第12條",
                "營業秘密法 第13條",
                "民法 第247-1條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】列入營業秘密清單之具體文件範圍與日常合理保密措施（帳號分級、浮水印、離場收回機制）。",
                "【待品碩決定】合約終止後離場競業禁止之年限、適用地域範圍、禁止業務類別及是否約定合理補償或違約金。",
            ],
        },
        {
            "no": "第四條",
            "topic": "加盟店對外標示獨立經營與總部連帶／表見代理責任界分",
            "opinion_num": "028",
            "report": "審查_20261203_加盟店出事總部責任.md",
            "extra_prefixes": [
                "民法 第103條",
                "民法 第169條",
                "民法 第188條 受僱人執行職務侵害他人權利者僱用人負連帶賠償責任",
                "消費者保護法 第7條",
            ],
            # 明確排除與表見代理／總部責任無關之處理原則第三點
            "exclude_prefixes": [
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
            ],
            "tbd": [
                "【待品碩決定】加盟店對外接單頁面、報價單與收據／發票之統一獨立經營標示文字樣式。",
                "【待品碩決定】加盟店造成客戶損害致總部遭連帶求償時之內部全額求償機制與強制投保商業責任險額度。",
            ],
        },
        {
            "no": "第五條",
            "topic": "總部與加盟店共用客戶名單之個人資料委託處理與監督義務",
            "opinion_num": "029",
            "report": "審查_20261203_加盟共用客戶名單個資法.md",
            "extra_prefixes": [
                "個人資料保護法 第4條",
                "個人資料保護法 第8條第1項",
                "個人資料保護法 第9條第1項",
                "個人資料保護法 第11條第3項",
                "個人資料保護法 第19條第1項",
                "個人資料保護法 第20條第1項",
                "個人資料保護法 第27條第1項",
                "個人資料保護法 第48條第2項",
                "個人資料保護法施行細則 第7條",
                "個人資料保護法施行細則 第8條",
                "個人資料保護法施行細則 第12條第2項",
            ],
            # 排除未在看法 029【根據】出現之舊整條版「個人資料保護法 第19條 契約關係...」
            "exclude_prefixes": [
                "個人資料保護法 第19條 契約關係蒐集處理個資應有特定目的並採適當安全措施",
            ],
            "tbd": [
                "【待品碩決定】客戶名單與派單資料之法律歸屬架構（總部統一為個資保有者並委託加盟店處理 vs 加盟店各自獨立蒐集）。",
                "【待品碩決定】加盟合約終止時，加盟店刪除客戶個資與收回系統帳號之驗收期限與違約罰則。",
            ],
        },
        {
            "no": "第六條",
            "topic": "禁止多層級介紹抽成與合理市價商品服務原則（多層次傳銷界線）",
            "opinion_num": "030",
            "report": "審查_20261203_加盟與多層次傳銷界線.md",
            "extra_prefixes": [
                "多層次傳銷管理法 第3條",
                "多層次傳銷管理法 第4條第1項",
                "多層次傳銷管理法 第5條第1項",
                "多層次傳銷管理法 第6條第1項",
                "多層次傳銷管理法 第18條",
                "多層次傳銷管理法 第29條第1項",
                "多層次傳銷管理法 第32條第1項",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】是否允許既有加盟主轉介新加盟主領取「單次一次性」介紹費，及其金額與發放條件（或全面禁止轉介抽成）。",
            ],
        },
        {
            "no": "第七條",
            "topic": "加盟店退場、包月客戶承接與未履行預收款退費善後",
            "opinion_num": "031",
            "report": "審查_20261203_加盟店退場包月客戶善後.md",
            "extra_prefixes": [
                "民法 第169條",
                "民法 第226條",
                "民法 第254條",
                "民法 第256條",
                "民法 第259條",
                "民法 第294條",
                "民法 第300條",
                "民法 第301條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】包月費收款主體採「加盟店獨立收款」或「總部統收按期撥付」。",
                "【待品碩決定】加盟店履約保證金金額、動用條件（專用於清償退場未履行包月客戶退費）及退還期限。",
                "【待品碩決定】加盟店退場前之最低預告期間與包月客戶轉移同意書通知流程。",
            ],
        },
        {
            "no": "第八條",
            "topic": "加盟店開業前商業登記、稅籍登記與食品業者登錄查核（套用規則 R-20261202-47af2e）",
            "opinion_num": "032",
            "report": "審查_20261203_加盟店開業登記.md",
            "extra_prefixes": [
                "商業登記法 第3條",
                "商業登記法 第4條",
                "商業登記法 第5條",
                "商業登記法 第31條",
                "小規模營業人營業稅起徵點 第三點",
                "加值型及非加值型營業稅法 第28條",
                "加值型及非加值型營業稅法 第45條",
                "加值型及非加值型營業稅法 第51條第1項",
                "稅籍登記規則 第3條第1項",
                "稅籍登記規則 第4-1條",
                "食品安全衛生管理法 第8條第3項",
                "食品安全衛生管理法 第48條",
                "食品業者登錄辦法 第4條",
                "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-62",
                "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-63",
                "衛生福利部食品藥物管理署 食品業者登錄問答集 A1-7",
                "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-15",
                "衛生福利部食品藥物管理署 食品業者登錄問答集 A6-3",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】加盟合約是否一律強制要求加盟店於開業前辦妥商業／公司登記與稅籍登記，抑或允許開業初期未達 5 萬元起徵點者暫免商業登記。",
                "【待品碩決定】是否將「檢附非登不可販售業及（若有代他店配送餐點時）物流業登錄字號」列為總部開通系統食品派單權限之前置查核門禁。",
            ],
        },
        {
            "no": "第九條",
            "topic": "加盟店服務定價原則與限制轉售價格紅線（公平交易法第 19 條）",
            "opinion_num": "033",
            "report": "審查_20261203_加盟統一定價限制轉售價格.md",
            "extra_prefixes": [
                "公平交易法 第19條第1項",
                "公平交易法 第19條第2項",
                "公平交易法 第40條第1項",
                "公平交易法施行細則 第25條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】總部對加盟店跑腿費與包月費之定價指引採「純建議售價（無拘束力）」或「最高價上限（須另行備妥正當理由事證）」模式。",
                "【待品碩決定】總部建議售價參考表之定期調整通知機制，並確認合約中不納入違反售價即罰款、停權或解約之強制條款。",
            ],
        },
        {
            "no": "第十條",
            "topic": "加盟店指定採購與營業限制條款（公平交易法第 20 條第 5 款與事前揭露之區分）",
            "opinion_num": "034",
            "report": "審查_20261203_加盟指定進貨採購限制.md",
            "extra_prefixes": [
                "公平交易法 第20條第5款",
                "公平交易法施行細則 第28條第1項",
                "公平交易法施行細則 第28條第2項",
                "公平交易法 第40條第1項",
                "公平交易法 第25條",
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第三點",
                "公平交易委員會對於加盟業主經營行為案件之處理原則 第五點",
                "公平交易法 第42條",
            ],
            "exclude_prefixes": [],
            "tbd": [
                "【待品碩決定】需向總部採購之品牌識別物料清單（如制服、識別證件、專用包袋），以及改採品質規格標準由加盟店自行採購之通用清潔耗材清單。",
                "【待品碩決定】上述指定採購品項之供應價格計算方式與變更通知機制（同步補入簽約前資訊揭露書）。",
            ],
        },
    ]

    lines = [
        "# 生活管家，就醬點！加盟合約條款大綱（草稿）",
        "",
        "> **聲明：本大綱為法規整理，非正式合約，簽約前請律師審閱。**",
        f"> 產生時間：{started}（由 `scripts/research/round_76_franchise_outline.py` 程式逐字引用看法 025～034 自動產生，不改寫原看法文字）",
        "> 適用情境：模式 A 加盟（加盟主自行出資設立獨立營業主體，使用「生活管家，就醬點！」品牌與營運系統）",
        "",
        "---",
        "",
    ]

    removed_citations: list[tuple[str, str]] = []
    new_cites_by_clause: dict[str, list[str]] = {}

    for c in clauses:
        op = opinions[c["opinion_num"]]
        report_path = LOG_DIR / c["report"]
        report_txt = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
        source_corpus = op["basis"] + "\n" + report_txt

        raw_cites = resolve_citations(op["basis"], fb_titles, pb_titles, extra_prefixes=c["extra_prefixes"])
        excl = c.get("exclude_prefixes", [])
        filtered_cites: list[tuple[str, str]] = []
        for ttl, tag in raw_cites:
            if any(ttl.startswith(ep) for ep in excl):
                continue
            # 核對該法規條號確實出現於該則看法【根據】或對應審查報告中
            ref = gate.parse_law_ref(ttl)
            cited_in_source = (ttl in source_corpus)
            if not cited_in_source and ref:
                law, art, _ = ref
                cited_in_source = (f"第{art}條" in source_corpus or f"§{art}" in source_corpus or f"第 {art} 條" in source_corpus)
            if not cited_in_source:
                # 若為處理原則「第X點」或問答集「A1-62」等，檢查關鍵編號
                m_pt = re.search(r"(第[一二三四五六七八九十]+點|A\d+-\d+)", ttl)
                if m_pt and m_pt.group(1) in source_corpus:
                    cited_in_source = True
            if cited_in_source:
                filtered_cites.append((ttl, tag))

        new_titles = [ttl for ttl, _ in filtered_cites]
        new_cites_by_clause[c["no"]] = new_titles
        for old_t in old_cites_by_clause.get(c["no"], []):
            if old_t not in new_titles:
                removed_citations.append((c["no"], old_t))

        lines.append(f"## {c['no']}：{c['topic']}")
        lines.append(f"- **對應研究來源**：看法 {c['opinion_num']}（{op['title']}）／審查報告 `{c['report']}`")
        lines.append(f"- **法規重點**（引自看法 {c['opinion_num']}，逐字引用不改寫）：{op['view']}")
        lines.append("- **法規依據**（僅列對應看法或報告實際引用過之事實庫／待簽章區完整標題）：")
        for ttl, tag in filtered_cites:
            lines.append(f"  - [依據] {ttl}（{tag}）")
        lines.append("- **待品碩決定之商業條件與數字**（不自行填寫商業數字）：")
        for item in c["tbd"]:
            lines.append(f"  - {item}")
        lines.append("")
        lines.append("---")
        lines.append("")

    OUTLINE_PATH.write_text("\n".join(lines), encoding="utf-8")

    # 三、程式檢查：驗證大綱內每一條法規依據存在，且不含過度斷言或復活錯誤用語
    clause_cnt, tbd_cnt, cite_total, missing = verify_outline_citations(OUTLINE_PATH)
    ok_text, text_hits = vof.check_outline_text(OUTLINE_PATH.read_text(encoding="utf-8"))

    ended = datetime.datetime.now(tz).isoformat()
    rec = {
        "round": 77,
        "topic": "修加盟合約條款大綱（逐字引用看法 025～032、過度斷言與復活錯誤攔截 case_078/079、刪除非相關依據）",
        "started": started,
        "ended": ended,
        "status": "completed" if (not missing and ok_text) else "failed",
        "outline_file": OUTLINE_PATH.name,
        "clause_count": clause_cnt,
        "tbd_count": tbd_cnt,
        "citation_total": cite_total,
        "missing_citations_count": len(missing),
        "removed_citations": [{"clause": cl, "title": t} for cl, t in removed_citations],
        "outline_text_check_ok": ok_text,
        "outline_text_hits": text_hits,
        "note": f"大綱法規重點改為逐字引用看法 025～032（不改寫）；新增 case_078/079 驗證復活錯誤與過度斷言攔截；刪除 {len(removed_citations)} 筆非相關／未引用依據；依據檢查找不到 {len(missing)} 條。",
    }
    if "--no-ledger" not in sys.argv:
        with open(LEDGER_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"大綱檔名: {OUTLINE_PATH.name}")
    print(f"大綱條款數: {clause_cnt}")
    print(f"待品碩決定項數: {tbd_cnt}")
    print(f"法規依據總數: {cite_total}")
    print(f"依據檢查找不到條數: {len(missing)}")
    print(f"被刪掉的依據數: {len(removed_citations)}")
    for cl, t in removed_citations:
        print(f"  [REMOVED] {cl}: {t}")
    print(f"大綱過度斷言與復活錯誤檢查: {'PASS' if ok_text else 'FAIL ' + str(text_hits)}")
    if missing or not ok_text:
        for m in missing:
            print(f"  [MISSING] {m}")
        sys.exit(1)
    print("=" * 72)


if __name__ == "__main__":
    main()
