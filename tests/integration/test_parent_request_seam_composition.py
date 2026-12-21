"""Owned loopback witness for whole-parent contextualization requests (010-a).

ONE actual combined seam: owned manifest -> OriginalStore -> real structured
text extraction -> provenance.Registry -> deterministic chunk-counter
fixture chunks -> ParentRequestBuilder (bind_chunk + all-labels scope gate)
-> the pinned gateway envelope on owned 127.0.0.1 loopback HTTP.

Acceptance coverage (order 010-a criteria 1-4):

- the parent view is the ordered original block records of one exact
  revision + extraction from real structured text extraction; the target
  chunks are built by the existing deterministic chunk-counter fixture
  (whitespace-split SUPPLIED_UNVERIFIED counts; no tokenizer/model/network);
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
- the structural budget is inspectable UTF-8 bytes within the existing
  schema limits, with an explicit finite deadline and the capped requested
  output; observed loopback usage is surfaced unchanged (safe usage
  reporting); no previously generated output becomes a source.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or model
downloads.
"""

from __future__ import annotations

import hashlib
import json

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
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest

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
