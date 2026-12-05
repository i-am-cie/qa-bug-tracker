"""Tests for the Markdown report renderer."""

from qa_bug_tracker.model import Bug
from qa_bug_tracker.report import render_markdown
from qa_bug_tracker.tracker import Tracker


def test_report_empty():
    report = render_markdown(Tracker())
    assert "No bugs recorded." in report


def test_report_overview_numbers():
    tracker = Tracker()
    tracker.add(Bug("B-1", "Login fails", severity="critical"))
    tracker.add(Bug("B-2", "Cart wrong", severity="major"))
    tracker.transition("B-2", "in-progress")
    tracker.transition("B-2", "resolved")
    report = render_markdown(tracker)
    assert "Total: 2" in report
    assert "Open: 1" in report
    assert "Resolved: 1" in report


def test_report_lists_blocking():
    tracker = Tracker()
    tracker.add(Bug("B-1", "Paywall blocks checkout", severity="blocker"))
    report = render_markdown(tracker)
    assert "B-1" in report
    assert "blocker" in report


def test_report_open_section():
    tracker = Tracker()
    tracker.add(Bug("B-1", "Avatar glitches", assignee="bob"))
    report = render_markdown(tracker)
    assert "Open bugs" in report
    assert "@bob" in report
