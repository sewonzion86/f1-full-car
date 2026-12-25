"""Compare a finished run with the values of the report:  python scripts/compare.py work/car_forces.json"""
import csv
import json
import sys
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "results" / "forces.csv"
LIMIT = 5.0                                           # percent of the total force


def main(name):
    new = json.load(open(name))
    rows = {r["part"]: r for r in csv.DictReader(open(TABLE))}
    bad = 0
    print(f"{'part':20s}{'force':12s}{'report':>8s}{'this run':>10s}")
    for part, r in rows.items():
        run = new if part == "whole car" else new["parts"][part]
        for key in ("downforce_N", "drag_N"):
            old = float(r[key])
            bad += abs(run[key] - old) > LIMIT / 100 * abs(float(rows["whole car"][key]))
            print(f"{part:20s}{key[:-2]:12s}{old:8.0f}{run[key]:10.0f}")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
