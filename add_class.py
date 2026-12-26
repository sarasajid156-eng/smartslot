"""
add_class.py - a simple window to add a new class.
Run:  python add_class.py   (first run python solve.py once)
"""
import csv
import shutil
import tkinter as tk
from tkinter import messagebox, ttk

from solve import load_all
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


def main():
    _, _, events, _ = load_all()
    teachers = sorted({e.teacher for e in events})
    all_groups = sorted({g for e in events for g in e.groups})

    win = tk.Tk()
    win.title("SmartSlot - add a class")

    def label(text, row):
        tk.Label(win, text=text).grid(row=row, column=0, sticky="nw", padx=8, pady=4)

    label("Course name", 0)
    course = tk.Entry(win, width=42)
    label("Type", 1)
    kind = ttk.Combobox(win, values=list(KINDS), state="readonly", width=40)
    kind.set("Lecture")
    label("Teacher", 2)
    teacher = ttk.Combobox(win, values=teachers, width=40)
    label("Groups (click one or more)", 3)
    groups = tk.Listbox(win, selectmode="multiple", height=10, width=42, exportselection=False)
    for g in all_groups:
        groups.insert("end", g)
    label("Length (half hours)", 4)
    slots = tk.Spinbox(win, from_=1, to=10, width=5)
    slots.delete(0, "end")
    slots.insert(0, "3")
    for row, widget in enumerate([course, kind, teacher, groups, slots]):
        widget.grid(row=row, column=1, sticky="w", padx=8, pady=4)

    def save():
        try:
            chosen = [groups.get(i) for i in groups.curselection()]
            message = add_row(course.get().strip(), kind.get(), teacher.get().strip(),
                              chosen, int(slots.get()))
            messagebox.showinfo("Done", message)
        except (DataError, ValueError) as err:
            messagebox.showerror("Problem", str(err))

    tk.Button(win, text="Add class", command=save).grid(row=5, column=1, sticky="w", padx=8, pady=8)
    win.mainloop()


if __name__ == "__main__":
    main()
