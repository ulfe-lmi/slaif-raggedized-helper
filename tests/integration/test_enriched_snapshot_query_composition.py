"""Retained enriched pinned query with an actual resident CPU session
(PAR-011-ENRICHED-PINNED-QUERY-A).

The fixed private retained entry
(``raw_snapshot_query.search_retained_enriched_data``) connects one
actual retained enriched snapshot (one held ``PinOwner``) to the
normal bounded resident CPU query - dense and lexical scoring, fusion
and the original-backed citation result - through the qualified fixed
retained catalog entry:

- one genuine deterministic positive: two actual final enriched
  publications from the actual staged builder output (the first
  membership carrying a genuine original-only bundle, the second the
  admitted rows only) are bound to the actual admitted encoder space,
  definition, query policy and execution fingerprints of a separately
  controlled resident CPU session over the controlled synthetic worker
  fixture before publication; the actual generation-1 selection is
  acquired under its expected identity, and the retained entry serves
  the exact held snapshot through the actual session encoding: the
  returned ranker identity equals the just-materialized catalog ID,
  every fused citation is the exact ordered row of that catalog, the
  stored encoded response identity equals what the actual rankers
  consume, and the held target remains the admitted identity across
  the actual newer selection that completes inside the same request;
- the current scope and policy gates govern encoder start, retrieval
  and release: a narrowed or unavailable currently authorized
  partition receives the established truthful outcome before the
  encoder starts, and the same current query authorization revalidates
  after the last full held pin revalidation immediately before each
  effect: a changed test-owned policy during the potentially long
  retained materialization refuses at the actual encoder boundary with
  no encoder call, a bounded synthetic transition during a genuine
  late pin revalidation withholds the next effect, and a changed
  current policy before release refuses with the held pin and durable
  evidence unchanged;
- the fixed boundary: a crossed family, a closed owner, wrong stores
  or root, malformed deadlines, a non-open encoder, a non-owner caller
  and an incompatible query declaration against the actual session are
  all refused content-free, with the durable evidence unchanged;
- a compact matched fixture: the two normal calls (the normal raw
  pinned entry over the raw family and the retained entry over the
  enriched family) use the same resident encoder and produce equal
  payload bytes and identity, invoking encoding separately, over
  distinct snapshot and catalog identities with agreeing original
  revisions, dependencies, blocks, chunk bytes, source bytes and
  scopes, and the two fused original-citation sets agree on the case.

All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the approved pinned synthetic CPU setup
are the only execution; the resident session runs the controlled
synthetic worker and loads no model package or weights, and no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Baseline NOT_RUN.
DHA NONE.
"""

from dataclasses import replace
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_cpu_embedding_backend import make_tree  # noqa: E402
from test_cpu_embedding_worker_composition import FAKE  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_catalog_composition import call  # noqa: E402
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _build,
    _ids,
    _third_original,
    econtext,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    enc,
    final_core_of,
    final_id_of,
    publish,
    raw_snapshot,
    select,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    _counts,
    canonical_map,
    dual,  # noqa: F401
    wire,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401, E402
    restore_owned_directories,
)
from test_raw_snapshot_files_composition import complete  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    cpu_embedding_worker,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_artifacts,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)

TEXT = "hello"
EPOCH = "1" * 64
EPOCH_OTHER = "2" * 64


def _authority(epoch=EPOCH, grants=GRANTS_OK, restrictions=None, unavailable=()):
    return q.QueryAuthority(epoch, grants, restrictions, tuple(unavailable))


def _provider(state):
    boundaries = []

    def provider(boundary, admission):
        boundaries.append(boundary)
        return state[min(len(boundaries) - 1, len(state) - 1)]

    provider.boundaries = boundaries
    return provider


def _acquire(d, root, owner, snapshot_id, generation, observation):
    return owner._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        snapshot_id,
        generation,
        end=time.monotonic() + 30.0,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: observation[0],
    )


def _rows_ids(d):
    return tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))


def _session(d, tmp_path, monkeypatch):
    """One separately controlled resident CPU session over the
    controlled synthetic worker fixture: the FAKE framework is the only
    execution, no model package or weight is loaded, and the actual
    admitted identity is read from the real opened session."""
    cpu_root = tmp_path / "cpu-artifacts"
    manifest, _, _, definition, token = make_tree(cpu_root)
    data = d["defs"][1].artifact.read_bytes()
    (cpu_root / "tokenizer.json").write_bytes(data)
    entry = next(item for item in manifest["files"] if item["role"] == "tokenizer")
    entry.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, cpu_root)
    token = replace(token, sha256=entry["sha256"])
    script = tmp_path / "synthetic-framework.py"
    script.write_text(FAKE)
    original = cpu_embedding_worker._argv

    def isolated_fixture(*args):
        argv = original(*args)
        argv[argv.index("/worker.py") - 1] = str(script)
        return argv

    monkeypatch.setattr(cpu_embedding_worker, "_argv", isolated_fixture)
    cpu_runtime = native_tokenizers.Runtime(
        Path(os.environ["SLAIF_CPU_V2_TEST_ROOT"]),
        Path(os.environ["SLAIF_CPU_V2_TEST_PACKAGES"]),
        "python3.12",
    )
    worker_policy = cpu_embedding_worker.Policy(
        address_bytes=1024**3, cpu_seconds=30, lifetime_seconds=120
    )
    encoder = query_embedding.ResidentQueryEncoder(
        raw,
        cpu_root,
        definition,
        token,
        inv.inventory_id,
        d["runtime"],
        cpu_runtime,
        worker_policy=worker_policy,
    )
    encoder.__enter__()
    query = encoder.encode_query(TEXT)
    identity = dict(
        space=query.space_id,
        definition=query.definition_fingerprint,
        policy=query.query_policy_id,
        execution=query.execution_fingerprint[7:],
        inv=inv,
        query=query,
    )
    return encoder, identity


def _bound_builder(d, ids, identity):
    """The actual staged enriched candidate with the exact admitted
    encoder space, definition, query policy and execution fingerprints
    bound before publication; the synthetic producer stores the
    controlled corpus vectors unchanged."""
    actual = vector_codec.encode(d["matrix"], bs.POLICY)
    batch = json.loads(d["batch_metadata"])
    assert batch["vector_container_sha256"] == actual.container_sha256
    batch["dependencies"].update(
        space_id=identity["space"],
        definition_fingerprint=identity["definition"][7:],
        inventory_id=identity["inv"].inventory_id,
    )
    metadata = wire(batch)
    identifier = bs.publish(d["derived"], metadata, actual.container)
    mapped = [
        replace(
            row,
            batch_container_id=identifier,
            batch_metadata_sha256=hashlib.sha256(metadata).hexdigest(),
        )
        for row in d["wire_rows"]
    ]
    header = dict(
        d["header"], space_id=identity["space"], definition_fingerprint=identity["definition"]
    )
    map_bytes = canonical_map(header, mapped)
    context = econtext(
        space_id=identity["space"],
        definition_fingerprint=identity["definition"],
        query_policy_fingerprint=identity["policy"],
        query_execution_fingerprint=identity["execution"],
    )
    return raw_snapshot_file_builder.build_enriched(
        d["store"],
        d["derived"],
        map_bytes,
        ids,
        (),
        context,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence):
    assert _counts(d) == pre_counts
    post_trees, _ = _durable(d)
    for root in (d["store_root"], d["handles"]["a"][2], d["handles"]["c"][2]):
        assert post_trees[str(root)] == pre_trees[str(root)]
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_retained_enriched_pin_serves_the_actual_resident_query(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual

    # The genuine third original uses the shared synthetic native
    # session before the tokenizer arming.
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)

    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        # Two genuine final enriched candidates from the actual staged
        # builder output, bound to the actual admitted encoder
        # identity before publication: the first membership carries the
        # genuine original-only bundle, the second the admitted rows
        # only.
        staged1 = _bound_builder(d, _ids(d, bundle_e_id), identity)
        staged2 = _bound_builder(d, _rows_ids(d), identity)
        final1 = final_id_of(staged1.core_bytes)
        final2 = final_id_of(staged2.core_bytes)
        assert final1 != final2
        published1 = publish(d, root, staged1.core_bytes, staged1.files)
        assert published1.created and published1.snapshot_id == final1
        first = select(d, root, final1)
        assert first.pointer.generation == 1

        # The actual held enriched pin under its expected identity.
        observation = [v2.POLICY]
        owner = pin.PinOwner()
        held = _acquire(d, root, owner, final1, 1, observation)
        assert owner.state == "ACTIVE"
        assert held.data == first.data

        materialized = []
        real_load = catalog.load_retained_enriched_catalog

        def witnessing_load(*args, **kwargs):
            value = real_load(*args, **kwargs)
            materialized.append(value)
            return value

        monkeypatch.setattr(catalog, "load_retained_enriched_catalog", witnessing_load)

        provider = _provider([_authority()])
        result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, TEXT, provider
        )
        # The fixed boundary sequence: the initial authorization, the
        # same current authorization revalidated at the actual encoder
        # boundary, retrieval and release.
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        # The result is bound to the held snapshot and the actual
        # retained encoding.
        assert (result.snapshot_id, result.generation) == (final1, 1)
        assert result.pointer_bytes == first.pointer.pointer_bytes
        assert result.question_sha256 == hashlib.sha256(TEXT.encode()).hexdigest()
        assert result.query_payload_sha256 == identity["query"].payload_sha256
        assert result.query_execution_fingerprint == identity["execution"]
        assert result.authority_sha256 == q.lexical._authority_hash(GRANTS_OK, None)
        assert result.policy_epoch == EPOCH
        assert (
            result.execution_origin,
            result.authorization_status,
            result.qualification,
        ) == ("SUPPLIED_UNVERIFIED", "SUPPLIED_POLICY_PROVIDER_ONLY", "NOT_QUALIFIED")
        # The returned ranker identity is the just-materialized
        # catalog ID, and that catalog is the sole ranker input.
        assert len(materialized) == 1
        source = materialized[0]
        assert type(source) is catalog.EnrichedCatalog
        assert source.snapshot_id == final1
        assert (result.hybrid.snapshot_id, result.hybrid.catalog_id) == (
            final1,
            source.catalog_id,
        )
        assert (
            result.hybrid.dense.catalog_id == result.hybrid.lexical.catalog_id == source.catalog_id
        )
        # The exact retained original source citation: every fused hit
        # is the exact ordered row of that catalog.
        assert len(result.hybrid.fusion.hits) == 2
        for hit in result.hybrid.fusion.hits:
            row = source.rows[hit.ordinal]
            declaration = json.loads(row.declaration_bytes)
            assert (
                hit.chunk_id,
                hit.revision_id,
                hit.representation_id,
            ) == (
                declaration["chunk_id"],
                declaration["revision_id"],
                declaration["representation_id"],
            )
            assert hit.scope_bytes == row.scope_bytes
            assert hit.original_chunk_bytes == row.chunk_bytes
        assert {hit.original_chunk_bytes for hit in result.hybrid.fusion.hits} == {
            row.chunk_bytes for row in source.rows
        }
        # The current grants control both modalities over the same
        # admitted row set.
        assert result.hybrid.dense.eligible == result.hybrid.lexical.eligible == 2
        # The independent fixed directory load on the same identity
        # returns the same exact catalog.
        independent = call(d, root, final1)
        assert independent == source
        assert independent.catalog_id == source.catalog_id
        # The published core is bound to the actual session identity,
        # and the stored encoded response identity is what the actual
        # rankers consumed.
        core = json.loads(held.data.core_bytes)
        assert (
            core["embedding"]["space_id"],
            core["embedding"]["definition_fingerprint"],
            core["embedding"]["query_policy_fingerprint"],
            core["embedding"]["query_execution_fingerprint"],
        ) == (
            identity["space"],
            identity["definition"],
            identity["policy"],
            identity["execution"],
        )
        # A narrowed current grant still serves the held snapshot with
        # zero eligible everywhere and no ranked result.
        narrowed = q.records.Grants(schema_version=1, corpora=(), versions=(), labels=())
        narrowed_provider = _provider([_authority(grants=narrowed)])
        narrowed_result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, TEXT, narrowed_provider
        )
        assert narrowed_result.snapshot_id == final1
        assert narrowed_result.hybrid.dense.eligible == narrowed_result.hybrid.lexical.eligible == 0
        assert narrowed_result.hybrid.fusion.hits == ()
        assert narrowed_result.query_payload_sha256 == identity["query"].payload_sha256

        # The actual newer selection completes inside the same request
        # that crosses the final boundary: after the real materialized
        # parts return and before the final held revalidation, the
        # actual generation-2 selection completes, and the returned
        # result is still the held generation.
        advance = {}
        real_materialize = catalog._materialize_enriched

        def advance_witness(*args, **kwargs):
            parts = real_materialize(*args, **kwargs)
            advance["published"] = publish(d, root, staged2.core_bytes, staged2.files)
            advance["second"] = select(d, root, final2, first.pointer.pointer_bytes)
            return parts

        with monkeypatch.context() as witness:
            witness.setattr(catalog, "_materialize_enriched", advance_witness)
            advanced = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, TEXT, provider
            )
        assert advance["published"].created and advance["published"].snapshot_id == final2
        assert advance["second"].pointer.generation == 2
        assert (advanced.snapshot_id, advanced.generation) == (final1, 1)
        assert advanced.hybrid.catalog_id == source.catalog_id
        # The held target remains the admitted identity across the
        # subsequent selection.
        assert owner.check() == held
        assert held.data.core_bytes == final_core_of(staged1.core_bytes)
        owner2 = pin.PinOwner()
        observed = _acquire(d, root, owner2, final2, 2, observation)
        assert observed.pointer.generation == 2
        assert observed.pointer.snapshot_id == final2
        assert observed.data == advance["second"].data

        # The lifetime boundary: close releases the state machine
        # exactly, with the durable evidence unchanged and no new
        # annotation, tokenizer start or selection.
        owner.close()
        owner2.close()
        assert owner.state == "CLOSED" and owner2.state == "CLOSED"
        _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence)
        assert not reached
    finally:
        encoder.close()


def test_retained_enriched_pin_scope_and_policy_outcomes(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    synthetic_root = tmp_path / "synthetic-root"
    synthetic_root.mkdir(mode=0o700)

    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        staged1 = _bound_builder(d, _ids(d, bundle_e_id), identity)
        final1 = final_id_of(staged1.core_bytes)
        publish(d, root, staged1.core_bytes, staged1.files)
        select(d, root, final1)

        # The incompatible-declaration snapshot: the same staged
        # builder output with the dual synthetic context identity
        # instead of the actual admitted session.
        staged_s = _build(d, _ids(d, bundle_e_id))
        final_s = final_id_of(staged_s.core_bytes)
        assert final_s != final1
        publish(d, synthetic_root, staged_s.core_bytes, staged_s.files)
        select(d, synthetic_root, final_s)

        observation = [v2.POLICY]
        owner = pin.PinOwner()
        held = _acquire(d, root, owner, final1, 1, observation)
        owner_s = pin.PinOwner()
        held_s = _acquire(d, synthetic_root, owner_s, final_s, 1, observation)

        encodes = []
        original_encode = encoder.encode_query

        def counted_encode(text):
            encodes.append(text)
            return original_encode(text)

        monkeypatch.setattr(encoder, "encode_query", counted_encode)

        # A narrowed or unavailable currently authorized partition
        # receives the established truthful outcome, and the encoder is
        # never started.
        unavailable_provider = _provider([_authority(unavailable=(d["partition"],))])
        with pytest.raises(q.ScopeUnavailableError):
            q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, TEXT, unavailable_provider
            )
        assert encodes == []
        assert owner.state == "ACTIVE"
        assert unavailable_provider.boundaries == ["before_encode"]

        # A changed test-owned policy during the potentially long
        # retained materialization refuses at the actual encoder
        # boundary with no encoder call: the policy observation flips
        # after the real materialized parts return, and the same
        # current query authorization no longer holds at the encoder
        # boundary.
        state = [_authority(), _authority()]
        real_materialize = catalog._materialize_enriched
        materialized = []
        seen = []

        def mid_witness(*args, **kwargs):
            parts = real_materialize(*args, **kwargs)
            materialized.append(1)
            state[1] = _authority(EPOCH_OTHER)
            return parts

        def mid_provider(boundary, admission):
            value = state[min(len(seen), 1)]
            seen.append((boundary, value.epoch))
            return value

        with monkeypatch.context() as witness:
            witness.setattr(catalog, "_materialize_enriched", mid_witness)
            with pytest.raises(q.PinnedQueryError):
                q.search_retained_enriched_data(
                    d["store"],
                    d["derived"],
                    str(root),
                    owner,
                    encoder,
                    TEXT,
                    mid_provider,
                )
        # The real materializer finished exactly once, and the actual
        # second before_encode callback saw the changed epoch at the
        # asserted policy boundary.
        assert materialized == [1]
        assert seen == [("before_encode", EPOCH), ("before_encode", EPOCH_OTHER)]
        assert encodes == []
        assert owner.state == "ACTIVE"

        # A bounded synthetic transition during a genuine late pin
        # revalidation: the test-owned policy flips after the last full
        # held revalidation completes its actual physical reopen before
        # the encoder boundary, and the next effect is withheld.
        late_state = [_authority(), _authority()]
        late_checks = []
        late_seen = []
        real_check = owner.check

        def late_check(*args, **kwargs):
            value = real_check(*args, **kwargs)
            late_checks.append(1)
            if len(late_checks) == 5:
                late_state[1] = _authority(EPOCH_OTHER)
            return value

        def late_provider(boundary, admission):
            value = late_state[min(len(late_seen), 1)]
            late_seen.append((boundary, value.epoch))
            return value

        with monkeypatch.context() as late_witness:
            late_witness.setattr(owner, "check", late_check)
            with pytest.raises(q.PinnedQueryError):
                q.search_retained_enriched_data(
                    d["store"],
                    d["derived"],
                    str(root),
                    owner,
                    encoder,
                    TEXT,
                    late_provider,
                )
        # The genuine late revalidation (the captured check, the pre-
        # materialization pin check, the two retained checks and the
        # last full check before the encoder boundary) finished before
        # the transition, the actual second before_encode callback saw
        # the changed epoch, and the encoder was never started.
        assert late_checks == [1, 1, 1, 1, 1]
        assert late_seen == [("before_encode", EPOCH), ("before_encode", EPOCH_OTHER)]
        assert encodes == []
        assert owner.state == "ACTIVE"

        # A changed current policy before release refuses with the
        # held pin and the durable evidence unchanged.
        release_boundaries = []

        def release_provider(boundary, admission):
            release_boundaries.append(boundary)
            if boundary == "before_return":
                return _authority(EPOCH_OTHER)
            return _authority()

        with pytest.raises(q.PinnedQueryError):
            q.search_retained_enriched_data(
                d["store"],
                d["derived"],
                str(root),
                owner,
                encoder,
                TEXT,
                release_provider,
            )
        assert release_boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        assert owner.check() == held
        assert owner.state == "ACTIVE"

        # An incompatible query declaration: the actual session cannot
        # leave a ranked result over the synthetic-context snapshot.
        with pytest.raises(q.PinnedQueryError):
            q.search_retained_enriched_data(
                d["store"],
                d["derived"],
                str(synthetic_root),
                owner_s,
                encoder,
                TEXT,
                _provider([_authority()]),
            )
        assert encodes == [TEXT, TEXT]
        assert owner_s.state == "ACTIVE"
        assert owner_s.check() == held_s

        owner.close()
        owner_s.close()
        assert owner.state == "CLOSED" and owner_s.state == "CLOSED"
        _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence)
        assert not reached
    finally:
        encoder.close()


def test_retained_enriched_pin_boundary_refusals(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual

    # The genuine raw family uses the shared synthetic native session
    # before the tokenizer arming.
    raw_core, raw_files = raw_snapshot(d)
    reached = _forbidden_session(monkeypatch)

    raw_root = tmp_path / "raw-root"
    raw_root.mkdir(mode=0o700)
    raw_pub = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), raw_core, raw_files
    )
    selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id, None
    )
    raw_owner = pin.PinOwner()
    raw_owner.acquire_selected_data(d["store"], d["derived"], str(raw_root))
    assert raw_owner.state == "ACTIVE"

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    staged1 = _build(d, _rows_ids(d))
    final1 = final_id_of(staged1.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    select(d, root, final1)
    observation = [v2.POLICY]
    owner = pin.PinOwner()
    _acquire(d, root, owner, final1, 1, observation)

    # A recording revalidation witness that stays empty at the end:
    # every boundary refusal is distinguished from an unexpected held
    # revalidation.
    checks = []
    real_check = owner.check

    def recording_check(*args, **kwargs):
        checks.append(1)
        return real_check(*args, **kwargs)

    monkeypatch.setattr(owner, "check", recording_check)

    def fake_encoder(state="open"):
        value = object.__new__(q.query_embedding.ResidentQueryEncoder)
        value._state = state
        return value

    open_encoder = fake_encoder("open")
    provider = _provider([_authority()])
    args = (d["store"], d["derived"], str(root), owner, open_encoder, TEXT, provider)

    # Crossed family: an active raw owner on its own genuine root.
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(
            d["store"], d["derived"], str(raw_root), raw_owner, open_encoder, TEXT, provider
        )
    # A non-owner caller and wrong store types.
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), object(), open_encoder, TEXT, provider
        )
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(
            d["derived"], d["derived"], str(root), owner, open_encoder, TEXT, provider
        )
    # A wrong root string and a non-open encoder.
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(
            d["store"], d["derived"], str(root) + "x", owner, open_encoder, TEXT, provider
        )
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, fake_encoder("closed"), TEXT, provider
        )
    # Malformed deadlines.
    for bad in (0, 120001, "120000"):
        with pytest.raises(q.PinnedQueryError):
            q.search_retained_enriched_data(*args, deadline_ms=bad)
    # A closed owner.
    owner.close()
    assert owner.state == "CLOSED"
    with pytest.raises(q.PinnedQueryError):
        q.search_retained_enriched_data(*args)
    raw_owner.close()
    assert checks == []
    assert not reached


def test_resident_cpu_matched_variants_share_one_encoder_identity(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual

    # The genuine raw family over the owned bundles uses the shared
    # synthetic native session before the tokenizer arming.
    _, raw_files = raw_snapshot(d)
    reached = _forbidden_session(monkeypatch)

    enriched_root = tmp_path / "enriched-data"
    enriched_root.mkdir(mode=0o700)
    raw_root = tmp_path / "raw-data"
    raw_root.mkdir(mode=0o700)

    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        query = identity["query"]
        # The enriched variant: the actual staged builder output bound
        # to the actual admitted encoder identity, published, selected
        # and retained.
        staged = _bound_builder(d, _rows_ids(d), identity)
        final = final_id_of(staged.core_bytes)
        published = publish(d, enriched_root, staged.core_bytes, staged.files)
        assert published.created and published.snapshot_id == final
        select(d, enriched_root, final)
        observation = [v2.POLICY]
        owner = pin.PinOwner()
        _acquire(d, enriched_root, owner, final, 1, observation)
        provider = _provider([_authority()])
        enriched_result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(enriched_root), owner, encoder, TEXT, provider
        )
        owner.close()

        # The raw variant: the genuine raw family over the same owned
        # bundles, its row map and stored batches re-declared to the
        # same actual encoder identity, published and selected through
        # the normal raw pinned entry.
        raw_mapping = json.loads(dict(raw_files)["map"])
        raw_mapping.update(
            space_id=identity["space"], definition_fingerprint=identity["definition"]
        )
        for raw_row in raw_mapping["rows"]:
            batch_id = raw_row["batch_container_id"]
            stored = d["derived"].load(batch_id)
            before = derived_store._encode(derived_store._parse(stored.manifest)["metadata"])
            matrix = bs.load(d["derived"], batch_id, before).matrix
            payload = vector_codec.encode(matrix, bs.POLICY).container
            metadata = json.loads(before)
            metadata["dependencies"].update(
                space_id=identity["space"],
                definition_fingerprint=identity["definition"][7:],
                inventory_id=identity["inv"].inventory_id,
            )
            blob = wire(metadata)
            raw_row["batch_container_id"] = bs.publish(d["derived"], blob, payload)
            raw_row["batch_metadata_sha256"] = hashlib.sha256(blob).hexdigest()
        ids = tuple(sorted({r["bundle_container_id"] for r in raw_mapping["rows"]}))
        raw_core, payloads = complete(d["store"], d["derived"], raw_mapping, ids)
        raw_core["embedding"].update(
            query_policy_fingerprint=identity["policy"],
            query_execution_fingerprint=identity["execution"],
        )
        raw_pub = publication.publish_directory(
            d["store"], d["derived"], str(raw_root), enc(raw_core), payloads
        )
        selection.compare_and_select_data(
            d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id, None
        )
        raw_owner = pin.PinOwner()
        raw_owner.acquire_selected_data(d["store"], d["derived"], str(raw_root))
        raw_result = q.search_pinned_data(
            d["store"], d["derived"], str(raw_root), raw_owner, encoder, TEXT, provider
        )
        raw_owner.close()

        # The two normal calls use the same resident encoder and
        # produce equal payload bytes and identity; they invoke
        # encoding separately, each through the actual session.
        assert (
            enriched_result.query_payload_sha256,
            raw_result.query_payload_sha256,
        ) == (query.payload_sha256, query.payload_sha256)
        assert (
            enriched_result.query_execution_fingerprint,
            raw_result.query_execution_fingerprint,
        ) == (identity["execution"],) * 2
        # Each physically published variant has distinct snapshot and
        # catalog identities...
        assert enriched_result.snapshot_id == final != raw_result.snapshot_id
        assert enriched_result.hybrid.catalog_id != raw_result.hybrid.catalog_id
        enriched_catalog = call(d, enriched_root, final)
        raw_catalog = catalog.load_catalog(
            d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id
        )
        # ...while the exact original revisions, dependencies, blocks,
        # chunk bytes, source bytes and scope agree.
        assert (
            raw_catalog.revisions,
            raw_catalog.dependencies,
            raw_catalog.blocks,
        ) == (
            enriched_catalog.revisions,
            enriched_catalog.dependencies,
            enriched_catalog.blocks,
        )
        assert {
            (row.chunk_bytes, row.source_bytes, row.scope_bytes) for row in raw_catalog.rows
        } == {(row.chunk_bytes, row.source_bytes, row.scope_bytes) for row in enriched_catalog.rows}
        # The two fused original-citation sets agree on this case.
        assert {hit.original_chunk_bytes for hit in enriched_result.hybrid.fusion.hits} == {
            hit.original_chunk_bytes for hit in raw_result.hybrid.fusion.hits
        }
        # The honest synthetic evidence markers are preserved, with no
        # precision or installed-service claim.
        assert (
            enriched_result.execution_origin,
            enriched_result.qualification,
        ) == ("SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
        assert (raw_result.execution_origin, raw_result.qualification) == (
            "SUPPLIED_UNVERIFIED",
            "NOT_QUALIFIED",
        )
        assert not reached
    finally:
        encoder.close()
