# Colombia Energy Model: Agent Rules

## Project goal
Build a clean, documented dataset for an energy system model of Colombia (PyPSA / linopy).
Phase 1 is data only: find, download, check and clean the inputs. No optimisation yet.

## How to work
- Work through TASKS.md from top to bottom. Pick the first unchecked task, finish it, tick it, move on.
- Commit after every finished task with a clear message (e.g. "T03: hourly demand 2019-2024 cleaned").
- Keep going until every task is done or you are blocked. Do not stop after one task.
- If blocked (missing access, unclear choice with big consequences), write it under "Blocked" in TASKS.md, skip to the next task you can do, and mention it in your next update.
- Never invent data. If a source is missing or unreliable, say so.

## Decision log (most important)
For every non-trivial choice, add an entry to DECISIONS.md:
- What you chose
- Which alternatives you considered
- Why you chose this one (data quality, coverage, licence, resolution, effort)
- What would make you change it later
Write it so Sebastian can learn from it, short and concrete.

## Progress messages
After each finished task, send a short update (max 3 lines):
1. What is done
2. Anything surprising or worth checking
3. What comes next
No long reports.

## Data standards
- Time resolution: hourly, in local time (UTC-5, Colombia has no DST), timestamps also stored in UTC.
- Units: MW for power, MWh for energy, capacity factors as 0-1.
- Raw downloads go to data/raw/ and are never edited. Cleaned files go to data/clean/.
- Every dataset gets a short entry in data/SOURCES.md: source, URL, licence, date downloaded, coverage, known issues.
- Cleaning steps live in scripts (src/), not by hand, so they can be rerun.
- Flag gaps, outliers and duplicates instead of silently fixing them; document every fill method.

## Code
- Python, pandas, plain scripts. Keep dependencies in requirements.txt.
- Small functions, one script per data source.
