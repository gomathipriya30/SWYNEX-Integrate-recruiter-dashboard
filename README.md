# Task 03: Integrate Recruiter Dashboard (synthetic practice data)

## Purpose
A recruiter dashboard for a simulated recruitment portal. It has **status filters** and a
**recruiter review screen**, and it is integrated with the application API from Task 02: the dashboard
and the API share one data store and one status-change function, so the workflow rules from Task 01 are
enforced in a single place. All data is synthetic.

## Tools
- VS Code and PowerShell (Windows)
- Python 3.9 or newer
- Flask (see `requirements.txt`)
- A web browser (the pages are plain HTML and CSS, no JavaScript, no external files)

## Setup and run
From the project root folder:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/app.py
```

Open `http://127.0.0.1:5000/dashboard`. Stop the server with `Ctrl+C`.

If PowerShell blocks the activate script, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

## Run the automated tests
```
python tests/run_tests.py
```
The expected last line is `Summary: 15/15 passed`. The script writes `validation/logs/test-run.txt`
and `validation/validation-template.csv`.

## What the dashboard does
| Screen | Address | What it shows |
|---|---|---|
| Dashboard | `/dashboard` | Status summary cards (All, Open, Pending, Closed), filters, and the application table |
| Review screen | `/dashboard/review/<id>` | Application details, the decisions the current role may take, and the review history |

**Status filters.** Filter by `status`, `role` and `reviewer_role`, alone or combined. The summary cards
are also links that filter by status. The page shows "Showing N of 24 applications". When nothing matches,
an empty state with a "Clear filters" button is shown. An invalid filter value (for example
`status=archived`) returns HTTP 400 with a message instead of being ignored.

**Recruiter review screen.** Shows the application fields and the actions allowed for the current role,
taken from the Task 01 workflow. A recruiter sees buttons such as "Move to pending" and "Close
application". A viewer, and anyone looking at a closed application, sees a notice and no buttons. Each
change is recorded in the review history.

**Viewing as.** The header switch (recruiter or viewer) sets the `actor` value in the address. It
simulates who is using the screen and is not real login.

## Status rules (from Task 01)
| From | To | recruiter | viewer |
|---|---|---|---|
| open | pending | Yes | No |
| pending | open | Yes | No |
| pending | closed | Yes | No |
| open | closed | Yes | No |
| closed | any | No | No |

A transition that is not in the table returns **409**. A transition that exists but the role may not
perform returns **403**.

## API (carried over from Task 02)
| Method | Path | What it does |
|---|---|---|
| GET | `/applications` | List applications (filters `status`, `role`, `reviewer_role`) |
| GET | `/applications/<id>` | Read one application |
| POST | `/applications` | Create an application (server assigns the id, status starts as `open`) |
| PATCH | `/applications/<id>/status` | Change status (header `X-Actor-Role`) |

Changes made through the API appear on the dashboard, and changes made on the dashboard are visible through
the API (tests T13 and T14). The 11 API tests from Task 02 were also run against this version and passed.

## Project structure
```
SWYNEX-Integrate-recruiter-dashboard/
├── baseline/                   output of earlier tasks, copied unchanged
│   ├── workflow.json           Task 01 states and permitted transitions
│   ├── schema.json             Task 01 record schema
│   └── task02_app.py           Task 02 API, the starting point for this task
├── data/
│   ├── original/               supplied inputs, never edited
│   │   ├── practice-data.csv
│   │   ├── data-dictionary.csv
│   │   ├── validation-template.csv
│   │   └── mock-input.json
│   └── working/
│       └── practice-data.csv   working copy that the app loads
├── src/
│   ├── app.py                  API and dashboard
│   ├── templates/              base, dashboard, review and error pages
│   └── static/style.css
├── tests/
│   └── run_tests.py            automated validation
├── validation/
│   ├── validation-template.csv completed test results
│   └── logs/
│       ├── test-run.txt
│       ├── test-run-screenshot-part1.png
│       ├── test-run-screenshot-part2.png
│       ├── dashboard-all-screenshot.png
│       ├── dashboard-filter-screenshot.png
│       ├── dashboard-empty-state-screenshot.png
│       ├── review-recruiter-screenshot.png
│       ├── review-after-change-screenshot.png
│       └── review-viewer-screenshot.png
├── CHANGES.md                  original-to-output workflow
├── requirements.txt
└── README.md
```

## Inputs (all synthetic)
- `data/original/practice-data.csv`: 24 records, 5 fields (`application_id`, `role`, `status`,
  `submitted_date`, `reviewer_role`). Status counts: open 9, pending 10, closed 5.
- `data/original/data-dictionary.csv`: field meanings.
- `data/original/mock-input.json`: the same 24 records as JSON. The app reads the CSV; I checked that the
  JSON and CSV contain identical records.
- `baseline/`: my Task 01 and Task 02 output, reused as the starting point.

## Assumptions
- Roles, statuses and permitted transitions are exactly those of Task 01.
- The default "Viewing as" role is `recruiter`. A viewer has read-only access.
- The review screen offers only the transitions the current role is allowed to make.
- Invalid filter values are reported as an error, not silently ignored.
- If the data file is missing, empty or contains an invalid row, the app refuses to start instead of
  silently dropping data.

## Limitations
- Data is kept in memory. Changes and the review history are lost when the server stops, and the CSV file is
  never modified. Records from the CSV start with an empty history.
- The "Viewing as" switch is not authentication. Anyone can change `actor` in the address. There is no
  login and no CSRF protection, because the app is a local exercise.
- `submitted_date` holds placeholders such as "Submitted Date 1", although the data dictionary says ISO
  date/time. I flagged this (the review screen labels it as a placeholder) and did not change the data, so
  dates cannot be sorted or filtered.
- No pagination, search or sorting. Each filter accepts one exact value.
- Runs on Flask's development server, one process only.

## Validation results
| ID | Case | Result |
|---|---|---|
| T01 | Normal: dashboard lists 24 records, cards 9 / 10 / 5 | PASS |
| T02 | Empty input file stops startup | PASS |
| T03 | Viewer cannot close an application from the review screen (403) | PASS |
| T04 | Filter status=pending shows 10 rows | PASS |
| T05 | Combined filters (open + viewer) show 3 rows | PASS |
| T06 | Filters with no match show the empty state | PASS |
| T07 | Invalid filter value returns 400 | PASS |
| T08 | Recruiter sees the allowed actions for an open application | PASS |
| T09 | Viewer sees a read-only review screen | PASS |
| T10 | Recruiter moves an application to pending, counts update | PASS |
| T11 | Closed application has no actions and cannot be reopened (409) | PASS |
| T12 | Unknown application returns 404 | PASS |
| T13 | A change made through the API appears on the dashboard | PASS |
| T14 | An application created through the API appears on the dashboard | PASS |
| T15 | Startup with invalid data is refused | PASS |

Evidence: `validation/validation-template.csv` (expected, observed and evidence for every test),
`validation/logs/test-run.txt`, and the screenshots in `validation/logs/`.
