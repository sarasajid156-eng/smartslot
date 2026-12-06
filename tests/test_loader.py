"""Bad-input tests: the loader must reject broken files with a clear message."""
import csv, os, tempfile, unittest
from src.loader import load_events, load_rooms, DataError

HEAD = ["event_id","course","course_type","teacher","groups","duration_slots","needs_room_type",
        "old_day","old_start","old_end","old_room"]
GOOD = ["E1","Calculus","Lecture","Dr. A","BSCS-F25 Green","3","Classroom","Mon","09:00","10:30","A1-205"]

def make(row_changes=None, drop_col=None):
    row = dict(zip(HEAD, GOOD)); row.update(row_changes or {})
    head = [h for h in HEAD if h != drop_col]
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
    w = csv.DictWriter(f, fieldnames=head, extrasaction="ignore"); w.writeheader(); w.writerow(row); f.close()
    return f.name

class TestLoader(unittest.TestCase):
    rooms = load_rooms("data/rooms.csv")
    def bad(self, **kw):
        path = make(**kw)
        with self.assertRaises(DataError): load_events(path, self.rooms)
        os.remove(path)
    def test_good_row_loads(self):
        path = make(); self.assertEqual(len(load_events(path, self.rooms)), 1); os.remove(path)
    def test_end_before_start(self):   self.bad(row_changes={"old_start": "11:00", "old_end": "10:00"})
    def test_unknown_room(self):       self.bad(row_changes={"old_room": "Z9-999"})
    def test_unknown_day(self):        self.bad(row_changes={"old_day": "Sun"})
    def test_outside_hours(self):      self.bad(row_changes={"old_start": "07:00", "old_end": "08:30"})
    def test_wrong_duration(self):     self.bad(row_changes={"duration_slots": "5"})
    def test_no_teacher(self):         self.bad(row_changes={"teacher": ""})
    def test_missing_column(self):     self.bad(drop_col="teacher")

if __name__ == "__main__":
    unittest.main()
