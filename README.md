# SmartSlot
AI timetable generator for the School of Computing (Fall 2026 data).

## Setup (once)
    python -m pip install -r requirements.txt

## Commands
| Command | What it does |
|---|---|
| `python main.py` | Audits the old timetable and the baseline |
| `python solve.py` | Makes a new timetable: output/timetable.csv |
| `python experiments.py` | Compares 4 methods (a few minutes): output/results.csv |
| `python add_class.py` | Window to add a class (run solve.py first) |
| `python update.py` | Run after editing the events CSV; moves as little as possible |
| `python assistant.py Mon 10:00` | Ask about your classes |
| `python evaluate_assistant.py` | Keyword baseline vs TF-IDF model |
| `python -m unittest discover tests` | Tests |

`solve.py` starts from scratch. `update.py` keeps the current timetable.

## Method
- **Hard rules:** no teacher, group or room in two places at once; correct room type;
  09:00-17:00, Monday to Friday; times in data/unavailable.csv stay empty.
- **Baseline:** first free day, time and room.
- **Backtracking:** hardest classes first; if stuck, take out only the blocking classes and place them again.
- **Hill climbing:** 1,200,000 random moves and swaps; keep a change if the cost does not go up.
- **Score (lower is better):** student impossible walk 100, gap of 2h or more 50, wasted gap minute 1.
  The solver also penalises teacher impossible walks (100) and group days over 6 hours (100).

## Results, all 610 classes
| Method | Score | Waiting min | Long gaps | Impossible walks (students / teachers) | Heavy days |
|---|---|---|---|---|---|
| Old timetable | 35637.4 | 21120 | 73 | 114 / 37 | 42 |
| Baseline | 29981.5 | 14070 | 46 | 140 / 73 | 49 |
| Backtracking | 20623.8 | 6960 | 19 | 129 / 78 | 97 |
| Hill climbing | 1812.9 | 1980 | 0 | 1 / 1 | 1 |

Single batches (F23 to F26) reach score 0, but then other batches are not using any rooms or
teachers, so that is easier than real life. Use the all-classes row.

## Assistant
TF-IDF + logistic regression: 23/24 (95.8%). Keyword baseline: 16/24 (66.7%).
The example questions were written for this project (with AI help), not collected from students,
and the test set is small.

## Limitations
- Walking times are estimates.
- Room capacities and group sizes are missing, so class size is not checked.
- Teacher availability and prayer/lunch breaks are not included until added to data/unavailable.csv.
- So this is not a fair "better than the university" claim: the real timetable may follow rules we do not know.
- Voice is not included.
