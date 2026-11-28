import re
from pathlib import Path

HERE = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris")
LOG_DIR = HERE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
ARCHIVE_TARGET = LOG_DIR / "_未驗證封存" / "01_Experiences_and_Evidence_舊事實庫.md"
FACTS_PATH = LOG_DIR / "01_事實庫.md"
PENDING_PATH = LOG_DIR / "00_待簽章區.md"

content = ARCHIVE_TARGET.read_text(encoding="utf-8")
facts_txt = FACTS_PATH.read_text(encoding="utf-8")
pending_txt = PENDING_PATH.read_text(encoding="utf-8")
pool = facts_txt + "\n" + pending_txt

item_pattern = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*：(.+)$")

extracted = []
for line in content.splitlines():
    m = item_pattern.match(line.strip())
    if m:
        num = int(m.group(1))
        title = m.group(2).strip()
        body = m.group(3).strip()
        full = title + " " + body
        
        # Check specific laws
        # Let's inspect which laws appear
        found_laws = []
        for match in re.finditer(r"([《\w]*[\u4e00-\u9fff]{2,10}(?:法|條例|規則|辦法|標準|指導原則|檢核表))(?:\s*第\s*([0-9\-一二三四五六七八九十]+)\s*條)?", full):
            law_name = match.group(1).replace("《", "").replace("》", "")
            art_no = match.group(2)
            if law_name in ["辦法", "方法", "無法", "說法", "做法", "憲法", "看法", "演算法", "語法"]:
                continue
            ref = f"{law_name} 第{art_no}條" if art_no else law_name
            found_laws.append(ref)
            
        if found_laws:
            extracted.append((num, title, body, list(set(found_laws))))

print(f"Total items with laws: {len(extracted)}")
for num, title, body, laws in extracted:
    # Check if in current pool
    not_in_pool = []
    for l in laws:
        # Check if law or article is in pool
        if l not in pool:
            not_in_pool.append(l)
    print(f"[{num:03d}] {title}")
    print(f"      提及法規: {laws}")
    print(f"      尚未在庫: {not_in_pool}")
