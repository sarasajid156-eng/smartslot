"""
baseline.py - the simplest timetable maker ("first free slot").
It takes the classes one by one and puts each in the first day, time and room
that breaks no hard rule. It does NOT care about gaps or walking.
"""
from dataclasses import replace
from .loader import DAYS, DAY_START, DAY_END, SLOT_MIN


def _keys(event, day, start, room):
    """Everything that is 'busy' if this class sits here: one key per half hour."""
    people = [("teacher", event.teacher)] + [("group", g) for g in event.groups]
    if event.room_type != "Online":          # online classes do not block a room
        people.append(("room", room))
    return [(who, day, t) for who in people
            for t in range(start, start + event.duration, SLOT_MIN)]


def _first_free_place(event, rooms, busy):
    # only rooms of the right type, so labs go to lab rooms
    good_rooms = [name for name, r in rooms.items() if r["room_type"] == event.room_type]
    for day in DAYS:
        # the last start time still lets the class finish by 17:00
        for start in range(DAY_START, DAY_END - event.duration + 1, SLOT_MIN):
            for room in good_rooms:
                keys = _keys(event, day, start, room)
                if not any(k in busy for k in keys):
                    return day, start, room, keys
    return None


def build_baseline(events, rooms):
    """Returns (placed, unplaced). The original events are not changed."""
    busy, placed, unplaced = set(), [], []
    for event in events:
        found = _first_free_place(event, rooms, busy)
        if found is None:
            unplaced.append(event)
            continue
        day, start, room, keys = found
        busy.update(keys)
        placed.append(replace(event, day=day, start=start,
                              end=start + event.duration, room=room))
    return placed, unplaced
