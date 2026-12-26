"""Tests: the solver must never break a hard rule."""
import unittest

from solve import load_all
from src.scoring import count_clashes
from src.solver import Timetable, backtrack
from src.update import update_timetable


class TestSolver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rooms, walk, events, _ = load_all()
        cls.events = [e for e in events if any("-F25" in g for g in e.groups)]
        cls.rooms, cls.walk = rooms, walk
        cls.tt = Timetable(cls.events, rooms, walk)
        backtrack(cls.tt)
        cls.result = cls.tt.result()

    def test_every_class_placed(self):
        self.assertEqual(len(self.result), len(self.events))

    def test_no_clashes(self):
        self.assertEqual(sum(count_clashes(self.result, self.rooms).values()), 0)

    def test_room_types(self):
        for e in self.result:
            self.assertEqual(self.rooms[e.room]["room_type"], e.room_type)

    def test_update_keeps_everything(self):
        previous = {e.event_id: {"teacher": e.teacher, "groups": ";".join(e.groups),
                                 "needs_room_type": e.room_type, "room": e.room, "day": e.day,
                                 "start": f"{e.start // 60}:{e.start % 60:02d}",
                                 "end": f"{e.end // 60}:{e.end % 60:02d}"} for e in self.result}
        kept, new, moved = update_timetable(Timetable(self.events, self.rooms, self.walk), previous)
        self.assertEqual((kept, new, moved), (len(self.events), [], []))


if __name__ == "__main__":
    unittest.main()
