"""
update.py - after you edit data/events_to_schedule.csv, run:  python update.py
It keeps the old timetable and moves only what it has to.
"""
from solve import load_all
from src.loader import DataError, to_hhmm
from src.solver import Timetable, save_timetable
from src.update import read_timetable, update_timetable

PATH = "output/timetable.csv"


def run_update():
    rooms, walk, events, blocked = load_all()
    tt = Timetable(events, rooms, walk, blocked)
    kept, new, moved = update_timetable(tt, read_timetable(PATH))
    save_timetable(tt.result(), PATH)
    lines = [f"Kept {kept} classes where they were. New: {len(new)}. Moved: {len(moved)}."]
    for label, numbers in (("NEW", new), ("MOVED", moved)):
        for i in numbers:
            day, start, room = tt.place[i]
            lines.append(f"  {label}: {tt.events[i].course} -> {day} {to_hhmm(start)} {room}")
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        print(run_update())
    except DataError as err:
        print("PROBLEM:", err)
