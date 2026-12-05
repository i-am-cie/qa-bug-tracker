"""Markdown report rendering for the bug tracker."""

from .model import SEVERITIES
from .tracker import Tracker


def render_markdown(tracker: Tracker) -> str:
    bugs = tracker.all()
    lines = ["# Bug Report", ""]

    if not bugs:
        lines += ["No bugs recorded.", ""]
        return "\n".join(lines)

    counts = tracker.counts()
    open_total = counts["open"] + counts["in-progress"] + counts["reopened"]
    lines += [
        "## Overview",
        "",
        f"- Total: {counts['total']}",
        f"- Open: {open_total}",
        f"- Resolved: {counts['resolved']}",
        f"- Closed: {counts['closed']}",
        "",
        "## By severity",
        "",
        "| Severity | Count |",
        "| --- | --- |",
    ]
    for sev in SEVERITIES:
        lines.append(f"| {sev} | {len(tracker.by_severity()[sev])} |")

    blocking = tracker.blocking()
    lines += ["", "## Blocking / Critical", ""]
    if blocking:
        for bug in blocking:
            lines.append(
                f"- [{bug.bug_id}] ({bug.severity}/{bug.priority}) "
                f"{bug.title} — {bug.status}"
            )
    else:
        lines.append("None.")

    open_bugs = tracker.open_bugs()
    lines += ["", "## Open bugs", ""]
    if open_bugs:
        for bug in open_bugs:
            owner = bug.assignee or "unassigned"
            lines.append(
                f"- [{bug.bug_id}] {bug.title} "
                f"({bug.severity}, {bug.status}, @{owner})"
            )
    else:
        lines.append("None.")

    lines.append("")
    return "\n".join(lines)
