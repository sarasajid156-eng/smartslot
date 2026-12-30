"""
app.py - SmartSlot web app.
Run:  python -m streamlit run app.py
"""
import os
import re
import shutil
import threading
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import streamlit as st

import changes
import changes_ui
import login
import ui
from class_data import KINDS, add_row
from planner import ACTIVITIES, NEXT_CLASS_TIME, find_activity, plan, time_left
from solve import load_all
from src.assistant import answer, predict, train_model
from src.loader import DAYS, DataError, to_hhmm, to_minutes
from src.update import read_timetable
from voice import listen

os.chdir(os.path.dirname(os.path.abspath(__file__)))  # the data paths are relative

TIMETABLE = "output/timetable.csv"
START_COPY = "data/timetable_start.csv"  # saved on GitHub, so the online app has a timetable


@st.cache_resource
def get_model():
    return train_model()


@st.cache_resource
def get_lock():
    return threading.Lock()  # so two people cannot save at the same moment


st.set_page_config(page_title="SmartSlot", page_icon="📅", layout="wide")
st.markdown(ui.style(), unsafe_allow_html=True)

with get_lock():
    if not os.path.exists(TIMETABLE):
        if not os.path.exists(START_COPY):
            st.error("No timetable found. Run: python solve.py")
            st.stop()
        os.makedirs("output", exist_ok=True)
        shutil.copy(START_COPY, TIMETABLE)
    try:
        rooms, walk, events, _ = load_all()
        timetable = list(read_timetable(TIMETABLE).values())
    except DataError as err:
        st.error(str(err))
        st.stop()

groups = sorted({g for e in events for g in e.groups})
teachers = sorted({e.teacher for e in events})



def open_section(name):
    st.session_state["group"] = name


def open_from_search():
    st.session_state["group"] = st.session_state["search"]
    st.session_state["search"] = None


group = st.session_state.get("group")

if group is None:  # the home page: a search box and one box for each section
    st.markdown(ui.banner("Choose your section to see its timetable"), unsafe_allow_html=True)
    st.selectbox("🔍 Search your section", groups, index=None, placeholder="Type to search",
                 key="search", on_change=open_from_search)
    for program, (full_name, _, _) in ui.PROGRAMS.items():
        sections = [g for g in groups if g.split("-")[0] == program]
        if not sections:
            continue
        st.markdown(f'<div class="program">{program} · {full_name}</div>', unsafe_allow_html=True)
        columns = st.columns(4)
        for i, name in enumerate(sections):
            columns[i % 4].button(name, key=f"card_{program}_{i}", on_click=open_section,
                                  args=(name,), use_container_width=True)
    st.stop()

st.button("← All sections", on_click=open_section, args=(None,))
st.markdown(ui.banner(group), unsafe_allow_html=True)
source = st.radio("Which timetable?", ["University (current)", "SmartSlot (our new one)"],
                  horizontal=True)
if source == "University (current)":
    timetable = [{"day": e.day, "start": to_hhmm(e.start), "end": to_hhmm(e.end),
                  "course": e.course, "room": e.room, "teacher": e.teacher,
                  "groups": ";".join(e.groups)}
                 for e in events if e.day]  # classes added in the app have no old time
    st.caption("From the university data in this project. Classes added here are not included.")
else:
    st.caption("A timetable made by our project. It is NOT the official one.")
login.box()
today = datetime.now(ZoneInfo("Asia/Karachi")).date()
date = st.date_input("📆 Date", value=today, format="DD/MM/YYYY")
monday = date - timedelta(days=date.weekday())
show_tab, change_tab, ask_tab, add_tab = st.tabs(
    ["🗓️ Timetable", "✏️ Extra / Cancel / Seminar", "🎙️ Assistant", "➕ Add a weekly class"])

with show_tab:
    st.caption(f"Week of {monday:%d %B %Y}")
    items = changes.load()
    mine = [r for n in range(5)
            for r in changes.day_rows(timetable, items, monday + timedelta(days=n))
            if group in r["groups"].split(";")]
    st.markdown(ui.week(mine), unsafe_allow_html=True)
    changes_ui.boxes(group, get_lock())

with change_tab:
    if login.can_edit():
        changes_ui.show(timetable, group, rooms, teachers, date, get_lock())
    else:
        st.info("Only the CR or teacher can change classes. Log in at the top.")

with ask_tab:
    now = datetime.now(ZoneInfo("Asia/Karachi"))
    day, minutes = now.strftime("%a"), now.hour * 60 + now.minute
    st.caption(f"Pakistan time: {now:%a %H:%M}")
    if st.checkbox("Pretend it is another day and time (for demos)"):
        day = st.selectbox("Day", DAYS)
        minutes = to_minutes(st.time_input("Time", value=datetime(2000, 1, 1, 10, 0).time())
                             .strftime("%H:%M"))
    # use that weekday's cancellations and extra classes
    ahead = next(d for d in (today + timedelta(days=n) for n in range(7)) if d.strftime("%a") == day)
    timetable = [r for r in timetable if r["day"] != day] + [
        r for r in changes.day_rows(timetable, changes.load(), ahead) if r["cancelled"] is None]

    with st.form("ask", clear_on_submit=True):  # nothing happens until Ask is pressed
        question = st.text_input("Type your question", placeholder="What is my next class?")
        recording = st.audio_input("Or ask by voice (in English)")
        asked = st.form_submit_button("Ask", type="primary")
    if not asked:
        question = ""
    elif recording is not None:  # a recording is used instead of the typed question
        with st.spinner("Listening..."):
            question, problem = listen(recording)
        if problem:
            st.warning(problem)
            question = ""
        else:
            st.info(f"I heard: {question}")
    elif question.strip():
        st.info(f"You asked: {question}")
    else:
        st.warning("Type a question or record one, then press Ask.")
    if question.strip():
        if day not in DAYS:
            st.info("No classes at the weekend. Tick the demo box to try another day.")
        else:
            activity = find_activity(question)
            if activity:
                _, walk_guess, length_guess = ACTIVITIES[activity]
                st.text(plan(activity, walk_guess, length_guess, timetable, group, day, minutes))
                st.caption("Walking and activity times are guesses. Change them below.")
            elif re.search(NEXT_CLASS_TIME, question.lower()):
                st.text(time_left(timetable, group, day, minutes))
            else:
                intent = predict(get_model(), question)
                st.text(answer(intent, question, timetable, group, day, minutes, rooms, walk))

    with st.expander("Do I have time? (click to open)"):
        if day not in DAYS:
            st.info("No classes at the weekend.")
        else:
            st.text(time_left(timetable, group, day, minutes))
            choice = st.selectbox("I want to", list(ACTIVITIES))
            _, walk_guess, length_guess = ACTIVITIES[choice]
            walk_time = st.number_input("Minutes to walk one way (guess)", 0, 90, walk_guess,
                                        key=f"walk_{choice}")
            length = st.number_input("Minutes to spend there", 5, 240, length_guess,
                                     key=f"length_{choice}")
            st.text(plan(choice, walk_time, length, timetable, group, day, minutes))

with add_tab:
    if not login.can_edit():
        st.info("Only the CR or teacher can add classes. Log in at the top.")
    else:
        st.warning("Online, a class added here can be LOST when the app restarts. "
                   "Everyone using the app sees it until then.")
        with st.form("add_class"):
            course = st.text_input("Course name")
            kind = st.selectbox("Type", list(KINDS))
            teacher = st.selectbox("Teacher (choose, or type a new name)", teachers,
                                   index=None, accept_new_options=True)
            class_groups = st.multiselect("Groups", groups)
            slots = st.number_input("Length (half hours)", min_value=1, max_value=10, value=3)
            submitted = st.form_submit_button("Add class")
        if submitted:
            try:
                with get_lock():
                    message = add_row(course.strip(), kind, (teacher or "").strip(),
                                      class_groups, int(slots))
                st.session_state["added"] = message
                st.rerun()  # reload so the timetable tab shows the new class
            except DataError as err:
                st.error(str(err))
        if "added" in st.session_state:
            st.success("Class added.")
            st.text(st.session_state.pop("added"))
