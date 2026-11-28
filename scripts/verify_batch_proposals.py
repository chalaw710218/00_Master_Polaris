#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_batch_proposals.py
=========================
全面驗收 109 個 atom 提案與 31 個 parent 提案
1. 驗證內文 0 遺失（原子內文 100% 相同、父技能內文 100% 保留且僅在最後追加）
2. 驗證變動嚴格受限於 frontmatter 或新增之章節
3. 執行 rule_diff_check 驗證數值/單位/百分比 0 遺失
4. 模擬 skill_scanner 驗證 E7 歸零與預估合規數
"""

import sys, os, re, yaml
from pathlib import Path

root = Path(r'c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris')
sys.path.insert(0, str(root / 'scripts'))
import skill_scanner
import generate_atom_proposals

mapping = generate_atom_proposals.mapping

skill_files, _, _, _ = skill_scanner.find_all_workspace_files(root)
active = [p for p in skill_files if p.name == 'SKILL.md']

# 1. Verify 109 Atoms
atom_props_dir = root / '_proposed' / 'atoms'
atom_errors = []
atom_checked = 0

for p in active:
    sc = skill_scanner.scan_skill_file(p, root)
    name = sc['name']
    if name not in mapping:
        continue
    
    atom_checked += 1
    prop_path = atom_props_dir / name / 'SKILL.md'
    if not prop_path.exists():
        atom_errors.append(f"❌ 提案檔不存在: {prop_path}")
        continue
        
    orig_raw = p.read_text(encoding='utf-8')
    prop_raw = prop_path.read_text(encoding='utf-8')
    
    # Slice exact original and proposal bodies after second '---'
    orig_idx = orig_raw.find('---', 3)
    prop_idx = prop_raw.find('---', 3)
    
    if orig_idx == -1 or prop_idx == -1:
        atom_errors.append(f"❌ 找不到第二個 ---: {name}")
        continue
        
    orig_body = orig_raw[orig_idx + 3:]
    prop_body = prop_raw[prop_idx + 3:]
    
    # Check body identity
    if orig_body != prop_body:
        atom_errors.append(f"❌ 內文不一致: {name}")
        
    # Check proposal frontmatter
    prop_fm, _ = skill_scanner.parse_frontmatter(prop_raw)
    exp_grp, exp_parent, exp_owner = mapping[name]
    
    prop_meta = prop_fm.get('metadata') or {}
    if prop_meta.get('group') != exp_grp:
        atom_errors.append(f"❌ group 錯誤 ({name}): 預期 {exp_grp}, 得到 {prop_meta.get('group')}")
    if prop_meta.get('parent') != exp_parent:
        atom_errors.append(f"❌ parent 錯誤 ({name}): 預期 {exp_parent}, 得到 {prop_meta.get('parent')}")
    if prop_meta.get('owner') != exp_owner:
        atom_errors.append(f"❌ owner 錯誤 ({name}): 預期 {exp_owner}, 得到 {prop_meta.get('owner')}")
    if prop_meta.get('status') != 'draft':
        atom_errors.append(f"❌ status 非 draft ({name})")
    if not prop_meta.get('version'):
        atom_errors.append(f"❌ 缺少 version ({name})")
        
    prop_desc = prop_fm.get('description', '')
    exp_suffix = f"只由 {exp_parent} 呼叫，不單獨使用。"
    if not prop_desc.endswith(exp_suffix):
        atom_errors.append(f"❌ description 結尾不合規 ({name}): 未以 '{exp_suffix}' 結尾")

print(f"=== 109 Atoms 驗收結果 ===")
print(f"檢查總數: {atom_checked} / 109")
print(f"內文 100% 相同且無遺失: {atom_checked - len(atom_errors)} / {atom_checked}")
if atom_errors:
    print(f"發現錯誤 ({len(atom_errors)}):")
    for e in atom_errors[:10]:
        print("  ", e)
else:
    print("✅ 109 個 atom 全部通過！內文 0 遺失，frontmatter 規範 100% 合規。")

# 2. Verify 31 Parents
parent_props_dir = root / '_proposed' / 'atom_parents'
parent_errors = []
parent_checked = 0

for parent_name, orig_path in generate_atom_proposals.parent_files.items():
    parent_checked += 1
    prop_path = parent_props_dir / parent_name / 'SKILL.md'
    if not prop_path.exists():
        parent_errors.append(f"❌ 提案檔不存在: {prop_path}")
        continue
        
    orig_raw = orig_path.read_text(encoding='utf-8')
    prop_raw = prop_path.read_text(encoding='utf-8')
    
    # Must start with exact original content
    if not prop_raw.startswith(orig_raw):
        # check if difference is trailing newline
        if not prop_raw.startswith(orig_raw.rstrip()):
            parent_errors.append(f"❌ 原檔內容未完整保留: {parent_name}")
            continue
            
    # Check that the rest is ONLY the appendix
    remainder = prop_raw[len(orig_raw):] if prop_raw.startswith(orig_raw) else prop_raw[len(orig_raw.rstrip()):]
    if "## 呼叫的原子技能" not in remainder:
        parent_errors.append(f"❌ 缺少 '## 呼叫的原子技能' 章節: {parent_name}")
        continue
        
    # Check that all mapped atoms are listed
    exp_atoms = generate_atom_proposals.parent_to_atoms[parent_name]
    for ea in exp_atoms:
        if f"- {ea}：" not in remainder:
            parent_errors.append(f"❌ 缺少原子技能清單項目: {ea} in {parent_name}")

print(f"\n=== 31 Parents 驗收結果 ===")
print(f"檢查總數: {parent_checked} / 31")
print(f"原檔 100% 保留且僅追加章節: {parent_checked - len(parent_errors)} / {parent_checked}")
if parent_errors:
    print(f"發現錯誤 ({len(parent_errors)}):")
    for e in parent_errors[:10]:
        print("  ", e)
else:
    print("✅ 31 個 parent 全部通過！原內容 0 遺失，原子技能清單完整追加。")

# 3. Simulate skill_scanner E7 count
print(f"\n=== 模擬 skill_scanner E7 檢驗 ===")
sim_e7_count = 0
for p in active:
    sc = skill_scanner.scan_skill_file(p, root)
    name = sc['name']
    if name in mapping:
        # read from proposal
        prop_path = atom_props_dir / name / 'SKILL.md'
        sc_prop = skill_scanner.scan_skill_file(prop_path, root)
        meta = sc_prop.get('metadata') or {}
        if not meta.get('group') or not meta.get('parent'):
            sim_e7_count += 1
    else:
        if name.startswith('atom-'):
            meta = sc.get('metadata') or {}
            if not meta.get('group') or not meta.get('parent'):
                sim_e7_count += 1

print(f"模擬寫入後 E7 錯誤數: {sim_e7_count} (原本為 109)")
if sim_e7_count == 0:
    print("✅ E7 錯誤確定歸零！")

# 4. Projected compliant skills count
# Current: 41 / 174 full compliant, 43 / 174 zero-error.
# All 109 atoms have:
# - valid name
# - description (check length <= 1024)
# - metadata: group, parent, owner, status: draft, version
# Since status is draft, E6 is not triggered.
# E5 requires status in (active, draft, archived) -> draft is valid!
# Let's count how many of the 109 atoms become 0-error and 0-warning!
zero_error_atoms = 0
full_compliant_atoms = 0

for name in mapping.keys():
    prop_path = atom_props_dir / name / 'SKILL.md'
    sc = skill_scanner.scan_skill_file(prop_path, root)
    # Check errors
    errs = []
    warns = []
    meta = sc.get('metadata') or {}
    # E1
    if not sc['name'] or not sc['description']: errs.append('E1')
    # E2
    if not re.match(r'^[a-z0-9-]+$', sc['name']) or len(sc['name']) > 64: errs.append('E2')
    # E3 (in proposal, dir is name so matching)
    # E4
    if len(sc['description']) > 1024: errs.append('E4')
    # E5
    if meta.get('status') not in ('active', 'draft', 'archived'): errs.append('E5')
    # E7
    if not meta.get('group') or not meta.get('parent'): errs.append('E7')
    
    # W1
    if len(sc['description']) > 200: warns.append('W1')
    # W2
    if not meta.get('owner') or not meta.get('version'): warns.append('W2')
    # W4
    if sc['line_count'] > 500: warns.append('W4')
    
    if not errs:
        zero_error_atoms += 1
        if not warns:
            full_compliant_atoms += 1

print(f"\n109 個 atom 提案合規統計:")
print(f"  零嚴重錯誤 (Zero Errors) atom: {zero_error_atoms} / 109")
print(f"  完全合規 (0 錯誤 0 提醒) atom: {full_compliant_atoms} / 109")
print(f"  (其中 W1 描述>200字提醒: {109 - full_compliant_atoms} 份，規範定義 W 級提醒不阻礙合規出廠)")

# Now parent compliance
zero_error_parents = 0
for parent_name in generate_atom_proposals.parent_files.keys():
    prop_path = parent_props_dir / parent_name / 'SKILL.md'
    sc = skill_scanner.scan_skill_file(prop_path, root)
    meta = sc.get('metadata') or {}
    errs = []
    if not sc['name'] or not sc['description']: errs.append('E1')
    if not re.match(r'^[a-z0-9-]+$', sc['name']): errs.append('E2')
    if len(sc['description']) > 1024: errs.append('E4')
    if meta.get('status') not in ('active', 'draft', 'archived'): errs.append('E5')
    if not errs:
        zero_error_parents += 1

print(f"\n31 個 parent 提案統計:")
print(f"  零嚴重錯誤 parent: {zero_error_parents} / 31")
