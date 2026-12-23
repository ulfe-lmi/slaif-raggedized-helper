"""Bounded normal composition of the guarded retained rerank kernel with
the reviewed private local client and profile contract
(PAR-012-NORMAL-COMPOSITION-A).

The fixed normal retained rerank path
(``raw_snapshot_query.search_retained_rerank_data``) composes the
guarded retained query kernel (the fixed retained-query flow with the
bounded rerank candidate projection, the source-owned pair request over
the exact native pair admission, the strict wire response and the
ordered per-request result) with the bound private worker exchange -
one owned AF_UNIX socket per exchange under the one absolute query end
computed by the retained-query clock from before encoding.

- the separately scoped fixed trusted setup
  (``prepare_retained_rerank_composition``) runs the existing profile
  readiness assessment over the manifest, the exact serving scope, the
  current epoch, the trusted worker observation and both named gate
  facts, takes the actual bounded warmed observation on the same fixed
  client and ties the wire model fingerprint to the verified selected
  manifest artifact (the consistent sha256 representation) and the
  wire tokenizer fingerprint to that verified serving scope and the
  actual native definition; the setup rejects a mismatched client or
  profile identity before any exposure;
- the bounded test-owned run over the genuine retained snapshot and
  the admitted native pairs on the real private socket observes the
  exact entered IDs and text at the controlled worker start, a causal
  score-driven rank change over the real round trip, the preserved
  original evidence and the authorized fallback behavior, and carries
  only the ordered retrieval evidence and the bounded stage result
  into the normal caller surface;
- independently changed current policy before dispatch and before
  return, in independent cases, refuses at the applicable effect; the
  before-dispatch change never starts a worker request;
- an empty retrieval preserves the established empty outcome without
  any per-query private socket activity: no rerank connection and no
  worker request;
- only the operator's explicit RRF-only choice over a correlated typed
  worker refusal (the abnormal termination settling the admitted
  operation unavailable over the real socket) produces the labeled
  degradation; the same correlated refusal without the explicit policy
  stays a refusal, as do identity, policy, cancellation and generic
  transport errors;
- the bounded internal caller-owned absolute monotonic end (the
  fixed-end entry) carries the unchanged exact end from the caller
  through the real current policy observations, the retained
  catalog, the CPU query encoding, the native pair admission, the
  rerank transport and the final release under the same nominal pin,
  observed policy, staged candidate and returned query contract as
  the relative entry: an expired or malformed end starts no work, a
  late usable result releases no detached success, and the
  established empty-result and pre-dispatch fail-closed behaviors
  are retained under the same end;

The shared retained fixture, the pinned native fixture and the
controlled synthetic worker are reused unchanged from the reviewed
projection, pair request, transport and profile readiness suites,
with the cached synthetic CPU fixture and the short local AF_UNIX
scratch; the actual pin and encoder are closed on every exit path of
each focused test.  All synthetic and offline: no representative
measurement, deployed service, GPU, precision or installed-service
qualification is established.  Bounded pytest in owned scratch: wall
120s, CPU 60s, address space 1 GiB, one thread.
RERANK-01 NOT_RUN. DHA NONE.
"""
import dataclasses
import hashlib
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_owned_enriched_dual_partition_composition import dual  # noqa: F401, E402
import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_local_transport as transport_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
import test_rerank_profile_readiness as profile_test  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_local_transport as rlt,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_pair_admission as rpa,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_profile_readiness as rro,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper.rerank_request_ownership import (  # noqa: E402
    Outcome,
    Refused,
)

DOC = pair_test.DOC
REQUEST_ID = "rnc-012-normal-composition-a"
# The wire model fingerprint is the consistent sha256 representation
# of the verified selected manifest artifact.
MODEL_FP = "sha256:" + profile_test.SYNTHETIC_ARTIFACT
UID = os.getuid()
OWNER = f"uid:{UID}"
LIMIT = 500
DEADLINE_MS = 60000
PROFILE_NAME = "rerank-gpu"
CODE_IDENTITY = "synthetic-code-scope"
RUNTIME_IDENTITY = "synthetic-v100-fp16"


def _profile_inputs(tokenizer_fp):
    """The trusted profile contract inputs over the test-owned runtime,
    bound to the actual native definition fingerprint: the serving
    scope's expected definition is the native definition, the worker
    observes the same, and both named gate facts bind to the scope's
    canonical identity."""
    scope = rro.TrustedServingScope(
        PROFILE_NAME, CODE_IDENTITY, RUNTIME_IDENTITY,
        profile_test.SYNTHETIC_ARTIFACT, tokenizer_fp)
    identity = rro.scope_identity(
        PROFILE_NAME, CODE_IDENTITY, RUNTIME_IDENTITY,
        profile_test.SYNTHETIC_ARTIFACT, tokenizer_fp)
    facts = {
        gate_id: profile_test.gate_fact(gate_id, runtime_scope=identity)
        for gate_id in rro.REQUIRED_GATE_IDS
    }
    return (
        profile_test.load_example_config(),
        profile_test.qualified_manifest(),
        profile_test.worker(observed_definition=tokenizer_fp),
        scope,
        facts,
    )


def _transport_setup(tmp_path, definition, runtime, policy=None,
                     collaborator_flags=None, model_fingerprint=MODEL_FP):
    """The separately scoped fixed trusted setup: the test-owned
    runtime, the owned private socket and the prepared bound state."""
    tokenizer_fp = "sha256:" + pair_test.expected_fingerprint(definition)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    os.chmod(root, 0o700)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    for name, value in (collaborator_flags or {}).items():
        setattr(collaborator, name, value)
    transport = rlt.RerankLocalTransport(
        root, UID, collaborator, model_fingerprint=model_fingerprint,
        tokenizer_fingerprint=tokenizer_fp, clock=time.monotonic)
    transport.open()
    holder["transport"] = transport
    client = rlt.RerankLocalClient(
        root, expected_model_fingerprint=model_fingerprint,
        expected_tokenizer_fingerprint=tokenizer_fp, deadline_seconds=15.0)
    try:
        assert transport.warm() is True
        config_value, manifest, worker, scope, facts = _profile_inputs(tokenizer_fp)
        composition = q.prepare_retained_rerank_composition(
            client, config_value, manifest, worker,
            expected_epoch=profile_test.WORKER_EPOCH, gate_evidence=facts,
            serving_scope=scope, definition=definition, runtime=runtime,
            limit=LIMIT, request_id=REQUEST_ID, policy=policy)
    except BaseException:
        client.close()
        transport.close()
        raise
    return root, collaborator, transport, client, composition


def _authority_state(*epochs):
    return [projection_test._authority(epoch=e) for e in epochs]


def _fixture(dual, tmp_path, monkeypatch):  # noqa: F811
    # The projection identity binds the pair cap: the retained fixture
    # and the composed call must use the same explicit cap, so the
    # independent expected pair-ID assertion stays valid.
    return pair_test._projection_fixture(dual, tmp_path, monkeypatch, pair_cap=2)


def test_composed_normal_path_over_the_real_private_socket(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        tokenizer_fp = "sha256:" + pair_test.expected_fingerprint(definition)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The prepared bound state: the enabled profile contract,
            # the warmed observation on the bound client, and the wire
            # identity block tied to the verified artifact and the
            # exact native definition.
            assert composition.model_fingerprint == MODEL_FP
            assert composition.artifact_sha256 == profile_test.SYNTHETIC_ARTIFACT
            assert composition.worker.status == "warmed"
            assert composition.worker.model_fingerprint == MODEL_FP
            assert composition.worker.tokenizer_fingerprint == tokenizer_fp
            assert composition.profile.selection.status == rro.SELECTION_SELECTED
            assert composition.profile.readiness.status == rro.READINESS_READY
            assert composition.client is client
            proj = outcome.projection
            pids = [pair_test.expected_pair_id(REQUEST_ID, proj, c)
                    for c in proj.candidates]
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            # The normal caller surface: the ordered retrieval
            # evidence and the bounded stage result only; the private
            # projection, the wire request and the rendered pair
            # material stay internal.
            assert type(result) is q.RetainedRerankCompositionResult
            assert [f.name for f in dataclasses.fields(result)] == [
                "query", "stage"]
            # The fixed kernel boundary sequence is preserved through
            # the normal composition.
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
                "before_return",
            ]
            # The bounded stage result: one finite score per admitted
            # ID, the causal score-driven rank change, the observed
            # worker identity and the observed timings.
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            kernel_hits = result.query.hybrid.fusion.hits
            assert len(kernel_hits) == 2
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in stage.hits] == [(1, 0.5), (0, 0.25)]
            for row, hit in zip(stage.hits, (kernel_hits[1], kernel_hits[0])):
                assert row.hit is hit
                assert (row.hit.partition_id, row.hit.chunk_id,
                        row.hit.revision_id, row.hit.representation_id) == (
                    hit.partition_id, hit.chunk_id, hit.revision_id,
                    hit.representation_id)
                assert (row.hit.dense_rank, row.hit.lexical_rank,
                        row.hit.rank, row.hit.score) == (
                    hit.dense_rank, hit.lexical_rank, hit.rank, hit.score)
                assert row.hit.scope_bytes == hit.scope_bytes
                assert row.hit.original_chunk_bytes == hit.original_chunk_bytes
            assert stage.model_fingerprint == MODEL_FP
            assert (stage.queue_seconds, stage.compute_seconds) == (0.001, 0.002)
            # The controlled worker start observed the exact entered
            # IDs and text: the exact admitted pair order and values
            # over the real socket.
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            assert [pair.pair_id for pair in wire.pairs] == pids
            assert [pair.query for pair in wire.pairs] == [DOC, DOC]
            for pair_value, cand in zip(wire.pairs, proj.candidates):
                assert pair_value.passage.encode("utf-8") == cand.rendered_bytes
            # The actual exchange completed under the bound client and
            # retained the exact bound result.
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {pids[0]: 0.25, pids[1]: 0.5},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The preserved ordinary result and the canonical
            # projection identity over the same fixtures.
            provider2 = projection_test._provider(
                [projection_test._authority()])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            provider3 = projection_test._provider(
                [projection_test._authority()])
            proj_again = q.search_retained_enriched_projection_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider3, dense_k=1, lexical_k=1, pair_cap=2)
            assert proj_again.query == result.query
            assert proj_again.projection.projection_id == proj.projection_id
            # The held pin stays intact through the private effects.
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_policy_change_before_dispatch_starts_no_worker_request(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The same current policy holds through the native pair
            # exposure and changes immediately before the dispatch
            # effect.
            provider = projection_test._provider(_authority_state(
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH_OTHER))
            with pytest.raises(q.PinnedQueryError) as error:
                q.search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1,
                    deadline_ms=DEADLINE_MS, pair_cap=2,
                    composition=composition)
            assert str(error.value) == "pinned query refused"
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
            ]
            # No exposure at the dispatch effect: the worker request
            # was never started and no operation was admitted on the
            # private socket.
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.pending_count == 0
            assert transport.inflight_count == 0
            assert transport.results(OWNER) == {}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_policy_change_before_return_refuses_after_the_exchange(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The same current policy holds through exposure and
            # dispatch and changes at the release boundary.
            provider = projection_test._provider(_authority_state(
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH_OTHER))
            with pytest.raises(q.PinnedQueryError) as error:
                q.search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1,
                    deadline_ms=DEADLINE_MS, pair_cap=2,
                    composition=composition)
            assert str(error.value) == "pinned query refused"
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
                "before_return",
            ]
            # The actual exchange happened before the release
            # refusal; no result is released and the held pin is
            # intact.
            assert len(collaborator.starts) == 1
            proj = outcome.projection
            pids = [pair_test.expected_pair_id(REQUEST_ID, proj, c)
                    for c in proj.candidates]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {pids[0]: 0.25, pids[1]: 0.5},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_empty_retrieval_has_no_per_query_socket_activity(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # No per-query private socket activity: the client
            # exchange and any readiness observation are refused if
            # reached during the query.
            def refused(*args, **kwargs):
                raise AssertionError("per-query private socket activity")

            monkeypatch.setattr(rlt.RerankLocalClient, "rerank", refused)
            monkeypatch.setattr(rlt.RerankLocalClient, "readiness", refused)
            # The genuinely empty retained result: the current
            # authorization restricts every row of the held snapshot.
            restrictions = p.Restrictions(schema_version=1, corpora=(), versions=())
            provider = projection_test._provider(
                [projection_test._authority(restrictions=restrictions)])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The distinct empty interaction: the established empty
            # outcome is preserved and the stage result is absent.
            assert result.stage is None
            assert result.query.hybrid.fusion.hits == ()
            assert result.query.question_sha256 == \
                hashlib.sha256(DOC.encode("utf-8")).hexdigest()
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            # The preserved ordinary empty result over the same
            # authorization.
            provider2 = projection_test._provider(
                [projection_test._authority(restrictions=restrictions)])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_unready_or_unbound_composition_refuses_before_the_query(tmp_path, monkeypatch):
    runtime, definition = pair_test.native_fixture(tmp_path)
    tokenizer_fp = "sha256:" + pair_test.expected_fingerprint(definition)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    try:
        def refusing_session(*args, **kwargs):
            raise AssertionError("native session reached before readiness")

        monkeypatch.setattr(rpa, "Session", refusing_session)
        # A profile that requires reranking stays unready without a
        # qualified warmed worker.
        unready = rro.assess_profile_readiness(
            profile_test.load_example_config(), profile_test.qualified_manifest(),
            profile_test.worker(
                warmed=False, observed_definition=tokenizer_fp),
            expected_epoch=profile_test.WORKER_EPOCH,
            gate_evidence=composition.profile.readiness and _profile_inputs(
                tokenizer_fp)[4],
            serving_scope=_profile_inputs(tokenizer_fp)[3])
        assert unready.readiness.status == rro.READINESS_UNREADY
        missing = rro.assess_profile_readiness(
            profile_test.load_example_config(), profile_test.qualified_manifest(),
            profile_test.worker(observed_definition=tokenizer_fp),
            expected_epoch=profile_test.WORKER_EPOCH,
            gate_evidence=_profile_inputs(tokenizer_fp)[4],
            serving_scope=_profile_inputs(tokenizer_fp)[3],
            rerank_profile="missing-rerank-profile")
        assert missing.selection.status == rro.SELECTION_UNAVAILABLE
        other_model = rlt.RerankReadiness("warmed", "sha256:" + "e" * 64, tokenizer_fp)
        other_tokenizer = rlt.RerankReadiness("warmed", MODEL_FP, "sha256:" + "f" * 64)
        not_warmed = rlt.RerankReadiness("running", MODEL_FP, tokenizer_fp)
        cases = [
            dataclasses.replace(composition, profile=unready),
            dataclasses.replace(composition, profile=missing),
            dataclasses.replace(composition, worker=not_warmed),
            dataclasses.replace(composition, worker=other_model),
            dataclasses.replace(composition, worker=other_tokenizer),
            dataclasses.replace(
                composition, model_fingerprint="sha256:" + "e" * 64),
        ]
        for value in cases:
            calls = []

            def provider(boundary, admission):
                calls.append(boundary)
                raise AssertionError("kernel entered before readiness")

            with pytest.raises(q.PinnedQueryError) as error:
                q.search_retained_rerank_data(
                    None, None, "/nonexistent/retained", None, None, DOC,
                    provider, dense_k=1, lexical_k=1, composition=value)
            assert str(error.value) == "pinned query refused"
            assert calls == []
        # No exposure on the private socket in any case.
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
    finally:
        client.close()
        transport.close()


def test_setup_rejects_mismatched_client_or_profile_before_exposure(tmp_path, monkeypatch):
    runtime, definition = pair_test.native_fixture(tmp_path)
    tokenizer_fp = "sha256:" + pair_test.expected_fingerprint(definition)

    def refusing_session(*args, **kwargs):
        raise AssertionError("native session reached before exposure")

    monkeypatch.setattr(rpa, "Session", refusing_session)

    def open_transport(tmp_path, name, model_fingerprint):
        root = tmp_path / name
        root.mkdir(mode=0o700)
        os.chmod(root, 0o700)
        holder = {}
        collaborator = transport_test.ControlledCollaborator(holder)
        transport = rlt.RerankLocalTransport(
            root, UID, collaborator, model_fingerprint=model_fingerprint,
            tokenizer_fingerprint=tokenizer_fp, clock=time.monotonic)
        transport.open()
        holder["transport"] = transport
        client = rlt.RerankLocalClient(
            root, expected_model_fingerprint=model_fingerprint,
            expected_tokenizer_fingerprint=tokenizer_fp, deadline_seconds=15.0)
        assert transport.warm() is True
        return collaborator, transport, client

    # The loaded model identity differs from the verified selected
    # manifest artifact representation: the actual bounded warmed
    # observation is taken, then the model binding refuses, with no
    # operation admitted and no worker request started.
    other_model_fp = "sha256:" + "e" * 64
    collaborator, transport, client = open_transport(
        tmp_path, "private-model", other_model_fp)
    try:
        config_value, manifest, worker, scope, facts = _profile_inputs(tokenizer_fp)
        with pytest.raises(q.PinnedQueryError) as error:
            q.prepare_retained_rerank_composition(
                client, config_value, manifest, worker,
                expected_epoch=profile_test.WORKER_EPOCH, gate_evidence=facts,
                serving_scope=scope, definition=definition,
                runtime=runtime, limit=LIMIT, request_id=REQUEST_ID)
        assert str(error.value) == "pinned query refused"
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
    finally:
        client.close()
        transport.close()

    # The worker observation bound to another profile: the readiness
    # assessment stays unready and the setup refuses before the socket
    # observation is taken.
    collaborator, transport, client = open_transport(tmp_path, "private-profile", MODEL_FP)
    try:
        config_value, manifest, _, scope, facts = _profile_inputs(tokenizer_fp)
        other_worker = profile_test.worker(
            profile="other-profile", observed_definition=tokenizer_fp)
        readiness_calls = []
        real_readiness = client.readiness

        def recording_readiness():
            readiness_calls.append(1)
            return real_readiness()

        monkeypatch.setattr(client, "readiness", recording_readiness)
        with pytest.raises(q.PinnedQueryError) as error:
            q.prepare_retained_rerank_composition(
                client, config_value, manifest, other_worker,
                expected_epoch=profile_test.WORKER_EPOCH, gate_evidence=facts,
                serving_scope=scope, definition=definition,
                runtime=runtime, limit=LIMIT, request_id=REQUEST_ID)
        assert str(error.value) == "pinned query refused"
        assert readiness_calls == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
    finally:
        client.close()
        transport.close()

    # The serving scope expects a different native definition than the
    # actual one, and the worker agrees with the scope: the
    # assessment stays ready and the warmed observation is taken,
    # then the scope-to-native-definition binding refuses.
    other_definition_fp = "sha256:" + "d" * 64
    scope3 = rro.TrustedServingScope(
        PROFILE_NAME, CODE_IDENTITY, RUNTIME_IDENTITY,
        profile_test.SYNTHETIC_ARTIFACT, other_definition_fp)
    identity3 = rro.scope_identity(
        PROFILE_NAME, CODE_IDENTITY, RUNTIME_IDENTITY,
        profile_test.SYNTHETIC_ARTIFACT, other_definition_fp)
    facts3 = {
        gate_id: profile_test.gate_fact(gate_id, runtime_scope=identity3)
        for gate_id in rro.REQUIRED_GATE_IDS
    }
    collaborator, transport, client = open_transport(tmp_path, "private-scope", MODEL_FP)
    try:
        config_value, manifest, _, _, _ = _profile_inputs(tokenizer_fp)
        worker3 = profile_test.worker(observed_definition=other_definition_fp)
        readiness_calls = []
        real_readiness = client.readiness

        def recording_readiness():
            readiness_calls.append(1)
            return real_readiness()

        monkeypatch.setattr(client, "readiness", recording_readiness)
        with pytest.raises(q.PinnedQueryError) as error:
            q.prepare_retained_rerank_composition(
                client, config_value, manifest, worker3,
                expected_epoch=profile_test.WORKER_EPOCH, gate_evidence=facts3,
                serving_scope=scope3, definition=definition,
                runtime=runtime, limit=LIMIT, request_id=REQUEST_ID)
        assert str(error.value) == "pinned query refused"
        assert readiness_calls == [1]
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
    finally:
        client.close()
        transport.close()


def test_correlated_typed_refusal_yields_the_authorized_rrf_only_stage(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        policy = config.DegradationPolicy(
            enabled=True, allow=[config.DegradationStep(name="rrf-only")])
        (troot, collaborator, transport, client,
         composition) = _transport_setup(
            tmp_path, definition, runtime, policy=policy,
            collaborator_flags={"worker_crash": True})
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The labeled degradation over the admitted fused prefix:
            # the original evidence preserved in order, the fixed
            # reason exposed, no manufactured scores or timings.
            assert type(result.stage) is ordering.RrfOnlyResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RRF_ONLY
            assert stage.reason == "reranker unavailable"
            kernel_hits = result.query.hybrid.fusion.hits
            assert len(kernel_hits) == 2
            assert stage.hits == kernel_hits
            for row_hit, hit in zip(stage.hits, kernel_hits):
                assert row_hit is hit
            assert not hasattr(stage, "model_fingerprint")
            assert not hasattr(stage, "queue_seconds")
            # The correlated typed worker refusal: the admitted
            # operation was started on the real private socket and
            # settled unavailable without delivery.
            assert len(collaborator.starts) == 1
            assert len(collaborator.finish_outcomes) == 1
            assert type(collaborator.finish_outcomes[0]) is Outcome
            assert collaborator.finish_outcomes[0].state == "failed"
            assert transport.results(OWNER) == {}
            # The preserved ordinary result over the same fixtures.
            provider2 = projection_test._provider(
                [projection_test._authority()])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_correlated_typed_refusal_without_the_policy_stays_a_refusal(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(
            tmp_path, definition, runtime, collaborator_flags={"worker_crash": True})
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            with pytest.raises(q.PinnedQueryError) as error:
                q.search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1,
                    deadline_ms=DEADLINE_MS, pair_cap=2,
                    composition=composition)
            assert str(error.value) == "pinned query refused"
            # The correlated typed refusal stayed a refusal: the
            # worker request ran and settled unavailable without
            # delivery, and no stage result was released.
            assert len(collaborator.starts) == 1
            assert transport.results(OWNER) == {}
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
            ]
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_fixed_end_reaches_the_trusted_rerank_dispatch_unchanged(
        dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The caller pre-establishes the exact absolute monotonic
            # end before any pin/read/model work.
            end = time.monotonic() + 10.0
            dispatch_ends = []
            real_rerank = rlt.RerankLocalClient.rerank

            def recording_rerank(self, request, operation_end=None):
                dispatch_ends.append(operation_end)
                return real_rerank(self, request, operation_end)

            monkeypatch.setattr(rlt.RerankLocalClient, "rerank",
                                recording_rerank)
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q._search_retained_rerank_data_fixed_end(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, end=end, dense_k=1, lexical_k=1, pair_cap=2,
                composition=composition)
            # The unchanged exact end reaches the trusted rerank
            # dispatch, with no relative reset.
            assert dispatch_ends == [end]
            # The normal caller surface and the fixed kernel boundary
            # sequence are retained under the bounded end.
            assert type(result) is q.RetainedRerankCompositionResult
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
                "before_return",
            ]
            assert type(result.stage) is ordering.OrderedRerankResult
            assert result.stage.kind == ordering.KIND_RERANKED
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in result.stage.hits] == [(1, 0.5), (0, 0.25)]
            # The actual exchange completed on the real private
            # socket under the same exact entered identity.
            proj = outcome.projection
            pids = [pair_test.expected_pair_id(REQUEST_ID, proj, c)
                    for c in proj.candidates]
            assert len(collaborator.starts) == 1
            assert [pair.pair_id for pair in
                    collaborator.starts[0].wire.pairs] == pids
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {pids[0]: 0.25, pids[1]: 0.5},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The relative entry remains usable and returns the same
            # query contract over the same fixtures: the distinct
            # request identity admits the second exchange on the same
            # bound client.
            provider2 = projection_test._provider(
                [projection_test._authority()])
            relative = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2,
                composition=dataclasses.replace(
                    composition, request_id=REQUEST_ID + "-rel"))
            assert relative.query == result.query
            assert relative.stage.kind == result.stage.kind
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in relative.stage.hits] == [
                (row.hit.ordinal, row.rerank_score)
                for row in result.stage.hits]
            assert relative.stage.model_fingerprint == \
                result.stage.model_fingerprint
            # The preserved ordinary result over the same fixtures.
            provider3 = projection_test._provider(
                [projection_test._authority()])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider3, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            # The held pin stays intact through the private effects.
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_expired_or_malformed_fixed_end_starts_no_work(tmp_path, monkeypatch):
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    try:
        # Any per-query private socket activity is refused if reached:
        # the bounded end is admitted before any kernel observation.
        def refused(*args, **kwargs):
            raise AssertionError("per-query private socket activity")

        monkeypatch.setattr(rlt.RerankLocalClient, "rerank", refused)
        monkeypatch.setattr(rlt.RerankLocalClient, "readiness", refused)
        cases = {
            "past": time.monotonic() - 1.0,
            "now": time.monotonic(),
            "over_ceiling": time.monotonic() + 120000 / 1000.0 + 1.0,
            "string": "10.0",
            "bool": True,
            "int": 10,
            "infinite": float("inf"),
            "nan": float("nan"),
            "none": None,
        }
        for _label, value in cases.items():
            calls = []

            def provider(boundary, admission):
                calls.append(boundary)
                raise AssertionError("kernel entered before end admission")

            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    None, None, "/nonexistent/retained", None, None, DOC,
                    provider, end=value, dense_k=1, lexical_k=1,
                    composition=composition)
            assert str(error.value) == "pinned query refused"
            assert calls == []
        # No kernel observation and no per-query socket activity in
        # any case.
        assert collaborator.starts == []
        assert transport.live_operations() == ()
        assert transport.results(OWNER) == {}
    finally:
        client.close()
        transport.close()


def test_late_usable_result_releases_no_detached_success(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The usable reply is delivered only after the caller's
            # exact absolute end: the bounded control stops the
            # exchange at that end and releases nothing.
            collaborator.worker_delay = 6.0
            end = time.monotonic() + 4.0
            provider = projection_test._provider(
                [projection_test._authority()])
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, end=end, dense_k=1, lexical_k=1,
                    pair_cap=2, composition=composition)
            assert str(error.value) == "pinned query refused"
            # The fixed deadline end: the dispatch effect was started
            # and the usable late reply is refused at the one
            # absolute end, before the release boundary.
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
            ]
            assert len(collaborator.starts) == 1
            # No detached success is released; the held pin is
            # intact.
            assert transport.results(OWNER) == {}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
            # The late delivery settles the admitted operation as a
            # terminal refusal and the slot releases once.
            assert transport_test._wait(
                lambda: (
                    len(collaborator.finish_outcomes) > 0
                    and isinstance(collaborator.finish_outcomes[-1],
                                   Refused)
                    and collaborator.finish_outcomes[-1].reason
                    == "terminal"
                ),
                timeout=10.0,
            )
            assert transport_test._wait(
                lambda: transport.inflight_count == 0, timeout=6.0)
        finally:
            collaborator.worker_delay = 0.0
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_fixed_end_retains_the_empty_and_pre_dispatch_fail_closed(
        dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            socket_calls = []

            def refused(*args, **kwargs):
                socket_calls.append(1)
                raise AssertionError("per-query private socket activity")

            monkeypatch.setattr(rlt.RerankLocalClient, "rerank", refused)
            monkeypatch.setattr(rlt.RerankLocalClient, "readiness", refused)
            # The established empty outcome under the bounded end:
            # the current authorization restricts every row of the
            # held snapshot.
            restrictions = p.Restrictions(schema_version=1, corpora=(),
                                           versions=())
            provider = projection_test._provider(
                [projection_test._authority(restrictions=restrictions)])
            result = q._search_retained_rerank_data_fixed_end(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, end=time.monotonic() + 10.0, dense_k=1,
                lexical_k=1, pair_cap=2, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The distinct empty interaction: the established empty
            # outcome is preserved and the stage result is absent.
            assert result.stage is None
            assert result.query.hybrid.fusion.hits == ()
            assert socket_calls == []
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            # The preserved ordinary empty result over the same
            # authorization.
            provider2 = projection_test._provider(
                [projection_test._authority(restrictions=restrictions)])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            # The established fail-closed pre-dispatch behavior under
            # the bounded end: the same current policy holds through
            # the native pair exposure and changes immediately before
            # the dispatch effect.
            provider3 = projection_test._provider(_authority_state(
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH_OTHER))
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider3, end=time.monotonic() + 10.0,
                    dense_k=1, lexical_k=1, pair_cap=2,
                    composition=composition)
            assert str(error.value) == "pinned query refused"
            assert provider3.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
                "before_pair_exposure",
                "before_dispatch",
            ]
            # No exposure at the dispatch effect: the worker request
            # was never started and no operation was admitted on the
            # private socket.
            assert socket_calls == []
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_fixed_end_retains_the_typed_scope_unavailable_outcome(
        dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The established typed scope-unavailable outcome under
            # the bounded end: the current authorization marks the
            # held partition unavailable for the reader.
            provider = projection_test._provider(
                [projection_test._authority(unavailable=(d["partition"],))])
            with pytest.raises(q.ScopeUnavailableError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, end=time.monotonic() + 10.0,
                    dense_k=1, lexical_k=1, pair_cap=2,
                    composition=composition)
            assert str(error.value) == "query scope unavailable"
            # The typed outcome is observed at the first policy
            # boundary: no encoding, no model work, no dispatch
            # effect and no per-query socket activity.
            assert provider.boundaries == ["before_encode"]
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()
