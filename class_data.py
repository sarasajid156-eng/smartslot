"""
class_data.py - saves a new class. Used by add_class.py (window) and app.py (web).
"""
import csv
import shutil

from src.loader import DataError
from update import run_update

EVENTS = "data/events_to_schedule.csv"
KINDS = {"Lecture": "Classroom", "Big lecture": "Lecture Theatre", "Computer lab": "Computer Lab",
         "DLD lab": "DLD Lab", "Physics lab": "Physics Lab", "Online": "Online"}


def add_row(course, kind, teacher, groups, slots):
    """Adds the class to the CSV, then updates the timetable. Undoes it if it fails."""
    if not course or not teacher or not groups:
        raise DataError("Please fill in the course, the teacher and at least one group.")
    with open(EVENTS, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)
    number = max(int(r["event_id"].lstrip("E")) for r in rows) + 1
    new = dict.fromkeys(fields, "")
    new.update({"event_id": f"E{number:03d}", "course": course, "teacher": teacher,
                "course_type": "Lab" if "lab" in kind else "Online" if kind == "Online" else "Lecture",
                "groups": ";".join(groups), "n_groups": len(groups), "duration_slots": slots,
                "duration_hours": slots / 2, "needs_room_type": KINDS[kind]})
    shutil.copy(EVENTS, EVENTS + ".bak")
    try:
        with open(EVENTS, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows + [new])
        return run_update()
    except Exception:
        shutil.copy(EVENTS + ".bak", EVENTS)
        raise
