"""
add_class.py - a simple window to add a new class.
Run:  python add_class.py   (first run python solve.py once)
"""
import tkinter as tk
from tkinter import messagebox, ttk

from class_data import KINDS, add_row
from solve import load_all
from src.loader import DataError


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
