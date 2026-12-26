"""
assistant.py - ask questions about your timetable by typing.
Run:  python assistant.py                (uses today's day and time)
      python assistant.py Mon 10:00      (pretend it is Monday 10:00, good for a demo)
"""
import sys
from datetime import datetime

from solve import load_all
from src.assistant import train_model, predict, answer
from src.loader import DAYS, DataError, to_minutes
from src.update import read_timetable


def main():
    rooms, walk, events, _ = load_all()
    try:
        timetable = list(read_timetable("output/timetable.csv").values())
    except DataError as err:
        print(err)
        return
    if len(sys.argv) == 3:
        day, now = sys.argv[1].title(), to_minutes(sys.argv[2])
    else:
        t = datetime.now()
        day, now = t.strftime("%a"), t.hour * 60 + t.minute
    if day not in DAYS:
        print("No classes on", day, "- try:  python assistant.py Mon 10:00")
        return

    groups = sorted({g for e in events for g in e.groups})
    group = input("Your group (for example BSDS-F25 Green): ").strip().lower()
    matches = [g for g in groups if g.lower() == group]
    if not matches:
        print("Unknown group. Groups are:", ", ".join(groups))
        return

    model = train_model()
    print("Ask me a question. Type q to stop.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() == "q":
            break
        if question:
            print(answer(predict(model, question), question, timetable, matches[0],
                         day, now, rooms, walk))


if __name__ == "__main__":
    main()
