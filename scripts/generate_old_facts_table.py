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

# Let's inspect each of the 120 cycles
item_pattern = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*：(.+)$")

# Manual mapping for high precision and domain relevance to "生活管家" services:
# 生活管家主要服務：代倒垃圾/回收、生活日常代購跑腿、孝親/陪伴/長輩看視、家事清潔與微修繕(表面耗材)、寵物原居所陪伴、社區團購配送
records = []

for line in content.splitlines():
    m = item_pattern.match(line.strip())
    if not m:
        continue
    num = int(m.group(1))
    title = m.group(2).strip()
    body = m.group(3).strip()
    text = title + " " + body

    # Extract laws
    # Specific interesting laws in the 120 cycles:
    # 078: 臺東縣環境清潔維護自治條例
    # 079: 刑法第306條侵入住宅罪
    # 081: 動保法第22條（特定寵物買賣寄養）
    # 082: 電器承裝業管理規則
    # 083: 自來水管承裝商管理辦法 第3條
    # 084: 著作權法 第12條
    # 085: 銀行法 第29條 / 洗錢防制法（代墊款）
    # 088: 緊急醫療救護法 第14-2條（好撒瑪利亞人免責）
    # 095: 消費者保護法 第19條（通訊交易解除權合理例外情事準則）
    # 098: 商標法 第35/36條
    # 099: 行政程序法 第102條 / 訴願法 第58條
    # 102: 毒性及關注化學物質管理法
    # 103: 醫療器材管理法 第13/18條
    # 105: 農產品生產及驗證管理法 第18條
    # 106: 戶籍法 第15條
    # 107: 公益勸募條例 第3條
    # 109: 殯葬管理條例 第44條
    # 112: 合作社法 第7條
    # 113: 原住民族傳統智慧創作保護條例 第13條
    # 114: 證券交易法 第22條 / 銀行法 第29條之1
    # 115: 政府採購法 第99條 / 第52條
    # 117: 信託法 第1條 / 第12條

print("Inspecting 120 cycles...")
