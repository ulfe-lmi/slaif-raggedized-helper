"""Structural page checks preserve reviewed lookup callback boundaries."""

from copy import deepcopy
from dataclasses import replace

import pytest

from slaif_raggedized_helper import private_visual_lookup as lookup
from slaif_raggedized_helper.schema import Capability
from test_private_visual_lookup import _REFUSED, _search, _unexpected
from test_private_visual_lookup import page, retained, reviewed  # noqa: F401


class _Lookalike(str):
    pass


@pytest.mark.parametrize(("path", "name", "replacement"), [
    ((), "manifest_id", "a" * 64),
    (("work",), "producer_fingerprint", "sha256:" + "a" * 64),
    (("work", "binding"), "page_number", True),
    (("work", "binding"), "renderer_fingerprint", "changed"),
    (("work", "model"), "name", "changed"),
    (("work", "model"), "revision", "changed"),
    (("work", "model"), "adapter", "changed"),
    (("work", "model"), "declared_capabilities", frozenset({Capability.TEXT})),
    (("work", "model"), "declared_capabilities", frozenset({"vision"})),
    (("work", "model"), "extra", "additional field"),
    (("revision",), "schema_version", True),
    (("revision",), "blob", "a" * 64),
    (("revision", "source"), "processing_approved", 1),
    (("revision", "source"), "relative_path", "changed.pdf"),
    (("revision", "source"), "access_labels", ("other",)),
    (("revision", "source"), "access_labels", (_Lookalike("staff"),)),
    (("revision", "source"), "extra", "additional field"),
])
def test_pin_rejects_structural_drift(reviewed, path, name, replacement):  # noqa: F811
    pin = lookup._pin_reviewed_pages((reviewed,))
    assert pin() is True
    target = reviewed
    for part in path:
        target = getattr(target, part)
    if hasattr(target, "__dict__"):
        vars(target)[name] = replacement
    else:
        object.__setattr__(target, name, replacement)
    assert pin() is False


def test_pin_rejects_equal_replacement_record(reviewed):  # noqa: F811
    pin = lookup._pin_reviewed_pages((reviewed,))
    copied = deepcopy(reviewed.work)
    assert copied == reviewed.work and copied is not reviewed.work
    object.__setattr__(reviewed, "work", copied)
    assert pin() is False


@pytest.mark.parametrize("target", ["original", "callback"])
def test_nested_callback_drift_refuses_before_read(page, reviewed, monkeypatch, target):  # noqa: F811
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    calls = []

    def authorize(pages, end):
        calls.append(end)
        assert pages[0] is not reviewed
        assert pages[0].revision.source is not reviewed.revision.source
        candidate = reviewed if target == "original" else pages[0]
        vars(candidate.revision.source)["access_labels"] = (_Lookalike("staff"),)
        return True

    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (reviewed,), authorize)
    assert len(calls) == 1


def test_callback_copy_must_initially_match(page, reviewed, monkeypatch):  # noqa: F811
    copies = []

    def copy_pages(pages):
        copied = deepcopy(pages)
        copies.append(copied)
        if len(copies) == 2:
            return (replace(copied[0], manifest_id="a" * 64),)
        return copied

    monkeypatch.setattr(lookup, "deepcopy", copy_pages)
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (reviewed,), _unexpected)


def test_lookup_checks_live_approvals_without_rebuilding_identities(
    page, reviewed, monkeypatch,  # noqa: F811
):
    calls, identities = [], []
    actual_identity = lookup._page_identity

    def identify(candidate):
        identities.append(candidate)
        return actual_identity(candidate)

    def authorize(pages, end):
        calls.append((pages, end))
        return True

    monkeypatch.setattr(lookup, "_page_identity", identify)
    hit, = _search(page, (reviewed,), authorize)
    assert hit.manifest_id == reviewed.manifest_id
    assert len(calls) == 5
    assert all(pages is calls[0][0] and end is calls[0][1] for pages, end in calls)
    assert len(identities) == 2
    assert identities[0] is reviewed and identities[1] is calls[0][0][0]
