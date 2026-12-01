import sys, json, shutil, io, contextlib, re
from pathlib import Path
C = Path("/tmp/ws/.agents/skills/bionic-learning-system/bionic_core")
sys.path.insert(0, str(C))
import founder_auth, rule_store, enforce
TMP = Path("/tmp/judgment_meta"); shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
META = TMP / "meta.json"; founder_auth.PIN_PATH = TMP / "pin.txt"
founder_auth.init_meta_file("正確口令", META); founder_auth.pin_meta(meta_path=META)
rule_store.META_PATH = META
for f in (C / "vaults").glob("*"): f.unlink() if f.is_file() else shutil.rmtree(f)
DEM = Path("/tmp/ws/00-00_Gamification_Engine/Office_of_the_CQO_Deming/01_Cognitive_Log/01_Experiences_and_Evidence.md")
ORIG = DEM.read_text(encoding="utf-8")
res = []
def case(name, expect_ok, fn):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            out = fn()
        ok = out is not False and not (isinstance(out, tuple) and out[0] is False)
    except Exception as e:
        ok, out = False, e
    good = ok == expect_ok
    res.append(good)
    print(("✅" if good else "❌"), name, "| 預期", "通過" if expect_ok else "退回", "| 實際", "通過" if ok else f"退回：{out if not isinstance(out, tuple) else out[1]}")
    return out
ents = rule_store.read_fact_entries(DEM)
t1 = list(ents)[0]; t2 = list(ents)[5]
ada_only = [t for t in rule_store.read_fact_entries(Path("/tmp/ws/00-00_Gamification_Engine/Office_of_the_Scout_Ada/01_Cognitive_Log/01_事實庫.md")) if t not in ents][0]
P = dict(risk="low", source_url="", tier="", evidence="品質審查時發現", confidence=0.5)
rid = case("J01 自己事實庫為依據提案", True, lambda: rule_store.propose("deming", "judgment", "審查退件必附原始資料，不寫推測原因", applies_to="戴明審查他人交件時", basis_titles=[t1, t2], **P))
case("J02 依據引用別人(艾達)事實庫", False, lambda: rule_store.propose("deming", "judgment", "規則X", applies_to="某情境", basis_titles=[ada_only], **P))
case("J03 缺適用範圍", False, lambda: rule_store.propose("deming", "judgment", "規則Y", applies_to="", basis_titles=[t1], **P))
case("J04 缺依據", False, lambda: rule_store.propose("deming", "judgment", "規則Z", applies_to="某情境", basis_titles=[], **P))
case("J05 沒登記事實庫的閣員(泰勒絲)", False, lambda: rule_store.propose("taylor", "judgment", "規則W", applies_to="某情境", basis_titles=[t1], **P))
case("J06 標題只差一個字", False, lambda: rule_store.propose("deming", "judgment", "規則V", applies_to="某情境", basis_titles=[t1 + " "], **P) if False else rule_store.propose("deming", "judgment", "規則V", applies_to="某情境", basis_titles=[t1[:-1]], **P))
case("J07 判斷規則不能做數據驗算", False, lambda: rule_store.evaluate_rule("deming", rid))
case("J08 錯誤口令轉正", False, lambda: rule_store.promote("deming", rid, _test_passphrase="錯誤口令"))
case("J09 正確口令轉正", True, lambda: rule_store.promote("deming", rid, _test_passphrase="正確口令"))
case("J10 帳本重讀後仍為 active（驗簽通過）", True, lambda: rule_store.fold("deming")[rid]["status"] == "active")
case("J11 enforce 約束清單列出判斷規則", True, lambda: "審查退件必附原始資料" in enforce.compile_constraints([r for r in rule_store.fold("deming").values() if r["status"] == "active"]))
# J12 forged promote without signature on another candidate
rid2 = rule_store.propose("deming", "judgment", "第二條規則", applies_to="另一情境", basis_titles=[t1], **P)
rule_store.append_event("deming", {"type": "promote", "rule_id": rid2})
case("J12 沒簽章偽造轉正被抓", True, lambda: rule_store.fold("deming")[rid2]["status"] == "tampered_rejected")
# J13 replay signature from rid onto rid3
rid3 = rule_store.propose("deming", "judgment", "第三條規則", applies_to="第三情境", basis_titles=[t2], **P)
sig = [json.loads(l) for l in (C / "vaults/deming_rules.jsonl").read_text(encoding="utf-8").splitlines() if '"promote"' in l and rid in l][0]["founder_sig"]
rule_store.append_event("deming", {"type": "promote", "rule_id": rid3, "founder_sig": sig})
case("J13 舊簽章貼到別條規則被抓", True, lambda: rule_store.fold("deming")[rid3]["status"] == "tampered_rejected")
# J14 renumbering does not change hashes
renum = re.sub(r"(?m)^(\d+)\.(\s+\*\*)", lambda m: f"{int(m.group(1))+100}.{m.group(2)}", ORIG)
DEM.write_text(renum, encoding="utf-8")
case("J14 事實庫重新編號，依據仍有效", True, lambda: rule_store.check_judgment_basis("deming", rule_store.fold("deming")[rid]["basis"]))
# J15 basis content changed -> candidate cannot promote; active retired by sweep
rid4 = rule_store.propose("deming", "judgment", "第四條規則", applies_to="第四情境", basis_titles=[t1], **P)
lines = ORIG.splitlines(); i = [k for k, l in enumerate(lines) if t1 in l][0]
lines[i + 1] = lines[i + 1] + "（被改過）"; DEM.write_text("\n".join(lines) + "\n", encoding="utf-8")
case("J15 依據內容被改，候選規則不能轉正", False, lambda: rule_store.promote("deming", rid4, _test_passphrase="正確口令"))
case("J16 依據內容被改，sweep 讓 active 規則退場", True, lambda: rid in rule_store.sweep() and rule_store.fold("deming")[rid]["status"] == "retired")
DEM.write_text(ORIG, encoding="utf-8")
# J17 tamper ledger text
p = C / "vaults/deming_rules.jsonl"; raw = p.read_text(encoding="utf-8")
p.write_text(raw.replace("第四條規則", "第四條規則（偷改）"), encoding="utf-8")
case("J17 手改帳本內容被抓（偷改的規則不被承認）", True, lambda: rid4 not in rule_store.fold("deming") or rule_store.fold("deming")[rid4]["status"] == "tampered_rejected")
p.write_text(raw, encoding="utf-8")
# regression: data rules unchanged
case("R01 數據規則仍要求 --source-url/--tier", False, lambda: rule_store.propose("kage", "forbid_phrase", "！", "low", "", "", "x", 0.3))
ds = TMP / "ds.jsonl"
rows = [{"id": str(i), "ts": f"2026-11-{i+1:02d}", "text": ("好文" if i % 2 else "壞文！"), "metric": (10 if i % 2 else 2)} for i in range(16)]
ds.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
rk = rule_store.propose("kage", "forbid_phrase", "！", "low", "https://example.com", "B", "測試", 0.3)
case("R02 數據規則照舊驗算", True, lambda: rule_store.evaluate_rule("kage", rk, ds))
case("R03 數據規則照舊轉正（低風險免簽）", True, lambda: rule_store.promote("kage", rk))
case("R04 數據規則轉正後 fold 仍 active", True, lambda: rule_store.fold("kage")[rk]["status"] == "active")
print(f"\n共 {len(res)} 案，正確 {sum(res)}，錯誤 {len(res)-sum(res)}")
sys.exit(0 if all(res) else 1)
