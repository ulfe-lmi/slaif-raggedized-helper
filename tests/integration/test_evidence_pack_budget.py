"""Bounded coherent evidence-budget selection over the literal
full-warning oracle (PAR-013-COHERENT-PACK-BUDGET-A).

The fixed private step (``evidence_pack_budget.select_evidence_pack_budget``)
sits after admission and support expansion and before citation
allocation: ordered indivisible groups of exact approved original
excerpt records (primary plus the support required to preserve its
meaning), the composed caller's required-group marks, and the supplied
trusted count operation over the complete ordered candidate evidence
sequence.  The fixture uses the real bounded original excerpt seam
over an actual staged enriched pin whose complete original is the
literal full warning

    Limit 5 A.\nExcept during startup.

- 33 ASCII fixture units, the complete header [0,11) and its
  qualifier [11,33) - and deterministic fixture counters over the
  complete exact ordered sequence input (group and excerpt
  boundaries retained; one unit per ASCII character, a declared
  fixture policy, never an installed-tokenizer claim):

- at capacity 33 the complete original bytes and the qualifier
  survive as the complete required group, the exact admitted total is
  33, and the original records pass through unchanged in the stable
  retained order; at capacity 32 the same required group yields the
  fixed insufficient-evidence outcome with no partial excerpt; the
  counter observes the complete ordered text as one sequence (a
  per-group additive count is never made);
- an optional group case in which the full sequence is one unit over
  and the coherent required group still fits (the optional group is
  dropped, never at the expense of a required one), and the complete
  candidate retained when it fits, in final group order;
- a context where the additive per-group counts differ from the
  complete-sequence count (a one-time sequence envelope unit per
  measured sequence): admission follows the complete-sequence
  observation;
- fixed typed content-free refusals (budget, groups, counter,
  duplicate, the existing registry selector limit) separated from the
  fixed insufficient-evidence outcome, including the empty required
  set and a wholly optional candidate.

All synthetic and offline: the owned 127.0.0.1 loopback and the
cached synthetic native fixture are the only execution; the entry
under test starts no worker and loads no model package or weights.
Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import _complete  # noqa: E402
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    canonical_map,
    digest,
    wire,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401, E402
    restore_owned_directories,
)
from test_source_evidence import (  # noqa: E402
    _acquire,
    _authority,
    _expose,
    _hit,
    _provider,
    _stage,
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_vectors,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_retrieval as er,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_pack_budget as epb,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    retrieval_representation as rr,
)
from slaif_raggedized_helper import (  # noqa: E402
    schema,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

# The literal full-warning oracle: the complete original is 33 ASCII
# fixture units and its qualifier occupies [11, 33).
WARNING_DOC = "Limit 5 A.\nExcept during startup."
HEADER_SPAN = (0, 11)
QUALIFIER_SPAN = (11, 33)

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64


def _ascii_units(sequence):
    """The literal fixture count: one unit per ASCII character of the
    complete exact ordered candidate evidence sequence (a declared
    fixture policy, never an installed-tokenizer claim); the group and
    excerpt boundaries in the input carry no units of their own, so
    the required group reproduces the full 33-unit exact warning text."""
    total = 0
    for group_texts in sequence:
        for text in group_texts:
            total += len(text.encode("ascii"))
    return total


def _envelope_units(sequence):
    """The second deterministic fixture counter: one unit per ASCII
    character of the complete exact ordered sequence plus one sequence
    envelope unit per measured sequence, so individually measured
    groups summed differ from the complete selected measurement."""
    return _ascii_units(sequence) + 1


@pytest.fixture
def warning_world(tmp_path, server):
    """One actual staged enriched snapshot over the literal 33-unit
    ASCII warning original: the shared synthetic native session, the
    real bundle, one real owned annotation, the real enriched render
    and the admitted row, all under the locked synthetic setup.  The
    fixture refuses loudly if the locked setup stops producing the
    complete warning original as one block."""
    paths, runtime, make = make_native(tmp_path)
    raw = WARNING_DOC.encode("utf-8")
    root = tmp_path / "root"
    root.mkdir()
    (root / "x").write_bytes(raw)
    source = dict(
        logical_id="x",
        relative_path="x",
        display_uri="urn:owned-x",
        corpus="ctx",
        access_labels=["internal"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        title="Warning Titre",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )
    sources = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[source])).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    derived_root = v2._store_root(tmp_path, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (
            make(paths[0], "bge_body"),
            make(paths[0], "bge_representation"),
            make(paths[1], "reranker_pair"),
        )
        revision = store.admit(root, sources[0])
        metadata, members, item, result = make_bundle(store, revision, defs, runtime)
        assert len(result.chunks) >= 1
        # The single block carries the complete 33-character warning
        # original; the fragment spans the whole block.
        target = result.chunks[0]
        fragments = [f for f in target.fragments if type(f) is p.SourceFragment]
        assert fragments
        fragment = fragments[0]
        ordinal = result.chunks.index(target)
        block = next(b for b in item.blocks if b.block_id == fragment.block_id)
        assert block.text == WARNING_DOC
        assert (fragment.start, fragment.end) == (0, len(WARNING_DOC))
        journey = dict(
            store=store,
            rev_a=revision,
            registry=p.Registry((revision,), (item.dependency,), item.blocks),
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
        )
        handle = _complete(journey, target, tmp_path, "ex-a", derived, server)
        assert handle[3].status == "RUNNING" and handle[5].count("/v1/responses") == 1
        bundle_id = ingestion_store.publish(store, derived, metadata, members)
        bundle = ingestion_store.load(store, derived, bundle_id)
        scope = bundle.scope.model_dump(mode="json")
        # The canonical source-scope digest of the bundle scope: the
        # exact bytes the retained row must carry for the bound chunk.
        scope_sha256 = hashlib.sha256(
            se._json(bundle.scope.model_dump(mode="json"))
        ).hexdigest()
        partition = schema.fingerprint(
            dict(
                schema=1,
                corpus=scope["corpus"],
                version=scope["version"],
                labels=scope["labels"],
            )
        )
        rep = er._owned_enriched_render(
            handle[2],
            handle[1].plan_bytes,
            handle[0],
            original=revision,
            registry=journey["registry"],
            approved_blocks=item.blocks,
            target=target,
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            store=derived,
            definition=defs[1],
            native_runtime=runtime,
        )
        assert rep.count == nt.count(defs[1], runtime, rep.text)
        matrix = np.zeros((1, 1024), dtype="<f4")
        matrix[0, 0] = 1.0
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(
                dict(
                    kind=esr.ENRICHED_POLICY_KIND,
                    enriched_policy=asdict(rr.EnrichedPolicy()),
                    batch_policy=asdict(rr.BatchPolicy()),
                )
            )[7:],
            chunk_policy_fingerprint=target.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )
        scope_sha = schema.fingerprint(
            dict(kind="embedding-source-scope-v1", scope=rep.scope.model_dump(mode="json"))
        )[7:]
        batch_obj = dict(
            schema=1,
            kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID,
                inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header["representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID,
            ),
            rows=[
                dict(
                    chunk_id=rep.chunk_id,
                    revision_id=rep.revision_id,
                    extraction_id=rep.extraction_id,
                    representation_id=rep.representation_id,
                    rendered_sha256=rep.rendered_sha256,
                    source_scope_sha256=scope_sha,
                    input_sha256=rep.count.input_sha256,
                    token_count=rep.count.count,
                )
            ],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint(),
        )
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(
                ordinal=ordinal,
                partition_id=partition,
                partition_row=0,
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=scope_sha,
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json),
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(batch_metadata),
                batch_row=0,
                execution_fingerprint=EXECUTION_FINGERPRINT,
            )
        ]
        yield dict(
            store=store,
            derived=derived,
            derived_root=derived_root,
            revision=revision,
            target=target,
            ordinal=ordinal,
            fragment=fragment,
            block=block,
            handle=handle,
            raw=raw,
            partition=partition,
            header=header,
            wire_rows=wire_rows,
            map_bytes=canonical_map(header, wire_rows),
            bundle_id=bundle_id,
            scope_sha256=scope_sha256,
        )
    finally:
        derived.close()
        store.close()


def _load_groups(d, root, final, spans):
    """Load the exact approved original excerpt records for the literal
    spans through the real bounded seam under one held pin, in the
    supplied order, with the first span's group required."""
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    assert owner.state == "ACTIVE"
    records = []
    for span in spans:
        hit = _hit(d, start=span[0], end=span[1])
        records.append(_expose(d, root, owner, _provider([_authority(d)]), hit))
    return owner, records


def test_required_group_capacity_boundary_and_full_sequence_count(
    warning_world, tmp_path
):  # noqa: F811
    d = warning_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    owner, (ex_header, ex_qualifier) = _load_groups(
        d, root, final, [HEADER_SPAN, QUALIFIER_SPAN]
    )
    # The literal full-warning oracle: the complete original bytes and
    # the qualifier at [11, 33), released by the real seam.
    assert ex_header.excerpt_bytes == b"Limit 5 A.\n"
    assert ex_qualifier.excerpt_bytes == b"Except during startup."
    assert (
        ex_header.excerpt_bytes + ex_qualifier.excerpt_bytes
        == WARNING_DOC.encode("utf-8")
    )
    required_group = epb.EvidenceGroup(
        primary=ex_header, support=(ex_qualifier,), required=True)

    # At capacity 33 the complete required group survives: the exact
    # admitted total, the original records passed through unchanged in
    # the stable retained order.
    calls = []

    def counting(full_text):
        calls.append(full_text)
        return _ascii_units(full_text)

    result = epb.select_evidence_pack_budget((required_group,), 33, counting)
    assert type(result) is epb.EvidenceBudgetSelection
    assert result.admitted_total == 33
    assert result.groups == (required_group,)
    assert result.groups[0] is required_group
    assert result.excerpts == (ex_header, ex_qualifier)
    assert result.excerpts[0] is ex_header
    assert result.excerpts[1] is ex_qualifier
    # The fixture count observes the complete exact ordered sequence
    # with its group and excerpt boundaries as one complete sequence:
    # a single call, the complete selected order and boundaries,
    # never a per-group count, and the counter reproduces the full
    # 33-unit exact warning text from it.
    assert calls == [(("Limit 5 A.\n", "Except during startup."),)]
    assert _ascii_units(calls[0]) == 33
    # The complete original bytes and the qualifier survive.
    assert b"".join(r.excerpt_bytes for r in result.excerpts) == WARNING_DOC.encode(
        "utf-8"
    )

    # At capacity 32 the same required group is wholly unaffordable:
    # the fixed insufficient-evidence outcome, with no partial
    # required group and no excerpt at all.
    calls.clear()
    under = epb.select_evidence_pack_budget((required_group,), 32, counting)
    assert type(under) is epb.EvidenceBudgetInsufficient
    assert under.reason == "insufficient-evidence"
    assert not hasattr(under, "groups")
    assert not hasattr(under, "excerpts")
    assert calls == [(("Limit 5 A.\n", "Except during startup."),)]

    # An empty required set (a wholly optional candidate) yields the
    # fixed outcome as well, before any complete-sequence
    # measurement.
    optional_group = epb.EvidenceGroup(primary=ex_header, support=())
    calls.clear()
    empty_required = epb.select_evidence_pack_budget(
        (optional_group,), 33, counting)
    assert type(empty_required) is epb.EvidenceBudgetInsufficient
    assert calls == []
    # An empty candidate has the same fixed outcome.
    assert type(epb.select_evidence_pack_budget((), 33, counting)) is (
        epb.EvidenceBudgetInsufficient
    )
    owner.close()
    assert owner.state == "CLOSED"


def test_optional_group_policy_and_additive_difference(
    warning_world, tmp_path
):  # noqa: F811
    d = warning_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    owner, (ex_header, ex_qualifier, ex_optional) = _load_groups(
        d, root, final, [HEADER_SPAN, QUALIFIER_SPAN, (0, 2)]
    )
    assert ex_optional.excerpt_bytes == b"Li"
    required_group = epb.EvidenceGroup(
        primary=ex_header, support=(ex_qualifier,), required=True)
    optional_group = epb.EvidenceGroup(primary=ex_optional, support=())
    groups = (required_group, optional_group)

    # The full sequence is one unit over the coherent required group:
    # complete candidate 35, required group 33.  At capacity 34 the
    # optional group is dropped - never at the expense of a required
    # one - and the required group is retained in the stable order.
    result = epb.select_evidence_pack_budget(groups, 34, _ascii_units)
    assert type(result) is epb.EvidenceBudgetSelection
    assert result.admitted_total == 33
    assert result.groups == (required_group,)
    assert result.excerpts == (ex_header, ex_qualifier)
    assert result.excerpts[0] is ex_header
    assert result.excerpts[1] is ex_qualifier

    # When the complete candidate fits, the complete candidate is
    # retained in final group order.
    full = epb.select_evidence_pack_budget(groups, 35, _ascii_units)
    assert type(full) is epb.EvidenceBudgetSelection
    assert full.admitted_total == 35
    assert full.groups == groups
    assert full.excerpts == (ex_header, ex_qualifier, ex_optional)
    assert full.excerpts[2] is ex_optional

    # The additive per-group counts differ from the complete selected
    # measurement under the sequence-envelope fixture counter: the two
    # actual groups measured individually (11 + 1) + (22 + 1) = 35,
    # the complete selected sequence 33 + 1 = 34.  The fixture asserts
    # the complete measurement differs from the sum of the
    # individually measured groups, and the measured whole-candidate
    # outcome is correct: at capacity 34 the two-group required set is
    # admitted at its exact complete count, where a per-group additive
    # count would refuse, and at capacity 33 it is insufficient.
    group_a = epb.EvidenceGroup(primary=ex_header, support=(), required=True)
    group_b = epb.EvidenceGroup(primary=ex_qualifier, support=(), required=True)
    individual = _envelope_units((("Limit 5 A.\n",),)) + _envelope_units(
        (("Except during startup.",),))
    complete = _envelope_units(
        (("Limit 5 A.\n",), ("Except during startup.",)))
    assert individual == 35 and complete == 34
    assert complete != individual
    result = epb.select_evidence_pack_budget(
        (group_a, group_b), 34, _envelope_units)
    assert type(result) is epb.EvidenceBudgetSelection
    assert result.admitted_total == complete
    assert result.groups == (group_a, group_b)
    assert result.excerpts == (ex_header, ex_qualifier)
    assert result.excerpts[0] is ex_header
    assert result.excerpts[1] is ex_qualifier
    under = epb.select_evidence_pack_budget(
        (group_a, group_b), 33, _envelope_units)
    assert type(under) is epb.EvidenceBudgetInsufficient
    owner.close()
    assert owner.state == "CLOSED"


def test_field_shape_duplicate_and_counter_refusals(
    warning_world, tmp_path
):  # noqa: F811
    d = warning_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    owner, (ex_header, ex_qualifier) = _load_groups(
        d, root, final, [HEADER_SPAN, QUALIFIER_SPAN]
    )
    required_group = epb.EvidenceGroup(
        primary=ex_header, support=(ex_qualifier,), required=True)

    def refused(budget=33, counter=_ascii_units, expected="budget"):
        with pytest.raises(epb.PackBudgetRefused) as error:
            epb.select_evidence_pack_budget(
                (required_group,), budget, counter)
        assert error.value.reason == expected

    # Field and shape refusals are fixed typed content-free refusals,
    # separate from the insufficient-evidence outcome.
    for bad in (0, -1, "33", 33.0, True, None):
        refused(budget=bad)
    refused(counter="count", expected="counter")
    refused(counter=None, expected="counter")
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget(
            [required_group], 33, _ascii_units)
    assert error.value.reason == "groups"
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget(
            ("group",), 33, _ascii_units)
    assert error.value.reason == "groups"
    for bad_group in (
        epb.EvidenceGroup(primary=object(), support=()),
        epb.EvidenceGroup(primary=ex_header, support="x"),
        epb.EvidenceGroup(primary=ex_header, support=[ex_qualifier]),
        epb.EvidenceGroup(primary=ex_header, support=(object(),)),
        epb.EvidenceGroup(primary=ex_header, support=(), required="yes"),
    ):
        with pytest.raises(epb.PackBudgetRefused) as error:
            epb.select_evidence_pack_budget((bad_group,), 33, _ascii_units)
        assert error.value.reason == "groups"
    # The existing citation registry selector limit bounds the
    # admitted candidate shape, applied from tuple lengths and the
    # remaining allowance before any traversal beyond the ceiling,
    # with zero counter calls.
    calls = []

    def recording(sequence):
        calls.append(sequence)
        return _ascii_units(sequence)

    overlong_support = epb.EvidenceGroup(
        primary=ex_header,
        support=tuple([ex_qualifier] * cr.MAX_SELECTORS),
    )
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget((overlong_support,), 33, recording)
    assert error.value.reason == "groups"
    assert calls == []
    overlong_groups = tuple(
        epb.EvidenceGroup(primary=ex_header, support=(), required=True)
        for _ in range(cr.MAX_SELECTORS + 1)
    )
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget(overlong_groups, 10**9, recording)
    assert error.value.reason == "groups"
    assert calls == []
    # A duplicate occurrence of an exact excerpt refuses: the same
    # record as another group's support, and the same span reloaded
    # as a distinct record.
    duplicate_support = epb.EvidenceGroup(
        primary=ex_header, support=(ex_qualifier, ex_qualifier), required=True)
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget((duplicate_support,), 33, _ascii_units)
    assert error.value.reason == "duplicate"
    cross_groups = (
        required_group,
        epb.EvidenceGroup(primary=ex_header, support=()),
    )
    with pytest.raises(epb.PackBudgetRefused) as error:
        epb.select_evidence_pack_budget(cross_groups, 33, _ascii_units)
    assert error.value.reason == "duplicate"
    # An invalid counter observation refuses, separate from both the
    # field refusals and the insufficient-evidence outcome.
    for bad_result in (33.0, -1, "33", None):
        refused(counter=lambda text, r=bad_result: r, expected="counter")
    # The trusted counter itself failing refuses with the same fixed
    # counter reason.

    def failing(sequence):
        raise ValueError("counter failure")

    refused(counter=failing, expected="counter")
    owner.close()
    assert owner.state == "CLOSED"


def test_held_end_guards_measurement_materialization(
    warning_world, tmp_path, monkeypatch
):  # noqa: F811
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(warning_world, root)
    owner, (header,) = _load_groups(warning_world, root, final, [HEADER_SPAN])
    groups = (epb.EvidenceGroup(primary=header, required=True),)
    end = 101.0
    now = end
    monkeypatch.setattr(epb, "time", SimpleNamespace(monotonic=lambda: now))
    original_materialize = epb._measurement_input
    materialized = []
    counts = []

    def materialize(selected):
        nonlocal now
        sequence = original_materialize(selected)
        materialized.append(sequence)
        now = end
        return sequence

    monkeypatch.setattr(epb, "_measurement_input", materialize)
    try:
        for invalid_end in (end, end - 1.0, None, True, 102, float("inf"), float("nan")):
            with pytest.raises(epb.PackBudgetRefused) as refused:
                epb.select_evidence_pack_budget(groups, 11, counts.append, end=invalid_end)
            assert refused.value.reason == "end"
        assert materialized == counts == []

        original_admit = epb._admit_group

        def admit(selected, remaining):
            nonlocal now
            allowance = original_admit(selected, remaining)
            now = end
            return allowance

        # Group admission crosses the end at zero materializations.
        now = end - 1.0
        with monkeypatch.context() as patch:
            patch.setattr(epb, "_admit_group", admit)
            with pytest.raises(epb.PackBudgetRefused) as refused:
                epb.select_evidence_pack_budget(groups, 11, counts.append, end=end)
            assert refused.value.reason == "end"
        assert materialized == counts == []

        # Materialization crosses the end after admission, at zero counter calls.
        now = end - 1.0
        with pytest.raises(epb.PackBudgetRefused) as refused:
            epb.select_evidence_pack_budget(groups, 11, counts.append, end=end)
        assert refused.value.reason == "end"
        assert materialized == [(("Limit 5 A.\n",),)]
        assert counts == []
    finally:
        owner.close()
