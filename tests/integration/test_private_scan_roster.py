"""Independent private roster pins over disposable reviewed scan identities."""

from dataclasses import replace
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input, private_scan_roster as roster
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_plan import _write
from test_private_scan_owned_journey import owned_scan  # noqa: F401
from test_private_scan_serving_journey import scan, serving  # noqa: F401

_GENERATION = 17
_REFUSAL = "^private scan roster refused$"


@pytest.fixture
def approved(owned_scan, tmp_path):  # noqa: F811
    session = owned_scan.serving
    pages = (session.chosen, session.other)
    parent = tmp_path / "roster"
    parent.mkdir(mode=0o700)
    path = parent / "approved.json"
    expected = dict(kind="reviewed-scan-roster-v1", generation=_GENERATION, pages=[
        dict(
            revision_id=page.revision.revision_id,
            scope_fingerprint=page.work.scope_fingerprint,
            page_number=page.work.binding.page_number,
            image_id=page.work.binding.image_ref.image_id,
            manifest_id=page.manifest_id,
            work_key=page_work_key(page.work),
        )
        for page in pages
    ])
    raw = json.dumps(expected, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return SimpleNamespace(
        path=path, pin=_write(path, raw, mode=0o400), raw=raw, expected=expected,
        pages=pages, conflicting=session.scan.pages[2],
    )


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded roster check reached an unrelated operation")


def test_exact_ordered_roster_and_checked_reader(approved, monkeypatch):
    end = monotonic() + 10.0
    calls = []
    read = roster.checked_file._read_checked

    def observe(path, cutoff, cap, refusal):
        assert path == str(approved.path) and cutoff is end and cap == 32768
        calls.append(path)
        return read(path, cutoff, cap, refusal)

    monkeypatch.setattr(roster.checked_file, "_read_checked", observe)
    monkeypatch.setattr(OriginalStore, "read_verified", _unexpected)
    monkeypatch.setattr(Store, "load", _unexpected)
    raw = roster.scan_roster_bytes(approved.pages, generation=_GENERATION, end=end)
    assert raw == approved.raw and calls == []
    assert roster.check_scan_roster(
        str(approved.path), approved.pin, approved.pages, generation=_GENERATION, end=end,
    )
    assert calls == [str(approved.path)]


@pytest.mark.parametrize("change", ["order", "generation", "manifest", "work", "image"])
def test_valid_changed_identity_does_not_match(approved, change):
    end = monotonic() + 10.0
    first, second = approved.pages
    generation = _GENERATION
    if change == "order":
        pages = (second, first)
    elif change == "generation":
        pages = approved.pages
        generation += 1
    elif change == "manifest":
        pages = (replace(first, manifest_id="a" * 64), second)
    elif change == "work":
        work = replace(first.work, producer_fingerprint="sha256:" + "b" * 64)
        pages = (replace(first, work=work), second)
    else:
        binding = replace(first.work.binding, png_sha256="b" * 64)
        pages = (replace(first, work=replace(first.work, binding=binding)), second)
    assert roster.scan_roster_bytes(pages, generation=generation, end=end) != approved.raw
    assert not roster.check_scan_roster(
        str(approved.path), approved.pin, pages, generation=generation, end=end,
    )


@pytest.mark.parametrize(
    "change", ["duplicate", "coordinate", "revision", "scope", "source", "bad-page", "foreign"],
)
def test_invalid_page_identities_refuse_before_file_read(approved, monkeypatch, change):
    end = monotonic() + 10.0
    first, second = approved.pages
    if change == "duplicate":
        pages = (first, first)
    elif change == "coordinate":
        binding = replace(first.work.binding, png_sha256="c" * 64)
        pages = (first, replace(first, work=replace(first.work, binding=binding)))
        assert pages[0].work.binding.image_ref.image_id != pages[1].work.binding.image_ref.image_id
    elif change == "revision":
        pages = (first, approved.conflicting)
    elif change == "scope":
        pages = (replace(first, work=replace(first.work, scope_fingerprint="sha256:" + "a" * 64)),)
    elif change == "source":
        source = first.revision.source
        forged = source.model_copy(update={"access_labels": list(source.access_labels)})
        pages = (replace(first, revision=first.revision.model_copy(update={"source": forged})),)
    elif change == "bad-page":
        forged = replace(first.work.binding)
        object.__setattr__(forged, "page_number", True)
        pages = (replace(first, work=replace(first.work, binding=forged)),)
    else:
        pages = (object(), second)
    monkeypatch.setattr(roster.checked_file, "_read_checked", _unexpected)
    with pytest.raises(ValueError, match=_REFUSAL) as caught:
        roster.scan_roster_bytes(pages, generation=_GENERATION, end=end)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert not roster.check_scan_roster(
        str(approved.path), approved.pin, pages, generation=_GENERATION, end=end,
    )


@pytest.mark.parametrize(
    "case", ["missing", "replacement", "noncanonical", "oversize", "link", "pin"],
)
def test_checked_file_and_pin_refusals(approved, monkeypatch, case):
    path, pin = approved.path, approved.pin
    if case == "missing":
        path.unlink()
    elif case == "replacement":
        other = path.with_name("replacement.json")
        _write(other, approved.raw + b"\n")
        other.replace(path)
    elif case == "noncanonical":
        path.unlink()
        pin = _write(path, json.dumps(approved.expected, indent=2).encode())
    elif case == "oversize":
        path.unlink()
        pin = _write(path, approved.raw.ljust(32769, b" "))
    elif case == "link":
        other = path.with_name("target.json")
        path.rename(other)
        path.symlink_to(other)
    else:
        pin = approved.pin.upper()
        monkeypatch.setattr(roster.checked_file, "_read_checked", _unexpected)
    assert not roster.check_scan_roster(
        str(path), pin, approved.pages, generation=_GENERATION, end=monotonic() + 10.0,
    )


def test_generation_and_page_limits(approved, monkeypatch):
    end = monotonic() + 10.0
    first = approved.pages[0]
    # Other identities exercise the shape bound without reading any page records.
    pages = tuple(replace(
        first, work=replace(first.work, binding=replace(first.work.binding, page_number=number)),
    ) for number in range(1, 34))
    raw = roster.scan_roster_bytes(pages[:32], generation=2**53 - 1, end=end)
    assert len(raw) <= 32768 and len(json.loads(raw)["pages"]) == 32
    assert roster.scan_roster_bytes((first,), generation=1, end=end)
    monkeypatch.setattr(roster.checked_file, "_read_checked", _unexpected)
    for roster_pages, generation in (
        (pages, 1), ((), 1), ([first], 1), ((first,), True),
        ((first,), 0), ((first,), 1.0), ((first,), 2**53),
    ):
        with pytest.raises(ValueError, match=_REFUSAL):
            roster.scan_roster_bytes(roster_pages, generation=generation, end=end)
        assert not roster.check_scan_roster(
            str(approved.path), approved.pin, roster_pages, generation=generation, end=end,
        )


def test_original_end_is_checked_before_read_and_after_release(approved, monkeypatch):
    clock = SimpleNamespace(now=100.0)
    monkeypatch.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr(roster.checked_file, "_read_checked", _unexpected)
    for end in (100.0, 130.1, 110, float("inf"), float("nan")):
        with pytest.raises(ValueError, match=_REFUSAL):
            roster.scan_roster_bytes(approved.pages, generation=_GENERATION, end=end)
        assert not roster.check_scan_roster(
            str(approved.path), approved.pin, approved.pages, generation=_GENERATION, end=end,
        )

    encode = roster._json

    def encode_at_cutoff(value):
        clock.now = 110.0
        return encode(value)

    with monkeypatch.context() as late:
        late.setattr(roster, "_json", encode_at_cutoff)
        with pytest.raises(ValueError, match=_REFUSAL):
            roster.scan_roster_bytes(approved.pages, generation=_GENERATION, end=110.0)
    clock.now = 100.0

    def read_at_cutoff(path, end, cap, refusal):
        clock.now = end
        return approved.raw

    monkeypatch.setattr(roster.checked_file, "_read_checked", read_at_cutoff)
    assert not roster.check_scan_roster(
        str(approved.path), approved.pin, approved.pages, generation=_GENERATION, end=110.0,
    )


@pytest.mark.parametrize("phase", ["encode", "read"])
def test_nonordinary_interruption_keeps_identity(approved, monkeypatch, phase):
    end = monotonic() + 10.0
    interruption = KeyboardInterrupt("synthetic roster interruption")

    def interrupt(*args):
        raise interruption

    if phase == "encode":
        monkeypatch.setattr(roster, "_page_identity", interrupt)
        with pytest.raises(KeyboardInterrupt) as caught:
            roster.scan_roster_bytes(approved.pages, generation=_GENERATION, end=end)
        assert caught.value is interruption
    else:
        monkeypatch.setattr(roster.checked_file, "_read_checked", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        roster.check_scan_roster(
            str(approved.path), approved.pin, approved.pages, generation=_GENERATION, end=end,
        )
    assert caught.value is interruption
