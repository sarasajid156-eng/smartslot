"""
solve.py - make a new timetable and save it in output/timetable.csv
Run:  python solve.py        (all groups)
      python solve.py F25    (one batch, saved as output/timetable_F25.csv)
"""
import sys

from src.loader import load_rooms, load_walking, load_events, DataError
from src.solver import (Timetable, backtrack, hill_climb, measure,
                        load_unavailable, save_timetable)


def load_all():
    rooms = load_rooms("data/rooms.csv")
    walk, _ = load_walking("data/walking_times.csv")
    events = load_events("data/events_to_schedule.csv", rooms)
    blocked = load_unavailable("data/unavailable.csv")
    return rooms, walk, events, blocked


def main():
    try:
        rooms, walk, events, blocked = load_all()
        path = "output/timetable.csv"
        if len(sys.argv) > 1:
            batch = sys.argv[1]
            events = [e for e in events if any(f"-{batch}" in g for g in e.groups)]
            path = f"output/timetable_{batch}.csv"
            if not events:
                print("No classes found for batch", batch)
                return
        tt = Timetable(events, rooms, walk, blocked)
        print(f"Backtracking on {len(events)} classes...")
        print(f"  done, went back {backtrack(tt)} times")
        print("Hill climbing (takes a minute or two)...")
        hill_climb(tt)
        result = tt.result()
        for name, value in measure(result, rooms, walk).items():
            print(f"  {name:28}: {round(value, 1)}")
        save_timetable(result, path)
        print("Saved", path)
    except DataError as err:
        print("PROBLEM:", err)


if __name__ == "__main__":
    main()
