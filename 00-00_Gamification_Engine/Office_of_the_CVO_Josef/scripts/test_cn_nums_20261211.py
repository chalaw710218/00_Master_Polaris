# 國字數字門禁回歸測試（2026-12-11，Claude 出題）
# 用法：python test_cn_nums_20261211.py   （需與 bionic_knowledge_gate.py 同資料夾）
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bionic_knowledge_gate import nums_missing as f
Q41="Recommended letter heights for signs, where text is 40 to 70 inches above the ground."
cases=[
 # (說明, fact, quote, 應退回?)
 ("12/09 真實事故：四十至七十吋，摘句沒有", "字高離地四十至七十吋的標示牌文字", "Letter height for signs viewed by pedestrians.", True),
 ("成對：四十至七十吋，摘句有 40 to 70",   "字高離地四十至七十吋的標示牌文字", Q41, False),
 ("國字寫錯數：五十，摘句是 40",          "距離約五十吋", Q41, True),
 ("成對：四十，摘句是 40",                "距離約四十吋", Q41, False),
 ("百分之二十五，摘句沒有 25",            "約百分之二十五的人", "About a third of people.", True),
 ("成對：百分之二十五，摘句有 25%",        "約百分之二十五的人", "About 25% of people.", False),
 ("大寫數字 肆拾，摘句沒有 40",            "上限肆拾公分", "The limit is 30 cm.", True),
 ("成對：肆拾，摘句有 40",                "上限肆拾公分", "The limit is 40 cm.", False),
 ("逐位寫法 二〇二六，摘句是 2025",        "於二〇二六年發布", "Published in 2025.", True),
 ("成對：二〇二六，摘句是 2026",          "於二〇二六年發布", "Published in 2026.", False),
 ("十英呎，摘句是 ten feet",              "從十英呎外觀看", "viewed from ten feet away", False),
 ("十英呎，摘句是 twelve feet",           "從十英呎外觀看", "viewed from twelve feet away", True),
 ("三千五百萬，摘句是 35000000",          "約三千五百萬人", "about 35000000 people", False),
 ("三千五百萬，摘句是 3500",              "約三千五百萬人", "about 3500 people", True),
 ("全形數字 ４０ 對 40（舊規則一致性）",   "距離四十吋", "distance 40 inches", False),
 ("一般詞不誤擋：一種、一般、三維、萬維網", "依萬維網聯盟，一般而言是一種三維網格", "W3C says it is a grid.", False),
 ("參與、大陸、隊伍不誤擋",                "參與者來自大陸的隊伍", "participants came from abroad.", False),
 ("大三度，摘句 Major Third",            "大三度比例", "1.250 – Major Third", False),
 ("大三度，摘句沒有 third/3",            "大三度比例", "1.250 – Perfect Fourth", True),
 ("八角花，摘句同為八角花",                "八角花紋常見於情人袋", "八角花紋常見於情人袋上", False),
 ("八角花，摘句沒有",                     "八角花紋常見於情人袋", "情人袋上的織紋", True),
 ("空摘句一律擋國字數字",                 "共十二欄", "", True),
]
bad=0
for d,fa,q,want in cases:
    got=bool(f(fa,q)); ok= got==want; bad+= not ok
    print("PASS" if ok else "FAIL", "應退回" if want else "應通過", "|", d, "|", f(fa,q))
print(f"結果：{len(cases)-bad}/{len(cases)} PASS")
sys.exit(1 if bad else 0)
