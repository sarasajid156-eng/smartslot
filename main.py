"""
main.py - load the data, check it, then compare the old timetable with the baseline.
Run with:  python main.py        (all groups)
           python main.py F25    (one batch only)
"""
import sys
from src.baseline import build_baseline
from src.loader import load_rooms, load_walking, load_events, DataError
from src.scoring import evaluate

def report(title, m):
    print(f"\n{title}")
    print(f"  clashes (teacher / room / group)      : {m['clashes_teacher']} / {m['clashes_room']} / {m['clashes_group']}")
    print(f"  gaps between classes (students)       : {m['group_gaps']}")
    print(f"  total waiting time                    : {m['total_gap_minutes']} min")
    print(f"  gaps of 2 hours or more               : {m['long_gaps_2h_plus']}")
    print(f"  impossible walks - students           : {m['impossible_walks_students']}")
    print(f"  impossible walks - teachers           : {m['impossible_walks_teachers']}")
    print(f"  SCORE (lower is better)               : {round(m['score'], 1)}")

def main():
    try:
        rooms = load_rooms("data/rooms.csv")
        walk, filled = load_walking("data/walking_times.csv")
        events = load_events("data/events_to_schedule.csv", rooms)
    except DataError as err:
        print("DATA PROBLEM:", err)
        return

    print("SmartSlot - input check passed")
    print(f"  classes: {len(events)}   rooms: {len(rooms)}   "
          f"teachers: {len({e.teacher for e in events})}   groups: {len({g for e in events for g in e.groups})}")
    if filled == 0:
        print("  NOTE: walking_times.csv is empty, using a default of 10 min between buildings")

    if len(sys.argv) > 1:                    # e.g. python main.py F25
        batch = sys.argv[1]
        events = [e for e in events if any(f"-{batch}" in g for g in e.groups)]
        if not events:
            print(f"No classes found for batch {batch}")
            return
        print(f"\nOnly batch {batch}: {len(events)} classes")

    report("Old university timetable", evaluate([e for e in events if e.day], rooms, walk))

    placed, unplaced = build_baseline(events, rooms)
    report("Baseline (first free slot)", evaluate(placed, rooms, walk))
    print(f"  classes placed                        : {len(placed)} of {len(events)}")
    for e in unplaced:
        print(f"  NOT PLACED: {e.event_id} {e.course}")

if __name__ == "__main__":
    main()
