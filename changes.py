"""
changes.py - extra classes, cancellations and seminars for ONE date.
The weekly timetable is never changed; these are saved in output/changes.json.
"""
import json
import os
import uuid
from datetime import timedelta

from src.loader import DAYS, to_hhmm, to_minutes

PATH = "output/changes.json"
TYPES = {"Lecture": "Classroom", "Big lecture": "Lecture Theatre", "Seminar": None,
         "Online class": "Online", "Online lab": "Online"}  # None = any real room


def load():
    if not os.path.exists(PATH):
        return []
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(items):
    os.makedirs("output", exist_ok=True)
    with open(PATH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(items, f, indent=1)
    os.replace(PATH + ".tmp", PATH)


def new(action, date, row, note=""):
    keep = ("course", "teacher", "room", "start", "end", "groups", "kind")
    return {**{k: row.get(k, "") for k in keep}, "id": uuid.uuid4().hex[:8],
            "action": action, "date": date.isoformat(), "note": note}


def key(row):
    return row["course"], row["start"], row["room"]


def day_rows(weekly, items, date):
    """All classes on one date. Cancelled ones stay in the list, marked."""
    today = [c for c in items if c["date"] == date.isoformat()]
    cancelled = {key(c): c["note"] for c in today if c["action"] == "cancel"}
    day = date.strftime("%a")
    rows = [dict(r, cancelled=cancelled.get(key(r))) for r in weekly if r["day"] == day]
    rows += [dict(c, day=day, extra=True, cancelled=cancelled.get(key(c)))
             for c in today if c["action"] == "extra"]
    return rows


def overlapping(rows, start, end):
    return [r for r in rows if r["cancelled"] is None
            and to_minutes(r["start"]) < end and start < to_minutes(r["end"])]


def free_room(rows, start, end, rooms, room_type):
    if room_type == "Online":
        return ["Online"]
    used = {r["room"] for r in overlapping(rows, start, end)}
    order = sorted(rooms.items(), key=lambda x: x[1]["room_type"] != "Lecture Theatre")  # big rooms first
    return [name for name, info in order if name not in used and info["room_type"] != "Online"
            and (room_type is None or info["room_type"] == room_type)]


def free_slots(weekly, items, date, length, teacher, group, rooms, room_type):
    """Times on this date when the group, the teacher and a room are all free."""
    if date.strftime("%a") not in DAYS:
        return []
    rows, slots = day_rows(weekly, items, date), []
    for start in range(9 * 60, 17 * 60 - length + 1, 30):
        end = start + length
        if any(group in r["groups"].split(";") or r["teacher"] == teacher
               for r in overlapping(rows, start, end)):
            continue
        free = free_room(rows, start, end, rooms, room_type)
        if free:
            slots.append((to_hhmm(start), to_hhmm(end), free[0]))
    return slots


def other_dates(weekly, items, date, *args):
    """Up to 3 later dates (within 2 weeks) that have a free time."""
    found = []
    for n in range(1, 15):
        other = date + timedelta(days=n)
        slots = free_slots(weekly, items, other, *args)
        if slots:
            found.append((other, slots[0]))
        if len(found) == 3:
            break
    return found
