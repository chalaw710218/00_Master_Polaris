import re
import json
from pathlib import Path

HERE = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris")
LOG_DIR = HERE / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log"
ARCHIVE_DIR = LOG_DIR / "_未驗證封存"
OLD_FACTS_PATH = LOG_DIR / "01_Experiences_and_Evidence.md"
ARCHIVE_TARGET = ARCHIVE_DIR / "01_Experiences_and_Evidence_舊事實庫.md"
NEW_FACTS_PATH = LOG_DIR / "01_事實庫.md"
PENDING_PATH = LOG_DIR / "00_待簽章區.md"
CURIOSITY_PATH = LOG_DIR / "03_Curiosities_and_Questions.md"

def main():
    old_content = OLD_FACTS_PATH.read_text(encoding="utf-8")
    lines = old_content.splitlines()

    # 1. 統計條目、http、時間戳
    items = []
    item_pattern = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*：(.+)$")
    time_pattern = re.compile(r"\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\]")

    timestamps = []
    http_count = 0

    for line in lines:
        m_time = time_pattern.search(line)
        if m_time:
            timestamps.append(m_time.group(1))
        m_item = item_pattern.match(line.strip())
        if m_item:
            num = int(m_item.group(1))
            title = m_item.group(2).strip()
            body = m_item.group(3).strip()
            has_http = "http://" in line or "https://" in line
            if has_http:
                http_count += 1
            items.append({
                "num": num,
                "title": title,
                "body": body,
                "raw": line.strip(),
                "has_http": has_http
            })

    print("=== 1. 舊事實庫統計結果 ===")
    print(f"總條目數: {len(items)} 條")
    print(f"含 http/https 網址條目數: {http_count} 條")
    if timestamps:
        print(f"最早時間戳: {timestamps[0]}")
        print(f"最晚時間戳: {timestamps[-1]}")
        print(f"時間戳清單: {timestamps}")

    # 2. 封存檔案
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    archive_header = "> 無出處，不可引用。0 條有網址，10/22 19:26–19:55 宣稱完成 60 輪。\n\n"
    ARCHIVE_TARGET.write_text(archive_header + old_content, encoding="utf-8")
    OLD_FACTS_PATH.write_text("已移至 _未驗證封存，現行事實庫為 01_事實庫.md。\n", encoding="utf-8")
    print("\n=== 2. 檔案封存完成 ===")
    print(f"已搬移至: {ARCHIVE_TARGET.name}")
    print(f"原位置只保留一行聲明: {OLD_FACTS_PATH.name}")

    # 3. 讀取新事實庫與待簽章區現有條目（提取條號或法規名稱）
    new_facts_txt = NEW_FACTS_PATH.read_text(encoding="utf-8") if NEW_FACTS_PATH.exists() else ""
    pending_txt = PENDING_PATH.read_text(encoding="utf-8") if PENDING_PATH.exists() else ""
    existing_pool = new_facts_txt + "\n" + pending_txt

    # 搜尋 120 條中提及具體法規/條號之項目
    # 比如：刑法、民法、消保法、銀行法、勞基法、個資法、道交條例、廢清法、電子簽章法、公司法、商標法、營業秘密法等
    candidates = []
    
    # 手動/關鍵字精確掃描 120 條
    law_keywords = [
        "法", "條例", "規則", "辦法", "憲則", "定型化", "第", "條"
    ]
    
    for it in items:
        text = it["title"] + " " + it["body"]
        # 尋找是否提及具體法規條號
        matches = re.findall(r"([《\w]*[\u4e00-\u9fff]{2,10}(?:法|條例|規則|辦法|標準))(?:\s*第\s*([0-9\-一二三四五六七八九十]+)\s*條)?", text)
        for law, art in matches:
            if law in ["辦法", "方法", "無法", "說法", "做法", "憲法", "看法", "演算法", "語法"]:
                continue
            full_ref = f"{law} 第{art}條" if art else law
            candidates.append((it["num"], full_ref, text))

    print(f"\n找到提及法規條目候選數: {len(candidates)}")

if __name__ == "__main__":
    main()
