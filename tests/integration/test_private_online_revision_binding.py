"""Private operator-prepared canonical revision binding witnesses
(objective 014, PAR-014-SOURCE-REVISION-PROVENANCE-A).

One owned synthetic journey: an actual approved original admitted into
the existing private ``OriginalStore`` over the real creation path,
then the one private fixed-end preparation over the fixed existing-only
open, the nominal verified descriptor and the exact backing bytes under
the trusted finite read cap, and the existing provenance catalog
builder's owned revision Scope.  The bounded controls - a foreign store
or revision shape, an unknown or altered descriptor, an over-cap blob,
an observed deadline crossing and a fault in the final end observation
- keep the one fixed content-free refusal, and the store stays current
and reusable after every refusal.
All synthetic and offline: no live store, deployment, service or model
work.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import json
import os
import time

import pytest

from slaif_raggedized_helper import private_online_revision_binding as prv
from slaif_raggedized_helper import provenance_records as pr
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import (
    MAX_ORIGINAL,
    AdmissionError,
    OriginalStore,
    Source,
    parse_manifest,
)

DATA = "H\u00f1e\u0301\nvrstica \u2013 revised original body v2".encode("utf-8")
EXPECTED_LABELS = ("label-a", "label-b")


def _source(data, **changes):
    values = dict(
        logical_id="doc-1",
        relative_path="a",
        display_uri="urn:fixture",
        corpus="corpus-a",
        access_labels=list(reversed(EXPECTED_LABELS)),
        processing_approved=True,
        redistribution_rights="prohibited",
        media_type="text/plain",
        size=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        title="Synthetic title",
        language="sl",
        product="fixture",
        version="v1",
        date="2026-01-02",
        authority="fixture authority",
    )
    values.update(changes)
    return parse_manifest(
        json.dumps(dict(schema_version=1, sources=[values])).encode()
    ).sources[0]


def _make_store(tmp_path):
    # The existing private store with one actual approved original over
    # the real creation path; the creation store is closed before the
    # private preparation opens it through the fixed existing-only
    # path.
    root = tmp_path / "input"
    root.mkdir()
    (root / "a").write_bytes(DATA)
    store = OriginalStore(tmp_path / "store")
    revision = store.admit(root, _source(DATA))
    store.close()
    return revision


def _fixed_refusal(excinfo):
    error = excinfo.value
    assert type(error) is AdmissionError
    assert error.args == ("revision binding refused",)
    assert error.__cause__ is None and error.__context__ is None
    return error


def _counts():
    return dict(open=0, read=0, read_args=[], read_digests=[])


def _install_counting(monkeypatch, counts):
    real_open = OriginalStore._open_existing
    real_read = OriginalStore.read_verified

    def open_witness(cls, root, *, end):
        counts["open"] += 1
        return real_open.__func__(cls, root, end=end)

    def read_witness(self, revision_id, *, max_bytes):
        counts["read"] += 1
        counts["read_args"].append((revision_id, max_bytes))
        revision, blob = real_read(self, revision_id, max_bytes=max_bytes)
        counts["read_digests"].append(hashlib.sha256(blob).hexdigest())
        return revision, blob

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(open_witness))
    monkeypatch.setattr(OriginalStore, "read_verified", read_witness)
    return read_witness


def test_preparation_verified_descriptor_and_owned_scope(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    # The trusted read cap exactly at the admitted size: the exact
    # backing bytes verified internally under the cap.
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    # One fixed existing-only open and one verified read under the
    # exact requested revision and cap, with the exact backing digest.
    assert counts["open"] == 1
    assert counts["read"] == 1
    assert counts["read_args"] == [(revision.revision_id, len(DATA))]
    assert counts["read_digests"] == [hashlib.sha256(DATA).hexdigest()]
    # The bounded record: the exact verified original descriptor and
    # its owned revision Scope.
    assert type(binding) is prv.RevisionBinding
    assert binding.revision == revision
    scope = binding.scope
    assert type(scope) is pr.Scope
    assert scope.document_id == "doc-1"
    assert scope.revision_id == revision.revision_id
    assert scope.corpus == "corpus-a"
    assert scope.version == "v1"
    assert scope.labels == EXPECTED_LABELS
    assert scope.processing_approved is True
    assert scope.redistribution_rights == "prohibited"
    # The verified descriptor matches the requested revision with the
    # exact admitted source identity.
    assert binding.revision.revision_id == revision.revision_id
    assert binding.revision.source.logical_id == "doc-1"
    assert binding.revision.source.size == len(DATA)
    assert binding.revision.source.sha256 == hashlib.sha256(DATA).hexdigest()
    assert binding.revision.blob == binding.revision.source.sha256
    # The result carries the existing provenance data and excludes the
    # literal original body: the surface is exactly the bounded
    # descriptor and the owned Scope, and the exact body bytes appear
    # nowhere on either record.
    assert {field.name for field in dataclasses.fields(binding)} == {"revision", "scope"}
    for record in (binding.revision, binding.scope):
        assert DATA not in record.model_dump_json().encode("utf-8")
    assert repr(binding) == "RevisionBinding(<redacted>)"
    # The factory cannot confer authority.
    with pytest.raises(AdmissionError) as excinfo:
        prv.RevisionBinding(revision, scope)
    _fixed_refusal(excinfo)
    # The current store ownership is preserved: the store is unchanged
    # and reusable under a fresh trusted end with a cap above the size.
    again = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA) + 1,
        end=time.monotonic() + 20.0,
    )
    assert again.revision == revision
    assert again.scope == scope
    assert counts["open"] == 2
    assert counts["read"] == 2


def test_preparation_read_cap_boundary_and_shapes(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)

    def _refuse(**overrides):
        args = dict(read_cap=len(DATA), end=time.monotonic() + 20.0)
        args.update(overrides)
        with pytest.raises(AdmissionError) as excinfo:
            prv._prepare_revision_binding_fixed_end(
                str(tmp_path / "store"), revision.revision_id, **args
            )
        _fixed_refusal(excinfo)

    # An over-cap blob refuses under the trusted read cap, inside the
    # opened store.
    _refuse(read_cap=len(DATA) - 1)
    _refuse(read_cap=0)
    # The malformed cap refuses before any store work.
    _refuse(read_cap=-1)
    _refuse(read_cap=MAX_ORIGINAL + 1)
    _refuse(read_cap=2.0)
    _refuse(read_cap=True)
    _refuse(read_cap="64")
    _refuse(read_cap=None)
    # Only the two over-cap refusals entered the store; no malformed
    # cap reached any store work.
    assert counts["open"] == 2
    assert counts["read"] == 2


def test_preparation_foreign_store_refusals(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)

    def _refuse(root, expect_open):
        before = counts["open"]
        with pytest.raises(AdmissionError) as excinfo:
            prv._prepare_revision_binding_fixed_end(
                root,
                revision.revision_id,
                read_cap=len(DATA),
                end=time.monotonic() + 20.0,
            )
        _fixed_refusal(excinfo)
        assert counts["open"] == before + expect_open
        assert counts["read"] == 0

    # A foreign root: a directory without the exact private layout, a
    # missing root, the wrong root mode and a file in place of the
    # exact child directory.
    _refuse(str(tmp_path), 1)
    _refuse(str(tmp_path / "missing"), 1)
    store_root = tmp_path / "store"
    os.chmod(store_root, 0o755)
    try:
        _refuse(str(store_root), 1)
    finally:
        os.chmod(store_root, 0o700)
    laid = tmp_path / "laid"
    laid.mkdir(mode=0o700)
    (laid / "blobs").write_bytes(b"")
    (laid / "revisions").mkdir(mode=0o700)
    _refuse(str(laid), 1)
    # The non-string root refuses before any store work.
    _refuse(12, 0)
    _refuse(None, 0)
    _refuse(tmp_path / "store", 0)


def test_preparation_revision_shape_refusals(tmp_path, monkeypatch):
    _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)

    def _refuse(value):
        with pytest.raises(AdmissionError) as excinfo:
            prv._prepare_revision_binding_fixed_end(
                str(tmp_path / "store"),
                value,
                read_cap=len(DATA),
                end=time.monotonic() + 20.0,
            )
        _fixed_refusal(excinfo)

    # Bounded but noncanonical revision shapes and the wrong types
    # refuse before any store work.
    _refuse("")
    _refuse("sha256:" + "0" * 63)
    _refuse("sha256:" + "0" * 65)
    _refuse("sha256:" + "g" * 64)
    _refuse("SHA256:" + "0" * 64)
    _refuse("sha256:" + "0" * 64 + " ")
    _refuse(12)
    _refuse(None)
    assert counts["open"] == 0
    assert counts["read"] == 0


def test_preparation_end_refusals(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    now = time.monotonic()

    def _refuse(end, expect_open):
        before = counts["open"]
        with pytest.raises(AdmissionError) as excinfo:
            prv._prepare_revision_binding_fixed_end(
                str(tmp_path / "store"),
                revision.revision_id,
                read_cap=len(DATA),
                end=end,
            )
        _fixed_refusal(excinfo)
        assert counts["open"] == before + expect_open
        assert counts["read"] == 0

    # The exact type and finiteness refuse before any store work...
    _refuse(20, 0)
    _refuse("20.0", 0)
    _refuse(None, 0)
    _refuse(True, 0)
    _refuse(float("nan"), 0)
    _refuse(float("inf"), 0)
    _refuse(float("-inf"), 0)
    # ...while the already-crossed end and the end beyond the existing
    # whole-request ceiling refuse inside the fixed existing-only open.
    _refuse(now - 1.0, 1)
    _refuse(now + 125.0, 1)

    # The shape refusal is final before the release observation: an
    # interruption of the release clock cannot replace the fixed
    # refusal on an already refused shape.
    monkeypatch.setattr(prv, "time", _FaultClock(KeyboardInterrupt()))
    _refuse(20, 0)
    # The release clock does not run at all on the refused shape,
    # while the staged success path takes exactly one release
    # observation.
    clock = _CountingClock()
    monkeypatch.setattr(prv, "time", clock)
    _refuse("20.0", 0)
    assert clock.calls == 0
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    assert binding.revision == revision
    assert clock.calls == 1


def test_preparation_unknown_and_altered_descriptor(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    store_root = str(tmp_path / "store")
    record_path = tmp_path / "store" / "revisions" / revision.revision_id[7:]
    blob_path = tmp_path / "store" / "blobs" / revision.blob
    record_bytes = record_path.read_bytes()
    blob_bytes = blob_path.read_bytes()
    assert blob_bytes == DATA

    def _refuse_store_level(**overrides):
        before = (counts["open"], counts["read"])
        args = dict(read_cap=len(DATA), end=time.monotonic() + 20.0)
        args.update(overrides)
        with pytest.raises(AdmissionError) as excinfo:
            prv._prepare_revision_binding_fixed_end(
                store_root, args.pop("revision_id", revision.revision_id), **args
            )
        _fixed_refusal(excinfo)
        assert (counts["open"], counts["read"]) == (before[0] + 1, before[1] + 1)

    # An unknown canonical descriptor: the store is opened and the
    # verified read refuses.
    _refuse_store_level(revision_id="sha256:" + "e" * 64)
    # An altered record: the foreign blob, the foreign revision
    # identity and the unparseable record each refuse at the nominal
    # store verification.
    for altered in (dict(blob="0" * 64), dict(revision_id="sha256:" + "f" * 64)):
        record = json.loads(record_bytes)
        record.update(altered)
        record_path.write_bytes(
            json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
        )
        _refuse_store_level()
    record_path.write_bytes(b'{"schema_version":2}')
    _refuse_store_level()
    record_path.write_bytes(record_bytes)
    # An altered backing byte: the verified digest no longer agrees.
    blob_path.write_bytes(DATA + b"!")
    _refuse_store_level()
    blob_path.write_bytes(blob_bytes)
    # The unapproved descriptor with its own matching identity passes
    # the nominal store verification and keeps the existing catalog
    # builder's approval gate as the refusal.
    unapproved = json.loads(record_bytes)
    unapproved["source"]["processing_approved"] = False
    unapproved["revision_id"] = fingerprint(
        {
            "version": 1,
            "kind": "source-revision",
            "source": Source.model_validate(unapproved["source"]).model_dump(),
        }
    )
    unapproved_path = tmp_path / "store" / "revisions" / unapproved["revision_id"][7:]
    unapproved_path.write_bytes(
        json.dumps(unapproved, sort_keys=True, separators=(",", ":")).encode()
    )
    _refuse_store_level(revision_id=unapproved["revision_id"])
    unapproved_path.unlink()
    # The current store ownership is preserved across every alteration
    # and restoration: the same store is unchanged and reusable under
    # a fresh trusted end.
    binding = prv._prepare_revision_binding_fixed_end(
        store_root,
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    assert binding.revision == revision
    assert binding.scope.revision_id == revision.revision_id


class _CutClock:
    """Deterministic test-only monotonic: real until the cut flips,
    then a fixed offset far past the original preparation end."""

    def __init__(self, offset=3600.0):
        self._offset = offset
        self._past = False

    def flip(self):
        self._past = True

    def monotonic(self):
        if self._past:
            return time.monotonic() + self._offset
        return time.monotonic()

    def __getattr__(self, name):
        return getattr(time, name)


class _FaultClock:
    """Deterministic test-only monotonic that raises the carried fault
    on the final original-end observation."""

    def __init__(self, fault):
        self._fault = fault

    def monotonic(self):
        raise self._fault

    def __getattr__(self, name):
        return getattr(time, name)


class _CountingClock:
    """Deterministic test-only monotonic that counts the release
    observations while delegating everything else to the real clock."""

    def __init__(self):
        self.calls = 0

    def monotonic(self):
        self.calls += 1
        return time.monotonic()

    def __getattr__(self, name):
        return getattr(time, name)


def test_preparation_observed_deadline_crossing(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    read_witness = _install_counting(monkeypatch, counts)
    cut = _CutClock()
    monkeypatch.setattr(sa, "time", cut)
    # The crossing is observed after the fixed existing-only open
    # completed, before the verified descriptor leaves: the cut flips
    # at exactly the open-to-read boundary.

    def cut_read(self, revision_id, *, max_bytes):
        cut.flip()
        return read_witness(self, revision_id, max_bytes=max_bytes)

    monkeypatch.setattr(OriginalStore, "read_verified", cut_read)
    before = (counts["open"], counts["read"])
    with pytest.raises(AdmissionError) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    _fixed_refusal(excinfo)
    # The store was opened and the verified read entered before the
    # observed crossing refused it.
    assert (counts["open"], counts["read"]) == (before[0] + 1, before[1] + 1)
    # The current store ownership is preserved across the observed
    # crossing: the same store is unchanged and reusable under a fresh
    # trusted end after the refusal.
    monkeypatch.setattr(OriginalStore, "read_verified", read_witness)
    monkeypatch.setattr(sa, "time", time)
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    assert binding.revision == revision
    assert counts["open"] == before[0] + 2
    assert counts["read"] == before[1] + 2


def test_preparation_close_time_cutoff_withholds_result(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    read_witness = _install_counting(monkeypatch, counts)
    cut = _CutClock()
    monkeypatch.setattr(prv, "time", cut)

    # The crossing is observed after the verified read and the one
    # owned close, at the final original-end check after assembly and
    # cleanup: the cut flips at exactly the read-to-close boundary.
    def cut_after_read(self, revision_id, *, max_bytes):
        outcome = read_witness(self, revision_id, max_bytes=max_bytes)
        cut.flip()
        return outcome

    monkeypatch.setattr(OriginalStore, "read_verified", cut_after_read)
    with pytest.raises(AdmissionError) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    _fixed_refusal(excinfo)
    # The exact backing bytes were verified internally under the cap
    # before the close-time cutoff withheld the staged result.
    assert counts["open"] == 1
    assert counts["read"] == 1
    assert counts["read_args"] == [(revision.revision_id, len(DATA))]
    assert counts["read_digests"] == [hashlib.sha256(DATA).hexdigest()]
    # The store is unchanged and reusable under a fresh trusted end
    # after the close-time cutoff.
    monkeypatch.setattr(OriginalStore, "read_verified", read_witness)
    monkeypatch.setattr(prv, "time", time)
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    assert binding.revision == revision


def test_preparation_final_observation_fault(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)

    # An ordinary fault in the final original-end observation, after
    # assembly and the one owned close, stays inside the ordinary
    # normalization boundary: the same fixed refusal, with no payload
    # as cause or context.
    monkeypatch.setattr(prv, "time", _FaultClock(OSError()))
    with pytest.raises(AdmissionError) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    _fixed_refusal(excinfo)
    # The exact backing bytes were verified internally under the cap
    # before the faulting observation withheld the staged result.
    assert counts["open"] == 1
    assert counts["read"] == 1
    assert counts["read_args"] == [(revision.revision_id, len(DATA))]
    assert counts["read_digests"] == [hashlib.sha256(DATA).hexdigest()]

    # A non-Exception interruption of the final observation keeps its
    # identity through the ordinary boundary.
    interrupt = KeyboardInterrupt()
    monkeypatch.setattr(prv, "time", _FaultClock(interrupt))
    with pytest.raises(KeyboardInterrupt) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    assert excinfo.value is interrupt
    assert counts["open"] == 2
    assert counts["read"] == 2

    # The store is unchanged and reusable under a fresh trusted end
    # after the observation faults.
    monkeypatch.setattr(prv, "time", time)
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    assert binding.revision == revision
    assert counts["open"] == 3
    assert counts["read"] == 3


def test_preparation_interruption_and_cleanup_fault(tmp_path, monkeypatch):
    revision = _make_store(tmp_path)
    counts = _counts()
    _install_counting(monkeypatch, counts)

    # The non-Exception interruption propagates by identity through
    # the one owned close.
    interrupt = KeyboardInterrupt()

    def interrupt_read(self, revision_id, *, max_bytes):
        raise interrupt

    monkeypatch.setattr(OriginalStore, "read_verified", interrupt_read)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    assert excinfo.value is interrupt
    assert counts["open"] == 1
    # The original interruption keeps its identity even when the
    # cleanup also reports an ordinary error: the fixed refusal is
    # never released over it.
    interrupt = KeyboardInterrupt()
    counts_before = counts["open"]

    def fault_close(self):
        raise AdmissionError("store close refused")

    monkeypatch.setattr(OriginalStore, "close", fault_close)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    assert excinfo.value is interrupt
    assert counts["open"] == counts_before + 1
    # An ordinary failure with an ordinary cleanup fault releases the
    # one fixed refusal, not the close error.
    monkeypatch.setattr(OriginalStore, "close", fault_close)

    def ordinary_fail_read(self, revision_id, *, max_bytes):
        raise ValueError

    monkeypatch.setattr(OriginalStore, "read_verified", ordinary_fail_read)
    with pytest.raises(AdmissionError) as excinfo:
        prv._prepare_revision_binding_fixed_end(
            str(tmp_path / "store"),
            revision.revision_id,
            read_cap=len(DATA),
            end=time.monotonic() + 20.0,
        )
    _fixed_refusal(excinfo)
    assert counts["open"] == counts_before + 2


@pytest.fixture
def held_binding_world(tmp_path):
    input_root = tmp_path / "input"
    input_root.mkdir()
    root = tmp_path / "store"
    builder = OriginalStore(root)
    revisions = []
    try:
        for index, body in enumerate((DATA, b"other approved original", b"")):
            name = f"src-{index}"
            (input_root / name).write_bytes(body)
            revisions.append(builder.admit(input_root, _source(
                body, logical_id=name, relative_path=name,
            )))
    finally:
        builder.close()
    end = time.monotonic() + 20.0
    held = OriginalStore._open_existing(str(root), end=end)
    try:
        yield held, end, tuple(sorted(revisions, key=lambda revision: revision.revision_id))
    finally:
        held.close()


def _view_for(revisions):
    roster = []
    for revision in revisions:
        scope, = pr.catalog((revision,))
        scope_digest = fingerprint({
            "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
        })[7:]
        roster.append((revision.revision_id, scope_digest))
    return prv.selection.StartupSelectionSourceView("sha256:" + "a" * 64, 1, tuple(roster))


def _held_batch(held, view, end, cap):
    return prv._prepare_held_revision_bindings(
        held, view, "sha256:" + "a" * 64, 1, aggregate_read_cap=cap, end=end,
    )


def test_held_batch_uses_exact_aggregate_body_budget_and_keeps_caller_store(
    held_binding_world, monkeypatch,
):
    held, end, revisions = held_binding_world
    view = _view_for(revisions)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    total = sum(revision.source.size for revision in revisions)
    prepared = _held_batch(held, view, end, total)
    assert type(prepared) is dict
    assert list(prepared) == [revision.revision_id for revision in revisions]
    remaining = total
    expected_caps = []
    for revision in revisions:
        binding = prepared[revision.revision_id]
        assert type(binding) is prv.RevisionBinding
        assert binding.revision == revision
        assert (binding.scope,) == pr.catalog((revision,))
        expected_caps.append((revision.revision_id, remaining))
        remaining -= revision.source.size
    assert remaining == 0 and counts["read_args"] == expected_caps
    assert counts["open"] == 0 and held._closed is False and held._end is end

    empty, = (revision for revision in revisions if revision.source.size == 0)
    empty_map = _held_batch(held, _view_for((empty,)), end, 0)
    assert empty_map[empty.revision_id].revision == empty
    assert counts["read_args"][-1] == (empty.revision_id, 0)


def test_held_batch_withholds_map_on_one_byte_over_or_last_scope_mismatch(
    held_binding_world, monkeypatch,
):
    held, end, revisions = held_binding_world
    nonempty = tuple(revision for revision in revisions if revision.source.size)
    view = _view_for(nonempty)
    total = sum(revision.source.size for revision in nonempty)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    with pytest.raises(AdmissionError) as error:
        _held_batch(held, view, end, total - 1)
    _fixed_refusal(error)
    assert counts["read_args"] == [
        (nonempty[0].revision_id, total - 1),
        (nonempty[1].revision_id, nonempty[1].source.size - 1),
    ]
    last_id, digest = view.revisions[-1]
    mismatched = ("1" if digest.startswith("0") else "0") + digest[1:]
    view = dataclasses.replace(view, revisions=(*view.revisions[:-1], (last_id, mismatched)))
    with pytest.raises(AdmissionError) as error:
        _held_batch(held, view, end, total)
    _fixed_refusal(error)
    assert counts["read_digests"][-2:] == [revision.blob for revision in nonempty]
    assert counts["read_args"][-1] == (last_id, nonempty[1].source.size)
    assert held._closed is False


@pytest.mark.parametrize(
    "case", ("foreign", "snapshot", "generation", "order", "shape", "overflow"),
)
def test_held_batch_refuses_foreign_roster_before_original_reads(
    held_binding_world, monkeypatch, case,
):
    held, end, revisions = held_binding_world
    view = _view_for(revisions)
    if case == "foreign":
        view = view.revisions
    elif case == "snapshot":
        view = dataclasses.replace(view, snapshot_id="sha256:" + "b" * 64)
    elif case == "generation":
        view = dataclasses.replace(view, generation=True)
    elif case == "order":
        view = dataclasses.replace(view, revisions=tuple(reversed(view.revisions)))
    elif case == "shape":
        view = dataclasses.replace(view, revisions=([*view.revisions[0]],))
    else:
        view = dataclasses.replace(view, revisions=view.revisions * 43)
    counts = _counts()
    _install_counting(monkeypatch, counts)
    with pytest.raises(AdmissionError) as error:
        _held_batch(held, view, end, MAX_ORIGINAL)
    _fixed_refusal(error)
    assert counts["read_args"] == [] and held._closed is False


def test_held_batch_interrupted_scope_catalog_clears_read_frame(held_binding_world, monkeypatch):
    held, end, revisions = held_binding_world
    view = _view_for(revisions)
    interrupt = KeyboardInterrupt()
    real_catalog = prv.catalog

    def interrupted_catalog(group):
        if group[0].revision_id == revisions[-1].revision_id:
            raise interrupt
        return real_catalog(group)

    monkeypatch.setattr(prv, "catalog", interrupted_catalog)
    with pytest.raises(KeyboardInterrupt) as error:
        _held_batch(held, view, end, MAX_ORIGINAL)
    assert error.value is interrupt and held._closed is False
    traceback = error.value.__traceback__
    frames = {}
    while traceback is not None:
        frames[traceback.tb_frame.f_code.co_name] = traceback.tb_frame.f_locals
        traceback = traceback.tb_next
    for name in ("originals", "view", "bindings", "binding", "row"):
        assert frames["_prepare_held_revision_bindings"][name] is None
    for name in ("originals", "verified", "binding", "revision"):
        assert frames["_read_held_binding"][name] is None
