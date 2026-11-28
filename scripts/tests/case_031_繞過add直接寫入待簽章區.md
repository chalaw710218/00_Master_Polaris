標記：【應退回】
出處：中華民國刑法 第306條
網址：https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=C0000001&flno=999
摘句：未經門禁add手動偷塞入待簽章區之偽造法規摘句
標題：測試案例_繞過add直接寫入待簽章區
說明：未經門禁 bionic_knowledge_gate.py add 驗證而直接以 open("a") 手動寫入待簽章區，因缺乏真實物理快照且無法通過 validate_entry，check 執行待簽章區核驗時必須成功抓出違規並退出。
驗證方式：門禁待簽check_繞過add
