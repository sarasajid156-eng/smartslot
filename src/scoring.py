"""
scoring.py - turns a timetable into numbers.
Lower score = better timetable.
"""
import itertools
from collections import defaultdict
from .loader import DEFAULT_WALK_MIN

# How bad is each problem? A clash is far worse than a long gap.
W_CLASH = 1000          # per hard clash
W_WALK = 100            # per impossible walk (gap shorter than walking time)
W_LONG_GAP = 50         # per gap of 2 hours or more
W_GAP_MIN = 1           # per wasted minute (gap minus walking time)
LONG_GAP = 120

def building_of(room, rooms):
    return rooms[room]["building"]

def walk_minutes(room_a, room_b, rooms, walk):
    ba, bb = building_of(room_a, rooms), building_of(room_b, rooms)
    if ba == bb or "ONLINE" in (ba, bb):
        return 0
    return walk.get((ba, bb), DEFAULT_WALK_MIN)

def _overlap(a, b):
    return a.day == b.day and a.start < b.end and b.start < a.end

def count_clashes(events, rooms):
    """Hard rules: nobody (teacher, room, group) is in two places at once."""
    by = {"teacher": defaultdict(list), "room": defaultdict(list), "group": defaultdict(list)}
    for e in events:
        by["teacher"][e.teacher].append(e)
        if not e.room.startswith("Online"):
            by["room"][e.room].append(e)
        for g in e.groups:
            by["group"][g].append(e)
    result = {}
    for kind, table in by.items():
        result[kind] = sum(1 for v in table.values() for a, b in itertools.combinations(v, 2) if _overlap(a, b))
    return result

def _gaps(events, key, rooms, walk):
    """For each person/group, look at neighbouring classes on the same day."""
    day_lists = defaultdict(list)
    for e in events:
        for k in key(e):
            day_lists[(k, e.day)].append(e)
    out = []   # (gap_minutes, walk_needed)
    for v in day_lists.values():
        v.sort(key=lambda e: e.start)
        for a, b in zip(v, v[1:]):
            gap = b.start - a.end
            if gap >= 0:
                out.append((gap, walk_minutes(a.room, b.room, rooms, walk)))
    return out

def evaluate(events, rooms, walk):
    clashes = count_clashes(events, rooms)
    g = _gaps(events, lambda e: e.groups, rooms, walk)
    t = _gaps(events, lambda e: [e.teacher], rooms, walk)
    m = {
        "clashes_teacher": clashes["teacher"], "clashes_room": clashes["room"], "clashes_group": clashes["group"],
        "group_gaps": len(g),
        "total_gap_minutes": sum(x for x, _ in g),
        "long_gaps_2h_plus": sum(1 for x, _ in g if x >= LONG_GAP),
        "impossible_walks_students": sum(1 for x, w in g if x < w),
        "impossible_walks_teachers": sum(1 for x, w in t if x < w),
        "wasted_gap_minutes": sum(max(0, x - w) for x, w in g),
    }
    hard = m["clashes_teacher"] + m["clashes_room"] + m["clashes_group"]
    m["score"] = (W_CLASH * hard + W_WALK * m["impossible_walks_students"]
                  + W_LONG_GAP * m["long_gaps_2h_plus"] + W_GAP_MIN * m["wasted_gap_minutes"])
    return m
