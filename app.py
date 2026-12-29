"""
app.py - SmartSlot web app.
Run:  python -m streamlit run app.py
"""
import os
import shutil
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from class_data import KINDS, add_row
from solve import load_all
from src.assistant import answer, predict, train_model
from src.loader import DAYS, DataError, to_minutes
from src.update import read_timetable

os.chdir(os.path.dirname(os.path.abspath(__file__)))  # the data paths are relative

TIMETABLE = "output/timetable.csv"
START_COPY = "data/timetable_start.csv"  # saved on GitHub, so the online app has a timetable


@st.cache_resource
def get_model():
    return train_model()


@st.cache_resource
def get_lock():
    return threading.Lock()  # so two people cannot save at the same moment


st.set_page_config(page_title="SmartSlot", layout="wide")
st.title("SmartSlot")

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

group = st.selectbox("Your group", groups)
show_tab, ask_tab, add_tab = st.tabs(["Timetable", "Assistant", "Add a class"])

with show_tab:
    mine = [r for r in timetable if group in r["groups"].split(";")]
    mine.sort(key=lambda r: (DAYS.index(r["day"]), r["start"]))
    columns = {"day": "Day", "start": "Start", "end": "End", "course": "Course",
               "room": "Room", "teacher": "Teacher"}
    if mine:
        st.dataframe([{title: r[key] for key, title in columns.items()} for r in mine],
                     hide_index=True)
    else:
        st.info("No classes for this group.")

with ask_tab:
    now = datetime.now(ZoneInfo("Asia/Karachi"))
    day, minutes = now.strftime("%a"), now.hour * 60 + now.minute
    st.caption(f"Pakistan time: {now:%a %H:%M}")
    if st.checkbox("Pretend it is another day and time (for demos)"):
        day = st.selectbox("Day", DAYS)
        minutes = to_minutes(st.time_input("Time", value=datetime(2000, 1, 1, 10, 0).time())
                             .strftime("%H:%M"))
    question = st.text_input("Ask about your classes", placeholder="What is my next class?")
    if question.strip():
        if day not in DAYS:
            st.info("No classes at the weekend. Tick the demo box to try another day.")
        else:
            intent = predict(get_model(), question)
            st.text(answer(intent, question, timetable, group, day, minutes, rooms, walk))

with add_tab:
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
