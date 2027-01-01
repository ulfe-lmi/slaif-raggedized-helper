"""Ordered review over real synthetic text stores and independently built plans."""

from dataclasses import FrozenInstanceError, fields
from hashlib import sha256
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import private_document_job_review as review
from slaif_raggedized_helper import private_online_serving_document_job as document
from test_contextualization_bundle_inputs import fd_count, namespace
from test_private_document_batch_group import documents  # noqa: F401 - multi-target fixture
from test_private_online_serving_document_annotation import _change_authority


def _targets(cases):
    return tuple(
        (target.chunk_id, approval.journal_root, approval.journal_device, approval.journal_inode)
        for _, target, _, approval in cases
    )


def _review(cases, **overrides):
    args, _, _, approval = cases[0]
    options = dict(
        targets=_targets(cases),
        authority_path=approval.authority_path,
        authority_sha256=approval.authority_sha256,
        model=approval.model,
        sampling=approval.sampling,
        output_reserve=approval.output_reserve,
        end=time.monotonic() + 20.0,
    )
    return review.prepare_document_job_review(*args[:3], **(options | overrides))


def _refused(cases, **overrides):
    with pytest.raises(
        review.DocumentJobReviewRefused, match="^private document job review refused$",
    ) as failure:
        _review(cases, **overrides)
    assert failure.value.__context__ is failure.value.__cause__ is None


def _no_preparation(*_args, **_kwargs):
    pytest.fail("the fixture reached document preparation before review admission")


@pytest.mark.parametrize("shared_journal", [False, True])
def test_review_keeps_caller_order_and_exact_independent_plan_bytes(
    documents, shared_journal, monkeypatch,  # noqa: F811
):
    targets = _targets(documents)
    if shared_journal:
        targets = targets[:1] + ((targets[1][0], *targets[0][1:]),)
    paths = (*documents[0][0][:2], *(row[1] for row in _targets(documents)))
    before = tuple(namespace(root) for root in paths)
    descriptors = fd_count()
    end = time.monotonic() + 20.0
    calls = []
    real_prepare = review.prepare_serving_document_job

    def observe(*args, **kwargs):
        calls.append((args, kwargs))
        return real_prepare(*args, **kwargs)

    monkeypatch.setattr(review, "prepare_serving_document_job", observe)
    result = _review(documents, targets=targets, end=end)
    assert type(result) is tuple and len(result) == len(targets)
    approval = documents[0][3]
    assert [args[3] for args, _ in calls] == [target[0] for target in targets]
    for args, options in calls:
        assert args[:3] == documents[0][0][:3]
        assert options["model"] is approval.model and options["sampling"] is approval.sampling
        assert options["output_reserve"] == approval.output_reserve and options["end"] is end
    for row, (chunk, journal, device, inode), (_, _, plan, _) in zip(
        result, targets, documents, strict=True,
    ):
        assert type(row) is review.DocumentJobReview and not hasattr(row, "__dict__")
        assert tuple(field.name for field in fields(row)) == (
            "chunk_id", "job_id", "plan_bytes", "plan_sha256", "journal_root",
            "journal_device", "journal_inode", "native_page_sha256",
        )
        assert (row.chunk_id, row.journal_root, row.journal_device, row.journal_inode) == (
            chunk, journal, device, inode,
        )
        assert row.job_id == plan.job_id and row.plan_bytes == plan.plan_bytes
        assert row.plan_sha256 == sha256(plan.plan_bytes).hexdigest()
        assert row.native_page_sha256 is None and chunk not in repr(row)
        with pytest.raises(FrozenInstanceError):
            row.plan_bytes = b"changed"
    assert tuple(namespace(root) for root in paths) == before
    assert fd_count() == descriptors


@pytest.mark.parametrize("case", [
    "outer-list", "inner-list", "empty", "over-rows", "row-length", "duplicate",
    "bool-device", "invalid-inode", "inconsistent-journal",
])
def test_review_refuses_malformed_targets_before_preparation(documents, monkeypatch, case):  # noqa: F811
    first, second = _targets(documents)
    chunk, journal, device, inode = first
    shapes = {
        "outer-list": [first],
        "inner-list": (list(first),),
        "empty": (),
        "over-rows": tuple((f"sha256:{i:064x}", *first[1:]) for i in range(129)),
        "row-length": (first[:-1],),
        "duplicate": (first, (chunk, *second[1:])),
        "bool-device": ((chunk, journal, True, inode),),
        "invalid-inode": ((chunk, journal, device, 0),),
        "inconsistent-journal": (first, (second[0], journal, device, inode + 1)),
    }
    monkeypatch.setattr(review, "prepare_serving_document_job", _no_preparation)
    _refused(documents, targets=shapes[case])


@pytest.mark.parametrize("case", ["wrong-pin", "alias", "nested", "under-store"])
def test_review_refuses_conflicting_journal_ownership(
    documents, tmp_path, monkeypatch, case,  # noqa: F811
):
    first, second = _targets(documents)
    original, _, _, _ = documents[0][0]
    if case == "wrong-pin":
        second = (*second[:-1], second[-1] + 1)
    else:
        if case == "alias":
            path = tmp_path / "journal-alias"
            path.symlink_to(first[1], target_is_directory=True)
        else:
            parent = first[1] if case == "nested" else original
            path = Path(parent) / "nested-journal"
            path.mkdir(mode=0o700)
        st = path.stat()
        second = (second[0], str(path), st.st_dev, st.st_ino)
    monkeypatch.setattr(review, "prepare_serving_document_job", _no_preparation)
    _refused(documents, targets=(first, second))


@pytest.mark.parametrize(
    "case", ["unknown", "authority", "root", "journal", "elapsed", "interrupt"],
)
def test_late_failure_releases_no_partial_review(documents, monkeypatch, case):  # noqa: F811
    first, second = _targets(documents)
    real_prepare = review.prepare_serving_document_job
    calls = []
    end = time.monotonic() + 20.0
    interrupted = KeyboardInterrupt("synthetic preparation interruption")
    before = fd_count()

    def prepare(*args, **kwargs):
        calls.append(args[3])
        if len(calls) == 2 and case == "interrupt":
            raise interrupted
        prepared = real_prepare(*args, **kwargs)
        if len(calls) == 2:
            if case == "authority":
                _change_authority(documents[0][3])
            if case in {"root", "journal"}:
                path = Path(args[0] if case == "root" else second[1])
                path.rename(path.with_name(path.name + "-held"))
                path.mkdir(mode=0o700)
            if case == "elapsed":
                monkeypatch.setattr(document, "_now", lambda: end)
        return prepared

    if case == "unknown":
        second = ("sha256:" + "a" * 64, *second[1:])
    monkeypatch.setattr(review, "prepare_serving_document_job", prepare)
    if case == "interrupt":
        with pytest.raises(KeyboardInterrupt) as failure:
            _review(documents, targets=(first, second), end=end)
        assert failure.value is interrupted
    else:
        _refused(documents, targets=(first, second), end=end)
    assert calls == [first[0], second[0]]
    assert fd_count() == before


@pytest.mark.parametrize("cap", ["_MAX_PLAN_BYTES", "_MAX_BLOCK_CHARS"])
def test_aggregate_limit_counts_both_real_targets(documents, monkeypatch, cap):  # noqa: F811
    real_prepare = review.prepare_serving_document_job
    costs = []

    def observe(*args, **kwargs):
        prepared = real_prepare(*args, **kwargs)
        block_chars = sum(len(block.text) for block in prepared.inputs.blocks)
        costs.append((len(prepared.plan.plan_bytes), block_chars))
        return prepared

    monkeypatch.setattr(review, "prepare_serving_document_job", observe)
    assert len(_review(documents)) == 2
    column = 0 if cap == "_MAX_PLAN_BYTES" else 1
    total = sum(row[column] for row in costs)
    monkeypatch.setattr(review.inventory, cap, total)
    assert len(_review(documents)) == 2
    monkeypatch.setattr(review.inventory, cap, total - 1)
    costs.clear()
    _refused(documents)
    assert len(costs) == 2 and sum(row[column] for row in costs) == total


@pytest.mark.parametrize("case", ["elapsed", "too-far", "wrong-route"])
def test_shared_input_refusal_precedes_preparation(documents, monkeypatch, case):  # noqa: F811
    monkeypatch.setattr(review, "prepare_serving_document_job", _no_preparation)
    options = {
        "elapsed": dict(end=time.monotonic() - 1.0),
        "too-far": dict(end=time.monotonic() + 60.0),
        "wrong-route": dict(model=documents[0][3].model.model_copy(update={"adapter": "native"})),
    }
    _refused(documents, **options[case])
