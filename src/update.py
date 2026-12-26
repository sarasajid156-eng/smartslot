"""
update.py (module) - change an existing timetable as little as possible.
Classes that are still valid stay where they are. Only new or changed
classes (and, if needed, one class that blocks them) are moved.
"""
import csv

from .loader import DataError, to_minutes


def read_timetable(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            return {r["event_id"]: r for r in csv.DictReader(f)}
    except FileNotFoundError:
        raise DataError(f"{path} not found. Run 'python solve.py' first.")


def _cheapest(tt, i, skip=None):
    good = [p for p in tt.all_places(i) if p != skip and tt.fits(i, *p)]
    return min(good, key=lambda p: tt.added_cost(i, p)) if good else None


def update_timetable(tt, previous):
    """Returns (number kept, list of new class numbers, list of moved class numbers)."""
    waiting, moved, new, kept = [], [], [], 0
    for i, e in enumerate(tt.events):
        old = previous.get(e.event_id)
        if old is None:
            new.append(i)
            waiting.append(i)
            continue
        same = (old["teacher"] == e.teacher and old["groups"] == ";".join(e.groups)
                and old["needs_room_type"] == e.room_type and old["room"] in tt.rooms
                and to_minutes(old["end"]) - to_minutes(old["start"]) == e.duration)
        place = (old["day"], to_minutes(old["start"]), old["room"])
        if same and tt.fits(i, *place):
            tt.put(i, *place)
            kept += 1
        else:
            moved.append(i)
            waiting.append(i)

    for i in waiting:
        place = _cheapest(tt, i)
        if place:
            tt.put(i, *place)
            continue
        # no free place: move ONE class out of the way
        for p in tt.all_places(i):
            blockers = tt.blockers(i, *p)
            if not blockers or len(blockers) != 1:
                continue
            j = blockers.pop()
            old_j = tt.place[j]
            tt.remove(j)
            tt.put(i, *p)
            other = _cheapest(tt, j, skip=old_j)
            if other:
                tt.put(j, *other)
                if j not in moved and j not in new:
                    moved.append(j)
                    kept -= 1
                break
            tt.remove(i)
            tt.put(j, *old_j)
        else:
            raise DataError(f"No place found for {tt.events[i].event_id} {tt.events[i].course}")
    return kept, new, moved
