"""Reproduce every number and figure in the report from data/derived (no raw data, no API keys needed).
Usage:  python reproduce.py        (writes figures to outputs/)"""
import subprocess, sys, pathlib
root = pathlib.Path(__file__).resolve().parent
for s in ("tables.py", "calibration.py", "robustness.py", "figures_results.py", "figures_settlement.py"):
    print(f"\n######## {s}", flush=True)
    subprocess.run([sys.executable, str(root/"analysis"/s)], check=True, cwd=root)
print("\nDone. Figures are in outputs/.")
