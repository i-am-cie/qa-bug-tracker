"""Data models and controlled vocabularies for the bug tracker."""

from dataclasses import dataclass, field

SEVERITIES = ("blocker", "critical", "major", "minor", "trivial")
PRIORITIES = ("p1", "p2", "p3", "p4")
STATUSES = ("open", "in-progress", "resolved", "closed", "reopened")

# Allowed forward/backward status transitions.
TRANSITIONS = {
    "open": {"in-progress", "reopened"},
    "in-progress": {"resolved", "open"},
    "resolved": {"closed", "reopened"},
    "closed": set(),
    "reopened": {"open", "in-progress"},
}


def _validate(kind: str, value: str, allowed: tuple[str, ...]) -> str:
    if value not in allowed:
        raise ValueError(f"invalid {kind}: {value!r}; allowed: {', '.join(allowed)}")
    return value


@dataclass
class Bug:
    """A single defect record.

    ``__test__ = False`` keeps pytest from collecting the dataclass itself.
    """

    __test__ = False

    bug_id: str
    title: str
    severity: str = "major"
    priority: str = "p3"
    status: str = "open"
    reporter: str = ""
    assignee: str = ""
    description: str = ""
    labels: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.bug_id or not self.bug_id.strip():
            raise ValueError("bug_id must be non-empty")
        if not self.title or not self.title.strip():
            raise ValueError("title must be non-empty")
        _validate("severity", self.severity, SEVERITIES)
        _validate("priority", self.priority, PRIORITIES)
        _validate("status", self.status, STATUSES)
