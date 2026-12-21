"""Owned loopback witness for whole-parent contextualization requests
(orders 010-a/010-b).

ONE actual combined seam: owned manifest -> OriginalStore -> real structured
text extraction -> provenance.Registry -> deterministic chunk-counter
fixture chunks -> ParentRequestBuilder (bind_chunk + all-labels scope gate)
-> the pinned gateway envelope on owned 127.0.0.1 loopback HTTP.

Acceptance coverage (order 010-a criteria 1-4, preserved, plus the 010-b
whole-parent correction criteria 1-3):

- the parent view is the ordered original block records of one exact
  revision + extraction from real structured text extraction; the target
  chunks are built by the existing deterministic chunk-counter fixture
  (whitespace-split SUPPLIED_UNVERIFIED counts; no tokenizer/model/network);
- the supplied ordered view must be the COMPLETE verified registry
  selection for the target's exact revision + extraction: the two-target
  loopback pass supplies the full extraction, the complete view includes
  every target fragment, and incomplete contiguous parent subsets are
  refused with zero dispatch — one subset omitting a target original, the
  independently observed finding shape (one of three blocks, target
  fragments absent) and one containing the target while omitting another
  original block; same-revision blocks of another extraction stay
  ineligible;
- Registry.bind_chunk and the existing all-labels reader scope check gate
  every request; caller grants and restrictions are explicit; scope and
  structural-budget refusals raise a fixed error and dispatch ZERO loopback
  requests (no usable generation input is produced);
- the nominal annotation GeneratorRequest carries the trusted instruction
  and exactly two ordered items: the deterministic complete approved parent
  serialization (stable prefix) and the target ID/original fragments/text
  (varying suffix); the recorded loopback envelope preserves item order and
  the prefix bytes across the two targets;
- the versioned parent fingerprint is stable across the two targets and a
  changed original view or generation dependency invalidates the relevant
  identity; the per-target generation fingerprint is distinct;
- the structural budget is the EXACT UTF-8 byte count of the complete
  parent serialization within the existing schema limits, with an explicit
  finite deadline and the capped requested output; the exact parent-byte
  boundary is verified (at-cap view builds, one byte over is refused with
  zero dispatch) and an oversized rejection materializes at most the
  configured cap plus one individually bounded original block and its
  marker; observed loopback usage is surfaced unchanged (safe usage
  reporting); no previously generated output becomes a source.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or model
downloads.
"""

from __future__ import annotations

import hashlib
import json
import tracemalloc

import pytest

from conftest import SYNTHETIC_API_KEY

from slaif_raggedized_helper import chunking, provenance_records as p, structured_text as st
from slaif_raggedized_helper.config import (
    GeneratorConfig,
    RouteCapabilities,
    RouteConfig,
)
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_OUTPUT_CAP_TOKENS,
    ANNOTATION_TEMPLATE_ID_V1,
    ContextualizationError,
    ParentRequestBuilder,
    Sampling,
    generation_fingerprint,
    parent_fingerprint,
    parent_serialization,
)
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    ModelIdentity,
)
from slaif_raggedized_helper.source_admission import (
    OriginalStore,
    Revision,
    Source,
    parse_manifest,
)

MODEL_NAME = "synthetic-qwen"
TEMPLATE_ID = ANNOTATION_TEMPLATE_ID_V1
INSTRUCTION = ANNOTATION_INSTRUCTION_V1
SAMPLING = Sampling(temperature=0.2, top_p=0.9)
MODEL = ModelIdentity(
    name=MODEL_NAME,
    adapter="gateway-responses",
    revision="fixture",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)
MODEL_NO_JSON = ModelIdentity(
    name=MODEL_NAME,
    adapter="gateway-responses",
    revision="fixture",
    declared_capabilities=frozenset({Capability.TEXT}),
)
GRANTS_OK = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("1",),
    labels=("internal", "restricted"),
)
GRANTS_NARROW = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("1",),
    labels=("internal",),
)


def sentence(words, prefix):
    return " ".join(f"{prefix}{j:04d}" for j in range(words)) + "."


# Two coherent sections of distinct, non-procedural prose (~280 words each:
# one chunk per section under the deterministic 512-word target). No
# warning/prerequisite/procedure/table/fence triggers.
DOC_A = (
    "# Context alpha\n"
    "\n"
    + sentence(280, "alpha")
    + "\n"
    "\n"
    "# Context beta\n"
    "\n"
    + sentence(280, "beta")
    + "\n"
)
DOC_B = "# Context gamma\n" + sentence(100, "gamma") + "\n"


# The independently observed owned three-block source shape (supervision
# audit/contextualization-order-preparation owned fixture): the exact
# two-paragraph original extracts to THREE ordered text blocks (paragraph,
# separator, paragraph) with two targets — target 1 spans blocks 0 and 1,
# target 2 spans block 2.
DOC_THREE = (
    "Set AB-17 to version v2.4 and use a 12 V supply. "
    "Do not enable extension mode during the initial run.\n\n"
    "The controller records duration in seconds. Use port P-8 for regular data "
    "and record the panel status before storage.\n"
)


def make_counters():
    """The existing deterministic chunk-counter fixture (006): whitespace-
    split SUPPLIED_UNVERIFIED counts; not a qualified tokenizer."""
    return chunking.Counters(
        "body-fixture",
        "representation-fixture",
        "pair-fixture",
        lambda t: len(t.split()),
        lambda t: len(t.split()),
        lambda q, t: len(q.split()) + len(t.split()) + 3,
    )


def build_store(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    raw_a, raw_b = DOC_A.encode("utf-8"), DOC_B.encode("utf-8")
    (root / "a").write_bytes(raw_a)
    (root / "b").write_bytes(raw_b)

    def source(name, raw, labels):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=list(labels),
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
        )

    sources = parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    source("a", raw_a, ("internal",)),
                    source("b", raw_b, ("internal", "restricted")),
                ],
            )
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    return store, [store.admit(root, s) for s in sources]


def build_journey(tmp_path):
    store, (rev_a, rev_b) = build_store(tmp_path)
    struct_a, struct_b = (
        st.extract(store, rev_a.revision_id),
        st.extract(store, rev_b.revision_id),
    )
    registry = p.Registry(
        (rev_a, rev_b),
        (struct_a.dependency, struct_b.dependency),
        struct_a.blocks + struct_b.blocks,
    )
    counters = make_counters()
    result_a = chunking.build(registry, struct_a.blocks, counters, "hello")
    result_b = chunking.build(registry, struct_b.blocks, counters, "hello")
    return store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b


def build_three_block_journey(tmp_path):
    """OWNED three-block seam over the independently observed source shape.

    The DOC_THREE original (the exact content of the independent owned
    fixture) extracts to THREE ordered text blocks. The registry also
    carries a SAME-REVISION second extraction over the copied block records
    (a different dependency definition), which proves same-revision
    other-extraction blocks stay ineligible for the primary parent view.
    The deterministic counter fixture with the observed word policy yields
    the observed two-target shape.
    """
    root = tmp_path / "root"
    root.mkdir()
    raw = DOC_THREE.encode("utf-8")
    (root / "three").write_bytes(raw)
    sources = parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    dict(
                        logical_id="three",
                        relative_path="three",
                        display_uri="urn:owned-three",
                        corpus="ctx",
                        access_labels=["internal"],
                        processing_approved=True,
                        redistribution_rights="allowed",
                        media_type="text/plain",
                        version="1",
                        size=len(raw),
                        sha256=hashlib.sha256(raw).hexdigest(),
                    )
                ],
            )
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    rev = store.admit(root, sources[0])
    struct = st.extract(store, rev.revision_id)
    blocks = struct.blocks
    # The observed three-block shape, pinned.
    assert len(blocks) == 3
    assert [b.order for b in blocks] == [0, 1, 2]
    second_dependency = p.Dependency(
        schema_version=1,
        revision_id=rev.revision_id,
        extraction_id=p.extraction_id("owned-three-second-extraction"),
        definition="owned-three-second-extraction",
    )
    second_blocks = tuple(
        block.model_copy(
            update={
                "extraction_id": second_dependency.extraction_id,
                # block IDs are registry-global; a second extraction of the
                # same revision carries its own records.
                "block_id": "s2-" + block.block_id,
            }
        )
        for block in blocks
    )
    registry = p.Registry(
        (rev,),
        (struct.dependency, second_dependency),
        blocks + second_blocks,
    )
    policy = chunking.Policy(target=24, soft_max=32, pair_max=80, query_reserve=8)
    result = chunking.build(registry, blocks, make_counters(), "hello", policy)
    # The observed two-target shape, pinned: target 1 spans blocks 0 and 1,
    # target 2 spans block 2.
    assert len(result.chunks) == 2

    def span_of(chunk):
        return [f.block_id for f in chunk.fragments if isinstance(f, p.SourceFragment)]

    assert span_of(result.chunks[0]) == [blocks[0].block_id, blocks[1].block_id]
    assert span_of(result.chunks[1]) == [blocks[2].block_id]
    return store, rev, struct, second_dependency, registry, result


def make_builder(registry, *, grants=GRANTS_OK, restrictions=None, model=MODEL,
                 sampling=SAMPLING, deadline_seconds=30.0,
                 max_parent_bytes=None):
    kwargs = dict(
        grants=grants,
        restrictions=restrictions,
        model=model,
        template_id=TEMPLATE_ID,
        instruction=INSTRUCTION,
        sampling=sampling,
        deadline_seconds=deadline_seconds,
    )
    if max_parent_bytes is not None:
        kwargs["max_parent_bytes"] = max_parent_bytes
    return ParentRequestBuilder(registry, **kwargs)


def make_generator(server_url):
    route = RouteConfig(
        base_url=f"{server_url}/v1",
        model=MODEL_NAME,
        timeout_seconds=5.0,
        capabilities=RouteCapabilities(json_mode=True),
    )
    config = GeneratorConfig(
        route=route,
        context_expected_tokens=2048,
        output_reserve_tokens=256,
        deadline_seconds=30.0,
        max_retries=0,
    )
    return GatewayGenerator(config, api_key=SYNTHETIC_API_KEY), route


def annotation_scenario():
    """Completed JSON per request; distinct observed usage per arrival order."""
    state = {"n": 0}

    def scenario(h, r):
        state["n"] += 1
        n = state["n"]
        text = (
            '{"context":"'
            f"010a-marker-{n}"
            '","support_block_ids":[],"needs_review":false}'
        )
        h._send_json(
            200,
            {
                "id": f"resp_010a_{n}",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": MODEL_NAME,
                "output": [
                    {
                        "id": f"m_{n}",
                        "type": "message",
                        "status": "completed",
                        "role": "assistant",
                        "content": [
                            {
                                "type": "output_text",
                                "text": text,
                                "annotations": [],
                                "logprobs": None,
                            }
                        ],
                        "phase": None,
                    }
                ],
                "usage": {"input_tokens": 110 + n, "output_tokens": 5 + n},
            },
        )

    return scenario


def test_whole_parent_two_target_loopback_witness(tmp_path, server):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    try:
        chunks_a = result_a.chunks
        assert len(chunks_a) == 2 and len(result_b.chunks) == 1
        # Deterministic counter fixture: supplied, unverified counts, not a
        # qualified tokenizer measurement.
        for chunk in chunks_a:
            assert all(c.availability == "available" for c in chunk.counts)
            assert all(
                c.provenance.startswith("SUPPLIED_UNVERIFIED:") for c in chunk.counts
            )
            assert any(
                c.provenance == "SUPPLIED_UNVERIFIED:body-fixture" for c in chunk.counts
            )
        # Same-scope binding through the registry for every target.
        for chunk in (*chunks_a, result_b.chunks[0]):
            scope = registry.bind_chunk(chunk)
            assert scope.revision_id in (
                rev_a.revision_id,
                rev_b.revision_id,
            )

        srv = server(annotation_scenario())
        generator, route = make_generator(srv.url)
        builder = make_builder(registry)

        built_a1 = builder.build_request(
            rev_a.revision_id,
            struct_a.dependency.extraction_id,
            struct_a.blocks,
            chunks_a[0],
        )
        built_a2 = builder.build_request(
            rev_a.revision_id,
            struct_a.dependency.extraction_id,
            struct_a.blocks,
            chunks_a[1],
        )

        # Criterion 3: parent digest stable across the two targets; distinct
        # per-target generation identity.
        assert (
            built_a1.parent.fingerprint
            == built_a2.parent.fingerprint
            == parent_fingerprint(
                rev_a.revision_id,
                struct_a.dependency.extraction_id,
                struct_a.blocks,
            )
        )
        assert built_a1.generation_fingerprint != built_a2.generation_fingerprint
        assert built_a1.request.request_id != built_a2.request.request_id
        assert (
            built_a1.parent.serialization_bytes
            == len(built_a1.parent.serialization.encode("utf-8"))
        )

        # Criterion 1 (010-b): the supplied view is the complete verified
        # registry selection for the exact revision + extraction, and the
        # complete view includes every target fragment.
        for built, chunk in ((built_a1, chunks_a[0]), (built_a2, chunks_a[1])):
            view_block_ids = {b.block_id for b in built.parent.blocks}
            assert view_block_ids == {b.block_id for b in struct_a.blocks}
            fragment_block_ids = {
                f.block_id for f in chunk.fragments if isinstance(f, p.SourceFragment)
            }
            assert fragment_block_ids and fragment_block_ids <= view_block_ids

        # Criterion 4: one actual owned loopback request per valid target.
        result1 = generator.generate(built_a1.request)
        result2 = generator.generate(built_a2.request)
        assert srv.paths == ["/v1/responses", "/v1/responses"]

        for index, (built, result) in enumerate(
            ((built_a1, result1), (built_a2, result2)), start=1
        ):
            assert result.outcome is CompletionOutcome.TERMINAL
            assert result.attempts == 1
            assert result.request_id == built.request.request_id
            assert result.fingerprint == gateway_backend_fingerprint(route)
            # Actual safe usage reporting: observed loopback usage, unchanged.
            assert result.usage.input_tokens == 110 + index
            assert result.usage.output_tokens == 5 + index
            assert result.text == (
                '{"context":"'
                f"010a-marker-{index}"
                '","support_block_ids":[],"needs_review":false}'
            )

        rec1, rec2 = srv.requests
        env1, env2 = json.loads(rec1.body), json.loads(rec2.body)

        # Credential only in the header; pinned wire path already asserted.
        for record in (rec1, rec2):
            assert record.headers["authorization"] == f"Bearer {SYNTHETIC_API_KEY}"

        # Pinned envelope shape: trusted instruction, JSON object output,
        # capped requested output, explicit sampling, no cache/native fields.
        for envelope in (env1, env2):
            assert envelope["model"] == MODEL_NAME
            assert envelope["instructions"] == INSTRUCTION
            assert envelope["max_output_tokens"] == SAMPLING.max_output_tokens == (
                ANNOTATION_OUTPUT_CAP_TOKENS
            )
            assert envelope["temperature"] == 0.2
            assert envelope["top_p"] == 0.9
            assert envelope["text"] == {"format": {"type": "json_object"}}
            assert envelope["store"] is False
            assert "prompt_cache_key" not in envelope
            parts = envelope["input"][0]["content"]
            assert len(parts) == 2
            assert all(part["type"] == "input_text" for part in parts)
            assert parts[0]["text"].startswith("slaif-parent-v1")
            assert parts[1]["text"].startswith("slaif-target-v1")

        # Criterion 4: preserved prefix bytes; two distinct target suffixes.
        assert (
            env1["input"][0]["content"][0]["text"]
            == built_a1.parent.serialization
            == built_a2.parent.serialization
            == env2["input"][0]["content"][0]["text"]
        )
        assert (
            env1["input"][0]["content"][1]["text"]
            != env2["input"][0]["content"][1]["text"]
        )
        # The raw recorded bodies share the exact prefix bytes up to the
        # first differing suffix position.
        body1, body2 = rec1.body, rec2.body
        common = 0
        while common < min(len(body1), len(body2)) and body1[common] == body2[common]:
            common += 1
        assert common > 100
        assert body1[common:] != body2[common:]

        # Criterion 2: item ordering preserved in the actual envelope; the
        # second item carries the target ID, original fragments and text.
        target2_text = env2["input"][0]["content"][1]["text"]
        assert f"chunk_id={chunks_a[1].chunk_id}" in target2_text
        for fragment in chunks_a[1].fragments:
            if isinstance(fragment, p.SourceFragment):
                assert (
                    f"block_id={fragment.block_id} start={fragment.start} "
                    f"end={fragment.end}" in target2_text
                )
                assert fragment.copied_text in target2_text
        assert chunks_a[1].text in target2_text

        # Criterion 2 (negative): no prior generated output becomes source.
        for envelope in (env1, env2):
            for part in envelope["input"][0]["content"]:
                assert "010a-marker-1" not in part["text"]

        # Explicit finite deadline and annotation purpose on the request.
        assert built_a1.request.deadline_seconds == 30.0
        assert built_a1.request.purpose is GeneratorPurpose.ANNOTATION
        assert built_a1.request.required_capabilities == frozenset(
            {Capability.JSON_MODE}
        )
        # Generation identity matches the explicit dependency binding.
        assert built_a1.generation_fingerprint == generation_fingerprint(
            built_a1.parent.fingerprint,
            chunks_a[0],
            MODEL,
            TEMPLATE_ID,
            INSTRUCTION,
            SAMPLING,
        )
    finally:
        store.close()


def test_scope_denied_before_any_generation_input(tmp_path, server):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    try:
        srv = server(annotation_scenario())
        generator, _ = make_generator(srv.url)

        # All-labels gate: the granted labels lack 'restricted', so the
        # document B target is refused although it binds in the registry.
        builder = make_builder(registry, grants=GRANTS_NARROW)
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            builder.build_request(
                rev_b.revision_id,
                struct_b.dependency.extraction_id,
                struct_b.blocks,
                result_b.chunks[0],
            )
        assert srv.paths == []  # zero gateway calls

        # The all-labels scope is the one from bind_chunk (both labels).
        scope = registry.bind_chunk(result_b.chunks[0])
        assert scope.labels == ("internal", "restricted")
        assert not p.reader_allows(scope, GRANTS_NARROW, None)
        assert p.reader_allows(scope, GRANTS_OK, None)

        # Same target, covering grants: the gate passes and one request
        # dispatches.
        builder_ok = make_builder(registry, grants=GRANTS_OK)
        built = builder_ok.build_request(
            rev_b.revision_id,
            struct_b.dependency.extraction_id,
            struct_b.blocks,
            result_b.chunks[0],
        )
        assert built.parent.scope == scope
        result = generator.generate(built.request)
        assert result.outcome is CompletionOutcome.TERMINAL
        assert srv.paths == ["/v1/responses"]

        # Explicit restrictions narrow only: a corpus restriction that excludes
        # the target scope is refused with zero further requests.
        restricted = p.Restrictions(schema_version=1, corpora=("other",), versions=None)
        builder_restricted = make_builder(
            registry, grants=GRANTS_OK, restrictions=restricted
        )
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            builder_restricted.build_request(
                rev_b.revision_id,
                struct_b.dependency.extraction_id,
                struct_b.blocks,
                result_b.chunks[0],
            )
        assert srv.paths == ["/v1/responses"]  # still exactly one
    finally:
        store.close()


def test_structural_budget_denied_before_dispatch(tmp_path, server):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    try:
        srv = server(annotation_scenario())
        make_generator(srv.url)
        parent_size = len("".join(b.text for b in struct_a.blocks).encode("utf-8"))
        assert parent_size > 1000
        builder = make_builder(registry, max_parent_bytes=1000)
        with pytest.raises(ContextualizationError, match="^parent budget exceeded$"):
            builder.build_request(
                rev_a.revision_id,
                struct_a.dependency.extraction_id,
                struct_a.blocks,
                result_a.chunks[0],
            )
        assert srv.paths == []  # zero gateway calls

        # The default budget covers the whole parent with headroom.
        builder_default = make_builder(registry)
        built = builder_default.build_request(
            rev_a.revision_id,
            struct_a.dependency.extraction_id,
            struct_a.blocks,
            result_a.chunks[0],
        )
        assert built.parent.serialization_bytes <= 65_536
    finally:
        store.close()


def test_identity_binding_and_builder_boundaries(tmp_path):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    try:
        extraction_id = struct_a.dependency.extraction_id
        blocks = struct_a.blocks
        chunk1, chunk2 = result_a.chunks

        # Parent digest: stable across targets, invalidated by a changed
        # original view (one block text changed -> new content digest).
        base_fp = parent_fingerprint(rev_a.revision_id, extraction_id, blocks)
        assert base_fp.startswith("sha256:")
        altered_text = blocks[2].text + " altered"
        altered = blocks[2].model_copy(
            update={
                "text": altered_text,
                "text_sha256": hashlib.sha256(altered_text.encode("utf-8")).hexdigest(),
            }
        )
        altered_blocks = blocks[:2] + (altered,) + blocks[3:]
        assert parent_fingerprint(
            rev_a.revision_id, extraction_id, altered_blocks
        ) != base_fp
        # A different revision also invalidates the identity.
        assert parent_fingerprint(rev_b.revision_id, extraction_id, blocks) != base_fp

        # Generation identity: distinct per target; invalidated by a changed
        # generation dependency; parent digest untouched by either.
        builder = make_builder(registry)
        built1 = builder.build_request(rev_a.revision_id, extraction_id, blocks, chunk1)
        built2 = builder.build_request(rev_a.revision_id, extraction_id, blocks, chunk2)
        assert (
            built1.parent.fingerprint == built2.parent.fingerprint == base_fp
        )
        assert built1.generation_fingerprint != built2.generation_fingerprint
        warm = make_builder(registry, sampling=Sampling(temperature=0.4, top_p=0.9))
        warm1 = warm.build_request(rev_a.revision_id, extraction_id, blocks, chunk1)
        assert warm1.parent.fingerprint == base_fp
        assert warm1.generation_fingerprint != built1.generation_fingerprint

        # Builder configuration boundaries: fixed input-free refusals.
        with pytest.raises(
            ContextualizationError, match="^invalid builder configuration$"
        ):
            make_builder(registry, model=MODEL_NO_JSON)
        with pytest.raises(ContextualizationError, match="^invalid sampling$"):
            Sampling(temperature=0.2, max_output_tokens=ANNOTATION_OUTPUT_CAP_TOKENS + 1)
        with pytest.raises(ContextualizationError, match="^invalid sampling$"):
            Sampling(temperature=2.1)

        # Target outside the parent scope (different revision) is refused
        # before any generation input.
        with pytest.raises(
            ContextualizationError, match="^target outside parent scope$"
        ):
            builder.build_request(
                rev_a.revision_id, extraction_id, blocks, result_b.chunks[0]
            )
        # A forged chunk (wrong content hash) fails the registry binding.
        forged = chunk1.model_copy(update={"text_sha256": "0" * 64})
        with pytest.raises(
            ContextualizationError, match="^target chunk binding refused$"
        ):
            builder.build_request(rev_a.revision_id, extraction_id, blocks, forged)
    finally:
        store.close()


def test_incomplete_contiguous_parent_refused_without_dispatch(tmp_path, server):
    store, rev, struct, second_dependency, registry, result = (
        build_three_block_journey(tmp_path)
    )
    try:
        srv = server(annotation_scenario())
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry)
        blocks = struct.blocks
        extraction_id = struct.dependency.extraction_id
        chunk1, chunk2 = result.chunks
        # chunk1 originals: blocks 0 and 1; chunk2 original: block 2.

        # One subset omits a target original: the contiguous one-block view
        # keeps block 0 (a chunk1 original) and omits block 1 (the other
        # chunk1 original). Refused before any generation input.
        with pytest.raises(ContextualizationError, match="^parent view incomplete$"):
            builder.build_request(rev.revision_id, extraction_id, blocks[:1], chunk1)
        assert srv.paths == []

        # The independently observed finding shape: one of the three parent
        # blocks, with the target's original fragments absent from the
        # parent item (chunk2's original is block 2; the view is block 0).
        with pytest.raises(ContextualizationError, match="^parent view incomplete$"):
            builder.build_request(rev.revision_id, extraction_id, blocks[:1], chunk2)
        assert srv.paths == []

        # A subset that contains the target but omits another original
        # block: the contiguous two-block view holds both chunk1 originals
        # yet omits block 2, another original of the same approved
        # extraction. Refused.
        with pytest.raises(ContextualizationError, match="^parent view incomplete$"):
            builder.build_request(rev.revision_id, extraction_id, blocks[:2], chunk1)
        assert srv.paths == []

        # A same-revision block of another extraction remains ineligible:
        # the ordered view keeps registry order but swaps the final record
        # for the copied block of the second extraction of the same
        # revision. Refused as an incomplete (non-identical) view.
        second_blocks = [
            b
            for b in registry._blocks.values()
            if b.extraction_id == second_dependency.extraction_id
        ]
        assert len(second_blocks) == 3
        mixed_view = blocks[:2] + (max(second_blocks, key=lambda b: b.order),)
        with pytest.raises(ContextualizationError, match="^parent view incomplete$"):
            builder.build_request(rev.revision_id, extraction_id, mixed_view, chunk1)
        assert srv.paths == []

        # The complete verified selection is still usable: one dispatch.
        built = builder.build_request(rev.revision_id, extraction_id, blocks, chunk1)
        result = generator.generate(built.request)
        assert result.outcome is CompletionOutcome.TERMINAL
        assert srv.paths == ["/v1/responses"]
    finally:
        store.close()


def test_parent_byte_boundary_exact(tmp_path, server):
    store, rev, struct, second_dependency, registry, result = (
        build_three_block_journey(tmp_path)
    )
    try:
        srv = server(annotation_scenario())
        make_generator(srv.url)
        blocks = struct.blocks
        extraction_id = struct.dependency.extraction_id
        chunk = result.chunks[0]
        # The exact UTF-8 byte count of the complete approved serialization.
        exact_bytes = len(
            parent_serialization(rev.revision_id, extraction_id, blocks).encode("utf-8")
        )
        # At the cap: the exact authorized successful view keeps the stable
        # serialization and the exact byte count.
        builder_at = make_builder(registry, max_parent_bytes=exact_bytes)
        built = builder_at.build_request(
            rev.revision_id, extraction_id, blocks, chunk
        )
        assert built.parent.serialization_bytes == exact_bytes
        assert (
            built.parent.serialization
            == parent_serialization(rev.revision_id, extraction_id, blocks)
        )
        # One byte over the cap is rejected with zero dispatch.
        builder_over = make_builder(registry, max_parent_bytes=exact_bytes - 1)
        with pytest.raises(ContextualizationError, match="^parent budget exceeded$"):
            builder_over.build_request(rev.revision_id, extraction_id, blocks, chunk)
        assert srv.paths == []
    finally:
        store.close()


def _synthetic_big_registry():
    """Synthetic owned registry: 512 blocks of ~8 KB each (~4.1 MB parent)."""
    raw = b"owned synthetic original for the bounded-materialization test\n"
    source = Source(
        logical_id="owned-budget-doc",
        relative_path="text.txt",
        display_uri="urn:owned-budget",
        corpus="ctx",
        access_labels=("internal",),
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/plain",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        version="1",
    )
    revision = Revision(
        schema_version=1,
        revision_id=p.fingerprint(
            {"version": 1, "kind": "source-revision", "source": source.model_dump()}
        ),
        source=source,
        blob=source.sha256,
    )
    dependency = p.Dependency(
        schema_version=1,
        revision_id=revision.revision_id,
        extraction_id=p.extraction_id("owned-budget-definition"),
        definition="owned-budget-definition",
    )
    blocks = tuple(
        p.Block(
            schema_version=1,
            block_id=f"blk-{i:04d}",
            revision_id=revision.revision_id,
            extraction_id=dependency.extraction_id,
            order=i,
            kind="text",
            anchor=f"line:{i}",
            text="B" + str(i) + " " + "x" * 8000,
            text_sha256=hashlib.sha256(
                ("B" + str(i) + " " + "x" * 8000).encode("utf-8")
            ).hexdigest(),
            origin="native",
        )
        for i in range(512)
    )
    registry = p.Registry((revision,), (dependency,), blocks)
    text = blocks[0].text[:16]
    fragment = p.SourceFragment(
        schema_version=1,
        kind="source",
        block_id=blocks[0].block_id,
        start=0,
        end=len(text),
        copied_text=text,
    )
    placeholder = p.Chunk(
        schema_version=1,
        chunk_id="sha256:" + "0" * 64,
        revision_id=revision.revision_id,
        extraction_id=dependency.extraction_id,
        policy_id=p.policy_id("owned-budget-policy"),
        fragments=(fragment,),
        text=text,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
    )
    chunk = placeholder.model_copy(update={"chunk_id": p.chunk_id(placeholder)})
    return registry, revision, dependency, blocks, chunk


def test_budget_rejection_bounded_materialization():
    # The complete parent is ~4.1 MB; the configured cap is 1000 bytes. The
    # refusal must materialize at most the configured cap plus one
    # individually bounded original block and its marker — a tiny fraction
    # of the full parent — and carry the exact fixed error.
    registry, revision, dependency, blocks, chunk = _synthetic_big_registry()
    assert registry.bind_chunk(chunk).revision_id == revision.revision_id
    parent_text_bytes = sum(len(b.text.encode("utf-8")) for b in blocks)
    assert parent_text_bytes > 4_000_000
    builder = make_builder(registry, max_parent_bytes=1000)
    tracemalloc.start()
    try:
        with pytest.raises(
            ContextualizationError, match="^parent budget exceeded$"
        ):
            builder.build_request(
                revision.revision_id,
                dependency.extraction_id,
                blocks,
                chunk,
            )
    finally:
        _current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    # One 8 KB block plus its marker is the only materialization allowance
    # beyond the 1000-byte cap; the full parent must not be assembled.
    assert peak < min(parent_text_bytes // 8, 262_144)
