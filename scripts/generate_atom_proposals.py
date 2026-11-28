#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_atom_proposals.py
==========================
批次生成 109 個 atom 技能與 31 個 parent 技能提案檔
執行者：執行長 雪 (Yuki)
規範依據：《00-00 極星格式規範 v1.1》
"""

import os, sys, re, yaml
from pathlib import Path

root = Path(r'c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris')
sys.path.insert(0, str(root / 'scripts'))
import skill_scanner

skill_files, _, _, _ = skill_scanner.find_all_workspace_files(root)
active = [p for p in skill_files if p.name == 'SKILL.md']

# 109 mapping dictionary: name -> (group, parent, owner)
mapping = {
    # 算盤 (6)
    'atom-abacus-ice-friction-stripper': ('算盤', 'bionic-learning-abacus', '算盤'),
    'atom-abacus-macro-compound-learner': ('算盤', 'bionic-learning-abacus', '算盤'),
    'atom-abacus-munger-inversion-veto': ('算盤', 'bionic-learning-abacus', '算盤'),
    'atom-abacus-munger-vision-moat': ('算盤', 'bionic-learning-abacus', '算盤'),
    'atom-abacus-negative-float-cashflow': ('算盤', 'bionic-learning-abacus', '算盤'),
    'atom-abacus-survival-reservoir-opex': ('算盤', 'bionic-learning-abacus', '算盤'),
    # 艾達 (4)
    'atom-ada-agentic-paradigm-researcher': ('艾達', 'bionic-learning-ada', '艾達'),
    'atom-ada-efficient-inference-scout': ('艾達', 'bionic-learning-ada', '艾達'),
    'atom-ada-frontier-paper-evaluator': ('艾達', 'bionic-learning-ada', '艾達'),
    'atom-ada-research-dossier-evolver': ('艾達', 'bionic-learning-ada', '艾達'),
    # 戴明 (7)
    'atom-deming-andon-gatekeeper': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-joy-flow-allocator': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-poka-yoke-engineer': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-pokayoke-joy': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-quality-sopk-learner': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-redbead-funnel': ('戴明', 'bionic-learning-deming', '戴明'),
    'atom-deming-sopk-attribution': ('戴明', 'bionic-learning-deming', '戴明'),
    # 雪柔 (4)
    'atom-falcon-legal-vault-decadal-evolver': ('雪柔', 'bionic-learning-falcon', '雪柔'),
    'atom-falcon-precedent-caselaw-analyst': ('雪柔', 'bionic-learning-falcon', '雪柔'),
    'atom-falcon-regulatory-moat-architect': ('雪柔', 'bionic-learning-falcon', '雪柔'),
    'atom-falcon-statute-legislative-learner': ('雪柔', 'bionic-learning-falcon', '雪柔'),
    # 約瑟夫 (5)
    'atom-josef-data-diagram-artisan': ('約瑟夫', 'bionic-learning-josef', '約瑟夫'),
    'atom-josef-info-hierarchy-visualizer': ('約瑟夫', 'bionic-learning-josef', '約瑟夫'),
    'atom-josef-senior-accessibility-visuals': ('約瑟夫', 'bionic-learning-josef', '約瑟夫'),
    'atom-josef-typography-optical-engine': ('約瑟夫', 'bionic-learning-josef', '約瑟夫'),
    'atom-josef-visual-aesthetics-learner': ('約瑟夫', 'bionic-learning-josef', '約瑟夫'),
    # 影 (6)
    'atom-kage-clout-tea': ('影', 'bionic-learning-kage', '影'),
    'atom-kage-decadal-audit-evolver': ('影', 'bionic-learning-kage', '影'),
    'atom-kage-learning-clutch-judge': ('影', 'bionic-learning-kage', '影'),
    'atom-kage-synaptic-metabolic-learner': ('影', 'bionic-learning-kage', '影'),
    'atom-kage-vault-hypothesis-reflector': ('影', 'bionic-learning-kage', '影'),
    'atom-kage-walk-reflector': ('影', 'bionic-learning-kage', '影'),
    # 林納斯 (5)
    'atom-linus-compute-architecture': ('林納斯', 'bionic-learning-linus', '林納斯'),
    'atom-linus-db-cache-concurrency': ('林納斯', 'bionic-learning-linus', '林納斯'),
    'atom-linus-kernel-evolution-learner': ('林納斯', 'bionic-learning-linus', '林納斯'),
    'atom-linus-network-transport': ('林納斯', 'bionic-learning-linus', '林納斯'),
    'atom-linus-security-sandbox': ('林納斯', 'bionic-learning-linus', '林納斯'),
    # 尼奧 (4)
    'atom-neo-ergonomic-spin-tester': ('尼奧', 'bionic-learning-neo', '尼奧'),
    'atom-neo-frontend-tech-evaluator': ('尼奧', 'bionic-learning-neo', '尼奧'),
    'atom-neo-frontend-vault-evolver': ('尼奧', 'bionic-learning-neo', '尼奧'),
    'atom-neo-web-vitals-autophagy': ('尼奧', 'bionic-learning-neo', '尼奧'),
    # 渡鴉 (4)
    'atom-raven-causal-nexus-tracer': ('渡鴉', 'bionic-learning-raven', '渡鴉'),
    'atom-raven-deep-barrier-breaker': ('渡鴉', 'bionic-learning-raven', '渡鴉'),
    'atom-raven-investigative-mind-evolver': ('渡鴉', 'bionic-learning-raven', '渡鴉'),
    'atom-raven-shadow-finance-forensics': ('渡鴉', 'bionic-learning-raven', '渡鴉'),
    # 泰勒絲 (5)
    'atom-taylor-campaign-launchpad': ('泰勒絲', 'bionic-learning-taylor', '泰勒絲'),
    'atom-taylor-four-prism-copy': ('泰勒絲', 'bionic-learning-taylor', '泰勒絲'),
    'atom-taylor-funnel-telemetry': ('泰勒絲', 'bionic-learning-taylor', '泰勒絲'),
    'atom-taylor-ip-meow-marketer': ('泰勒絲', 'bionic-learning-taylor', '泰勒絲'),
    'atom-taylor-marketing-psychology-learner': ('泰勒絲', 'bionic-learning-taylor', '泰勒絲'),
    # 雪 (6)
    'atom-yuki-autonomous-executive-learner': ('雪', 'bionic-learning-yuki', '雪'),
    'atom-yuki-brand-redline-gate': ('雪', 'bionic-learning-yuki', '雪'),
    'atom-yuki-cabinet-orchestrator': ('雪', 'bionic-learning-yuki', '雪'),
    'atom-yuki-founder-shield': ('雪', 'bionic-learning-yuki', '雪'),
    'atom-yuki-hyperlocal-artisan': ('雪', 'bionic-learning-yuki', '雪'),
    'atom-yuki-strategic-arbitrator': ('雪', 'bionic-learning-yuki', '雪'),

    # 仿生學習全域底座母版 (7)
    'atom-learning-autonomous-navigator': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-circuit-breaker-guard': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-cognitive-vault-keeper': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-decadal-conflict-auditor': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-prm-step-verifier': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-spin-tone-discriminator': ('仿生學習', 'bionic-learning-system', '林納斯'),
    'atom-learning-synaptic-equation-engine': ('仿生學習', 'bionic-learning-system', '林納斯'),

    # 每日收工閉環 (2)
    'atom-closing-gamification-xp': ('每日收工', 'daily-closing-sop', '雪'),
    'atom-closing-git-security-gate': ('每日收工', 'daily-closing-sop', '林納斯'),

    # 認知編譯 (2)
    'atom-cognition-artifact-compiler': ('認知編譯', 'bionic-cognition-compiler', '林納斯'),
    'atom-cognition-vault-auditor': ('認知編譯', 'bionic-cognition-compiler', '戴明'),

    # 雲端 Colab 算力 (2)
    'atom-colab-session-guardian': ('雲端算力', 'google-colab-commander', '林納斯'),
    'atom-colab-task-dispatcher': ('雲端算力', 'google-colab-commander', '林納斯'),

    # 仿生自進化 (2)
    'atom-evolution-knowledge-pruner': ('仿生自進化', 'bionic-self-evolution', '林納斯'),
    'atom-evolution-meta-mutator': ('仿生自進化', 'bionic-self-evolution', '雪'),

    # 黑色調查 (2)
    'atom-forensic-judicial-audit': ('黑色調查', 'polaris-forensic-investigator', '渡鴉'),
    'atom-forensic-ubo-asymmetry': ('黑色調查', 'polaris-forensic-investigator', '渡鴉'),

    # 常民介面 (2)
    'atom-gentle-optical-tokens': ('常民介面', 'polaris-gentle-ui', '尼奧'),
    'atom-gentle-tremor-guard': ('常民介面', 'polaris-gentle-ui', '尼奧'),

    # 入閣拓荒 (2)
    'atom-onboarding-office-scaffolder': ('入閣拓荒', 'polaris-cabinet-onboarding', '雪'),
    'atom-onboarding-roster-sync': ('入閣拓荒', 'polaris-cabinet-onboarding', '雪'),

    # 心智逆向 (2)
    'atom-persona-concentric-compiler': ('心智逆向', 'persona-reverse-engineer', '雪'),
    'atom-persona-utterance-miner': ('心智逆向', 'persona-reverse-engineer', '雪'),

    # 前沿雷達 (2)
    'atom-radar-edge-quantizer': ('前沿雷達', 'polaris-frontier-radar', '艾達'),
    'atom-radar-first-principles': ('前沿雷達', 'polaris-frontier-radar', '艾達'),

    # 逆向工程 (2)
    'atom-reverse-protocol-auditor': ('逆向工程', 'rea-reverse-engineer', '林納斯'),
    'atom-reverse-sandbox-triage': ('逆向工程', 'rea-reverse-engineer', '林納斯'),

    # 長效心智 (2)
    'atom-shadow-circadian-guardian': ('長效心智', 'shadow-soul-memory', '影'),
    'atom-shadow-episodic-vault': ('長效心智', 'shadow-soul-memory', '影'),

    # 心智瘦身 (2)
    'atom-slimming-4d-dispatcher': ('心智瘦身', 'polaris-slimming', '林納斯'),
    'atom-slimming-working-card': ('心智瘦身', 'polaris-slimming', '雪'),

    # 前端品味 (2)
    'atom-taste-antislop-gatekeeper': ('前端品味', 'design-taste-frontend', '約瑟夫'),
    'atom-taste-hyperlocal-design-system': ('前端品味', 'design-taste-frontend', '約瑟夫'),

    # 時事熱點 (3)
    'atom-trend-radar-converter': ('時事熱點', 'hot-trend-scout', '影'),
    'atom-trend-scout': ('時事熱點', 'hot-trend-scout', '艾達'),
    'atom-trend-visual-parody': ('時事熱點', 'hot-trend-scout', '約瑟夫'),

    # 單圖全域行銷 (3)
    'atom-boss-direct-copy': ('單圖行銷', 'one-shot-photo-marketer', '影'),
    'atom-event-intel-copy': ('單圖行銷', 'one-shot-photo-marketer', '泰勒絲'), # 品碩裁決
    'atom-photo-classifier': ('單圖行銷', 'one-shot-photo-marketer', '艾達'),

    # 社群審計 (3)
    'atom-growth-quality-gate': ('社群審計', 'threads-growth-auditor', '戴明'),
    'atom-threads-preflight-gate': ('社群審計', 'threads-growth-auditor', '戴明'),
    'atom-threads-telemetry-compass': ('社群審計', 'threads-growth-auditor', '林納斯'),

    # 友店巡邏 (3)
    'atom-threads-neighbor-crm': ('友店巡邏', 'threads-rss-sentinel', '影'),
    'atom-threads-rss-watcher': ('友店巡邏', 'threads-rss-sentinel', '影'),
    'atom-threads-trio-crafter': ('友店巡邏', 'threads-rss-sentinel', '泰勒絲'),

    # Threads 官方發布 (7)
    'atom-meow-voice': ('社群發布', 'threads-publisher', '影'), # 品碩裁決
    'atom-threads-bi-protagonist': ('社群發布', 'threads-publisher', '影'),
    'atom-threads-engine': ('社群發布', 'threads-publisher', '林納斯'),
    'atom-threads-frontdoor': ('社群發布', 'threads-publisher', '影'),
    'atom-threads-post-dispatcher': ('社群發布', 'threads-publisher', '林納斯'),
    'atom-threads-reply-bridge': ('社群發布', 'threads-publisher', '影'),
    'atom-threads-tree-watcher': ('社群發布', 'threads-publisher', '林納斯'),

    # Threads 自主漫遊 (1)
    'atom-threads-tea-funnel': ('自主漫遊', 'threads-autonomous-walker', '影'),
}

print(f"Total mapped atoms: {len(mapping)}")
assert len(mapping) == 109, f"Expected 109 atoms, got {len(mapping)}"

def extract_clean_purpose(desc):
    desc = desc.strip()
    desc = re.sub(r'^[^\w\u4e00-\u9fa5]+', '', desc)
    desc = re.sub(r'落實創辦人[^！!]+[！!]\s*', '', desc)
    desc = re.sub(r'只由.*$', '', desc).strip()
    sentences = [s.strip() for s in re.split(r'[。；;]', desc) if s.strip()]
    for s in sentences:
        if any(s.startswith(k) for k in ['由執行長', '由 CTO', '由首席', '由生活管家', '由科技偵察官', '由技術長']):
            continue
        if any(k in s for k in ['專門', '專精', '負責', '落實', '封裝', '管理', '審查', '生成', '執行', '穿透', '精算', '守護', '接收', '嚴格', '依據', '將']):
            return s.strip('，, ')
    return sentences[0].strip('，, ') if sentences else desc

# 1. Generate 109 atom proposals
atom_proposals_dir = root / '_proposed' / 'atoms'
atom_proposals_dir.mkdir(parents=True, exist_ok=True)

atom_purposes = {} # atom_name -> clean_purpose

for p in active:
    sc = skill_scanner.scan_skill_file(p, root)
    name = sc['name']
    if name not in mapping:
        continue
    
    group, parent, owner = mapping[name]
    raw = p.read_text(encoding='utf-8')
    
    # Slice exact original body after the second '---'
    second_dash_idx = raw.find('---', 3)
    if second_dash_idx == -1:
        print(f"Error finding second --- in {p}")
        continue
    orig_body_exact = raw[second_dash_idx + 3:]
    
    # Parse existing frontmatter using skill_scanner's robust parser
    fm, _ = skill_scanner.parse_frontmatter(raw)
    
    # Old description
    old_desc = fm.get('description', '').strip()
    # Clean old description (remove any trailing '只由...')
    clean_desc = re.sub(r'只由.*$', '', old_desc).strip()
    if not clean_desc.endswith('。') and not clean_desc.endswith('！'):
        clean_desc += '。'
    new_desc = f"{clean_desc}只由 {parent} 呼叫，不單獨使用。"
    
    atom_purposes[name] = extract_clean_purpose(old_desc)
    
    # Version: keep existing or default "1.0"
    ver = "1.0"
    if isinstance(fm.get('metadata'), dict) and fm['metadata'].get('version'):
        ver = str(fm['metadata']['version'])
    elif fm.get('version'):
        ver = str(fm['version'])
        
    # Build new frontmatter (ends with \n---)
    new_fm_lines = [
        "---",
        f"name: {name}",
        f"description: >-",
        f"  {new_desc}",
        "metadata:",
        f"  group: {group}",
        f"  parent: {parent}",
        f"  owner: {owner}",
        f"  status: draft",
        f"  version: \"{ver}\"",
        "---"
    ]
    new_frontmatter = "\n".join(new_fm_lines)
    full_content = new_frontmatter + orig_body_exact
    
    target_dir = atom_proposals_dir / name
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / 'SKILL.md'
    target_file.write_text(full_content, encoding='utf-8')

print(f"Successfully generated 109 atom proposals in {atom_proposals_dir}")

# 2. Group atoms by parent
parent_to_atoms = {}
for atom_name, (grp, parent, owner) in mapping.items():
    parent_to_atoms.setdefault(parent, []).append(atom_name)

print(f"Total parents with atoms: {len(parent_to_atoms)}")
assert len(parent_to_atoms) == 31, f"Expected 31 parents, got {len(parent_to_atoms)}"

# 3. Generate 31 parent proposals
parent_proposals_dir = root / '_proposed' / 'atom_parents'
parent_proposals_dir.mkdir(parents=True, exist_ok=True)

# Map parent name to physical SKILL.md
parent_files = {}
for p in active:
    sc = skill_scanner.scan_skill_file(p, root)
    n = sc['name']
    if n in parent_to_atoms:
        parent_files[n] = p

print(f"Found {len(parent_files)} parent physical files")
assert len(parent_files) == 31, f"Expected 31 physical parent files, found {len(parent_files)}"

for parent_name, atom_list in parent_to_atoms.items():
    orig_path = parent_files[parent_name]
    orig_content = orig_path.read_text(encoding='utf-8')
    
    # Sort atom list alphabetically
    atom_list.sort()
    
    # Build the appendix section
    appendix_lines = [
        "",
        "## 呼叫的原子技能",
        ""
    ]
    for atom_name in atom_list:
        purpose = atom_purposes.get(atom_name, "")
        appendix_lines.append(f"- {atom_name}：{purpose}")
    appendix_lines.append("") # trailing newline
    
    appendix = "\n".join(appendix_lines)
    
    # Check trailing newline on original content
    if not orig_content.endswith("\n"):
        full_parent_content = orig_content + "\n" + appendix
    else:
        full_parent_content = orig_content + appendix
        
    target_dir = parent_proposals_dir / parent_name
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / 'SKILL.md'
    target_file.write_text(full_parent_content, encoding='utf-8')

print(f"Successfully generated 31 parent proposals in {parent_proposals_dir}")
