"""qa-bug-tracker: deterministic defect ledger helpers for QA work.

Pure Python standard library only. Includes a validated bug model, a status
state machine, duplicate detection, aggregation by status / severity /
assignee and a Markdown report renderer.
"""

from . import model, report, tracker

__version__ = "0.1.0"

__all__ = ["model", "tracker", "report", "__version__"]
