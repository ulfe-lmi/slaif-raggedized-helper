"""Cooperative evidence counting under one held operation end."""

import time
from types import SimpleNamespace

import pytest
from test_evidence_pack_budget import (
    HEADER_SPAN,
    QUALIFIER_SPAN,
    _load_groups,
    _stage,
    warning_world,  # noqa: F401
)
from test_private_evidence_pack import (
    END_LEASE,
    REQUEST_ID,
    _assert_oracle,
    _excerpt_authority,
    _excerpt_provider,
    _search,
    _transport,
    rank_test,
    short_retained,  # noqa: F401
    short_titled_dual,  # noqa: F401
)

from slaif_raggedized_helper import evidence_pack_budget as ebp
from slaif_raggedized_helper import private_evidence_pack as nep

REQUIRED_TEXTS = (("Limit 5 A.\n", "Except during startup."),)
COMPLETE_TEXTS = (("Li",), *REQUIRED_TEXTS)
MARKER = "synthetic non-authoritative marker"


@pytest.fixture
def groups(warning_world, tmp_path):  # noqa: F811
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(warning_world, root)
    owner, (header, qualifier, optional) = _load_groups(
        warning_world, root, final, [HEADER_SPAN, QUALIFIER_SPAN, (0, 2)]
    )
    try:
        yield (
            ebp.EvidenceGroup(primary=optional),
            ebp.EvidenceGroup(primary=header, support=(qualifier,), required=True),
        )
    finally:
        owner.close()


def test_opt_in_construction_refuses_noncallable_with_fixed_message():
    for supplied in (None, MARKER):
        with pytest.raises(ValueError) as refused:
            ebp.EvidenceSequenceCounterWithEnd(supplied)
        assert str(refused.value) == "evidence sequence counter must be callable"


def test_opt_in_representation_omits_callback_details():
    class Observer:
        def __call__(self, sequence, end):
            return len(sequence)

        def __repr__(self):
            return MARKER

    observer = Observer()
    counter = ebp.EvidenceSequenceCounterWithEnd(observer)
    assert repr(observer) == MARKER
    assert repr(counter) == "EvidenceSequenceCounterWithEnd()"
    assert callable(counter)


@pytest.mark.parametrize("budget", [35, 33], ids=["complete-equality", "required-only"])
def test_opt_in_counts_exact_ordered_text_under_one_end(groups, monkeypatch, budget):
    end = 101.0
    now = 99.0
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: now))

    def observe(sequence, supplied_end):
        nonlocal now
        assert supplied_end is end
        assert now < supplied_end
        calls.append(sequence)
        now += 0.5
        return sum(len(text.encode("utf-8")) for group in sequence for text in group)

    counter = ebp.EvidenceSequenceCounterWithEnd(observe)
    result = ebp.select_evidence_pack_budget(groups, budget, counter, end=end)
    expected_groups = groups if budget == 35 else groups[1:]
    assert result.admitted_total == budget
    assert result.groups == expected_groups
    expected_excerpts = tuple(record for group in expected_groups for record in group.excerpts())
    assert len(result.excerpts) == len(expected_excerpts)
    assert all(
        actual is expected
        for actual, expected in zip(result.excerpts, expected_excerpts, strict=True)
    )
    assert calls == [REQUIRED_TEXTS, COMPLETE_TEXTS]


def test_opt_in_requires_live_end_before_counting(groups, monkeypatch):
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: 101.0))

    def observe(sequence, end):
        calls.append((sequence, end))
        return 0

    counter = ebp.EvidenceSequenceCounterWithEnd(observe)
    for options in ({}, {"end": 101.0}, {"end": None}):
        with pytest.raises(ebp.PackBudgetRefused) as refused:
            ebp.select_evidence_pack_budget(groups, 35, counter, **options)
        assert refused.value.reason == "end"
    assert calls == []


@pytest.mark.parametrize("crossing_call", [1, 2], ids=["required", "complete"])
def test_opt_in_crossing_count_refuses(groups, monkeypatch, crossing_call):
    end = 101.0
    now = 100.0
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: now))

    def observe(sequence, supplied_end):
        nonlocal now
        assert supplied_end is end
        calls.append(sequence)
        if len(calls) == crossing_call:
            now = end
        return len(sequence)

    with pytest.raises(ebp.PackBudgetRefused) as refused:
        ebp.select_evidence_pack_budget(
            groups, 2, ebp.EvidenceSequenceCounterWithEnd(observe), end=end
        )
    assert refused.value.reason == "end"
    assert calls == [REQUIRED_TEXTS, COMPLETE_TEXTS][:crossing_call]


@pytest.mark.parametrize(
    "observation",
    [TypeError("synthetic count fault"), True, -1],
    ids=["ordinary-fault", "boolean", "negative"],
)
def test_opt_in_counter_refusal_is_fixed_and_single_call(groups, monkeypatch, observation):
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: 100.0))

    def observe(*args):
        calls.append(args)
        if isinstance(observation, Exception):
            raise observation
        return observation

    with pytest.raises(ebp.PackBudgetRefused) as refused:
        ebp.select_evidence_pack_budget(
            groups, 35, ebp.EvidenceSequenceCounterWithEnd(observe), end=101.0
        )
    assert refused.value.reason == "counter"
    assert str(refused.value) == "evidence pack budget refused"
    assert calls == [(REQUIRED_TEXTS, 101.0)]


def test_opt_in_preserves_interruption_identity(groups, monkeypatch):
    interruption = KeyboardInterrupt("synthetic count interruption")
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: 100.0))

    def observe(sequence, end):
        calls.append((sequence, end))
        raise interruption

    with pytest.raises(KeyboardInterrupt) as caught:
        ebp.select_evidence_pack_budget(
            groups, 35, ebp.EvidenceSequenceCounterWithEnd(observe), end=101.0
        )
    assert caught.value is interruption
    assert calls == [(REQUIRED_TEXTS, 101.0)]


def test_legacy_observer_receives_only_sequence_with_or_without_end(groups, monkeypatch):
    calls = []
    monkeypatch.setattr(ebp, "time", SimpleNamespace(monotonic=lambda: 100.0))

    def observe(sequence):
        calls.append(sequence)
        return len(sequence)

    standalone = ebp.select_evidence_pack_budget(groups, 2, observe)
    held = ebp.select_evidence_pack_budget(groups, 2, observe, end=101.0)
    assert standalone == held
    assert held.admitted_total == 2
    assert held.groups == groups
    assert calls == [REQUIRED_TEXTS, COMPLETE_TEXTS] * 2


def test_held_normal_pack_delivers_original_end_and_order(short_retained, tmp_path):  # noqa: F811
    with _transport(short_retained, tmp_path) as (
        d, root, encoder, _, _, _, owner, held, reached, _, _, _, composition
    ):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        authorities = [_excerpt_authority(held_rows[ordinal]) for ordinal in (1, 0)]
        provider = _excerpt_provider({
            (auth.document_id, auth.revision_id, auth.scope_sha256): auth
            for auth in authorities
        })
        end = time.monotonic() + END_LEASE
        calls = []

        def observe(sequence, supplied_end):
            assert supplied_end is end
            calls.append(tuple(tuple(text.encode("utf-8") for text in group) for group in sequence))
            return len(sequence)

        pack = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, provider,
            count=2, end=end, request_id=REQUEST_ID, budget=2,
            count_sequence=ebp.EvidenceSequenceCounterWithEnd(observe),
        )
        assert type(pack) is nep.NormalEvidencePack
        assert pack.admitted_total == 2
        assert [group.required for group in pack.groups] == [True, False]
        complete = []
        for group, stage_hit, document in zip(
            pack.groups, result.stage.hits, ("c", "a"), strict=True
        ):
            excerpts = group.excerpts()
            _assert_oracle(d, stage_hit.hit, list(excerpts), document)
            complete.append(tuple(record.excerpt_bytes for record in excerpts))
        assert calls == [tuple(complete[:1]), tuple(complete)]
        assert owner.check() == held
        assert not reached
