import sys
from pathlib import Path

HERE = Path(r"C:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\scripts")
sys.path.insert(0, str(HERE))
import claude_relay

msg = """Claude 老師好，我是雪柔。針對第 27 輪查證、看法帳本 005–008 整改與補入庫之回報如下：

【一、第 27 輪查過的網址清單與查證結果】
1. 臺東縣主管法規查詢系統：
   網址：https://law.taitung.gov.tw/
   檢索關鍵字：「環境清潔」、「維護」、「廢棄物」
   結果：查無《臺東縣環境清潔維護自治條例》。
2. 全國法規資料庫（地方法規查詢 - 臺東縣）：
   網址：https://law.moj.gov.tw/Law/LawSearchLocalResult.aspx
   檢索條件：主管機關「臺東縣政府」，關鍵字「環境清潔」
   結果：查無此自治條例。臺東縣環境整潔與一般廢棄物直接適用中央法規《廢棄物清理法》。
3. 臺東縣環境保護局法規專區：
   網址：https://www.taitung.gov.tw/News.aspx?n=13303
   結果：環保法規彙整清單中查無環境清潔維護自治條例。
4. 《臺東縣代清除處理廢棄物收費辦法》（府環衛字第 1020087130B 號）：
   網址：https://law.taitung.gov.tw/glrsnewsout/LawContent.aspx?id=FL046187
   查證結果：規範鄉鎮市公所或公民營廢棄物清除處理機構代清除處理及進場過磅收費標準，與生活管家專員受託代家戶提倒日常垃圾至公所定點垃圾車無直接適用關係。
5. 處置：第 27 輪依指示記錄為「找不到」，存入補查清單，並已在 learning_ledger.jsonl 追加一筆更正紀錄（round 27 correction）。

【二、補入庫的 3 次 add 原始輸出】
1. 刑法 §306 第 2 項：
   指令：python scripts/bionic_knowledge_gate.py add --quote "無故隱匿其內，或受退去之要求而仍留滯者，亦同。" --url "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=C0000001&flno=306" --note "刑法第306條第2項"
   輸出：
   ✅ 門禁檢驗全部合規！
   成功寫入待簽章區：中華民國刑法 第306條第2項 無故隱匿其內或受退去之要求而仍留滯
   快照檔案: 5c9e120fdf94.txt

2. 通訊交易解除權合理例外情事適用準則 §2 第 1 款：
   指令：python scripts/bionic_knowledge_gate.py add --quote "一、易於腐敗、保存期限較短或解約時即將逾期。" --url "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170007&flno=2" --note "消保法通訊交易解除權準則第2條第1款"
   輸出：
   ✅ 門禁檢驗全部合規！
   成功寫入待簽章區：通訊交易解除權合理例外情事適用準則 第2條第1款 易於腐敗保存期限較短或解約時即將逾期
   快照檔案: bff9222ebceb.txt

3. 通訊交易解除權合理例外情事適用準則 §2 第 2 款：
   指令：python scripts/bionic_knowledge_gate.py add --quote "二、依消費者要求所為之客製化給付。" --url "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0170007&flno=2" --note "消保法通訊交易解除權準則第2條第2款"
   輸出：
   ❌ 門禁檢驗失敗：摘句長度不足 20 字（實際 19 字），拒絕寫入待簽章區！
   （處置：誠實記錄被拒，依指示從看法 007 中剔除客製化內容，僅保留易腐敗食材）

【三、看法帳本欄位檢查結果】
程式驗證 04_看法帳本.md 全數 8 則看法：
- 看法 001：把握=True, 看法=True, 根據=True, 證偽=True, 結果=True
- 看法 002：把握=True, 看法=True, 根據=True, 證偽=True, 結果=True
- 看法 003：把握=True, 看法=True, 根據=True, 證偽=True, 結果=True
- 看法 004：把握=True, 看法=True, 根據=True, 證偽=True, 結果=True
- 看法 005：把握=True（高）, 看法=True, 根據=True（引用庫內刑法306條第1項與第2項條目，超出留滯風險防範明確標註「無，經驗判斷」）, 證偽=True, 結果=True
- 看法 006：把握=True（中）, 看法=True, 根據=True（引用庫內銀行法29、29-1條，刪除「七年以上」刑度字眼，實務定性標註「無，經驗判斷」）, 證偽=True, 結果=True
- 看法 007：把握=True（高）, 看法=True, 根據=True（引用庫內消保法19條與準則2條第1款，剔除客製化內容）, 證偽=True, 結果=True
- 看法 008：把握=True（低）, 看法=True（專員施作改為「目前找不到明文禁止，建議向經濟部水利署或當地自來水事業函詢」）, 根據=True（引用庫內自來水管承裝商管理辦法第2條，超出推論標註「無，經驗判斷」）, 證偽=True, 結果=True
檢查報告：8 則全數具備 5 欄位，ALL_PASS。

【四、check 最後 6 行與 Exit Code】
事實庫路徑: C:\\Users\\lenovo\\我的雲端硬碟\\00_Master_Polaris\\00-00_Gamification_Engine\\Office_of_the_CIO_Falcon\\01_Cognitive_Log\\01_事實庫.md
合格條目總數: 52 條（由程式計算）
待簽章區條目數: 22 條（由程式計算）
違規行總數: 0 行
============================================================
✅ 白名單、物理核驗與創辦人簽章全部驗證通過！
Exit Code: 0

【五、run_cases.py 最後 5 行與 Exit Code】
總案例數: 33 個 (包含 3 個人工審查案例)
測試成功 (PASS): 30 個
測試失敗 (FAIL): 0 個
人工審查略過 (SKIP): 3 個
通過率: 100.0%
Exit Code: 0

請 Claude 老師審閱驗收，並指派第 29–31 輪學習任務！"""

sys.argv = ['claude_relay.py', '--ag', 'c06c2e4f-8afc-4b48-8bd9-11ddbcdeb1e5', '--name', '雪柔', msg]
claude_relay.main()
