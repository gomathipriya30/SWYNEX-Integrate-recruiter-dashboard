# Changes: original to output (Task 03)

## Original inputs (unchanged)
Stored in `data/original/`: practice-data.csv, data-dictionary.csv, validation-template.csv,
mock-input.json. All data is synthetic. These files were never edited.

## Baseline from earlier tasks (unchanged copies)
- `baseline/workflow.json` and `baseline/schema.json`: Task 01 output, as used by the Task 02 API.
- `baseline/task02_app.py`: the Task 02 API, kept as the reference for what changed.

## Working copy
`data/working/practice-data.csv` is an identical copy of the original. The app loads this file into
memory. No values were changed, and the app never writes to the file.

## Data issue found (not changed)
`submitted_date` contains placeholders ("Submitted Date 1" to "Submitted Date 5"), but the data dictionary
describes it as ISO date/time. The values were flagged and not replaced. The review screen shows the
value as supplied with a note that it is a placeholder.

## Check on the second input
`mock-input.json` and `practice-data.csv` hold the same 24 records. The app uses the CSV.

## What changed from the Task 02 app to the Task 03 app
| Area | Task 02 | Task 03 |
|---|---|---|
| Status change logic | Inside the PATCH endpoint | Moved into one shared function used by both the API and the dashboard |
| API endpoints | List, read, create, change status | Same endpoints, same behaviour (the 11 Task 02 tests also pass on this version) |
| Dashboard | None | New pages: dashboard with status filters, and the recruiter review screen |
| Review history | None | New: each status change is recorded and shown on the review screen |
| Files | `src/app.py` | `src/app.py` plus `src/templates/` and `src/static/style.css` |

## What the app does with the input
1. Reads `data/working/practice-data.csv`.
2. Refuses to start if the file is missing, empty, has no records, or a row breaks the schema.
3. Serves the 24 records from memory through the dashboard and the API.
4. Status changes and review history exist only while the server runs.

## Outputs produced
- `src/app.py`, `src/templates/`, `src/static/style.css` (the dashboard)
- `tests/run_tests.py` (automated validation, 15 tests)
- `validation/validation-template.csv` (completed by the test script, not typed by hand)
- `validation/logs/test-run.txt` and screenshots
- `requirements.txt`, `README.md`, `CHANGES.md`
