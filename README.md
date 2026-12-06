# SmartSlot
AI timetable generator for the School of Computing (Fall 2026 data).

## How to open and run (VS Code)
1. Unzip the folder.
2. VS Code -> File -> Open Folder -> choose the `smartslot` folder (the one that contains main.py).
3. Press F5 (or the Run button) and pick "Run SmartSlot (main.py)".
   Or open the terminal (Ctrl + `) and type:  python main.py
4. Tests: pick "Run tests" in the same menu, or type:  python -m unittest discover tests

No packages to install. Python 3.8 or newer is enough.

## Folder map
- data/            CSV inputs. Edit these to change classes, rooms, walking times.
- src/loader.py    reads and validates the CSV files
- src/scoring.py   clashes, gaps, impossible walks -> one score
- main.py          audits the old timetable (our baseline)
- tests/           bad-input tests

## Fill these in when you have them
- data/walking_times.csv   -> walking_minutes column (from your friend's map)
- data/rooms.csv           -> capacity column
- data/groups.csv          -> students column

## Next files we will add
- src/baseline.py   first-free-slot timetable
- src/solver.py     backtracking, then hill climbing
- src/assistant.py  question answering
