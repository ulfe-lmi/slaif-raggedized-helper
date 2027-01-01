"""Local dispatch-stage checks over real held synthetic evidence and policy selections."""

import hashlib
import time
from dataclasses import replace
from types import SimpleNamespace

import pytest

import test_contextualization_owned_reuse as v2
import test_private_online_evidence_authority as policy_fixture
from test_private_evidence_release import (
    GRANTS_OK,
    SPAN_CHARS,
    _acquire_owners,
    dual_world,  # noqa: F401
)

from slaif_raggedized_helper import evidence_citation_pack as packs
from slaif_raggedized_helper import private_evidence_answer as answer
from slaif_raggedized_helper import private_evidence_release as release
from slaif_raggedized_helper import private_online_evidence_authority as authority
from slaif_raggedized_helper import private_online_query_authority as query_authority
from slaif_raggedized_helper import private_policy_request as policy_request
from slaif_raggedized_helper import source_evidence as evidence
from slaif_raggedized_helper.provenance_records import Restrictions


@pytest.fixture
def dispatch_world(dual_world, tmp_path, monkeypatch):  # noqa: F811
    data = dual_world
    root = data["root"]
    owner = _acquire_owners(data, root, data["final"], [v2.POLICY])
    try:
        held = owner.check()
        end = time.monotonic() + 30.0
        pairs = policy_fixture._witness_pairs(held)
        principal = (
            policy_fixture.PRINCIPAL_ID, policy_fixture.VERIFIER,
            ("answer", "search", "sources:read"),
            GRANTS_OK.corpora, GRANTS_OK.versions, GRANTS_OK.labels,
        )
        payload = policy_fixture.encode_policy([principal], sorted(pairs.items()))
        policy_root, reader, operation = policy_fixture._witness_admission(
            tmp_path, "dispatch-policy", payload, end=end,
        )
        restrictions = Restrictions(
            schema_version=1, corpora=GRANTS_OK.corpora, versions=GRANTS_OK.versions,
        )
        provider = authority.prepare_online_evidence_authority(
            operation, owner, restrictions=restrictions,
        )

        def excerpt(document, offset):
            key = (
                document, data[f"revision_{document}"].revision_id,
                data[f"scope_sha256_{document}"],
            )
            block = data[f"block_{document}"]
            start = data[f"fragment_{document}"].start + offset
            stop = start + SPAN_CHARS
            hit = evidence.OriginalHit(
                data[f"ordinal_{document}"], key[1], key[2],
                data[f"target_{document}"].chunk_id,
                data[f"rep_{document}"].representation_id, block.block_id, start, stop,
            )

            def authorize(stage, admission):
                return provider(stage, admission, key)

            value = evidence.expose_retained_original_excerpt(
                data["store"], data["derived"], str(root), owner, hit, authorize, end=end,
            )
            assert value.excerpt_bytes == block.text[start:stop].encode("utf-8")
            return value

        pack = packs.build_evidence_citation_pack(
            (excerpt("x", 0), excerpt("y", 0), excerpt("x", 1)),
            data["final"], data["catalog_id"], "dispatch-stage-fixture",
        )
        keys = tuple(
            (value.document_id, value.revision_id, value.scope_sha256)
            for value in pack.excerpts[:2]
        )
        excerpt_admission = evidence.ExcerptAdmission(
            held.pointer.snapshot_id, held.pointer.core_sha256,
        )
        clock = SimpleNamespace(now=end - 10.0)

        def now():
            return clock.now

        # A controlled clock at the stage and admission boundaries. The
        # policy reader and pin still perform their real bounded operations.
        monkeypatch.setattr(query_authority, "time", SimpleNamespace(monotonic=now))
        monkeypatch.setattr(policy_request, "time", SimpleNamespace(monotonic=now))
        checks = []
        real_check = owner.check

        def check(*, deadline_ms):
            checks.append(deadline_ms)
            return real_check(deadline_ms=deadline_ms)

        reads = []
        real_read = reader.read_selection

        def read(*, deadline_ms):
            reads.append(deadline_ms)
            return real_read(deadline_ms=deadline_ms)

        monkeypatch.setattr(owner, "check", check)
        monkeypatch.setattr(reader, "read_selection", read)

        def build_guard(target=provider):
            return release.build_release_guard(
                pin_owner=owner, held_value=held, catalog_id=data["catalog_id"],
                pack=pack, operation_end=end, clock=now,
                authorization_provider=answer._guard_authorization_provider(target, held),
            )

        yield SimpleNamespace(
            owner=owner, held=held, pack=pack, keys=keys, clock=clock, end=end,
            dispatch_end=clock.now + 2.0, operation=operation, reader=reader,
            provider=provider, build_guard=build_guard, excerpt_admission=excerpt_admission,
            checks=checks, reads=reads, policy_root=policy_root, pairs=pairs,
            principal=principal, payload=payload, restrictions=restrictions,
        )
        assert owner.state == "ACTIVE"
        assert not owner.guard.locked()
        assert not operation.admission._latch_guard.locked()
        assert operation.admission._end is end
    finally:
        owner.close()
        assert owner.state == "CLOSED"


def _fixed_refusal(call):
    with pytest.raises(authority.OnlineEvidenceAuthorityError) as caught:
        call()
    assert str(caught.value) == "private online evidence authority refused"
    assert caught.value.__cause__ is None and caught.value.__context__ is None


def test_dispatch_groups_share_the_exact_clipped_end(dispatch_world):
    world = dispatch_world
    calls = []

    def observe(stage, admission, key, *, dispatch_end):
        assert stage == "before_dispatch"
        assert dispatch_end is world.dispatch_end
        assert admission == world.excerpt_admission
        value = world.provider(stage, admission, key, dispatch_end=dispatch_end)
        assert (value.document_id, value.revision_id, value.scope_sha256) == key
        assert value.grants is world.operation.admission.grants
        assert value.restrictions == world.restrictions
        calls.append(key)
        world.clock.now += 0.125
        return value

    guard = world.build_guard(observe)
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is True
    assert tuple(calls) == world.keys
    assert world.checks == [2000, 1750]
    assert world.reads == [2000, 2000, 1875, 1875]
    assert world.owner.value is world.held
    assert world.build_guard()("before_dispatch", world.pack, dispatch_end=world.end) is True


class _FloatSubclass(float):
    pass


def test_dispatch_invalid_ends_refuse_before_observation(dispatch_world):
    world = dispatch_world
    guard = world.build_guard()
    key = world.keys[0]
    for kwargs in (
        {}, {"dispatch_end": None}, {"dispatch_end": True}, {"dispatch_end": 1},
        {"dispatch_end": _FloatSubclass(world.dispatch_end)}, {"dispatch_end": 0.0},
        {"dispatch_end": -1.0}, {"dispatch_end": float("inf")}, {"dispatch_end": float("nan")},
        {"dispatch_end": world.end + 1.0}, {"dispatch_end": world.clock.now},
        {"dispatch_end": world.clock.now + 0.0005},
    ):
        assert guard("before_dispatch", world.pack, **kwargs) is False
        _fixed_refusal(
            lambda: world.provider("before_dispatch", world.excerpt_admission, key, **kwargs)
        )
    for stage in ("before_exposure", "after_completion"):
        assert guard(stage, world.pack, dispatch_end=None) is False
    for stage in ("before_exposure", "after_completion", "before_read", "before_return"):
        _fixed_refusal(
            lambda: world.provider(stage, world.excerpt_admission, key, dispatch_end=None)
        )
    assert guard("before_dispatch", replace(world.pack), dispatch_end=world.dispatch_end) is False
    with pytest.raises(TypeError):
        guard("before_dispatch", world.pack, world.dispatch_end)
    with pytest.raises(TypeError):
        world.provider("before_dispatch", world.excerpt_admission, key, world.dispatch_end)
    assert world.reads == world.checks == []

    admission = world.operation.admission
    try:
        # A future admission end disagrees with the prepared original end
        # even when the dispatch cutoff is earlier than both values.
        object.__setattr__(admission, "_end", world.end + 1.0)
        _fixed_refusal(lambda: world.provider(
            "before_dispatch", world.excerpt_admission, key, dispatch_end=world.dispatch_end,
        ))
        assert world.reads == []
    finally:
        object.__setattr__(admission, "_end", world.end)


def test_dispatch_search_route_refuses_before_work(dispatch_world, tmp_path, monkeypatch):
    world = dispatch_world
    _, reader, operation = policy_fixture._witness_admission(
        tmp_path, "dispatch-search-policy", world.payload,
        operations=policy_fixture.SEARCH_OPERATIONS, end=world.end,
    )
    provider = authority.prepare_online_evidence_authority(operation, world.owner)
    reads = []
    real_read = reader.read_selection

    def read(*, deadline_ms):
        reads.append(deadline_ms)
        return real_read(deadline_ms=deadline_ms)

    monkeypatch.setattr(reader, "read_selection", read)
    assert provider("before_read", world.excerpt_admission, world.keys[0]).document_id == "x"
    assert len(reads) == 2
    _fixed_refusal(lambda: provider(
        "before_dispatch", world.excerpt_admission, world.keys[0], dispatch_end=world.dispatch_end,
    ))
    assert len(reads) == 2
    assert world.build_guard(provider)(
        "before_dispatch", world.pack, dispatch_end=world.dispatch_end,
    ) is False
    assert len(reads) == 2
    assert world.checks == [2000]


@pytest.mark.parametrize("cut", ("final-reread", "guard-callback", "pin-revalidation"))
def test_dispatch_late_success_refused(dispatch_world, monkeypatch, cut):
    world = dispatch_world
    read = world.reader.read_selection
    check = world.owner.check

    def late_read(*, deadline_ms):
        result = read(deadline_ms=deadline_ms)
        if len(world.reads) == 2:
            world.clock.now = world.dispatch_end
        return result

    def late_check(*, deadline_ms):
        result = check(deadline_ms=deadline_ms)
        if len(world.checks) == 2:
            world.clock.now = world.dispatch_end
        return result

    def observe(stage, admission, key, *, dispatch_end):
        result = world.provider(stage, admission, key, dispatch_end=dispatch_end)
        if cut == "guard-callback":
            world.clock.now = dispatch_end
        return result

    if cut == "final-reread":
        monkeypatch.setattr(world.reader, "read_selection", late_read)
    elif cut == "pin-revalidation":
        monkeypatch.setattr(world.owner, "check", late_check)
    guard = world.build_guard(observe)
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is False
    assert world.clock.now == world.dispatch_end < world.end
    completed_groups = 2 if cut == "pin-revalidation" else 1
    assert world.reads == [2000] * (2 * completed_groups)
    assert world.checks == [2000] * completed_groups
    assert world.operation.admission._invalid is (cut == "final-reread")


def test_dispatch_pin_identity_drift_at_final_revalidation(dispatch_world, monkeypatch):
    world = dispatch_world
    detached = replace(world.held)

    def observe(stage, admission, key, *, dispatch_end):
        result = world.provider(stage, admission, key, dispatch_end=dispatch_end)
        if key == world.keys[-1]:
            monkeypatch.setattr(world.owner, "value", detached)
        return result

    guard = world.build_guard(observe)
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is False
    assert world.reads == [2000] * 4
    assert world.checks == [2000, 2000]
    assert world.owner.value is detached


def test_dispatch_changed_selection_latches_after_first_group(dispatch_world, monkeypatch):
    world = dispatch_world
    withdrawn = {key: pairs for key, pairs in world.pairs.items() if key != "y"}
    payload = policy_fixture.encode_policy([world.principal], sorted(withdrawn.items()))
    digest = hashlib.sha256(payload).hexdigest()
    policy_fixture._write_private(world.policy_root / (digest + ".bin"), payload)
    read = world.reader.read_selection

    def read_changed(*, deadline_ms):
        if len(world.reads) == 2:
            policy_fixture._replace_selection(world.policy_root, 2, payload)
        return read(deadline_ms=deadline_ms)

    monkeypatch.setattr(world.reader, "read_selection", read_changed)
    guard = world.build_guard()
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is False
    assert world.reads == [2000] * 3 and world.checks == [2000]
    assert world.operation.admission._invalid is True
    policy_fixture._replace_selection(world.policy_root, 1, world.payload)
    monkeypatch.setattr(world.reader, "read_selection", read)
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is False
    assert world.reads == [2000] * 3 and world.checks == [2000, 2000]


@pytest.mark.parametrize("interrupted", (False, True), ids=("ordinary", "interrupted"))
def test_dispatch_fault_releases_borrowed_guard(dispatch_world, monkeypatch, interrupted):
    world = dispatch_world
    error = KeyboardInterrupt() if interrupted else OSError("synthetic observation failure")

    def fault(*_args):
        assert world.owner.guard.locked()
        raise error

    guard = world.build_guard()
    with monkeypatch.context() as scoped:
        scoped.setattr(authority, "_admitted_stage_scope", fault)
        if interrupted:
            with pytest.raises(KeyboardInterrupt) as caught:
                guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end)
            assert caught.value is error
        else:
            assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is False
            _fixed_refusal(lambda: world.provider(
                "before_dispatch", world.excerpt_admission, world.keys[0],
                dispatch_end=world.dispatch_end,
            ))
        assert not world.owner.guard.locked()
        assert not world.operation.admission._latch_guard.locked()
    assert world.reads == [2000] * (1 if interrupted else 2)
    assert world.checks == [2000]
    assert guard("before_dispatch", world.pack, dispatch_end=world.dispatch_end) is True
    assert world.owner.value is world.held
