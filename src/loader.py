"""
loader.py - reads the CSV files and checks the input.
Every problem in the data raises a DataError with a clear message.
"""
import csv
from dataclasses import dataclass

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
DAY_START = 9 * 60          # 09:00 in minutes since midnight
DAY_END = 17 * 60           # 17:00
SLOT_MIN = 30               # one slot = 30 minutes
DEFAULT_WALK_MIN = 10       # used ONLY until the real walking_times.csv is filled in

class DataError(Exception):
    """Raised when an input file has a problem."""

@dataclass
class Event:
    event_id: str
    course: str
    course_type: str        # Lecture / Lab / Online
    teacher: str
    groups: list            # joint classes have more than one group
    duration: int           # in minutes
    room_type: str
    day: str                # where the CURRENT timetable puts it
    start: int              # minutes since midnight
    end: int
    room: str

def to_minutes(hhmm, where=""):
    try:
        h, m = hhmm.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        raise DataError(f"Bad time '{hhmm}' {where}")

def to_hhmm(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

def _read(path, required):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            missing = [c for c in required if c not in (reader.fieldnames or [])]
            if missing:
                raise DataError(f"{path}: missing column(s) {missing}")
            return list(reader)
    except FileNotFoundError:
        raise DataError(f"File not found: {path}")

def load_rooms(path):
    rows = _read(path, ["room", "building", "room_type"])
    return {r["room"]: r for r in rows}

def load_walking(path):
    """Returns {(buildingA, buildingB): minutes}. Falls back to a default if the file is empty."""
    rows = _read(path, ["from_building", "to_building", "walking_minutes"])
    walk, filled = {}, 0
    for r in rows:
        if r["walking_minutes"].strip():
            m = float(r["walking_minutes"])
            if m < 0:
                raise DataError(f"Negative walking time for {r['from_building']}-{r['to_building']}")
            walk[(r["from_building"], r["to_building"])] = m
            walk[(r["to_building"], r["from_building"])] = m
            filled += 1
    return walk, filled

def load_events(path, rooms):
    rows = _read(path, ["event_id", "course", "course_type", "teacher", "groups",
                        "duration_slots", "needs_room_type", "old_day", "old_start", "old_end", "old_room"])
    events, seen = [], set()
    for r in rows:
        where = f"(event {r['event_id']}, {r['course']})"
        if r["event_id"] in seen:
            raise DataError(f"Duplicate event id {r['event_id']}")
        seen.add(r["event_id"])
        # a NEW class (added with add_class.py) has no old day, time or room
        is_new = not any(r[c].strip() for c in ("old_day", "old_start", "old_end", "old_room"))
        if is_new:
            duration = int(r["duration_slots"]) * SLOT_MIN
            if not 0 < duration <= DAY_END - DAY_START:
                raise DataError(f"Impossible class length {where}")
            start, end = 0, duration
        else:
            if r["old_day"] not in DAYS:
                raise DataError(f"Unknown day '{r['old_day']}' {where}")
            start = to_minutes(r["old_start"], where)
            end = to_minutes(r["old_end"], where)
            if end <= start:
                raise DataError(f"End time is not after start time {where}")
            if start < DAY_START or end > DAY_END:
                raise DataError(f"Class is outside 09:00-17:00 {where}")
            duration = int(r["duration_slots"]) * SLOT_MIN
            if duration != end - start:
                raise DataError(f"Duration does not match start/end {where}")
            if r["old_room"] not in rooms:
                raise DataError(f"Unknown room '{r['old_room']}' {where}")
        if not r["teacher"].strip():
            raise DataError(f"Class has no teacher {where}")
        groups = [g for g in r["groups"].split(";") if g]
        if not groups:
            raise DataError(f"Class has no student group {where}")
        events.append(Event(r["event_id"], r["course"], r["course_type"], r["teacher"], groups,
                            duration, r["needs_room_type"], r["old_day"], start, end, r["old_room"]))
    return events
