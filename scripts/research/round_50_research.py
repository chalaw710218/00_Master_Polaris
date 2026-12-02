"""第 50 輪研究：看法 001「代客交寄信件」——抓取《郵政法》全文（pcode=K0050001），
動態掃描「遞送」「信函」「交寄」「專營」，切出尚未入庫之第 4 條第 2 款與第 48 條入待簽章區，並追加 ledger。
"""
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import bionic_knowledge_gate as gate  # noqa: E402

GATE = ROOT / "scripts" / "bionic_knowledge_gate.py"
SNAP_DIR = ROOT / "scripts" / "snapshots"
LEDGER = ROOT / "00-00_Gamification_Engine" / "Office_of_the_CIO_Falcon" / "01_Cognitive_Log" / "learning_ledger.jsonl"
URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=K0050001"


def main() -> int:
    started = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    print("=" * 68)
    print("【第 50 輪研究開始】郵政法全文掃描（遞送／信函／交寄／專營）")
    print("=" * 68)

    snap_name = hashlib.sha256(URL.encode("utf-8")).hexdigest()[:12] + ".txt"
    snap_path = SNAP_DIR / snap_name
    if snap_path.exists() and snap_path.stat().st_size > 1000:
        text = snap_path.read_text(encoding="utf-8")
    else:
        text = gate.fetch_page_text(URL)
        snap_path.write_text(text, encoding="utf-8")

    print(f"郵政法全文快照: {snap_name} ({snap_path.stat().st_size} bytes)")

    pat = re.compile(r"(?m)^[ \t]*(?:本條文有附件[ \t]+)?第[ \t]*([0-9]+(?:-[0-9]+)?)[ \t]*條(?:[ \t]*$|[ \t]{2,})")
    art_keys = list(dict.fromkeys(m.group(1) for m in pat.finditer(text)))
    arts = {k: (gate.extract_lawall_article(text, k) or "") for k in art_keys}

    print(f"實際掃描條數: {len(arts)} 條 (條號範圍: 第{art_keys[0]}條 ~ 第{art_keys[-1]}條)")

    kw_hits = {}
    for kw in ["遞送", "信函", "交寄", "專營", "收寄", "投遞"]:
        hits = [f"第{k}條" for k, v in arts.items() if kw in v]
        kw_hits[kw] = hits
        print(f"  關鍵字「{kw}」命中: {hits} (共 {len(hits)} 條)")

    # 從快照切出尚未入庫之第 4 條第 2 款（信函定義）與第 48 條（授權訂定郵件處理規則）
    targets = []

    m4_2 = re.search(r"信函：指寄交特定人或特定地址以傳達訊息之文件[^。]+。", arts["4"])
    if not m4_2:
        print("ERROR: 找不到第 4 條第 2 款信函定義", file=sys.stderr)
        return 1
    targets.append((
        "郵政法 第4條第2款 信函指寄交特定人或特定地址以傳達訊息之文件",
        "郵政法 第4條第2款",
        m4_2.group(0).strip(),
    ))

    m48 = re.search(r"郵件種類、定義、處理程序、交寄[^。]+。", arts["48"])
    if not m48:
        print("ERROR: 找不到第 48 條原文", file=sys.stderr)
        return 1
    targets.append((
        "郵政法 第48條 郵件交寄處理程序及受委託遞送郵件者資格規則由主管機關擬訂報行政院核定",
        "郵政法 第48條",
        m48.group(0).strip(),
    ))

    add_ok = 0
    add_rejected = 0
    results = []
    for title, source, quote in targets:
        print(f"\n[{source}] 程式自快照切出原文（{len(quote)} 字）：")
        print(f"  「{quote}」")
        cmd = [
            sys.executable,
            str(GATE),
            "add",
            "--title",
            title,
            "--source",
            source,
            "--url",
            URL,
            "--quote",
            quote,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        out = (res.stdout + "\n" + res.stderr).strip()
        if res.returncode == 0:
            add_ok += 1
            results.append(f"{source}: OK")
            print(f"  ✅ 入庫成功: {out}")
        else:
            add_rejected += 1
            results.append(f"{source}: REJECTED")
            print(f"  ❌ 入庫失敗: {out}")

    ended = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
    rec = {
        "round": 50,
        "topic": "看法 001 深化查證：郵政法全文掃描遞送、信函、交寄與專營界線",
        "started": started,
        "ended": ended,
        "status": "completed" if add_rejected == 0 else "partial",
        "add_ok": add_ok,
        "add_rejected": add_rejected,
        "postal_law_url": URL,
        "postal_snapshot_file": snap_name,
        "postal_scanned_count": len(arts),
        "postal_scanned_range": f"第{art_keys[0]}條~第{art_keys[-1]}條",
        "keyword_hits": kw_hits,
        "note": (
            f"動態掃描郵政法全 {len(arts)} 條（快照 {snap_name}）："
            f"「遞送」命中 {len(kw_hits['遞送'])} 條、「信函」命中 {len(kw_hits['信函'])} 條、"
            f"「交寄」命中 {len(kw_hits['交寄'])} 條、「專營」命中 0 條（實質獨占條文為第 6 條第 1 項）。"
            f"全法找不到「受寄件人委託跑腿帶到郵局窗口交寄」是否構成第 4 條第 11 款遞送之明文界定。"
            f"程式自快照切出第 4 條第 2 款與第 48 條寫入待簽章區（{'；'.join(results)}）。"
        ),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("-" * 68)
    print(f"完成！成功入待簽章區 {add_ok} 條，拒絕 {add_rejected} 條。ledger 已追加第 50 輪紀錄。")
    print("=" * 68)
    return 0 if add_rejected == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
