"""
planner.py - "Do I have time for lunch, namaz or a match before my next class?"
This is simple arithmetic on the timetable, not a trained AI model.
"""
import re

from src.assistant import classes_today
from src.loader import to_hhmm, to_minutes

# name: (words to look for, minutes to walk ONE way, minutes the activity takes)
# These are GUESSES. The student can change them in the app.
ACTIVITIES = {
    "Lunch": (r"lunch|breakfast|nashta|khana|cafe|cafeteria|eat", 5, 30),
    "Namaz": (r"namaz|namaaz|prayer|pray|salah|masjid|mosque", 5, 20),
    "Match": (r"match|cricket|football|game", 5, 60),
    "Go outside university": (r"outside|bahar|market", 15, 30),
}
NEXT_CLASS_TIME = r"how (much time|long).*(class|lecture)|time (left|until|till|before).*(class|lecture)"


def find_activity(question):
    for name, (words, _, _) in ACTIVITIES.items():
        if re.search(rf"\b({words})\b", question.lower()):
            return name
    return None


def free_window(timetable, group, day, now):
    """Returns (time you become free, your next class or None)."""
    free_from, upcoming = now, None
    for r in classes_today(timetable, group, day):
        start, end = to_minutes(r["start"]), to_minutes(r["end"])
        if start <= free_from < end:
            free_from = end          # you are in a class now
        elif start >= free_from:
            upcoming = r
            break
    return free_from, upcoming


def busy_text(timetable, group, day, now, free_from):
    """Lists the classes that keep you busy from now."""
    if free_from <= now:
        return ""
    names = [f"  {r['start']}-{r['end']}  {r['course']}" for r in classes_today(timetable, group, day)
             if to_minutes(r["end"]) > now and to_minutes(r["start"]) < free_from]
    return (f"You have class until {to_hhmm(free_from)} with no break:\n"
            + "\n".join(names) + "\n")


def time_left(timetable, group, day, now):
    free_from, upcoming = free_window(timetable, group, day, now)
    busy = busy_text(timetable, group, day, now, free_from)
    if upcoming is None:
        return busy + "No more classes today."
    start = to_minutes(upcoming["start"])
    return (busy + f"Next class: {upcoming['course']} at {upcoming['start']} in {upcoming['room']}.\n"
            f"Time from now: {start - now} minutes. Free time before it: {start - free_from} minutes.")


def plan(activity, walk_one_way, duration, timetable, group, day, now):
    free_from, upcoming = free_window(timetable, group, day, now)
    needed = 2 * walk_one_way + duration
    text = (f"{activity}: {walk_one_way} min there + {duration} min + {walk_one_way} min back "
            f"= {needed} minutes.\n")
    text += busy_text(timetable, group, day, now, free_from)
    if upcoming is None:
        return text + f"No more classes today. You can go from {to_hhmm(free_from)}."
    free = to_minutes(upcoming["start"]) - free_from
    text += f"You have {free} free minutes before {upcoming['course']} at {upcoming['start']}.\n"
    if free >= needed:
        back = to_hhmm(free_from + needed)
        return text + f"YES. Leave at {to_hhmm(free_from)}, be back by {back} ({free - needed} min spare)."
    longest = free - 2 * walk_one_way
    if longest > 0:
        return text + f"NOT ENOUGH for all of it. You could stay only {longest} minutes there."
    return text + "NO. There is not enough time to go and come back."
