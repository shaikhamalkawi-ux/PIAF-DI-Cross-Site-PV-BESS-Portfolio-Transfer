#!/usr/bin/env python3
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
steps=[
    root/'run_v27_candidate_budget.py',
    root/'verify_v27_oracles.py',
    root/'v28_resolution_robustness/analysis/run_v28_resolution_robustness.py',
    root/'v28_resolution_robustness/analysis/verify_v28_3x3_oracles.py',
    root/'v28_resolution_robustness/analysis/plot_v28_resolution_robustness.py',
]
for f in steps:
    print('RUN',f.relative_to(root),flush=True)
    subprocess.run([sys.executable,str(f)],check=True,cwd=root)
print('V28_CLEAN_REPRODUCTION: PASS')
