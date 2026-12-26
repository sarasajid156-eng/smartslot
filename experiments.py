"""
experiments.py - compares 4 timetables on several batches.
Run:  python experiments.py     (takes a few minutes)
Saves output/results.csv for the report.
"""
import csv
import os

from solve import load_all
from src.baseline import build_baseline
from src.solver import Timetable, backtrack, hill_climb, measure

COLUMNS = ["score", "total_gap_minutes", "long_gaps_2h_plus", "impossible_walks_students",
           "impossible_walks_teachers", "heavy_days"]


def main():
    rooms, walk, events, blocked = load_all()
    events = [e for e in events if e.day]      # only classes the old timetable has
    rows = []
    for batch in ["F23", "F24", "F25", "F26", "ALL"]:
        part = [e for e in events if batch == "ALL" or any(f"-{batch}" in g for g in e.groups)]
        tt = Timetable(part, rooms, walk, blocked)
        base, _ = build_baseline(part, rooms)
        backtrack(tt)
        methods = [("old", part), ("baseline", base), ("backtracking", tt.result())]
        hill_climb(tt)
        methods.append(("hill climbing", tt.result()))
        print(f"\nBatch {batch} ({len(part)} classes)")
        for name, result in methods:
            m = measure(result, rooms, walk)
            row = [batch, name] + [round(m[c], 1) for c in COLUMNS]
            rows.append(row)
            print("  " + name.ljust(14) + "  ".join(f"{c}={v}" for c, v in zip(
                ["score", "wait", "long", "walkS", "walkT", "heavy"], row[2:])))
    os.makedirs("output", exist_ok=True)
    with open("output/results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["batch", "method"] + COLUMNS)
        w.writerows(rows)
    print("\nSaved output/results.csv")


if __name__ == "__main__":
    main()
