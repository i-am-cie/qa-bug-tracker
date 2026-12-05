"""Deterministic bug ledger: state machine, deduplication and aggregation."""

from collections import defaultdict

from .model import Bug, SEVERITIES, STATUSES, TRANSITIONS


def normalize_title(title: str) -> str:
    """Lowercase and strip every whitespace run so spacing variants match."""
    return "".join(title.lower().split())


class Tracker:
    """In-memory defect ledger with validation-free ordering and grouping."""

    def __init__(self) -> None:
        self._bugs: dict[str, Bug] = {}

    def add(self, bug: Bug) -> Bug:
        if bug.bug_id in self._bugs:
            raise ValueError(f"duplicate bug id: {bug.bug_id}")
        self._bugs[bug.bug_id] = bug
        return bug

    def get(self, bug_id: str) -> Bug:
        return self._bugs[bug_id]

    def all(self) -> list[Bug]:
        return list(self._bugs.values())

    def transition(self, bug_id: str, to_status: str) -> Bug:
        """Move a bug to another status if the state machine allows it."""
        bug = self.get(bug_id)
        allowed = TRANSITIONS.get(bug.status, set())
        if to_status not in allowed:
            raise ValueError(
                f"cannot move {bug.status!r} -> {to_status!r} for {bug_id}"
            )
        bug.status = to_status
        return bug

    def duplicates(self) -> dict[str, list[str]]:
        """Group bug ids whose normalized title and severity collide."""
        groups: dict[str, list[str]] = defaultdict(list)
        for bug in self._bugs.values():
            key = f"{normalize_title(bug.title)}|{bug.severity}"
            groups[key].append(bug.bug_id)
        return {k: v for k, v in groups.items() if len(v) > 1}

    def by_status(self) -> dict[str, list[Bug]]:
        groups: dict[str, list[Bug]] = defaultdict(list)
        for bug in self._bugs.values():
            groups[bug.status].append(bug)
        return dict(groups)

    def by_severity(self) -> dict[str, list[Bug]]:
        groups: dict[str, list[Bug]] = defaultdict(list)
        for bug in self._bugs.values():
            groups[bug.severity].append(bug)
        return {sev: groups.get(sev, []) for sev in SEVERITIES}

    def by_assignee(self) -> dict[str, list[Bug]]:
        groups: dict[str, list[Bug]] = defaultdict(list)
        for bug in self._bugs.values():
            owner = bug.assignee.strip() or "(unassigned)"
            groups[owner].append(bug)
        return dict(groups)

    def open_bugs(self) -> list[Bug]:
        return [
            b
            for b in self._bugs.values()
            if b.status in ("open", "in-progress", "reopened")
        ]

    def blocking(self) -> list[Bug]:
        """High-severity bugs that are not yet closed."""
        return [
            b
            for b in self._bugs.values()
            if b.severity in ("blocker", "critical") and b.status != "closed"
        ]

    def counts(self) -> dict[str, int]:
        counts = {status: 0 for status in STATUSES}
        for bug in self._bugs.values():
            counts[bug.status] += 1
        counts["total"] = len(self._bugs)
        return counts
