"""Tests for the bug model, state machine and tracker aggregation."""

import pytest

from qa_bug_tracker.model import Bug
from qa_bug_tracker.tracker import Tracker


def make_tracker() -> Tracker:
    tracker = Tracker()
    tracker.add(Bug("B-1", "Login button missing", severity="critical",
                    assignee="alice"))
    tracker.add(Bug("B-2", "Cart total wrong", severity="major",
                    assignee="alice"))
    tracker.add(Bug("B-3", "Avatar upload fails", severity="minor",
                    assignee="bob"))
    return tracker


def test_bug_defaults():
    bug = Bug("B-1", "Crash on save")
    assert bug.severity == "major"
    assert bug.priority == "p3"
    assert bug.status == "open"
    assert bug.labels == []


def test_bug_rejects_empty_id():
    with pytest.raises(ValueError):
        Bug("  ", "Title")


def test_bug_rejects_empty_title():
    with pytest.raises(ValueError):
        Bug("B-1", "")


def test_bug_rejects_invalid_severity():
    with pytest.raises(ValueError):
        Bug("B-1", "Title", severity="urgent")


def test_bug_rejects_invalid_priority():
    with pytest.raises(ValueError):
        Bug("B-1", "Title", priority="p9")


def test_bug_rejects_invalid_status():
    with pytest.raises(ValueError):
        Bug("B-1", "Title", status="fixed")


def test_add_and_get():
    tracker = make_tracker()
    assert tracker.get("B-2").title == "Cart total wrong"
    assert len(tracker.all()) == 3


def test_add_duplicate_id_rejected():
    tracker = make_tracker()
    with pytest.raises(ValueError):
        tracker.add(Bug("B-1", "Another one"))


def test_valid_transition():
    tracker = make_tracker()
    tracker.transition("B-1", "in-progress")
    tracker.transition("B-1", "resolved")
    assert tracker.get("B-1").status == "resolved"


def test_invalid_transition_rejected():
    tracker = make_tracker()
    with pytest.raises(ValueError):
        tracker.transition("B-1", "closed")


def test_reopen_from_resolved():
    tracker = make_tracker()
    tracker.transition("B-2", "in-progress")
    tracker.transition("B-2", "resolved")
    tracker.transition("B-2", "reopened")
    assert tracker.get("B-2").status == "reopened"


def test_duplicates_detect_normalized_titles():
    tracker = Tracker()
    tracker.add(Bug("B-1", "Login fails"))
    tracker.add(Bug("B-2", "  Login   Fails "))
    # Different severity does not collide.
    tracker.add(Bug("B-3", "Login fails", severity="minor"))
    dup = tracker.duplicates()
    flattened = [item for ids in dup.values() for item in ids]
    assert "B-1" in flattened and "B-2" in flattened
    assert "B-3" not in flattened


def test_by_status_counts():
    tracker = make_tracker()
    tracker.transition("B-2", "in-progress")
    tracker.transition("B-2", "resolved")
    grouped = tracker.by_status()
    assert len(grouped["open"]) == 2
    assert len(grouped["resolved"]) == 1


def test_by_severity_keeps_all_levels():
    tracker = make_tracker()
    grouped = tracker.by_severity()
    assert grouped["critical"][0].bug_id == "B-1"
    assert grouped["blocker"] == []


def test_by_assignee_groups_unassigned():
    tracker = Tracker()
    tracker.add(Bug("B-1", "One", assignee="alice"))
    tracker.add(Bug("B-2", "Two"))
    grouped = tracker.by_assignee()
    assert [b.bug_id for b in grouped["alice"]] == ["B-1"]
    assert [b.bug_id for b in grouped["(unassigned)"]] == ["B-2"]


def test_open_bugs_excludes_closed():
    tracker = make_tracker()
    tracker.transition("B-3", "in-progress")
    tracker.transition("B-3", "resolved")
    tracker.transition("B-3", "closed")
    open_ids = [b.bug_id for b in tracker.open_bugs()]
    assert open_ids == ["B-1", "B-2"]


def test_blocking_excludes_closed_critical():
    tracker = make_tracker()
    tracker.transition("B-1", "in-progress")
    tracker.transition("B-1", "resolved")
    tracker.transition("B-1", "closed")
    assert tracker.blocking() == []


def test_counts():
    tracker = make_tracker()
    tracker.transition("B-2", "in-progress")
    tracker.transition("B-2", "resolved")
    counts = tracker.counts()
    assert counts["total"] == 3
    assert counts["open"] == 2
    assert counts["resolved"] == 1
    assert counts["closed"] == 0
