"""
main.py - SmartSlot step 1: load the data, check it, and audit the university's old timetable.
Run with:  python main.py
"""
from src.loader import load_rooms, load_walking, load_events, DataError
from src.scoring import evaluate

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

    m = evaluate(events, rooms, walk)
    print("\nAudit of the university's old timetable")
    print(f"  clashes (teacher / room / group)      : {m['clashes_teacher']} / {m['clashes_room']} / {m['clashes_group']}")
    print(f"  gaps between classes (students)       : {m['group_gaps']}")
    print(f"  total waiting time                    : {m['total_gap_minutes']} min")
    print(f"  gaps of 2 hours or more               : {m['long_gaps_2h_plus']}")
    print(f"  impossible walks - students           : {m['impossible_walks_students']}")
    print(f"  impossible walks - teachers           : {m['impossible_walks_teachers']}")
    print(f"  SCORE (lower is better)               : {m['score']}")

if __name__ == "__main__":
    main()
