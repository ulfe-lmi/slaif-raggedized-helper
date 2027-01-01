"""Offline verified reopen boundaries with disposable synthetic selections."""

from dataclasses import fields, replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_document_reopen as reopen
from slaif_raggedized_helper.context_generation import ANNOTATION_TEMPLATE_ID_V1
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.enriched_retrieval import VerifiedOwnerEvidence
from slaif_raggedized_helper.private_document_batch_owner import PreparedDocumentBatchGroup
from slaif_raggedized_helper.private_document_job_review import DocumentJobReview
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)

_MARKER = "synthetic non-authoritative marker"
_POLICY = "sha256:" + "0" * 64
_MEMBER = "e" * 64


def _write(path, value):
    raw = value if type(value) is bytes else json.dumps(value).encode()
    path.write_bytes(raw)
    path.chmod(0o600)
    return sha256(raw).hexdigest()


@pytest.fixture
def case(tmp_path, monkeypatch):
    tmp_path.chmod(0o700)
    original, derived, first, second = (
        tmp_path / name for name in ("original", "derived", "journal-0", "journal-1")
    )
    for root in (original, derived, first, second):
        root.mkdir(mode=0o700)
    authority_path = tmp_path / "authority"
    authority_sha = _write(authority_path, {
        "schema": 1,
        "grants": {"schema_version": 1, "corpora": ["fixture"], "versions": ["v1"], "labels": []},
        "restrictions": None, "template_id": ANNOTATION_TEMPLATE_ID_V1,
        "policy": _POLICY, "runtime": None,
    })
    rows = []
    targets = []
    for index, journal in enumerate((first, second)):
        chunk = "sha256:" + str(index + 1) * 64
        job = "sha256:" + str(index + 3) * 64
        plan = json.dumps({"fixture": index}).encode()
        stat = journal.stat()
        rows.append(DocumentJobReview(
            chunk, job, plan, sha256(plan).hexdigest(), str(journal),
            stat.st_dev, stat.st_ino, None,
        ))
        targets.append(dict(chunk_id=chunk, journal_root=str(journal), journal_device=stat.st_dev,
                            journal_inode=stat.st_ino))
    input_path = tmp_path / "input"
    input_pin = _write(input_path, {
        "schema": 1,
        "original_root": str(original), "derived_root": str(derived), "bundle_id": "f" * 64,
        "authority_path": str(authority_path), "authority_sha256": authority_sha,
        "model": {"name": "synthetic", "adapter": "gateway-responses", "revision": None,
                  "declared_capabilities": ["text", "json_mode"]},
        "sampling": {"temperature": 0.1, "top_p": None, "max_output_tokens": 64},
        "output_reserve": 64, "native_page_sha256": None, "targets": targets,
    })
    monkeypatch.setattr(reopen.review, "prepare_document_job_review", lambda **args: tuple(rows))
    end = monotonic() + 30.0
    selection = reopen.review_cli._read_selection(str(input_path), input_pin, end)
    line = reopen.review_cli._review_selection(selection, input_pin, end)
    review_pin = sha256((line + "\n").encode()).hexdigest()
    approval_data = []
    pins = []
    for index, row in enumerate(rows):
        approval = {
            "schema": 1, "input_sha256": input_pin, "review_sha256": review_pin,
            "job_id": row.job_id, "plan_sha256": row.plan_sha256,
            "config_path": str(tmp_path / "historical-config-absent"), "config_sha256": "a" * 64,
            "expected_runtime_scope": "runtime", "call_allowance": index,
            "count": {
                "route_identity": "historical-route", "runtime_scope": "runtime",
                "tokenizer_policy": "tokenizer", "template_build_id": "build",
                "context_capacity": 32768, "payload_cap_bytes": 1000, "wire_sha256": "b" * 64,
                "input_tokens": 16,
            },
        }
        path = tmp_path / f"approval-{index}"
        pins.append((str(path), _write(path, approval)))
        approval_data.append(approval)

    trace = []
    store = Store(derived)

    def borrow(until):
        trace.append(("borrow", until))
        return store

    def prepare(original, derived, bundle, chunks, *, approvals, borrow_store, end,
                native_page_sha256):
        trace.append(("prepare", end))
        assert native_page_sha256 is None
        authority = read_approved_serving_annotation_authority(
            str(authority_path), authority_sha, end,
        )
        borrowed = borrow_store(end)
        requests = []
        for chunk, approval in zip(chunks, approvals, strict=True):
            (row,) = (row for row in rows if row.chunk_id == chunk)
            assert approval.job_id == row.job_id
            requests.append(SimpleNamespace(
                target=SimpleNamespace(chunk_id=chunk), journal_root=Path(approval.journal_root),
                plan_bytes=row.plan_bytes, store=borrowed,
            ))
        return PreparedDocumentBatchGroup(authority, authority.bind(end), tuple(requests))

    def reopen_complete(*, target, journal_root, plan_bytes, store):
        trace.append(("complete", target.chunk_id))
        (row,) = (row for row in rows if row.chunk_id == target.chunk_id)
        return (
            SimpleNamespace(chunk_id=row.chunk_id, annotation_digest=_MEMBER, text=_MARKER),
            VerifiedOwnerEvidence(row.job_id, sha256(plan_bytes).hexdigest(), _MEMBER),
        )

    monkeypatch.setattr(reopen, "prepare_document_batch_group", prepare)
    monkeypatch.setattr(reopen.enriched, "_owned_enriched_text_complete", reopen_complete)
    try:
        yield SimpleNamespace(
            args=dict(input_path=str(input_path), input_sha256=input_pin,
                      approval_pins=tuple(pins), borrow_store=borrow, end=end),
            trace=trace, store=store, rows=rows, approval_data=approval_data,
            paths=dict(input=input_path, authority=authority_path, original=original,
                       journal=second, approval=Path(pins[0][0])),
            line=line,
        )
    finally:
        assert not store._closed
        store.close()


@pytest.mark.parametrize("order", [(1, 0), (1,), (0, 1)])
def test_reopens_one_borrow_in_approval_order(case, order):
    args = case.args | {"approval_pins": tuple(case.args["approval_pins"][i] for i in order)}
    batch = reopen.reopen_document_batch(**args)
    expected = tuple(case.rows[i] for i in order)
    assert batch.chunk_ids == tuple(row.chunk_id for row in expected)
    assert tuple(item.job_id for item in batch.approvals) == tuple(row.job_id for row in expected)
    assert batch.evidence == tuple(
        VerifiedOwnerEvidence(row.job_id, row.plan_sha256, _MEMBER) for row in expected
    )
    assert case.trace == [
        ("prepare", args["end"]), ("borrow", args["end"]),
        *(("complete", row.chunk_id) for row in expected),
    ]
    assert [request.store for request in batch.group.requests] == [case.store] * len(expected)
    assert {field.name for field in fields(batch)} == {
        "original_root", "derived_root", "bundle_id", "native_page_sha256",
        "chunk_ids", "approvals", "group", "evidence",
    }
    assert _MARKER not in repr(batch)


@pytest.mark.parametrize("kind", [
    "list", "empty", "over-limit", "malformed", "bad-path", "duplicate-path", "duplicate-job",
    "bad-approval-pin", "bad-input-pin", "bad-review-pin", "bad-plan", "wrong-input",
    "unknown-job", "missing", "extra-field", "elapsed", "bad-end",
])
def test_bad_inputs_refuse_before_borrow(case, kind):
    args = case.args.copy()
    pins = args["approval_pins"]
    if kind == "list":
        args["approval_pins"] = list(pins)
    elif kind == "empty":
        args["approval_pins"] = ()
    elif kind == "over-limit":
        args["approval_pins"] = (pins[0],) * 129
    elif kind == "malformed":
        args["approval_pins"] = ((pins[0][0],),)
    elif kind == "bad-path":
        args["approval_pins"] = (("relative", pins[0][1]),)
    elif kind == "duplicate-path":
        args["approval_pins"] = (pins[0], pins[0])
    elif kind == "duplicate-job":
        pin = _write(Path(pins[1][0]), case.approval_data[0])
        args["approval_pins"] = (pins[0], (pins[1][0], pin))
    elif kind == "bad-approval-pin":
        args["approval_pins"] = ((pins[0][0], "0" * 64),)
    elif kind == "bad-input-pin":
        args["input_sha256"] = "0" * 64
    elif kind == "missing":
        Path(pins[0][0]).unlink()
    elif kind in ("elapsed", "bad-end"):
        args["end"] = 0.0 if kind == "elapsed" else float("inf")
    else:
        changes = {
            "bad-review-pin": {"review_sha256": sha256(case.line.encode()).hexdigest()},
            "bad-plan": {"plan_sha256": "0" * 64},
            "wrong-input": {"input_sha256": "0" * 64},
            "unknown-job": {"job_id": "sha256:" + "0" * 64},
            "extra-field": {"other": True},
        }
        pin = _write(Path(pins[0][0]), case.approval_data[0] | changes[kind])
        args["approval_pins"] = ((pins[0][0], pin),)
    with pytest.raises(reopen.DocumentReopenRefused, match="^private document reopen refused$"):
        reopen.reopen_document_batch(**args)
    assert case.trace == []


@pytest.mark.parametrize("kind", ["input", "approval", "authority", "original", "journal"])
def test_drift_during_complete_withholds_the_batch(case, kind, monkeypatch):
    original = reopen.enriched._owned_enriched_text_complete

    def complete(**kwargs):
        result = original(**kwargs)
        if kwargs["target"].chunk_id == case.rows[-1].chunk_id:
            path = case.paths[kind]
            if kind == "journal":
                path.chmod(0o750)
            elif kind == "original":
                path.rename(path.with_name("old-original"))
                path.mkdir(mode=0o700)
            else:
                _write(path, b"changed")
        return result

    monkeypatch.setattr(reopen.enriched, "_owned_enriched_text_complete", complete)
    with pytest.raises(reopen.DocumentReopenRefused):
        reopen.reopen_document_batch(**case.args)
    assert [name for name, _ in case.trace] == ["prepare", "borrow", "complete", "complete"]


@pytest.mark.parametrize("kind", ["render-target", "job-id", "plan-sha", "member-digest"])
def test_complete_evidence_must_match_selection(case, kind, monkeypatch):
    original = reopen.enriched._owned_enriched_text_complete

    def complete(**kwargs):
        rendered, evidence = original(**kwargs)
        if kind == "render-target":
            rendered.chunk_id = "sha256:" + "0" * 64
        else:
            changes = {
                "job-id": {"job_id": "sha256:" + "0" * 64},
                "plan-sha": {"plan_sha256": "0" * 64},
                "member-digest": {"accepted_member_sha256": "0" * 64},
            }
            evidence = replace(evidence, **changes[kind])
        return rendered, evidence

    monkeypatch.setattr(reopen.enriched, "_owned_enriched_text_complete", complete)
    with pytest.raises(reopen.DocumentReopenRefused):
        reopen.reopen_document_batch(**case.args)
    assert [name for name, _ in case.trace] == ["prepare", "borrow", "complete"]


@pytest.mark.parametrize("fault", [OSError(_MARKER), KeyboardInterrupt(_MARKER)])
def test_second_owner_failure_keeps_caller_custody(case, fault, monkeypatch):
    original = reopen.enriched._owned_enriched_text_complete

    def complete(**kwargs):
        if kwargs["target"].chunk_id == case.rows[-1].chunk_id:
            raise fault
        return original(**kwargs)

    monkeypatch.setattr(reopen.enriched, "_owned_enriched_text_complete", complete)
    if isinstance(fault, Exception):
        with pytest.raises(reopen.DocumentReopenRefused) as caught:
            reopen.reopen_document_batch(**case.args)
        assert _MARKER not in str(caught.value)
        assert caught.value.__cause__ is caught.value.__context__ is None
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            reopen.reopen_document_batch(**case.args)
        assert caught.value is fault
    assert [name for name, _ in case.trace] == ["prepare", "borrow", "complete"]


def test_interrupted_store_borrow_propagates(case):
    fault = KeyboardInterrupt(_MARKER)

    def interrupted(end):
        assert end == case.args["end"]
        raise fault

    with pytest.raises(KeyboardInterrupt) as caught:
        reopen.reopen_document_batch(**(case.args | {"borrow_store": interrupted}))
    assert caught.value is fault
    assert [name for name, _ in case.trace] == ["prepare"]


@pytest.mark.parametrize("kind", ["duplicate-chunk", "wrong-journal", "past-end"])
def test_join_rejects_bad_review_binding(case, monkeypatch, kind):
    if kind == "duplicate-chunk":
        source = case.rows[0]
        case.rows[1] = replace(
            case.rows[1], chunk_id=source.chunk_id, journal_device=source.journal_device,
            journal_inode=source.journal_inode,
        )
    elif kind == "wrong-journal":
        case.rows[0] = replace(case.rows[0], journal_inode=case.rows[0].journal_inode + 1)

    args = case.args.copy()
    selection = reopen.review_cli._read_selection(
        args["input_path"], args["input_sha256"], args["end"],
    )
    line = reopen.review_cli._review_selection(selection, args["input_sha256"], args["end"])
    review_pin = sha256((line + "\n").encode()).hexdigest()
    args["approval_pins"] = tuple(
        (path, _write(Path(path), value | {"review_sha256": review_pin}))
        for (path, _), value in zip(args["approval_pins"], case.approval_data, strict=True)
    )
    if kind == "past-end":
        original = reopen._remaining

        def expired(end):
            return original(0.0 if case.trace else end)

        monkeypatch.setattr(reopen, "_remaining", expired)
    with pytest.raises(reopen.DocumentReopenRefused):
        reopen.reopen_document_batch(**args)
    expected = ["prepare", "borrow"] if kind == "past-end" else []
    assert [name for name, _ in case.trace] == expected


@pytest.mark.parametrize("config_path", [None, [], {}, "relative-config.json"])
def test_historical_config_path_requires_absolute_shape(case, config_path):
    path, _ = case.args["approval_pins"][0]
    pin = _write(Path(path), case.approval_data[0] | {"config_path": config_path})
    args = case.args | {"approval_pins": ((path, pin),)}
    with pytest.raises(reopen.DocumentReopenRefused):
        reopen.reopen_document_batch(**args)
    assert case.trace == []
