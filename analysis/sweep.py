"""Threshold sensitivity sweep for the AGING policy.

Runs the unchanged CloudSim-Lab2.jar once per threshold (its documented second CLI
argument) and collects the AGING rows of each summary.csv into one CSV. The reference
run (2.0 s) must reproduce results/summary.csv byte for byte.

    python analysis/sweep.py [--java PATH] [--out results/threshold-sweep.csv]
"""
import argparse, csv, filecmp, os, shutil, subprocess, sys, tempfile
from pathlib import Path

THRESHOLDS = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 8.0, 10.0]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help="project directory")
    p.add_argument("--java", help="java executable (default: bundled runtime, then PATH)")
    p.add_argument("--out", help="output CSV (default: results/threshold-sweep.csv)")
    a = p.parse_args()
    root = Path(a.root)
    bundled = root / "runtime" / "bin" / ("java.exe" if os.name == "nt" else "java")
    a.java = a.java or (str(bundled) if bundled.exists() else "java")
    a.out = a.out or str(root / "results" / "threshold-sweep.csv")
    jar = root / "CloudSim-Lab2.jar"
    rows, header = [], None
    with tempfile.TemporaryDirectory() as tmp:
        for th in THRESHOLDS:
            out = Path(tmp) / f"th-{th}"
            subprocess.run([a.java, "-jar", str(jar), str(out), str(th)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if th == 2.0:
                for f in ("summary.csv", "tasks.csv"):
                    if not filecmp.cmp(out / f, root / "results" / f, shallow=False):
                        sys.exit(f"reference run differs from results/{f}")
            with open(out / "summary.csv", newline="") as f:
                r = csv.reader(f)
                header = next(r)
                rows += [row for row in r if row[1] == "AGING"]
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{len(rows)} rows -> {a.out}")

if __name__ == "__main__":
    main()
