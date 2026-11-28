# -*- coding: utf-8 -*-
"""
細緻審查每一條 pending 條目，精準標記 A、B、C
"""
import json
from pathlib import Path

audit_report = json.loads(Path("scripts/bionic_audit_report.json").read_text(encoding="utf-8"))
pending_by_min = audit_report["pending"]

out_lines = []

for min_name, items in pending_by_min.items():
    out_lines.append(f"==================================================")
    out_lines.append(f"MINISTER: {min_name} (Total: {len(items)})")
    out_lines.append(f"==================================================")
    for it in items:
        out_lines.append(f"[{it['line_num']:03d}] [{it['chapter']}]")
        out_lines.append(f"TEXT: {it['text']}")
        out_lines.append("")

Path("scripts/pending_human_readable.txt").write_text("\n".join(out_lines), encoding="utf-8")
print("Done writing scripts/pending_human_readable.txt")
