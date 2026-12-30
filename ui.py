"""
ui.py - the look of the web app (colours and HTML). No timetable logic here.
Every HTML string has NO indentation: st.markdown shows indented HTML as plain code.
"""
from html import escape

PROGRAMS = {  # program: (full name, first colour, second colour)
    "BSAI": ("Artificial Intelligence", "#f9a26c", "#d9668b"),
    "BSCS": ("Computer Science", "#8b7cf6", "#5b5fc7"),
    "BSCYS": ("Cyber Security", "#2fb7a8", "#2c6e91"),
    "BSDS": ("Data Science", "#e879b9", "#9b5cc9"),
    "BSSE": ("Software Engineering", "#f2b84b", "#d9734e"),
    "Pharmacy": ("Pharmacy", "#6fbf73", "#3d8b6d"),
}
DAY_NAMES = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday", "Fri": "Friday"}
DAY_COLOURS = {"Mon": "#f9a26c", "Tue": "#e879b9", "Wed": "#a78bfa", "Thu": "#f2c14e", "Fri": "#5ec8d8"}

CSS = """
.stApp {background: linear-gradient(180deg,#3b2f5c 0%,#2b2945 45%,#1f2238 100%);}
[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1150px;}
[data-testid="stForm"], [data-testid="stExpander"] {background: rgba(255,255,255,.08); border-radius: 18px;}
.banner {position:relative; overflow:hidden; border-radius:24px; height:210px; margin-bottom:1rem; background:linear-gradient(180deg,#f9b98f,#e99bab 55%,#8d6fa8); box-shadow:0 12px 30px rgba(0,0,0,.35);}
.banner div {position:absolute;}
.sun {width:74px; height:74px; border-radius:50%; background:#fff3d6; right:14%; top:30px; box-shadow:0 0 50px #fff3d6;}
.hill {left:0; right:0; bottom:0;}
.far {height:95px; background:#7a5c91; clip-path:polygon(0 60%,15% 15%,30% 65%,48% 5%,66% 70%,82% 25%,100% 60%,100% 100%,0 100%);}
.near {height:55px; background:#3b2f5c; clip-path:polygon(0 30%,20% 80%,38% 20%,57% 75%,75% 35%,100% 85%,100% 100%,0 100%);}
.title {left:28px; top:22px; color:#2b1f47; font-size:2.6rem; font-weight:800;}
.subtitle {left:30px; top:88px; color:#2b1f47; font-weight:600;}
.program {margin:1.4rem 0 .5rem; font-size:1.25rem; font-weight:700;}
[class*="st-key-card_"] button {min-height:88px; border:0; border-radius:18px; color:#fff; box-shadow:0 6px 16px rgba(0,0,0,.3); transition:transform .15s;}
[class*="st-key-card_"] button:hover {transform:translateY(-4px); color:#fff; filter:brightness(1.1);}
[class*="st-key-card_"] button p {font-size:1.05rem; font-weight:700; text-shadow:0 1px 3px rgba(0,0,0,.45);}
.week {display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px;}
.dayname {margin:0 0 8px; font-weight:700; font-size:1.15rem; padding:8px; border-radius:12px; text-align:center; color:#1f2238;}
.slot {background:rgba(255,255,255,.09); border-left:5px solid; border-radius:12px; padding:10px 12px; margin-bottom:10px;}
.slot .time {font-weight:700; font-size:.9rem;}
.slot .course {font-weight:600; margin:4px 0;}
.slot small {opacity:.75;}
.free {opacity:.6; text-align:center;}
"""


def style():
    cards = "".join(
        f'[class*="st-key-card_{p}_"] button {{background:linear-gradient(135deg,{a},{b});}}'
        for p, (_, a, b) in PROGRAMS.items())
    return f"<style>{CSS}{cards}</style>".replace("\n\n", "\n")


def banner(subtitle):
    return ('<div class="banner"><div class="sun"></div><div class="hill far"></div>'
            '<div class="hill near"></div><div class="title">SmartSlot</div>'
            f'<div class="subtitle">{escape(subtitle)}</div></div>')


def card(r, colour):
    mark, extra_style = "", ""
    if r.get("cancelled") is not None:
        mark, extra_style, colour = f"❌ CANCELLED: {r['cancelled']}", "opacity:.6;", "#ef4444"
    elif r.get("extra"):
        mark = f"⭐ {r['kind']}"
    return (f'<div class="slot" style="border-color:{colour};{extra_style}">'
            f'<div class="time">{escape(r["start"])} - {escape(r["end"])}</div>'
            f'<div class="course">{escape(r["course"])}</div>'
            f'<small>{escape(r["room"])} · {escape(r["teacher"])}</small>'
            f'<div class="time">{escape(mark)}</div></div>')


def week(classes):
    """A column for each day, a card for each class."""
    columns = ""
    for day, name in DAY_NAMES.items():
        colour = DAY_COLOURS[day]
        slots = "".join(
            card(r, colour) for r in sorted(classes, key=lambda r: r["start"]) if r["day"] == day)
        columns += (f'<div class="day"><div class="dayname" style="background:{colour}">{name}</div>'
                    f'{slots or "<div class=free>No classes</div>"}</div>')
    return f'<div class="week">{columns}</div>'
