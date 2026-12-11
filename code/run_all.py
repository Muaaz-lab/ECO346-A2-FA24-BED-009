"""
Run the whole assignment from a clean checkout.

    python code/run_all.py

Each script reads the course data straight from the repository URLs, writes
its tables to output/ and its figure to figures/.
"""

from __future__ import annotations

import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = [
    ("Question 1", "q1_ranking.py"),
    ("Question 2", "q2_correlations.py"),
    ("Question 3", "q3_focus_country.py"),
    ("Question 4", "q4_trajectories.py"),
]

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

for label, script in SCRIPTS:
    print("\n" + "=" * 72)
    print(f"{label}  ->  code/{script}")
    print("=" * 72)
    t0 = time.time()
    runpy.run_path(str(HERE / script), run_name="__main__")
    print(f"[done in {time.time() - t0:.1f}s]")

print("\nAll figures are in figures/, all tables and reported numbers in output/.")
