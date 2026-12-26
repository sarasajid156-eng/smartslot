"""
solver.py - builds a good timetable in two stages.

1. Backtracking: place the hardest classes first. If a class has no free
   place, take out the classes that block it and place them again.
2. Hill climbing: move or swap classes, and keep a change only if the
   timetable does not get worse.
"""
import csv
import os
import random
from collections import defaultdict
from dataclasses import replace

from .loader import DAYS, DAY_START, DAY_END, SLOT_MIN, DataError, to_minutes, to_hhmm
from .scoring import walk_minutes, evaluate, W_WALK, W_LONG_GAP, W_GAP_MIN, LONG_GAP

HEAVY_DAY = 360      # more than 6 hours of class in one day is a "heavy day"
W_HEAVY = 100        # penalty for each heavy day of a group


def load_unavailable(path):
    """Times that must stay empty. 'who' is ALL, a teacher, a room or a group."""
    blocked = set()
    if not os.path.exists(path):
        return blocked
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["day"] not in DAYS:
                raise DataError(f"{path}: unknown day '{r['day']}'")
            for t in range(to_minutes(r["start"]), to_minutes(r["end"]), SLOT_MIN):
                blocked.add((r["who"], r["day"], t))
    return blocked


class Timetable:
    """Keeps track of where every class is and who is busy when."""

    def __init__(self, events, rooms, walk, blocked=()):
        self.events, self.rooms, self.walk = events, rooms, walk
        self.blocked = set(blocked)
        self.place = [None] * len(events)        # (day, start, room)
        self.busy = {}                           # (name, day, time) -> class number
        self.days = defaultdict(set)             # (kind, name, day) -> class numbers
        self.rooms_of = {}
        for name, r in rooms.items():
            self.rooms_of.setdefault(r["room_type"], []).append(name)

    # ---------- hard rules ----------
    def _names(self, i, room):
        e = self.events[i]
        names = [("T", e.teacher)] + [("G", g) for g in e.groups]
        if e.room_type != "Online":
            names.append(("R", room))
        return names

    def blockers(self, i, day, start, room):
        """Which classes are in the way? None means the time itself is not allowed."""
        e, found = self.events[i], set()
        if start < DAY_START or start + e.duration > DAY_END:
            return None
        names = self._names(i, room)
        for t in range(start, start + e.duration, SLOT_MIN):
            if ("ALL", day, t) in self.blocked:
                return None
            for kind, name in names:
                if (name, day, t) in self.blocked:
                    return None
                other = self.busy.get(((kind, name), day, t))
                if other is not None and other != i:
                    found.add(other)
        return found

    def fits(self, i, day, start, room):
        return self.blockers(i, day, start, room) == set()

    def all_places(self, i):
        e = self.events[i]
        for day in DAYS:
            for start in range(DAY_START, DAY_END - e.duration + 1, SLOT_MIN):
                for room in self.rooms_of.get(e.room_type, []):
                    yield day, start, room

    # ---------- change the timetable ----------
    def put(self, i, day, start, room):
        e = self.events[i]
        self.place[i] = (day, start, room)
        for name in self._names(i, room):
            for t in range(start, start + e.duration, SLOT_MIN):
                self.busy[(name, day, t)] = i
            if name[0] != "R":
                self.days[name + (day,)].add(i)

    def remove(self, i):
        e = self.events[i]
        day, start, room = self.place[i]
        for name in self._names(i, room):
            for t in range(start, start + e.duration, SLOT_MIN):
                del self.busy[(name, day, t)]
            if name[0] != "R":
                self.days[name + (day,)].discard(i)
        self.place[i] = None

    # ---------- soft goals ----------
    def day_cost(self, key):
        """Cost of one day for one group ('G') or one teacher ('T')."""
        items = sorted((self.place[i][1], self.events[i].duration, self.place[i][2])
                       for i in self.days.get(key, ()))
        cost = 0
        for (s1, d1, r1), (s2, _, r2) in zip(items, items[1:]):
            gap = s2 - s1 - d1
            need = walk_minutes(r1, r2, self.rooms, self.walk)
            if gap < need:
                cost += W_WALK
            if key[0] == "G":
                if gap >= LONG_GAP:
                    cost += W_LONG_GAP
                cost += W_GAP_MIN * max(0, gap - need)
        if key[0] == "G" and sum(x[1] for x in items) > HEAVY_DAY:
            cost += W_HEAVY
        return cost

    def keys_for(self, i, day):
        e = self.events[i]
        return [("T", e.teacher, day)] + [("G", g, day) for g in e.groups]

    def added_cost(self, i, place):
        """How much does the cost grow if class i (not placed now) goes here?"""
        keys = self.keys_for(i, place[0])
        before = sum(self.day_cost(k) for k in keys)
        self.put(i, *place)
        after = sum(self.day_cost(k) for k in keys)
        self.remove(i)
        return after - before

    def total_cost(self):
        return sum(self.day_cost(k) for k in list(self.days))

    def result(self):
        out = []
        for e, p in zip(self.events, self.place):
            if p:
                day, start, room = p
                out.append(replace(e, day=day, start=start, end=start + e.duration, room=room))
        return out


def backtrack(tt, max_backtracks=20000, seed=1):
    """Fill the timetable. Returns how many classes had to be taken out again.

    Hardest classes go first. If a class has no free place, we go back only on
    the classes that are in its way: take them out, put this class in, and
    place them again later. (This is smarter than undoing the last class,
    which got stuck on the full 610 classes.)
    """
    rng = random.Random(seed)
    load = defaultdict(int)
    for e in tt.events:
        load[e.teacher] += e.duration
        for g in e.groups:
            load[g] += e.duration

    def difficulty(i):
        e = tt.events[i]
        busiest = max([load[e.teacher]] + [load[g] for g in e.groups])
        return (-busiest, -e.duration, len(tt.rooms_of.get(e.room_type, [])))

    queue = sorted(range(len(tt.events)), key=difficulty)
    times_removed = defaultdict(int)
    backtracks = 0
    while queue:
        i = queue.pop(0)
        best, best_score = None, None
        for place in tt.all_places(i):
            blockers = tt.blockers(i, *place)
            if blockers is None:
                continue
            if not blockers:
                best, best_score = place, []
                break
            # prefer few blockers that were not removed many times before
            score = sum(1 + times_removed[j] for j in blockers) + rng.random()
            if best is None or score < best_score:
                best, best_score = place, score
        if best is None or backtracks > max_backtracks:
            e = tt.events[i]
            raise DataError(f"Could not place every class (stuck on {e.event_id} {e.course}). "
                            "Check data/unavailable.csv and rooms.")
        for j in tt.blockers(i, *best):
            tt.remove(j)
            times_removed[j] += 1
            backtracks += 1
            queue.insert(0, j)
        tt.put(i, *best)
    return backtracks


def hill_climb(tt, steps=1200000, seed=1):
    """Try small changes. Keep a change only if the cost does not go up."""
    rng = random.Random(seed)
    n = len(tt.events)
    places = [list(tt.all_places(i)) for i in range(n)]

    for _ in range(steps):
        i = rng.randrange(n)
        old = tt.place[i]
        choice = rng.random()

        if choice < 0.25:                       # SWAP the times of two classes
            j = rng.randrange(n)
            a, b = tt.events[i], tt.events[j]
            if i == j or a.duration != b.duration or a.room_type != b.room_type:
                continue
            new_i, new_j = tt.place[j], old
            changes = [(i, new_i), (j, new_j)]
        else:
            if choice < 0.65:                   # MOVE next to another class of the same group
                g = rng.choice(tt.events[i].groups)
                day = rng.choice(DAYS)
                near = [k for k in tt.days.get(("G", g, day), ()) if k != i]
                if not near:
                    continue
                k = rng.choice(near)
                s = tt.place[k][1]
                gap = rng.choice((0, SLOT_MIN))
                start = (s + tt.events[k].duration + gap if rng.random() < 0.5
                         else s - tt.events[i].duration - gap)
                rooms = tt.rooms_of[tt.events[i].room_type]
                new = (day, start, rng.choice(rooms))
            else:                               # MOVE anywhere
                new = rng.choice(places[i])
            changes = [(i, new)]

        keys = set()
        for c, p in changes:
            keys.update(tt.keys_for(c, p[0]))
            keys.update(tt.keys_for(c, tt.place[c][0]))
        before = sum(tt.day_cost(k) for k in keys)
        olds = [(c, tt.place[c]) for c, _ in changes]
        for c, _ in changes:
            tt.remove(c)

        done = []
        for c, p in changes:
            if not tt.fits(c, *p):
                break
            tt.put(c, *p)
            done.append(c)
        ok = len(done) == len(changes) and sum(tt.day_cost(k) for k in keys) <= before + 1e-6
        if not ok:                              # undo
            for c in done:
                tt.remove(c)
            for c, p in olds:
                tt.put(c, *p)


def heavy_days(events):
    total = defaultdict(int)
    for e in events:
        for g in e.groups:
            total[g, e.day] += e.duration
    return sum(1 for v in total.values() if v > HEAVY_DAY)


def measure(events, rooms, walk):
    m = evaluate(events, rooms, walk)
    m["heavy_days"] = heavy_days(events)
    return m


FIELDS = ["event_id", "course", "course_type", "teacher", "groups", "needs_room_type",
          "day", "start", "end", "room"]


def save_timetable(events, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for e in sorted(events, key=lambda e: (DAYS.index(e.day), e.start, e.room)):
            w.writerow([e.event_id, e.course, e.course_type, e.teacher, ";".join(e.groups),
                        e.room_type, e.day, to_hhmm(e.start), to_hhmm(e.end), e.room])
