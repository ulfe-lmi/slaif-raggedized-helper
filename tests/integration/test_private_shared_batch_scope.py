"""Explicitly shared authority across private document-batch preparations."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import private_document_batch_owner as batch
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.provenance_records import Restrictions
from test_contextualization_command_input import _write_private
from test_private_document_batch_group import _prepare, _refused, documents  # noqa: F401


class StringAlias(str):
    pass


def _prepared_authority(cases):
    approval = cases[0][3]
    return authority.read_approved_serving_annotation_authority(
        approval.authority_path, approval.authority_sha256, time.monotonic() + 10.0,
    )


def _assert_request(request, prepared, shared, store):
    assert prepared.authority is shared
    assert request.grants is request.builder._grants is shared.grants
    assert request.restrictions is request.builder._restrictions is shared.restrictions
    assert request.store is store
    assert request.policy_observation is prepared.policy_observation
    assert prepared.policy_observation() == shared.policy


def test_single_and_group_preparations_share_exact_scope_across_bound_operations(
    documents, monkeypatch,  # noqa: F811
):
    approval = documents[0][3]
    reads, borrows = [], []
    actual_read = authority.read_approved_serving_annotation_authority

    def read(path, pin, end):
        result = actual_read(path, pin, end)
        reads.append((path, pin, end, result))
        return result

    monkeypatch.setattr(authority, "read_approved_serving_annotation_authority", read)
    monkeypatch.setattr(batch, "read_approved_serving_annotation_authority", read)
    end = time.monotonic() + 20.0
    with Store._open_existing(documents[0][0][1], end=end) as store:
        def borrow(until):
            borrows.append(until)
            return store

        first = _prepare(documents[:1], borrow, end=end)
        shared = first.authority
        default = _prepare(documents[1:], borrow, end=end)
        assert default.authority == shared and default.authority is not shared
        assert default.requests[0].grants is not shared.grants
        assert default.requests[0].restrictions is not shared.restrictions

        second = batch.prepare_document_batch_owner(
            *documents[1][0], approval=documents[1][3], borrow_store=borrow, end=end,
            shared_authority=shared,
        )
        group = _prepare(documents, borrow, end=end, shared_authority=shared)
        assert len(borrows) == 4 and all(until is end for until in borrows)
        assert len(reads) == 8
        assert all(path == approval.authority_path and pin == approval.authority_sha256
                   and until is end and current == shared for path, pin, until, current in reads)
        assert all(current is not shared for _, _, _, current in reads[4:])

        _assert_request(first.requests[0], first, shared, store)
        _assert_request(second.request, second, shared, store)
        for request in group.requests:
            _assert_request(request, group, shared, store)

        operation_end = time.monotonic() + 40.0
        for prepared, requests in ((second, (second.request,)), (group, group.requests)):
            before = len(reads)
            rebound = batch.bind_document_batch_operation(prepared, operation_end=operation_end)
            assert rebound.policy_observation is not prepared.policy_observation
            after = (rebound.request,) if type(rebound) is batch.PreparedDocumentBatchOwner else (
                rebound.requests
            )
            for original, request in zip(requests, after, strict=True):
                assert request.builder is original.builder and request.target is original.target
                _assert_request(request, rebound, shared, store)
            assert len(reads) == before + 1 + len(requests)
            assert all(until < operation_end for _, _, until, _ in reads[before:])
        assert not store._closed


@pytest.mark.parametrize("case", [
    "wrong-path", "same-bytes-new-path", "pin", "authority-type", "grants-type",
    "grants-value", "nested-grants-type", "restrictions-type", "restrictions-value",
    "null-restrictions", "template", "policy", "runtime", "path-type", "changed-file",
])
def test_shared_authority_mismatches_refuse_before_job_or_borrow(
    documents, monkeypatch, tmp_path, case,  # noqa: F811
):
    shared = _prepared_authority(documents)
    approval = documents[0][3]
    path = Path(approval.authority_path)
    if case == "wrong-path":
        shared = replace(shared, _path=str(tmp_path / "elsewhere"))
    elif case == "same-bytes-new-path":
        other = _write_private(tmp_path / "other", "approval.json", path.read_bytes())
        assert other != approval.authority_path
        assert sha256(Path(other).read_bytes()).hexdigest() == approval.authority_sha256
        approval = replace(approval, authority_path=other)
    elif case == "pin":
        shared = replace(shared, _expected_sha256="0" * 64)
    elif case == "authority-type":
        shared = object()
    elif case == "grants-type":
        shared = replace(shared, grants=shared.grants.model_dump())
    elif case == "grants-value":
        shared = replace(shared, grants=shared.grants.model_copy(update={"corpora": ("other",)}))
    elif case == "nested-grants-type":
        alias = StringAlias(shared.grants.corpora[0])
        shared = replace(shared, grants=shared.grants.model_copy(update={"corpora": (alias,)}))
    elif case == "restrictions-type":
        shared = replace(shared, restrictions=shared.restrictions.model_dump())
    elif case == "restrictions-value":
        shared = replace(shared, restrictions=Restrictions(schema_version=1))
    elif case == "null-restrictions":
        shared = replace(shared, restrictions=None)
    elif case == "template":
        shared = replace(shared, template_id="other-template")
    elif case == "policy":
        shared = replace(shared, policy="sha256:" + "0" * 64)
    elif case == "runtime":
        shared = replace(shared, runtime=None)
    elif case == "path-type":
        shared = replace(shared, _path=StringAlias(shared._path))
    else:
        path.write_bytes(b"{}")

    def unexpected(*args, **kwargs):
        pytest.fail("the refused authority reached job preparation")

    monkeypatch.setattr(batch, "prepare_serving_document_job", unexpected)
    _refused(documents[:1], approvals=(approval,), shared_authority=shared)


@pytest.mark.parametrize("change", ["file", "equal-scope-replacement"])
def test_shared_authority_drift_at_borrow_refuses_and_preserves_caller_store(
    documents, change,  # noqa: F811
):
    shared = _prepared_authority(documents)
    end = time.monotonic() + 20.0
    trace = []
    with Store._open_existing(documents[0][0][1], end=end) as store:
        def borrow(until):
            if change == "file":
                path = Path(shared._path)
                path.write_bytes(b"{}")
                trace.append((until, path.read_bytes()))
            else:
                previous = shared.grants
                current = previous.model_copy()
                object.__setattr__(shared, "grants", current)
                trace.append((until, previous, shared.grants))
            return store

        _refused(documents, borrow, end=end, shared_authority=shared)
        (observed,) = trace
        assert observed[0] is end and not store._closed
        if change == "file":
            assert observed[1] == b"{}"
        else:
            assert observed[1] == observed[2] and observed[1] is not observed[2]
