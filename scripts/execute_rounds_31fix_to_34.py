# -*- coding: utf-8 -*-
import json
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
sys.path.insert(0, str(HERE))
import bionic_knowledge_gate as bkg

ledger_path = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-00_Gamification_Engine\Office_of_the_CIO_Falcon\01_Cognitive_Log\learning_ledger.jsonl")

def append_ledger(entry):
    with open(ledger_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

# ============================================================
# 一、修正第 31 輪衝突審計報告 (out_round31_audit_revised.txt)
# ============================================================
q_text = "二、依消費者要求所為之客製化給付。"
q_len = len(q_text)

audit_revised = f"""============================================================
第 31 輪：極星法務今日新條目與看法衝突審計報告（依指導修正版）
============================================================
審查日期：2026-11-27
審查人：雪柔（Falcon）
原則：只列出衝突與疑義，不自行解決，交品碩決定。

------------------------------------------------------------
【一、今日新條目與看法 vs 既有決策之潛在衝突】
------------------------------------------------------------
1. 水電表面耗材更換 vs 電氣/自來水管承裝特許業務界限
   - 今日新條目：
     * 《自來水管承裝商管理辦法》第 2 條（承裝商定義：承攬裝修自來水用戶用水設備工程業務之業者）
     * 《電器承裝業管理規則》第 3 條（承裝業應向直轄市或縣市主管機關登記並加入公會始得營業）
   - 看法 008：生活管家更換水龍頭皮墊及蓮蓬頭表面耗材非屬水管工程特許業務（把握：低，建議函詢主管機關）
   - 潛在衝突與疑義（無，經驗判斷）：
     營運規劃中包含「生活管家協助長輩更換燈泡、插座開關面板、水龍頭皮墊」。法規中承裝業登記營業要件是否涵蓋單純表面耗材更換（無，經驗判斷），若遭嚴格解釋可能有執業爭議。
   - 待品碩裁決方案：
     方案 A：維持現狀，但作業手冊嚴格明定「僅限旋入式燈泡及止水皮墊耗材，凡涉及接線、拆牆或配管者一律強制轉介在地特許水電行」。
     方案 B：以管家品牌名義正式向經濟部能源署及水利署發文請求行政函釋確認。

2. 代辦戶籍謄本之委託代理形式
   - 今日新條目：
     * 《戶籍法》第 65 條第 1 項（本人或利害關係人申請戶籍謄本不能親自申請時得以書面委託他人為之）
   - 潛在衝突與疑義（無，經驗判斷）：
     戶籍法第 65 條第 1 項明定「以書面委託他人為之」。實務作業疑義（無，經驗判斷）：生活管家跑腿專員受託代領長輩戶籍謄本時，是否必須每單嚴格具備委託人書面委託書正本及身分證明，抑或應限縮代辦範圍以防濫用。
   - 待品碩裁決方案：
     方案 A：定性為一般跑腿民事委任，每次委託均由客戶簽署法定書面委託書，嚴禁在宣傳單將此列為主力代辦項目。
     方案 B：長輩如需戶籍謄本，僅提供載送長輩至戶政事務所之「交通陪同」服務，由長輩親自臨櫃辦理，管家不以代理人身分受託。

3. 緊急救護破門之阻卻違法 vs 侵入住宅責任
   - 今日新條目：
     * 《中華民國刑法》第 306 條（侵入住宅與受退去要求仍留滯）
     * 《緊急醫療救護法》第 14-2 條第 1 項（救護人員以外之人施予急救免責範圍）
   - 我的看法（無，經驗判斷）：
     緊急醫療救護法 §14-2 條文字面為「適用民法、刑法緊急避難免責之規定」。我的看法（無，經驗判斷）：孝親巡視若發現長輩昏迷，破門入內救護是否能全然阻卻民法侵權或刑法侵入住宅/毀損責任，仍須視個案是否符合緊急避難之嚴格要件，專員單獨破門承擔極高不確定性法律風險。
   - 待品碩裁決方案：
     方案 A：強制規定管家遇緊急狀況不得擅自破門，一律通報 110/119 由公權力破門，管家僅在旁錄影存證並協助引導。
     方案 B：由委託人事前簽署緊急授權破門切結書（承諾自行承擔損壞且免除專員責任）。

------------------------------------------------------------
【二、今天沒查成清單】
------------------------------------------------------------
1. 臺東縣環境清潔維護自治條例（第 27 輪）
   - 狀況：程式查詢臺東縣主管法規系統（4 個關鍵字全回 0 筆）與全國法規資料庫地方法規（HTTP 404），搜尋端點未成功，未能確認真實存在與否。
   - 處置：記為「未能確認」，存入補查清單，建議由品碩親自向臺東縣環保局確認。

2. 通訊交易解除權合理例外情事適用準則 第 2 條第 2 款（客製化給付）
   - 狀況：條文摘句「{q_text}」經程式計算字數為 {q_len} 字（未達門禁系統每段至少 20 字元之物理硬門檻），被 cmd_add 拒絕入庫。
   - 處置：誠實記錄被拒，已從看法 007 中剔除客製化內容，列入補查清單。

3. 食藥署業者登錄範圍（非屬公司或商業登記之個人跑腿代購是否列管）
   - 狀況：相關行政函釋與法規尚未在庫內完成單一條單一項之物理核驗入庫，列入第 33 輪進一步研習。
============================================================
"""
(HERE / "out_round31_audit_revised.txt").write_text(audit_revised, encoding="utf-8")
print("✅ 第 31 輪審計修正報告已產生 (out_round31_audit_revised.txt)")

# ============================================================
# 二、第 32 輪：個人資料保護法 第 19 條第 1 項
# ============================================================
r32_start = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 32,
    "topic": "個人資料保護法第19條第1項（非公務機關蒐集處理個資要件）",
    "started": r32_start,
    "status": "started"
})

r32_title = "個人資料保護法 第19條第1項 非公務機關對個人資料之蒐集或處理應有特定目的"
r32_url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=I0050021&flno=19"
r32_source = "個人資料保護法 第19條"
r32_quote = "非公務機關對個人資料之蒐集或處理，除第六條第一項所規定資料外，應有特定目的，並符合下列情形之一者："

print("=== 執行第 32 輪 add ===")
ok32, msg32 = bkg.cmd_add(r32_title, r32_url, r32_quote, r32_source)
status32 = "✅ [ADD_SUCCESS]" if ok32 else "❌ [ADD_REJECTED]"
out32 = f"個人資料保護法第19條第1項: {status32} {msg32}"
print(out32)
(HERE / "out_round32_add.txt").write_text(out32, encoding="utf-8")

r32_end = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 32,
    "topic": "個人資料保護法第19條第1項（非公務機關蒐集處理個資要件）",
    "started": r32_start,
    "ended": r32_end,
    "status": "completed" if ok32 else "failed",
    "add_ok": 1 if ok32 else 0,
    "add_rejected": 0 if ok32 else 1,
    "note": msg32
})

time.sleep(1)

# ============================================================
# 三、第 33 輪：食品安全衛生管理法 第 8 條第 3 項
# ============================================================
r33_start = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 33,
    "topic": "食品安全衛生管理法第8條第3項（食品業者申請登錄始得營業要件）",
    "started": r33_start,
    "status": "started"
})

r33_title = "食品安全衛生管理法 第8條第3項 經中央主管機關公告類別及規模之食品業者應申請登錄始得營業"
r33_url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=L0040001&flno=8"
r33_source = "食品安全衛生管理法 第8條"
r33_quote = "經中央主管機關公告類別及規模之食品業者，應向中央或直轄市、縣（市）主管機關申請登錄，始得營業。"

print("=== 執行第 33 輪 add ===")
ok33, msg33 = bkg.cmd_add(r33_title, r33_url, r33_quote, r33_source)
status33 = "✅ [ADD_SUCCESS]" if ok33 else "❌ [ADD_REJECTED]"
out33 = f"食品安全衛生管理法第8條第3項: {status33} {msg33}"
print(out33)
(HERE / "out_round33_add.txt").write_text(out33, encoding="utf-8")

r33_end = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 33,
    "topic": "食品安全衛生管理法第8條第3項（食品業者申請登錄始得營業要件）",
    "started": r33_start,
    "ended": r33_end,
    "status": "completed" if ok33 else "failed",
    "add_ok": 1 if ok33 else 0,
    "add_rejected": 0 if ok33 else 1,
    "note": msg33
})

time.sleep(1)

# ============================================================
# 四、第 34 輪：民法 第 528 條
# ============================================================
r34_start = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 34,
    "topic": "民法第528條（稱委任者謂當事人約定一方委託他方處理事務契約）",
    "started": r34_start,
    "status": "started"
})

r34_title = "民法 第528條 稱委任者謂當事人約定一方委託他方處理事務他方允為處理之契約"
r34_url = "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=B0000001&flno=528"
r34_source = "民法 第528條"
r34_quote = "稱委任者，謂當事人約定，一方委託他方處理事務，他方允為處理之契約。"

print("=== 執行第 34 輪 add ===")
ok34, msg34 = bkg.cmd_add(r34_title, r34_url, r34_quote, r34_source)
status34 = "✅ [ADD_SUCCESS]" if ok34 else "❌ [ADD_REJECTED]"
out34 = f"民法第528條: {status34} {msg34}"
print(out34)
(HERE / "out_round34_add.txt").write_text(out34, encoding="utf-8")

r34_end = datetime.now().astimezone().isoformat()
append_ledger({
    "round": 34,
    "topic": "民法第528條（稱委任者謂當事人約定一方委託他方處理事務契約）",
    "started": r34_start,
    "ended": r34_end,
    "status": "completed" if ok34 else "failed",
    "add_ok": 1 if ok34 else 0,
    "add_rejected": 0 if ok34 else 1,
    "note": msg34
})
