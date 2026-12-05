# qa-bug-tracker

Offline, deterministic defect ledger for QA work. Pure Python standard
library — no database, no API keys, no third-party runtime dependency.

Part of the QA helper toolkit:

- [qa-data-factory](https://github.com/i-am-cie/qa-data-factory) — test data, validators, boundary values, masking
- [qa-coverage-matrix](https://github.com/i-am-cie/qa-coverage-matrix) — requirement-to-case coverage
- **qa-bug-tracker** — defect ledger, state machine, duplicates, aggregation
- [qa-report-parser](https://github.com/i-am-cie/qa-report-parser) — JUnit/pytest report parsing

## Features

- **Validated bug model** — controlled severity (`blocker` / `critical` / `major` / `minor` / `trivial`), priority (`p1`–`p4`) and status vocabulary; empty id/title rejected.
- **Status state machine** — explicit allowed transitions (`open → in-progress → resolved → closed`, reopen paths included); illegal moves raise `ValueError`.
- **Duplicate detection** — titles normalized (lowercase, whitespace removed) and grouped together with severity.
- **Aggregation** — group by status, severity or assignee; open list, blocking/critical list, status counts.
- **Markdown report** — overview counts, severity table, blocking items and open bugs.

## Install

No install required for use: add `src/` to `PYTHONPATH`, or install in editable mode.

```bash
pip install -r requirements-dev.txt   # pytest only, for tests
```

## Quick start

```python
from qa_bug_tracker.model import Bug
from qa_bug_tracker.tracker import Tracker
from qa_bug_tracker.report import render_markdown

tracker = Tracker()
tracker.add(Bug("B-1", "Paywall blocks checkout", severity="blocker",
                assignee="alice"))
tracker.transition("B-1", "in-progress")

print(render_markdown(tracker))
```

## Layout

```
src/qa_bug_tracker/
  model.py    # Bug dataclass, vocabularies, transitions
  tracker.py  # Tracker: add, transition, duplicates, aggregation
  report.py    # Markdown renderer
tests/
  test_tracker.py
  test_report.py
```

## Tests

```bash
pytest tests/ -q
```

CI runs the same suite on push and pull request to `main` (Ubuntu, Python 3.12).

## License

MIT © 2026 cie
