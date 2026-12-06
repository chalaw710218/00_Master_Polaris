"""
run_cases.py — 執行法規摘句與入庫門禁全維度測試案例檢驗 (支援 case_001～case_026)
讀取 scripts/tests/ 下的測試案例，使用 snapshots/ 快照與測試密鑰調用門禁進行判定
驗證「應通過」與「應退回」案例之判定結果是否 100% 符合預期標記
包含項款證明、法規全名完全比對、URL sha1 快照化、黑名單部分比對、手動貼假條目阻斷、無簽章阻斷、篡改阻斷、合法簽章通過、sign簽前核驗與非falcon辦公室阻斷全套 26 項測試
"""

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

# 強制 UTF-8 輸出
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
TESTS_DIR = HERE / "tests"
SNAP_DIR = HERE / "snapshots"
BIONIC_CORE = HERE.parent / ".agents" / "skills" / "bionic-learning-system" / "bionic_core"
sys.path.insert(0, str(BIONIC_CORE))
sys.path.insert(0, str(HERE))

from evidence_gate import quote_in_page
import founder_auth
import bionic_knowledge_gate

TEST_META_PATH = TESTS_DIR / "test_founder_vault.meta.json"
TEST_PIN_PATH = TESTS_DIR / "test_founder_pin.txt"
TEST_PASSPHRASE = "test_password_123"


def init_test_auth():
    """確保測試密鑰存在且 PIN 錨定檔案指向測試環境"""
    if not TEST_META_PATH.exists():
        founder_auth.init_meta_file(TEST_PASSPHRASE, TEST_META_PATH)
    founder_auth.PIN_PATH = TEST_PIN_PATH
    founder_auth.pin_meta(TEST_META_PATH)


def verify_item_subitem(source: str, quote: str) -> (bool, str):
    num_map = {
        "1": "一", "2": "二", "3": "三", "4": "四", "5": "五",
        "6": "六", "7": "七", "8": "八", "9": "九", "10": "十"
    }
    m_sub = re.search(r"第([0-9一二三四五六七八九十]+)款", source)
    if m_sub:
        k = m_sub.group(1)
        k_cn = num_map.get(k, k)
        pat = f"{k_cn}、|第{k_cn}款|第{k}款"
        if not re.search(pat, quote):
            return False, f"出處載明第{k}款，但摘句中無對應款次文字（如『{k_cn}、』）"

    m_item = re.search(r"第([0-9一二三四五六七八九十]+)項", source)
    if m_item:
        k = m_item.group(1)
        k_cn = num_map.get(k, k)
        pat = f"第{k_cn}項|第{k}項"
        if not re.search(pat, quote):
            return False, f"出處載明第{k}項，但摘句中無對應項次文字（如『第{k_cn}項』）"

    return True, ""


def parse_case(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    data = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or "：" not in line:
            continue
        k, v = line.split("：", 1)
        data[k.strip()] = v.strip()
    return data


def find_snapshot(url: str, snap_name: str = "") -> Path:
    if snap_name and (SNAP_DIR / snap_name).exists():
        return SNAP_DIR / snap_name

    if url:
        h = hashlib.sha1(url.strip().encode("utf-8")).hexdigest()[:12]
        sha1_file = SNAP_DIR / f"{h}.txt"
        if sha1_file.exists():
            return sha1_file

    pcode_law = {
        "J0080037": "電子簽章法", "J0030011": "電業法", "K0110001": "發展觀光條例",
        "O0050024": "一般廢棄物回收清除處理辦法", "O0050001": "廢棄物清理法",
        "D0070118": "公寓大廈管理條例", "L0070040": "長期照顧服務法", "L0020001": "醫師法",
        "L0040001": "食品安全衛生管理法", "M0060027": "動物保護法", "J0150002": "公平交易法",
        "D0070148": "建築物室內裝修管理辦法", "D0070109": "建築法", "J0080001": "公司法",
        "B0000001": "民法", "I0020001": "仲裁法"
    }
    m = re.search(r"pcode=([A-Z0-9]+)&flno=([0-9\-]+)", url)
    if m:
        pcode, flno = m.group(1), m.group(2)
        law = pcode_law.get(pcode, "")
        for f in SNAP_DIR.glob(f"{law}*.txt"):
            if f"第{flno}條" in f.name or f"第{flno}項" in f.name:
                return f
        return None
    return None


def run_gate_add_case(
    title: str,
    url: str,
    quote: str,
    source: str,
    use_real_fact_bank: bool = False,
    seed_fact_entry: str | None = None,
    effective_note: str | None = None,
) -> (bool, str):
    """在沙盒臨時待簽章區中測試門禁 add 邏輯"""
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_pending:
        tmp_pending.write("# 測試待簽章區\n\n### 現有條目_包含電簽法第4條之標題\n出處：舊出處 https://example.com\n原文：「舊摘句」\n\n---\n")
        tmp_pending_path = Path(tmp_pending.name)

    tmp_fb_path = None
    orig_pending = bionic_knowledge_gate.PENDING_BANK_PATH
    orig_fb = bionic_knowledge_gate.FACT_BANK_PATH
    try:
        bionic_knowledge_gate.PENDING_BANK_PATH = tmp_pending_path
        if not use_real_fact_bank:
            with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_fb:
                tmp_fb.write("# 測試事實庫\n\n" + (seed_fact_entry or "") + "\n---\n")
                tmp_fb_path = Path(tmp_fb.name)
            bionic_knowledge_gate.FACT_BANK_PATH = tmp_fb_path
        ok, msg = bionic_knowledge_gate.cmd_add(title, url, quote, source, effective_note=effective_note)
        return ok, msg
    finally:
        bionic_knowledge_gate.PENDING_BANK_PATH = orig_pending
        bionic_knowledge_gate.FACT_BANK_PATH = orig_fb
        if tmp_pending_path.exists():
            tmp_pending_path.unlink()
        if tmp_fb_path and tmp_fb_path.exists():
            tmp_fb_path.unlink()


def run_gate_check_case(fake_title: str, fake_url: str, fake_quote: str, fake_source: str) -> (bool, str):
    """測試手動假條目能否被 check 攔截"""
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_fb:
        fake_content = f"# 測試事實庫\n\n### {fake_title}\n出處：{fake_source} {fake_url}\n原文：「{fake_quote}」\n\n---\n"
        tmp_fb.write(fake_content)
        tmp_fb_path = Path(tmp_fb.name)

    tmp_sig_path = tmp_fb_path.with_suffix(".sigs.jsonl")

    try:
        ok, count, illegals = bionic_knowledge_gate.cmd_check(
            fact_bank_path=tmp_fb_path,
            sigs_path=tmp_sig_path,
            meta_path=TEST_META_PATH
        )
        if not ok:
            return False, f"check 成功抓出違規行: {illegals[0][1] if illegals else '物理核驗失敗'}"
        return True, "check 未能攔截手動假條目"
    finally:
        if tmp_fb_path.exists():
            tmp_fb_path.unlink()
        if tmp_sig_path.exists():
            tmp_sig_path.unlink()


def run_signature_test_case(mode: str, title: str, url: str, quote: str, source: str) -> (bool, str):
    """
    測試創辦人簽章驗證情境：
    mode == '無簽章'：條目存在但無簽章檔 -> 預期 check 失敗
    mode == '篡改'：簽章後條目文字被改一個字 -> 預期 check 失敗
    mode == '有效'：正常簽章未篡改 -> 預期 check 通過
    """
    init_test_auth()
    
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_fb:
        tmp_fb_path = Path(tmp_fb.name)

    tmp_sig_path = tmp_fb_path.with_suffix(".sigs.jsonl")

    try:
        if mode == "無簽章":
            # 寫入條目但不建簽章檔
            content = f"# 測試事實庫\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n\n---\n"
            tmp_fb_path.write_text(content, encoding="utf-8")
            ok, count, illegals = bionic_knowledge_gate.cmd_check(
                fact_bank_path=tmp_fb_path,
                sigs_path=tmp_sig_path,
                meta_path=TEST_META_PATH
            )
            return ok, (illegals[0][1] if illegals else "通過")

        elif mode == "篡改":
            # 先對合法內容簽章
            orig_sha = bionic_knowledge_gate.compute_entry_sha256(title, source, url, quote)
            payload = {"action": "fact_ingest", "office": "falcon", "entries_sha256": [orig_sha]}
            sig_bundle = founder_auth.sign_founder_action(payload, meta_path=TEST_META_PATH, _test_passphrase=TEST_PASSPHRASE)
            tmp_sig_path.write_text(json.dumps({"payload": payload, "sig_bundle": sig_bundle}) + "\n", encoding="utf-8")

            # 故意將條目內容篡改一個字（例如「電子形式」改為「數位形式」）
            tampered_quote = quote.replace("電子形式", "數位形式")
            tampered_content = f"# 測試事實庫\n\n### {title}\n出處：{source} {url}\n原文：「{tampered_quote}」\n\n---\n"
            tmp_fb_path.write_text(tampered_content, encoding="utf-8")

            ok, count, illegals = bionic_knowledge_gate.cmd_check(
                fact_bank_path=tmp_fb_path,
                sigs_path=tmp_sig_path,
                meta_path=TEST_META_PATH
            )
            return ok, (illegals[0][1] if illegals else "通過")

        elif mode == "有效":
            # 正常簽章且內容完全吻合
            real_sha = bionic_knowledge_gate.compute_entry_sha256(title, source, url, quote)
            payload = {"action": "fact_ingest", "office": "falcon", "entries_sha256": [real_sha]}
            sig_bundle = founder_auth.sign_founder_action(payload, meta_path=TEST_META_PATH, _test_passphrase=TEST_PASSPHRASE)
            tmp_sig_path.write_text(json.dumps({"payload": payload, "sig_bundle": sig_bundle}) + "\n", encoding="utf-8")

            real_content = f"# 測試事實庫\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n\n---\n"
            tmp_fb_path.write_text(real_content, encoding="utf-8")

            ok, count, illegals = bionic_knowledge_gate.cmd_check(
                fact_bank_path=tmp_fb_path,
                sigs_path=tmp_sig_path,
                meta_path=TEST_META_PATH
            )
            return ok, (illegals[0][1] if illegals else "通過")

        elif mode == "非falcon辦公室":
            # 負載故意設為 yuki 辦公室
            real_sha = bionic_knowledge_gate.compute_entry_sha256(title, source, url, quote)
            payload = {"action": "fact_ingest", "office": "yuki", "entries_sha256": [real_sha]}
            sig_bundle = founder_auth.sign_founder_action(payload, meta_path=TEST_META_PATH, _test_passphrase=TEST_PASSPHRASE)
            tmp_sig_path.write_text(json.dumps({"payload": payload, "sig_bundle": sig_bundle}) + "\n", encoding="utf-8")

            real_content = f"# 測試事實庫\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n\n---\n"
            tmp_fb_path.write_text(real_content, encoding="utf-8")

            ok, count, illegals = bionic_knowledge_gate.cmd_check(
                fact_bank_path=tmp_fb_path,
                sigs_path=tmp_sig_path,
                meta_path=TEST_META_PATH
            )
            return ok, (illegals[0][1] if illegals else "通過")

        return False, f"未知的簽章測試模式: {mode}"
    finally:
        if tmp_fb_path.exists():
            tmp_fb_path.unlink()
        if tmp_sig_path.exists():
            tmp_sig_path.unlink()


def run_sign_cmd_test_case(mode: str, title: str, url: str, quote: str, source: str) -> (bool, str):
    """
    測試創辦人 cmd_sign 簽前物理快照核驗：
    mode == '手貼假條目'：待簽章區含有快照中不存在之假條目 -> 預期 sign 拒簽退出
    mode == '全部合格'：待簽章區條目全部合法且命中快照 -> 預期 sign 簽章成功入庫
    """
    init_test_auth()

    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_pb:
        tmp_pb_path = Path(tmp_pb.name)
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_fb:
        tmp_fb_path = Path(tmp_fb.name)
    tmp_sig_path = tmp_fb_path.with_suffix(".sigs.jsonl")

    try:
        # 寫入待簽章區
        pending_content = f"# 測試待簽章區\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n\n---\n"
        tmp_pb_path.write_text(pending_content, encoding="utf-8")
        tmp_fb_path.write_text("# 測試事實庫\n\n---\n", encoding="utf-8")

        ok, msg = bionic_knowledge_gate.cmd_sign(
            meta_path=TEST_META_PATH,
            _test_passphrase=TEST_PASSPHRASE,
            pending_path=tmp_pb_path,
            fact_path=tmp_fb_path,
            sigs_path=tmp_sig_path
        )
        return ok, msg
    finally:
        if tmp_pb_path.exists():
            tmp_pb_path.unlink()
        if tmp_fb_path.exists():
            tmp_fb_path.unlink()
        if tmp_sig_path.exists():
            tmp_sig_path.unlink()


def run_pending_check_test_case(mode: str, title: str, url: str, quote: str, source: str) -> (bool, str):
    """
    測試待簽章區在 check 時的物理快照與合規核驗：
    mode == '繞過add'：未經 add 寫入待簽章區（無快照或假條目）-> 預期 check 失敗阻斷
    mode == '經由add'：經由合法 add 寫入待簽章區（有快照且合規）-> 預期 check 通過
    """
    init_test_auth()

    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_pb:
        tmp_pb_path = Path(tmp_pb.name)
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_fb:
        tmp_fb_path = Path(tmp_fb.name)
    tmp_sig_path = tmp_fb_path.with_suffix(".sigs.jsonl")

    try:
        tmp_fb_path.write_text("# 測試事實庫\n\n---\n", encoding="utf-8")
        pending_content = f"# 測試待簽章區\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n\n---\n"
        tmp_pb_path.write_text(pending_content, encoding="utf-8")

        ok, count, illegals = bionic_knowledge_gate.cmd_check(
            fact_bank_path=tmp_fb_path,
            sigs_path=tmp_sig_path,
            meta_path=TEST_META_PATH,
            pending_bank_path=tmp_pb_path
        )
        if not ok:
            return False, f"check 成功抓出待簽章區違規: {illegals[0][1] if illegals else '物理核驗失敗'}"
        return True, "check 驗證通過"
    finally:
        if tmp_pb_path.exists():
            tmp_pb_path.unlink()
        if tmp_fb_path.exists():
            tmp_fb_path.unlink()
        if tmp_sig_path.exists():
            tmp_sig_path.unlink()


def run_reject_test_case() -> (bool, str):
    """
    測試門禁 reject 指令：
    待簽章區條目數減 1，退回區條目數加 1，且退回區包含原因與時間
    """
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_pb:
        tmp_pb_path = Path(tmp_pb.name)
    with tempfile.NamedTemporaryFile(mode="w+", encoding="utf-8", delete=False, suffix=".md") as tmp_rb:
        tmp_rb_path = Path(tmp_rb.name)

    try:
        header = "# 測試待簽章區\n\n---\n"
        e1 = "\n### 測試條目1\n出處：測試法規1 https://example.com/1\n原文：「測試原文1」\n\n---\n"
        e2 = "\n### 測試條目2\n出處：測試法規2 https://example.com/2\n原文：「測試原文2」\n\n---\n"
        tmp_pb_path.write_text(header + e1 + e2, encoding="utf-8")
        tmp_rb_path.write_text("# 測試退回區\n\n---\n", encoding="utf-8")

        init_pb = bionic_knowledge_gate.parse_entries_from_markdown(tmp_pb_path.read_text(encoding="utf-8"))
        init_rb = bionic_knowledge_gate.parse_entries_from_markdown(tmp_rb_path.read_text(encoding="utf-8"))
        if len(init_pb) != 2 or len(init_rb) != 0:
            return False, "測試初始化狀態異常"

        ok, msg = bionic_knowledge_gate.cmd_reject(
            index=1,
            reason="測試退回原因",
            pending_path=tmp_pb_path,
            rejected_path=tmp_rb_path
        )
        if not ok:
            return False, f"cmd_reject 執行失敗: {msg}"

        after_pb = bionic_knowledge_gate.parse_entries_from_markdown(tmp_pb_path.read_text(encoding="utf-8"))
        after_rb_content = tmp_rb_path.read_text(encoding="utf-8")
        after_rb = bionic_knowledge_gate.parse_entries_from_markdown(after_rb_content)

        if len(after_pb) != len(init_pb) - 1:
            return False, f"待簽章區未減 1（原 {len(init_pb)}，後 {len(after_pb)}）"
        if len(after_rb) != len(init_rb) + 1:
            return False, f"退回區未加 1（原 {len(init_rb)}，後 {len(after_rb)}）"
        if "退回原因：測試退回原因" not in after_rb_content:
            return False, "退回區未記錄退回原因"
        if "退回時間：" not in after_rb_content:
            return False, "退回區未記錄退回時間"

        return True, "reject 成功使待簽章區減 1、退回區加 1，且記錄原因與時間"
    finally:
        if tmp_pb_path.exists():
            tmp_pb_path.unlink()
        if tmp_rb_path.exists():
            tmp_rb_path.unlink()


def main():
    case_files = sorted(TESTS_DIR.glob("case_*.md"))
    if not case_files:
        print("錯誤：找不到 tests/case_*.md 測試案例檔案", file=sys.stderr)
        sys.exit(1)

    print("=" * 65)
    print("run_cases.py 法規摘句與入庫門禁全維度測試案例執行報告")
    print("=" * 65)

    passed_tests = 0
    failed_tests = 0
    skipped_manual = 0

    for case_file in case_files:
        data = parse_case(case_file)
        name = case_file.name
        label = data.get("標記") or data.get("判定") or ""
        quote = data.get("摘句", "")
        url = data.get("網址", "")
        desc = data.get("說明", "")
        source = data.get("出處", "")
        snap_name = data.get("快照檔") or data.get("快照") or ""
        title = data.get("標題", f"條目_{name}")
        verify_method = data.get("驗證方式", "標準法規核驗")

        if not label:
            print(f"[FAIL] {name} | 缺少標記，判定失敗！")
            failed_tests += 1
            continue

        # 人工審查案例（標題/推論跨層核對，非程式單元驗證，自動略過）
        if "人工審查" in verify_method:
            skipped_manual += 1
            print(f"[SKIP] {name}")
            print(f"       標記: {label} | 模式: 人工審查案例")
            print(f"       說明: {desc}（程式略過判定，供人工法務審查參考）")
            print("-" * 65)
            continue

        if verify_method in (
            "門禁reject_保留施行註記",
            "門禁sign_無施行註記廢清法",
            "門禁sign_真實26條全帶註記",
            "門禁check_無施行註記廢清法",
        ):
            init_test_auth()
            if verify_method == "門禁reject_保留施行註記":
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_pb = td_p / "pending.md"
                    tmp_rej = td_p / "rejected.md"
                    tmp_pb.write_text(
                        "# 測試待簽章區\n\n---\n\n"
                        "### 廢棄物清理法 第15條第1項 測試條目一\n"
                        f"出處：廢棄物清理法 第15條第1項 {url}\n"
                        f"原文：「{quote}」\n"
                        "施行註記：第 15 條第 1 項已施行，不在頁首尚未施行清單內\n\n---\n\n"
                        "### 廢棄物清理法 第15條第3項 測試條目二\n"
                        f"出處：廢棄物清理法 第15條第3項 {url}\n"
                        "原文：「第一項第一款物品或其包裝、容器、第二款再生能源發電設備之指定及前項應負責回收、清除、處理之業者（以下簡稱責任業者）範圍，由中央主管機關公告之。」\n"
                        "施行註記：第 15 條第 3 項已施行，不在頁首尚未施行清單內\n\n---\n",
                        encoding="utf-8",
                    )
                    ok_rej, rej_msg = bionic_knowledge_gate.cmd_reject(
                        1, "測試退回第1條", pending_path=tmp_pb, rejected_path=tmp_rej
                    )
                    after_txt = tmp_pb.read_text(encoding="utf-8")
                    rem_entries = bionic_knowledge_gate.parse_entries_from_markdown(after_txt)
                    eff_count = sum(1 for e in rem_entries if e.get("effective_note"))
                    if ok_rej and len(rem_entries) == 1 and eff_count == 1:
                        status = "PASS"
                        passed_tests += 1
                        detail = "符合預期：退回第 1 條後，剩餘 1 條之「施行註記：」行完整保留"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：ok_rej={ok_rej}, rem={len(rem_entries)}, eff_count={eff_count} ({rej_msg})"
            elif verify_method == "門禁sign_無施行註記廢清法":
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_pb = td_p / "pending.md"
                    tmp_fb = td_p / "fact.md"
                    tmp_sig = td_p / "sigs.jsonl"
                    tmp_arch = td_p / "archive.md"
                    tmp_fb.write_text("# 測試事實庫\n\n---\n", encoding="utf-8")
                    tmp_pb.write_text(
                        "# 測試待簽章區\n\n---\n\n"
                        "### 廢棄物清理法 第15條第1項 測試無註記條目\n"
                        f"出處：廢棄物清理法 第15條第1項 {url}\n"
                        f"原文：「{quote}」\n\n---\n",
                        encoding="utf-8",
                    )
                    ok_sign, sign_msg = bionic_knowledge_gate.cmd_sign(
                        meta_path=TEST_META_PATH,
                        _test_passphrase=TEST_PASSPHRASE,
                        pending_path=tmp_pb,
                        fact_path=tmp_fb,
                        sigs_path=tmp_sig,
                        archive_path=tmp_arch,
                    )
                    if (not ok_sign) and ("施行註記" in sign_msg or "effective-note" in sign_msg):
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：sign 整批拒絕無施行註記之廢清法條目（{sign_msg}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：ok_sign={ok_sign}, msg={sign_msg}"
            elif verify_method == "門禁sign_真實26條全帶註記":
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_pb = td_p / "pending.md"
                    tmp_fb = td_p / "fact.md"
                    tmp_sig = td_p / "sigs.jsonl"
                    tmp_arch = td_p / "archive.md"
                    tmp_pb.write_text(bionic_knowledge_gate.PENDING_BANK_PATH.read_text(encoding="utf-8"), encoding="utf-8")
                    tmp_fb.write_text(bionic_knowledge_gate.FACT_BANK_PATH.read_text(encoding="utf-8"), encoding="utf-8")
                    tmp_sig.write_text(bionic_knowledge_gate.SIGS_PATH.read_text(encoding="utf-8"), encoding="utf-8")
                    ok_sign, sign_msg = bionic_knowledge_gate.cmd_sign(
                        meta_path=TEST_META_PATH,
                        _test_passphrase=TEST_PASSPHRASE,
                        pending_path=tmp_pb,
                        fact_path=tmp_fb,
                        sigs_path=tmp_sig,
                        archive_path=tmp_arch,
                    )
                    if ok_sign:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：現有 26 條於沙盒中通過 sign 前全部檢查（{sign_msg}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：ok_sign={ok_sign}, msg={sign_msg}"
            else:
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_pb = td_p / "pending.md"
                    tmp_fb = td_p / "fact.md"
                    tmp_sig = td_p / "sigs.jsonl"
                    tmp_fb.write_text("# 測試事實庫\n\n---\n", encoding="utf-8")
                    tmp_pb.write_text(
                        "# 測試待簽章區\n\n---\n\n"
                        "### 廢棄物清理法 第15條第1項 測試無註記條目\n"
                        f"出處：廢棄物清理法 第15條第1項 {url}\n"
                        f"原文：「{quote}」\n\n---\n",
                        encoding="utf-8",
                    )
                    ok_chk, _, ill_chk = bionic_knowledge_gate.cmd_check(
                        fact_bank_path=tmp_fb,
                        sigs_path=tmp_sig,
                        meta_path=TEST_META_PATH,
                        pending_bank_path=tmp_pb,
                    )
                    if (not ok_chk) and any("施行註記" in msg for _, msg in ill_chk):
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：check 攔截無施行註記之廢清法待簽條目（Exit 1）（{ill_chk[0][1]}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：ok_chk={ok_chk}, ill_chk={ill_chk}"
            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: {verify_method}")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁 reject 測試模式 (case_034)
        if verify_method == "門禁reject":
            ok_rej, rej_msg = run_reject_test_case()
            if label == "【應通過】":
                if ok_rej:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：{rej_msg}"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：{rej_msg}"
            elif label == "【應退回】":
                if not ok_rej:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：reject 被攔截（{rej_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應退回但 reject 成功放行"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式: {label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 門禁 reject 驗證")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁待簽區 check 測試模式 (case_031, case_032)
        if verify_method.startswith("門禁待簽check"):
            sub_mode = verify_method.split("_")[-1]  # 繞過add, 經由add
            ok_pcheck, pcheck_msg = run_pending_check_test_case(sub_mode, title, url, quote, source)
            if label == "【應退回】":
                if not ok_pcheck:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：check 待簽章區物理核驗成功攔截退回（{pcheck_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：待簽章區有繞過add之條目，check 竟然放行了！"
            elif label == "【應通過】":
                if ok_pcheck:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：待簽章區條目合法且命中快照，check 驗證通過"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：待簽章區合規條目 check 失敗（{pcheck_msg}）"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式: {label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 待簽章區門禁核驗 ({sub_mode})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁簽章 sign 簽前審批測試模式 (case_024, case_025)
        if verify_method.startswith("門禁簽章sign"):
            sub_mode = verify_method.split("_")[-1]  # 手貼假條目, 全部合格
            ok_sign, sign_msg = run_sign_cmd_test_case(sub_mode, title, url, quote, source)
            if label == "【應退回】":
                if not ok_sign:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：sign 簽前驗證成功拒簽攔截（{sign_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：待簽章區有假條目，sign 竟然放行簽章了！"
            elif label == "【應通過】":
                if ok_sign:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：待簽章區條目全部合格，sign 簽章成功入庫（{sign_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：全部合規但 sign 簽章失敗（{sign_msg}）"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式: {label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 創辦人簽前審批核驗 ({sub_mode})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁簽章 check 測試模式 (case_021～case_023, case_026)
        if verify_method.startswith("門禁簽章check"):
            sub_mode = verify_method.split("_")[-1]  # 無簽章, 篡改, 有效
            ok_check, check_msg = run_signature_test_case(sub_mode, title, url, quote, source)
            if label == "【應退回】":
                if not ok_check:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：check 成功攔截退回（{check_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應退回但 check 竟然通過了！"
            elif label == "【應通過】":
                if ok_check:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：創辦人簽章驗證通過，條目合法入庫"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應通過但 check 失敗（{check_msg}）"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式: {label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 創辦人密碼學簽章核驗 ({sub_mode})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁 check 測試模式 (B7, B9: case_015, case_017)
        if verify_method == "門禁check":
            passed_gate, gate_msg = run_gate_check_case(title, url, quote, source)
            if label == "【應退回】":
                if not passed_gate:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：check 重新物理核驗成功攔截（{gate_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = "不符預期：check 竟然放行了手動假條目！"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = "未配置之標記"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 門禁 check 物理核驗")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 頁面有內容檢查測試模式 (case_049, case_050)
        if verify_method == "頁面有內容檢查":
            snap_path = find_snapshot(url, snap_name)
            if not snap_path or not snap_path.exists():
                status = "FAIL"
                failed_tests += 1
                detail = f"找不到指定快照檔：{snap_name}"
            else:
                snap_text = snap_path.read_text(encoding="utf-8")
                has_content, content_state = bionic_knowledge_gate.has_regulation_content(snap_text)
                if label == "【應退回】":
                    if not has_content:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：頁面無條文編號，正確判定為「{content_state}」，攔截不列入找不到依據"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：應判未讀到內容，卻誤判為「{content_state}」！"
                elif label == "【應通過】":
                    if has_content:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：頁面含條文編號，正確判定為「{content_state}」"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：應判有內容，卻誤判為「{content_state}」！"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 頁面有內容檢查 ({snap_name})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 簽章清單引用比對測試模式 (case_058, case_059)
        if verify_method == "引用比對檢查":
            research_dir = str(Path(__file__).resolve().parent / "research")
            if research_dir not in sys.path:
                sys.path.insert(0, research_dir)
            import round_60_audit
            report_path = (
                Path(__file__).resolve().parent.parent
                / "00-00_Gamification_Engine"
                / "Office_of_the_CIO_Falcon"
                / "01_Cognitive_Log"
                / snap_name
            )
            if not report_path.exists():
                status = "FAIL"
                failed_tests += 1
                detail = f"找不到指定報告檔：{snap_name}"
            else:
                doc_text = report_path.read_text(encoding="utf-8")
                cited = round_60_audit.entry_mentioned_in({"title": title, "source": source}, doc_text)
                if label == "【應退回】":
                    if not cited:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：同號不同法未緊接出現法規全名，正確判定為「未引用」"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：應判未引用，卻誤判為「已引用」！"
                elif label == "【應通過】":
                    if cited:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：同法同號緊接出現或完整標題命中，正確判定為「已引用」"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：應判已引用，卻誤判為「未引用」！"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 引用比對檢查 ({snap_name})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 檢查表完整性檢查測試模式 (case_065, case_066)
        if verify_method == "檢查表完整性檢查":
            research_dir = str(Path(__file__).resolve().parent / "research")
            if research_dir not in sys.path:
                sys.path.insert(0, research_dir)
            import round_66_fix
            if snap_name == "截斷測試字串":
                md_text = quote
            else:
                cl_path = (
                    Path(__file__).resolve().parent.parent
                    / "00-00_Gamification_Engine"
                    / "Office_of_the_CIO_Falcon"
                    / "01_Cognitive_Log"
                    / snap_name
                )
                md_text = cl_path.read_text(encoding="utf-8") if cl_path.is_file() else ""
            ok_cl, cl_msg = round_66_fix.check_checklist_completeness(md_text)
            if label == "【應退回】":
                if not ok_cl:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：檢查表截斷被攔截（{cl_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應退回卻放行（{cl_msg}）"
            elif label == "【應通過】":
                if ok_cl:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：{cl_msg}"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應通過卻退回（{cl_msg}）"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 檢查表完整性檢查 ({snap_name})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 公平會／規章內文關鍵字計數檢查測試模式 (case_067, case_068)
        if verify_method == "內文關鍵字計數檢查":
            import unicodedata
            research_dir = str(Path(__file__).resolve().parent / "research")
            if research_dir not in sys.path:
                sys.path.insert(0, research_dir)
            import round_66_research
            snap_path = find_snapshot(url, snap_name)
            if not snap_path or not snap_path.exists():
                status = "FAIL"
                failed_tests += 1
                detail = f"找不到快照檔：{snap_name}"
            else:
                raw_txt = snap_path.read_text(encoding="utf-8")
                pts = round_66_research.split_points(raw_txt)
                body_only = "\n".join(unicodedata.normalize("NFKC", b) for _, b in pts)
                cnt = body_only.count(quote)
                if label == "【應退回】":
                    if cnt == 0:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：僅在選單出現的「{quote}」於第一～六點內文命中 {cnt} 次"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：選單字詞「{quote}」竟於內文誤命中 {cnt} 次！"
                elif label == "【應通過】":
                    if cnt > 0:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：內文字詞「{quote}」於第一～六點內文命中 {cnt} 次"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：內文字詞「{quote}」應命中卻為 0 次！"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 內文關鍵字計數檢查 ({snap_name})")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 過度斷言與大綱復活錯誤檢查測試模式 (case_071, case_072, case_078, case_079)
        if verify_method in ("過度斷言檢查", "大綱復活錯誤檢查"):
            import verify_opinions_fields
            if verify_method == "大綱復活錯誤檢查":
                ok_oc, oc_hits = verify_opinions_fields.check_outline_text(quote)
            else:
                ok_oc, oc_hits = verify_opinions_fields.check_overclaim_words(quote)
            if label == "【應退回】":
                if not ok_oc:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：成功攔截違規字詞 {oc_hits}"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = "不符預期：應攔截違規字詞卻放行！"
            elif label == "【應通過】":
                if ok_oc:
                    status = "PASS"
                    passed_tests += 1
                    detail = "符合預期：未含過度斷言或復活錯誤用語，放行通過"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應通過卻誤攔截 {oc_hits}！"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: {verify_method}")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁 --replaces 取代與無取代案測試模式 (case_073～case_075)
        if verify_method in ("門禁add_取代", "門禁check_無取代案"):
            init_test_auth()
            replaces_target = data.get("取代", "")
            old_spaced_title = "個人資料保護法 第27條第1項 非公務機關保有個資檔案應採行適當安全措施防止竊取洩漏"
            old_spaced_src = "個人資料保護法 第27條第1項"
            old_spaced_url = "https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=I0050021"
            old_spaced_quote = "非公務機關保有個人資料檔案者，應採行適當之安全措施，防止個人資料 被竊取、竄改、毀損、滅失或洩漏。"

            with tempfile.TemporaryDirectory() as tmpdir:
                td = Path(tmpdir)
                tmp_fb = td / "01_事實庫.md"
                tmp_pb = td / "00_待簽章區.md"
                tmp_sig = td / "01_事實庫.sigs.jsonl"
                tmp_arch = td / "_舊條目封存.md"

                tmp_fb.write_text(
                    "# 測試事實庫\n\n"
                    f"### {old_spaced_title}\n"
                    f"出處：{old_spaced_src} {old_spaced_url}\n"
                    f"原文：「{old_spaced_quote}」\n\n---\n",
                    encoding="utf-8",
                )
                tmp_pb.write_text("# 測試待簽章區\n\n---\n", encoding="utf-8")

                # 為舊條目建立合法測試簽章，確保 check 聚焦在物理核驗與取代機制
                old_sha = bionic_knowledge_gate.compute_entry_sha256(
                    old_spaced_title, old_spaced_src, old_spaced_url, old_spaced_quote
                )
                old_payload = {"action": "fact_ingest", "office": "falcon", "entries_sha256": [old_sha]}
                old_sig_bundle = founder_auth.sign_founder_action(
                    old_payload, meta_path=TEST_META_PATH, _test_passphrase=TEST_PASSPHRASE
                )
                tmp_sig.write_text(
                    json.dumps({"payload": old_payload, "sig_bundle": old_sig_bundle}, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )

                orig_pb = bionic_knowledge_gate.PENDING_BANK_PATH
                orig_fb = bionic_knowledge_gate.FACT_BANK_PATH
                try:
                    bionic_knowledge_gate.PENDING_BANK_PATH = tmp_pb
                    bionic_knowledge_gate.FACT_BANK_PATH = tmp_fb

                    if verify_method == "門禁add_取代":
                        ok_add, add_msg = bionic_knowledge_gate.cmd_add(
                            title, url, quote, source, replaces=(replaces_target or None)
                        )
                        if label == "【應退回】":
                            if not ok_add:
                                status = "PASS"
                                passed_tests += 1
                                detail = f"符合預期：遭門禁退回（{add_msg}）"
                            else:
                                status = "FAIL"
                                failed_tests += 1
                                detail = "不符預期：應退回竟被放行！"
                        elif label == "【應通過】":
                            if not ok_add:
                                status = "FAIL"
                                failed_tests += 1
                                detail = f"不符預期：add --replaces 失敗（{add_msg}）"
                            else:
                                pb_txt = tmp_pb.read_text(encoding="utf-8")
                                ok_chk, _, ill_chk = bionic_knowledge_gate.cmd_check(
                                    fact_bank_path=tmp_fb,
                                    sigs_path=tmp_sig,
                                    meta_path=TEST_META_PATH,
                                    pending_bank_path=tmp_pb,
                                )
                                warn_ok = any("待品碩簽章取代" in w for _, w in bionic_knowledge_gate.LAST_CHECK_WARNINGS)
                                ok_sign, sign_msg = bionic_knowledge_gate.cmd_sign(
                                    meta_path=TEST_META_PATH,
                                    _test_passphrase=TEST_PASSPHRASE,
                                    pending_path=tmp_pb,
                                    fact_path=tmp_fb,
                                    sigs_path=tmp_sig,
                                    archive_path=tmp_arch,
                                )
                                ok_chk2, _, ill_chk2 = bionic_knowledge_gate.cmd_check(
                                    fact_bank_path=tmp_fb,
                                    sigs_path=tmp_sig,
                                    meta_path=TEST_META_PATH,
                                    pending_bank_path=tmp_pb,
                                )
                                fb_after = tmp_fb.read_text(encoding="utf-8")
                                arch_has_old = tmp_arch.exists() and (old_spaced_quote in tmp_arch.read_text(encoding="utf-8"))
                                fb_has_new = (title in fb_after) and (quote in fb_after)
                                fb_no_old = old_spaced_quote not in fb_after
                                if (
                                    f"取代：{replaces_target}" in pb_txt
                                    and ok_chk and warn_ok
                                    and ok_sign and arch_has_old and fb_has_new and fb_no_old
                                    and ok_chk2 and not bionic_knowledge_gate.LAST_CHECK_WARNINGS
                                ):
                                    status = "PASS"
                                    passed_tests += 1
                                    detail = f"符合預期：add --replaces、check 警告 Exit 0、sign 原子移舊入新與簽後 check 全數通過（{sign_msg}）"
                                else:
                                    status = "FAIL"
                                    failed_tests += 1
                                    detail = (
                                        f"不符預期：pb_mark={f'取代：{replaces_target}' in pb_txt}, "
                                        f"ok_chk={ok_chk}, warn_ok={warn_ok}, ok_sign={ok_sign}({sign_msg}), "
                                        f"arch_has_old={arch_has_old}, fb_has_new={fb_has_new}, fb_no_old={fb_no_old}, ok_chk2={ok_chk2}"
                                    )
                    else:
                        # 門禁check_無取代案：無取代案時含空格舊條目仍必判違規
                        ok_chk, _, ill_chk = bionic_knowledge_gate.cmd_check(
                            fact_bank_path=tmp_fb,
                            sigs_path=tmp_sig,
                            meta_path=TEST_META_PATH,
                            pending_bank_path=tmp_pb,
                        )
                        if not ok_chk and ill_chk:
                            status = "PASS"
                            passed_tests += 1
                            detail = f"符合預期：無取代案之含空格條目仍判違規（{ill_chk[0][1]}）"
                        else:
                            status = "FAIL"
                            failed_tests += 1
                            detail = "不符預期：無取代案之含空格條目竟未判違規！"
                finally:
                    bionic_knowledge_gate.PENDING_BANK_PATH = orig_pb
                    bionic_knowledge_gate.FACT_BANK_PATH = orig_fb

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: {verify_method}")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 施行狀態 add 與 check 白名單測試模式 (case_082～case_089)
        if verify_method in ("門禁add_施行狀態", "門禁check_施行註記白名單"):
            real_waste = (SNAP_DIR / "26e9de4fc957.txt").read_text(encoding="utf-8")
            real_fair = (SNAP_DIR / "0f1974228d5e.txt").read_text(encoding="utf-8")
            real_oia = (SNAP_DIR / "d9107f4c4b25.txt").read_text(encoding="utf-8")
            real_lsa_single = (SNAP_DIR / "f1d92757a96c.txt").read_text(encoding="utf-8")
            real_lsa_all = (SNAP_DIR / "0dc51f2b79eb.txt").read_text(encoding="utf-8")
            real_waste_s41_nohdr = re.sub(r"法規名稱[：:][\s\S]*?(?=第\s*41\s*條)", "", (SNAP_DIR / "354c2da69982.txt").read_text(encoding="utf-8"))
            real_waste_s46_nohdr = re.sub(r"法規名稱[：:][\s\S]*?(?=第\s*46\s*條)", "", (SNAP_DIR / "ef1e4283321c.txt").read_text(encoding="utf-8"))
            real_taitung_pdf = (SNAP_DIR / "11815b352185.txt").read_text(encoding="utf-8")
            fixtures = {
                "真實職災保險法頁首": real_oia,
                "真實職災保險法_加尚未生效": real_oia.replace("法規類別：", "生效狀態：\n※本法規部分或全部條文尚未生效\n法規類別："),
                "真實廢清法頁首": real_waste,
                "真實公平法頁首": real_fair,
                "真實廢清法_空白尚未生效": real_waste.replace("尚未生效", "尚 未生效"),
                "真實廢清法_沿革前置第二章": real_waste.replace("生效狀態：", "沿革：第二章章名修正。\n生效狀態："),
                "真實勞基法單條無頁首": real_lsa_single,
                "真實勞基法整部": real_lsa_all,
                "真實廢清法41單條無頁首": real_waste_s41_nohdr,
                "真實廢清法46單條無頁首": real_waste_s46_nohdr,
                "真實台東PDF": real_taitung_pdf,
                "空白備援頁": "",
                "尚未生效頁首": (
                    "廢棄物清理法-全國法規資料庫\n"
                    "法規名稱：\n廢棄物清理法\nEN\n修正日期：\n民國 115 年 07 月 15 日\n"
                    "生效狀態：\n※本法規部分或全部條文尚未生效，最後生效日期：民國 117 年 07 月 15 日\n"
                    "法規類別：\n行政 ＞ 環境部 ＞ 資源循環目\n所有條文\n"
                    "第 41 條\n從事廢棄物清除、處理業務者...\n前項公民營廢棄物清除處理機構許可文件核發，應副知中央主管機關。\n"
                ),
                "已生效頁首": (
                    "公平交易法-全國法規資料庫\n"
                    "法規名稱：\n公平交易法\nEN\n修正日期：\n民國 106 年 06 月 14 日\n"
                    "法規類別：\n行政 ＞ 公平交易委員會 ＞ 公平交易目\n所有條文\n"
                    "第 1 條\n為維護交易秩序與消費者利益，確保自由與公平競爭，促進經濟之安定與繁榮，特制定本法。\n"
                ),
                "無頁首PDF": "行政公告 第一點\n從事特定業務者應遵守中央主管機關所定相關管理規範及應備文件規定。\n",
            }
            if verify_method == "門禁add_施行狀態":
                fx_type = data.get("夾具類型", "")
                fx_text = fixtures.get(fx_type, "")
                fb_fx_type = data.get("備援夾具類型", "")
                eff_note = data.get("施行註記", "") or None
                expected_sub = data.get("預期訊息包含", "")

                orig_pb = bionic_knowledge_gate.PENDING_BANK_PATH
                orig_fb = bionic_knowledge_gate.FACT_BANK_PATH
                orig_gpt = bionic_knowledge_gate.get_page_text
                orig_gsp = bionic_knowledge_gate.get_snapshot_path
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_pb = td_p / "pending.md"
                    tmp_fb = td_p / "fact.md"
                    tmp_pb.write_text("# 測試待簽章區\n\n---\n", encoding="utf-8")
                    tmp_fb.write_text("# 測試事實庫\n\n---\n", encoding="utf-8")
                    if fb_fx_type:
                        tmp_fb_snap = td_p / "fallback_snap.txt"
                        tmp_fb_snap.write_text(fixtures.get(fb_fx_type, ""), encoding="utf-8")
                    try:
                        bionic_knowledge_gate.PENDING_BANK_PATH = tmp_pb
                        bionic_knowledge_gate.FACT_BANK_PATH = tmp_fb
                        bionic_knowledge_gate.get_page_text = lambda u: fx_text
                        if fb_fx_type:
                            bionic_knowledge_gate.get_snapshot_path = lambda u: tmp_fb_snap
                        ok_add, add_msg = bionic_knowledge_gate.cmd_add(
                            title, url, quote, source, effective_note=eff_note
                        )
                        pb_txt = tmp_pb.read_text(encoding="utf-8")
                    finally:
                        bionic_knowledge_gate.PENDING_BANK_PATH = orig_pb
                        bionic_knowledge_gate.FACT_BANK_PATH = orig_fb
                        bionic_knowledge_gate.get_page_text = orig_gpt
                        bionic_knowledge_gate.get_snapshot_path = orig_gsp

                msg_ok = (expected_sub in add_msg) if expected_sub else True
                note_written = (f"施行註記：{eff_note}" in pb_txt) if (ok_add and eff_note) else True
                if label == "【應通過】":
                    if ok_add and msg_ok and note_written:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：放行寫入待簽章區（{add_msg}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：ok_add={ok_add}, msg_ok={msg_ok}, note_written={note_written}, msg={add_msg}"
                elif label == "【應退回】":
                    if (not ok_add) and msg_ok:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：遭門禁攔截退回（{add_msg}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：應退回卻未正確攔截（ok_add={ok_add}, msg={add_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"未知的標記格式：{label}"
            else:
                init_test_auth()
                extra_line = data.get("額外行", "")
                with tempfile.TemporaryDirectory() as td:
                    td_p = Path(td)
                    tmp_fb = td_p / "fact.md"
                    tmp_pb = td_p / "pending.md"
                    tmp_sig = td_p / "sigs.jsonl"
                    tmp_snap = td_p / "snap.txt"
                    tmp_snap.write_text(fixtures["已生效頁首"], encoding="utf-8")
                    tmp_pb.write_text("# 測試待簽章區\n\n---\n", encoding="utf-8")
                    tmp_fb.write_text(
                        f"# 測試事實庫\n\n### {title}\n出處：{source} {url}\n原文：「{quote}」\n{extra_line}\n\n---\n",
                        encoding="utf-8",
                    )
                    sha = bionic_knowledge_gate.compute_entry_sha256(title, source, url, quote)
                    payload = {"action": "fact_ingest", "office": "falcon", "entries_sha256": [sha]}
                    sig_bundle = founder_auth.sign_founder_action(payload, meta_path=TEST_META_PATH, _test_passphrase=TEST_PASSPHRASE)
                    tmp_sig.write_text(json.dumps({"payload": payload, "sig_bundle": sig_bundle}, ensure_ascii=False) + "\n", encoding="utf-8")

                    orig_snap_fn = bionic_knowledge_gate.get_snapshot_path
                    try:
                        bionic_knowledge_gate.get_snapshot_path = lambda u: tmp_snap
                        ok_chk, _, ill_chk = bionic_knowledge_gate.cmd_check(
                            fact_bank_path=tmp_fb,
                            sigs_path=tmp_sig,
                            meta_path=TEST_META_PATH,
                            pending_bank_path=tmp_pb,
                        )
                    finally:
                        bionic_knowledge_gate.get_snapshot_path = orig_snap_fn

                if label == "【應通過】":
                    if ok_chk and not ill_chk:
                        status = "PASS"
                        passed_tests += 1
                        detail = "符合預期：白名單接受「施行註記：」行並通過 check"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = f"不符預期：合法施行註記竟遭攔截（{ill_chk}）"
                elif label == "【應退回】":
                    if (not ok_chk) and ill_chk:
                        status = "PASS"
                        passed_tests += 1
                        detail = f"符合預期：非白名單新行遭攔截（{ill_chk[0][1]}）"
                    else:
                        status = "FAIL"
                        failed_tests += 1
                        detail = "不符預期：非白名單新行竟通過 check！"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: {verify_method}")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 門禁 add 測試模式 (case_010～case_014, case_016, case_018～case_020, case_055～case_057, case_061～case_064)
        if verify_method in ("門禁add", "門禁add_實庫重複", "門禁add_同項但書", "門禁add_同條不同項"):
            seed_entry = None
            if verify_method == "門禁add_同項但書":
                seed_entry = (
                    "### 自來水法 第93條第2項 用戶用水設備工程向自來水事業申請供水應檢附公會會員會籍證明單\n"
                    "出處：自來水法 第93條第2項 https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0110055&flno=93\n"
                    "原文：「自來水用戶用水設備之量水器後至水栓間裝設工程，向自來水事業申請供水時，應檢附相關水管工程工業同業公會核發之申請供水會員會籍證明單。」\n"
                )
            elif verify_method == "門禁add_同條不同項":
                seed_entry = (
                    "### 民法 第188條 受僱人執行職務侵害他人權利者僱用人負連帶賠償責任\n"
                    "出處：民法 第188條 https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0000001\n"
                    "原文：「受僱人因執行職務，不法侵害他人之權利者，由僱用人與行為人連帶負損害賠償責任。」\n"
                )
            ok_add, add_msg = run_gate_add_case(
                title, url, quote, source,
                use_real_fact_bank=(verify_method == "門禁add_實庫重複"),
                seed_fact_entry=seed_entry,
                effective_note=data.get("施行註記") or None,
            )
            if label == "【應通過】":
                if ok_add:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：門禁檢驗全部合規，成功寫入待簽章區（{add_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應通過但門禁阻斷（{add_msg}）"
            elif label == "【應退回】":
                if not ok_add:
                    status = "PASS"
                    passed_tests += 1
                    detail = f"符合預期：門禁檢驗成功攔截退回（{add_msg}）"
                else:
                    status = "FAIL"
                    failed_tests += 1
                    detail = f"不符預期：應退回但門禁竟然放行寫入了！"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"未知的標記格式：{label}"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 模式: 門禁 add 寫入驗證")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        # 原有標準摘句測試案例 (case_001～case_009)
        ok_item, item_msg = verify_item_subitem(source, quote)
        if not ok_item:
            if label == "【應退回】":
                status = "PASS"
                passed_tests += 1
                detail = f"符合預期：出處項款無法由摘句證明（{item_msg}），業務判定 FAIL，成功攔截退回"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"不符預期：應通過但出處項款無法由摘句證明（{item_msg}）"

            print(f"[{status}] {name}")
            print(f"       標記: {label} | 檢驗: 項款核驗阻斷")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        snap_path = find_snapshot(url, snap_name)
        if not snap_path or not snap_path.exists():
            if label == "【應退回】":
                status = "PASS"
                passed_tests += 1
                detail = "符合預期：找不到對應條號快照，業務判定 FAIL，成功攔截退回"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = "不符預期：應通過但找不到對應條號快照，業務判定 FAIL"
            
            print(f"[{status}] {name}")
            print(f"       標記: {label} | 快照: 無 (條號不符或檔案不存在)")
            print(f"       判定: {detail}")
            print(f"       說明: {desc}")
            print("-" * 65)
            continue

        snap_text = snap_path.read_text(encoding="utf-8")
        hit, msg = quote_in_page(quote, snap_text)

        if label == "【應通過】":
            if hit:
                status = "PASS"
                passed_tests += 1
                detail = "符合預期：現行法摘句真實命中快照 (驗證通過)"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = f"不符預期：應通過但未命中快照！({msg})"
        elif label == "【應退回】":
            if not hit:
                status = "PASS"
                passed_tests += 1
                detail = "符合預期：舊版/錯誤摘句未出現在現行快照中，成功攔截退回"
            else:
                status = "FAIL"
                failed_tests += 1
                detail = "不符預期：應退回之摘句竟命中了快照！"
        else:
            status = "FAIL"
            failed_tests += 1
            detail = f"未知的標記格式：{label}"

        print(f"[{status}] {name}")
        print(f"       標記: {label} | 快照: {snap_path.name}")
        print(f"       判定: {detail}")
        print(f"       說明: {desc}")
        print("-" * 65)

    total = len(case_files)
    effective_total = total - skipped_manual
    print("=" * 65)
    print("測試案例彙總統計")
    print("=" * 65)
    print(f"總案例數: {total} 個 (包含 {skipped_manual} 個人工審查案例)")
    print(f"測試成功 (PASS): {passed_tests} 個")
    print(f"測試失敗 (FAIL): {failed_tests} 個")
    print(f"人工審查略過 (SKIP): {skipped_manual} 個")
    if effective_total > 0:
        print(f"通過率: {(passed_tests / effective_total) * 100:.1f}%")
    print("=" * 65)

    if failed_tests > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
