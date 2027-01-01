"""The held launch roster rechecks private bytes, inputs and live approval."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_scan_roster as roster
from slaif_raggedized_helper import private_scan_selection as selection
from test_private_citation_source import _write_private
from test_private_scan_selection import (
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    selected,  # noqa: F401
    serving,  # noqa: F401
)


def test_held_current_preserves_file_and_review_counts(selected, monkeypatch):  # noqa: F811
    _, pages, approved, options, reviews = selected
    end = options["end"]
    events = []
    real_read = roster.checked_file._read_checked
    real_canonical = selection.scan_roster_bytes

    def read(path, cutoff, *args):
        assert path is approved.path and cutoff is end
        events.append("read")
        return real_read(path, cutoff, *args)

    def canonical(*args, **kwargs):
        events.append("canonical")
        return real_canonical(*args, **kwargs)

    def review(page, cutoff):
        events.append("review")
        return approved.authorize_review(page, cutoff)

    monkeypatch.setattr(roster.checked_file, "_read_checked", read)
    monkeypatch.setattr(selection, "scan_roster_bytes", canonical)
    held = selection._hold_scan_selection(
        replace(approved, authorize_review=review), pages, end=end,
    )
    assert events == ["canonical"] and reviews == []
    for _ in range(3):
        assert held(end) is True
    assert events == ["canonical"] + ["read", "review", "review", "read"] * 3
    assert reviews == [(page, end) for page in pages] * 3


@pytest.mark.parametrize("case", [
    "changed-file", "changed-pin", "changed-page", "first-read-drift", "last-read-drift",
    "last-review-page", "last-review-callback", "late-read", "interrupt", "revoked",
])
def test_held_current_refuses_stale_inputs_and_preserves_interrupt(
    selected, monkeypatch, case,  # noqa: F811
):
    _, pages, approved, options, reviews = selected
    end = options["end"]
    reads = []
    interruption = KeyboardInterrupt("synthetic roster review interruption")
    real_read = roster.checked_file._read_checked

    def change_page():
        object.__setattr__(pages[0].work.binding, "png_sha256", "0" * 64)

    def read(path, cutoff, *args):
        raw = real_read(path, cutoff, *args)
        reads.append(cutoff)
        if case == "first-read-drift" or (case == "last-read-drift" and len(reads) == 2):
            change_page()
        if case == "late-read":
            clock = SimpleNamespace(monotonic=lambda: end)
            monkeypatch.setattr(context_command_input, "time", clock)
        return raw

    def review(page, cutoff):
        result = approved.authorize_review(page, cutoff)
        if page is pages[-1]:
            if case == "last-review-page":
                change_page()
            if case == "last-review-callback":
                object.__setattr__(reference, "authorize_review", approved.authorize_review)
            if case == "interrupt":
                raise interruption
            if case == "revoked":
                return False
        return result

    reference = replace(approved, authorize_review=review)
    held = selection._hold_scan_selection(reference, pages, end=end)
    monkeypatch.setattr(roster.checked_file, "_read_checked", read)
    if case == "changed-file":
        replacement = Path(reference.path).with_name("replacement.json")
        _write_private(replacement, b"synthetic roster replacement")
        replacement.replace(reference.path)
    if case == "changed-pin":
        object.__setattr__(reference, "expected_sha256", "0" * 64)
    if case == "changed-page":
        change_page()
    if case == "interrupt":
        with pytest.raises(KeyboardInterrupt) as caught:
            held(end)
        assert caught.value is interruption
    else:
        assert held(end) is False
    expected_reads = 0 if case in ("changed-pin", "changed-page") else (
        2 if case == "last-read-drift" else 1
    )
    assert reads == [end] * expected_reads
    assert reviews == ([(page, end) for page in pages] if case in (
        "last-read-drift", "last-review-page", "last-review-callback", "interrupt", "revoked",
    ) else [])
