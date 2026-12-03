"""第 74 輪研究腳本：
一、修第 73 輪 (b)：自民法快照（2a547148a1b9.txt）切出 §226、§254、§256、§259 add 入待簽章區。
二、加盟專題 8：掃描《商業登記法》（pcode=J0080004，快照 a6571682f522.txt，38 條）關鍵字
    「登記」「小規模」「免」「起徵點」「營業」，切出 §3、§4、§5、§31 add 入待簽章區，
    並由程式產生 01_Cognitive_Log/加盟店開業前登記檢查表.md，追加 ledger 第 74 輪紀錄。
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
import bionic_knowledge_gate as gate  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
LOG_DIR = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
LEDGER = LOG_DIR / "learning_ledger.jsonl"
CHECKLIST_OUT = LOG_DIR / "加盟店開業前登記檢查表.md"

CIVIL_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001"
BRA_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0080004"
BRA_KWS = ["登記", "小規模", "免", "起徵點", "營業"]
ART_PAT = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")


def run_add(title: str, source: str, url: str, quote: str) -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, str(GATE), "add", "--title", title, "--source", source, "--url", url, "--quote", quote],
        capture_output=True, text=True, encoding="utf-8",
    )
    return r.returncode == 0, (r.stdout + "\n" + r.stderr).strip()


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()

    civil_txt = gate.get_page_text(CIVIL_URL)
    q_226 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "226") or "").strip()
    q_254 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "254") or "").strip()
    q_256 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "256") or "").strip()
    q_259 = re.sub(r"\s+", " ", gate.extract_lawall_article(civil_txt, "259") or "").strip()

    bra_txt = gate.get_page_text(BRA_URL)
    bra_snap = gate.get_snapshot_path(BRA_URL).name
    ok_b, state_b = gate.has_regulation_content(bra_txt)
    bra_arts = list(dict.fromkeys(m.group(1) for m in ART_PAT.finditer(bra_txt)))
    bra_hits = {k: [f"第{a}條" for a in bra_arts if k in (gate.extract_lawall_article(bra_txt, a) or "")] for k in BRA_KWS}

    q_b3 = re.sub(r"\s+", " ", gate.extract_lawall_article(bra_txt, "3") or "").strip()
    q_b4 = re.sub(r"\s+", " ", gate.extract_lawall_article(bra_txt, "4") or "").strip()
    q_b5 = re.sub(r"\s+", " ", gate.extract_lawall_article(bra_txt, "5") or "").strip()
    q_b31 = re.sub(r"\s+", " ", gate.extract_lawall_article(bra_txt, "31") or "").strip()

    targets = [
        ("民法 第226條 因可歸責於債務人之事由致給付不能債權人得請求損害賠償及一部不能拒絕履行", "民法 第226條", CIVIL_URL, q_226),
        ("民法 第254條 契約當事人一方遲延給付他方得定相當期限催告履行逾期不履行得解除契約", "民法 第254條", CIVIL_URL, q_254),
        ("民法 第256條 債權人於有民法第226條可歸責債務人給付不能情形時得解除其契約", "民法 第256條", CIVIL_URL, q_256),
        ("民法 第259條 契約解除時雙方回復原狀義務：受領金錢應附加利息償還勞務應照價額償還", "民法 第259條", CIVIL_URL, q_259),
        ("商業登記法 第3條 商業指以營利為目的以獨資或合夥方式經營之事業", "商業登記法 第3條", BRA_URL, q_b3),
        ("商業登記法 第4條 商業除第5條小規模商業外非經所在地主管機關登記不得成立", "商業登記法 第4條", BRA_URL, q_b4),
        ("商業登記法 第5條 攤販家庭農林漁牧手工業民宿及每月銷售額未達營業稅起徵點小規模商業免辦商業登記", "商業登記法 第5條", BRA_URL, q_b5),
        ("商業登記法 第31條 未經設立登記以商業名義經營業務命限期補辦屆期不辦處一萬至五萬元罰鍰按次處罰", "商業登記法 第31條", BRA_URL, q_b31),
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

    # 程式產生 01_Cognitive_Log/加盟店開業前登記檢查表.md
    checklist_items = [
        (
            "商業登記（獨資或合夥行號）",
            "以獨資或合夥經營加盟店者，除屬小規模商業（如每月銷售額未達營業稅起徵點，勞務承攬／代辦業為每月新臺幣 5 萬元）得免辦外，非經商業所在地主管機關登記不得成立；未登記而以商業名義經營者，命限期補辦，屆期處 1 萬～5 萬元罰鍰並按次處罰（若加盟店採公司組織則另依公司法辦理公司登記）",
            "商業登記法 第3條、第4條、第5條、第31條；事實庫 小規模營業人營業稅起徵點 第三點",
        ),
        (
            "稅籍登記（國稅局）",
            "營業人之總機構及其他固定營業場所應於開始營業前向主管稽徵機關申請稅籍登記；未依規定申請者限期補辦並得處 3,000～30,000 元罰鍰（按次處罰），另追繳稅款並按所漏稅額處五倍以下罰鍰及得停止營業",
            "事實庫 加值型及非加值型營業稅法 第28條、第45條、第51條第1項；事實庫 稅籍登記規則 第3條第1項",
        ),
        (
            "網路銷售頁面揭露統一編號及名稱",
            "加盟店透過網路平臺、行動裝置應用程式（LINE／Threads／官網等）銷售貨物或勞務者，應於明顯位置清楚揭露營利事業統一編號及名稱",
            "事實庫 稅籍登記規則 第4-1條",
        ),
        (
            "食品業者登錄——販售業（套用規則 R-20261202-47af2e）",
            "加盟店已具商業、公司或稅籍登記且承接食品代購或生鮮團購者，依規則 R-20261202-47af2e 屬食品販售業，須於非登不可系統完成「販售業」登錄始得營業（未登錄經命限期改正不改正處 3 萬～300 萬元罰鍰）",
            "事實庫 食品安全衛生管理法 第8條第3項、第48條；事實庫 食品業者登錄辦法 第4條；事實庫 食藥署問答集 A1-62、A1-63、A6-15",
        ),
        (
            "食品業者登錄——物流業（套用規則 R-20261202-47af2e）",
            "加盟店已具商業或公司登記且有幫其他店家配送餐點（非僅運送自家貨物）者，依規則 R-20261202-47af2e 屬物流業，須另行完成「物流業」登錄（與販售業分別登錄）",
            "事實庫 食品安全衛生管理法 第8條第3項、第48條；事實庫 食品業者登錄辦法 第4條；事實庫 食藥署問答集 A1-7、A6-3",
        ),
        (
            "對外獨立經營標示與開立自身收據／發票",
            "加盟店應於接單頁面、報價單與收據／發票清楚標示獨立經營加盟店與自身營業名稱／統編，避免使客戶誤信係與總部締約而觸發總部表見代理責任（具體標示設計：無，經驗判斷）",
            "民法 第103條、第169條；事實庫 民法 第188條；公平會加盟處理原則 第三點(六)",
        ),
    ]

    cl_lines = [
        "# 生活管家加盟店開業前登記檢查表（品碩與加盟主核對用）",
        "",
        f"> 產生時間：{started}（由 `scripts/research/round_74_research.py` 程式自動產生，合計 **{len(checklist_items)} 項**，已套用生效規則 `R-20261202-47af2e`）",
        "",
        "| # | 登記／合規項目 | 法定要件與罰則摘要 | 法規依據 |",
        "|---:|---|---|---|",
    ]
    for i, (item, desc, basis) in enumerate(checklist_items, 1):
        cl_lines.append(f"| {i} | {item} | {desc} | {basis} |")
    cl_lines.append("")
    CHECKLIST_OUT.write_text("\n".join(cl_lines), encoding="utf-8")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 74,
        "topic": "修第 73 輪(b)（民法 §226/254/256/259 債務不履行解約退費）＋加盟專題 8：加盟店開業前登記（商業登記法 J0080004）",
        "started": started,
        "ended": ended,
        "status": "completed" if rej_cnt == 0 else "partial",
        "bra_url": BRA_URL,
        "bra_snapshot": bra_snap,
        "bra_scanned_count": len(bra_arts),
        "bra_keyword_hits": bra_hits,
        "checklist_file": CHECKLIST_OUT.name,
        "checklist_items_count": len(checklist_items),
        "add_ok": ok_cnt,
        "add_rejected": rej_cnt,
        "added_titles": added_titles,
        "note": f"切出民法 §226/254/256/259 與商業登記法 §3/4/5/31（快照 {bra_snap}，{len(bra_arts)} 條）寫入待簽章區 {ok_cnt} 條、拒絕 {rej_cnt} 條；程式產生 {CHECKLIST_OUT.name}（{len(checklist_items)} 項）。",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=" * 72)
    print(f"BRA_URL: {BRA_URL} | 快照: {bra_snap} | 狀態: {state_b} | 掃描條數: {len(bra_arts)}")
    for k in BRA_KWS:
        print(f"KW_HIT[{k}]={len(bra_hits[k])}: {bra_hits[k][:10]}{' ...' if len(bra_hits[k]) > 10 else ''}")
    print(f"檢查表: {CHECKLIST_OUT.name} | 項數: {len(checklist_items)}")
    print(f"ADD 統計: OK={ok_cnt}, REJECTED={rej_cnt}")
    print("=" * 72)
    return 0 if rej_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
