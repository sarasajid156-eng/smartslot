"""changes_ui.py - the "Extra / cancel / seminar" tab."""
import streamlit as st

import changes
import login
from src.loader import to_hhmm, to_minutes


def add(*items):
    changes.save(changes.load() + list(items))
    st.rerun()


def show(weekly, group, rooms, teachers, date, lock):
    st.warning("Online, these changes can be lost after a restart.")
    what = st.radio("I want to", ["Add an extra class", "Cancel a class", "Add a seminar"],
                    horizontal=True)
    st.write(f"Date: **{date:%A %d %B %Y}** (change it at the top)")
    if date.strftime("%a") not in ("Mon", "Tue", "Wed", "Thu", "Fri"):
        st.info("That is a weekend. Pick a weekday at the top.")
    items = changes.load()
    rows = changes.day_rows(weekly, items, date)
    mine = [r for r in rows if group in r["groups"].split(";") and r["cancelled"] is None]

    if what == "Cancel a class":
        if not mine:
            st.info("No class to cancel on this date.")
            return
        row = st.selectbox("Which class?", mine, format_func=lambda r: f"{r['start']} {r['course']}")
        note = st.text_input("Comment", placeholder="Sir cancelled the class")
        if st.button("Cancel this class"):
            with lock:
                add(changes.new("cancel", date, row, note or "Cancelled"))
        return

    seminar = what == "Add a seminar"
    course = st.text_input("Seminar title" if seminar else "Course name").strip()
    teacher = st.selectbox("Speaker" if seminar else "Teacher", teachers, index=None,
                           accept_new_options=True)
    kind = "Seminar" if seminar else st.selectbox("Type", [k for k in changes.TYPES if k != "Seminar"])
    length = st.selectbox("Length (minutes)", [30, 60, 90, 120, 150, 180], index=2)
    row = {"course": course, "teacher": teacher or "", "groups": group, "kind": kind}

    if seminar:  # you choose the time; it may replace classes
        start = to_minutes(st.selectbox("Time", [to_hhmm(m) for m in range(540, 990, 30)]))
        end = start + length
        clash = changes.overlapping(mine, start, end)
        room = st.selectbox("Room", changes.free_room(
            [r for r in rows if r not in clash], start, end, rooms, None))
        replace = True
        if clash:
            st.warning("This replaces: " + ", ".join(f"{r['course']} ({r['start']})" for r in clash)
                       + ". The WHOLE class is cancelled for this date.")
            replace = st.checkbox("Yes, replace it")
        if st.button("Save seminar", disabled=not (course and room and replace and end <= 1020)):
            row.update(start=to_hhmm(start), end=to_hhmm(end), room=room)
            with lock:
                add(changes.new("extra", date, row),
                    *[changes.new("cancel", date, r, f"Replaced by seminar: {course}") for r in clash])
        return

    if not (course and teacher):
        st.info("Type the course and choose a teacher to see free times.")
        return
    args = (length, teacher, group, rooms, changes.TYPES[kind])
    slots = changes.free_slots(weekly, items, date, *args)
    when = date
    if not slots:
        st.warning("No free time on this date. Suggestions:")
        others = changes.other_dates(weekly, items, date, *args)
        if not others:
            st.info("Nothing free in the next 2 weeks.")
            return
        when, slot = st.selectbox("Other dates", others,
                                  format_func=lambda o: f"{o[0]:%a %d %b}  {o[1][0]}-{o[1][1]}  {o[1][2]}")
    else:
        slot = st.selectbox("Free times", slots, format_func=lambda s: f"{s[0]}-{s[1]} in {s[2]}")
    if st.button("Save class"):
        row.update(start=slot[0], end=slot[1], room=slot[2])
        with lock:
            add(changes.new("extra", when, row))


def boxes(group, lock):
    """Boxes under the timetable, each with a delete button."""
    items = sorted((c for c in changes.load() if group in c["groups"].split(";")),
                   key=lambda c: (c["date"], c["start"]))
    st.subheader("Extra classes, seminars and cancellations")
    if not items:
        st.caption("Nothing yet.")
    columns = st.columns(3)
    for i, c in enumerate(items):
        with columns[i % 3].container(border=True):
            label = "❌ Cancelled" if c["action"] == "cancel" else f"➕ {c['kind']}"
            st.text(f"{label}\n{c['course']}\n{c['date']}  {c['start']}-{c['end']}\n{c['room']}\n{c['note']}")
            if login.can_edit() and st.button("Delete", key=f"del_{c['id']}"):
                with lock:
                    changes.save([x for x in changes.load() if x["id"] != c["id"]])
                st.rerun()
