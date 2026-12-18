"""Paths. Everything is relative to this file; no machine-specific paths."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DERIVED = ROOT / "data" / "derived"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
