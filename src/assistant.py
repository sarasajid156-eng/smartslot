"""
assistant.py - understands a question (intent) and answers it from the timetable.
"""
import csv
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

from .loader import to_minutes, to_hhmm
from .scoring import walk_minutes

KEYWORDS = {"walking_time": ["walk", "far", "distance", "reach"],
            "free_gaps": ["free", "break", "gap", "lunch"],
            "today_schedule": ["today", "schedule", "timetable"],
            "next_class": ["next"]}


def read_examples(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return [r["text"] for r in rows], [r["intent"] for r in rows]


def keyword_intent(text):
    """Baseline: the first intent whose keyword is in the question."""
    words = text.lower()
    for intent, keys in KEYWORDS.items():
        if any(k in words for k in keys):
            return intent
    return "unknown"


def train_model(path="data/intents_train.csv"):
    """TF-IDF turns text into numbers. Letter pieces help with spelling mistakes."""
    features = make_union(TfidfVectorizer(ngram_range=(1, 2)),
                          TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)))
    model = make_pipeline(features, LogisticRegression(C=10, max_iter=2000))
    model.fit(*read_examples(path))
    return model


def predict(model, text):
    probabilities = model.predict_proba([text.lower()])[0]
    best = probabilities.argmax()
    return model.classes_[best] if probabilities[best] >= 0.4 else "unknown"


def classes_today(timetable, group, day):
    mine = [r for r in timetable if group in r["groups"].split(";") and r["day"] == day]
    return sorted(mine, key=lambda r: r["start"])


def describe(r):
    return f"{r['start']}-{r['end']}  {r['course']}  in {r['room']}  ({r['teacher']})"


def answer(intent, question, timetable, group, day, now, rooms, walk):
    today = classes_today(timetable, group, day)
    later = [r for r in today if to_minutes(r["start"]) >= now]

    if intent == "next_class":
        return describe(later[0]) if later else "No more classes today."

    if intent == "today_schedule":
        return "\n".join(map(describe, today)) or "No classes today."

    if intent == "free_gaps":
        if not today:
            return "You are free all day."
        gaps = [f"{a['end']}-{b['start']}" for a, b in zip(today, today[1:]) if a["end"] < b["start"]]
        ends = f"You finish at {today[-1]['end']}."
        return ("Free gaps: " + ", ".join(gaps) if gaps else "No gaps between your classes.") + " " + ends

    if intent == "walking_time":
        buildings = re.findall(r"\b(a1|a2|b1|c1|c2)\b", question.lower())
        if len(buildings) == 2:
            a, b = (x.upper() for x in buildings)
            minutes = 0 if a == b else walk.get((a, b))
            return f"About {minutes} minutes from {a} to {b} (estimated)."
        if not later:
            return "No more classes today."
        before = [r for r in today if to_minutes(r["start"]) < now]
        if not before:
            return f"Your next class is in {later[0]['room']}. Tell me two buildings, for example: A1 to C2."
        a, b = before[-1]["room"], later[0]["room"]
        minutes = walk_minutes(a, b, rooms, walk)
        return f"About {minutes} minutes from {a} to {b} (estimated). Next class starts at {to_hhmm(to_minutes(later[0]['start']))}."

    return "Sorry, I can answer: next class, walking time, today's schedule, free gaps."
