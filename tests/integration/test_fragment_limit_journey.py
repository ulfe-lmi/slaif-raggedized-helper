"""Installed chunk preparation and exact plan admission over one synthetic original."""

from contextlib import contextmanager
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
from shutil import which

import pytest

from slaif_raggedized_helper import chunking, derived_store, ingestion_store, jobs
from slaif_raggedized_helper import native_chunking
from slaif_raggedized_helper import private_online_serving_document_job as document_job
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402
from test_private_online_serving_document_job import assert_refused, prepare  # noqa: E402

_FACTS = (
    "hello world, gate 1 holds at 12 units 🚀.\n",
    "hello world, gate 2 holds at 13 units.\r\n",
    "hello world, gate 3 holds at 14 units.\n",
    "hello world, gate 4 holds at 15 units.\r\n",
    "hello world, gate 5 holds at 16 units.\n",
    "hello world, gate 6 holds at 17 units.\r\n",
    "hello world, gate 7 holds at 18 units.\n",
    "hello world, gate 8 holds at 19 units.\r\n",
    "hello world, gate 9 holds at 20 units.\n",
)
_BLANKS = (" \r\n\t\n", "\t\r\n", "  \n", "\r\n", "\n", " \t\r\n", "\t\n", " \r\n")
_UNITS = (
    "# Archive flow limits\r\n",
    *(unit for pair in zip(_FACTS[:-1], _BLANKS, strict=True) for unit in pair),
    _FACTS[-1],
)
_RAW = "".join(_UNITS).encode("utf-8")
_LEGACY_POLICY = dict(
    target=512, soft_max=768, representation_max=1024, pair_max=1280, query_reserve=64,
    max_blocks=4096, max_chars=1000000, max_chunks=4096, max_calls=20000,
    max_work_chars=20000000, deadline_ms=15000,
)


def _digest(raw):
    return sha256(raw).hexdigest()


@pytest.fixture
def authored(tmp_path):
    native_paths, runtime, make = make_native(tmp_path)
    definitions = (
        make(native_paths[0], "bge_body"), make(native_paths[0], "bge_representation"),
        make(native_paths[1], "reranker_pair"),
    )

    def declaration(definition):
        fields = asdict(definition)
        return {key: str(value) if key == "artifact" else value
                for key, value in fields.items() if key != "role"}

    profile = dict(
        schema_version=1,
        native_runtime=dict(root=str(runtime.root), packages=str(runtime.packages),
                            python=runtime.python),
        bge=declaration(definitions[0]), reranker=declaration(definitions[2]),
        pdf_runtime=None, chunk_policy=_LEGACY_POLICY,
    )
    root = tmp_path / "source-root"
    root.mkdir()
    (root / "source").write_bytes(_RAW)
    entry, = parse_manifest(json.dumps(dict(schema_version=1, sources=[dict(
        logical_id="owned", relative_path="source", display_uri="urn:owned-fragment-fixture",
        corpus="fixture", access_labels=["typed"], processing_approved=True,
        redistribution_rights="allowed", media_type="text/markdown", version="v1",
        size=len(_RAW), sha256=_digest(_RAW),
    )])).encode()).sources
    original = tmp_path / "original"
    derived = tmp_path / "derived"
    derived.mkdir(mode=0o700)
    store = OriginalStore(original)
    try:
        revision = store.admit(root, entry)
    finally:
        store.close()
    return tmp_path, (str(original), str(derived)), revision, profile, definitions


def _cli(paths, *args):
    original, derived = paths
    entry = which("raggedized")
    assert entry is not None
    return subprocess.run(
        [sys.executable, "-B", entry, "chunk", *args,
         "--original-store", original, "--derived-store", derived],
        capture_output=True, text=True, timeout=60, check=False,
    )


def _prepare(authored, policy):
    tmp_path, paths, revision, profile, _ = authored
    profile_path = tmp_path / "profile.json"
    profile_path.write_text(json.dumps(profile | {"chunk_policy": policy}), encoding="utf-8")
    result = _cli(
        paths, "--revision", revision.revision_id, "--adapter", "structured_text",
        "--profile", str(profile_path),
    )
    assert result.returncode == 0, (result.returncode, result.stdout, result.stderr)
    return json.loads(result.stdout)


@contextmanager
def _reopen(authored, summary):
    _, paths, revision, _, _ = authored
    inspected = _cli(paths, "inspect", "--bundle", summary["bundle_id"])
    assert inspected.returncode == 0, (inspected.stdout, inspected.stderr)
    assert json.loads(inspected.stdout) == summary
    original = OriginalStore(paths[0])
    try:
        with derived_store.Store(paths[1]) as derived:
            assert original.read_original(revision.revision_id) == _RAW
            yield ingestion_store.load(original, derived, summary["bundle_id"])
    finally:
        original.close()


def _check_bundle(authored, bundle, policy, sizes):
    _, _, revision, _, definitions = authored
    assert bundle.revision == revision and revision.source.sha256 == _digest(_RAW)
    assert [len(chunk.fragments) for chunk in bundle.chunks] == sizes
    assert len(bundle.blocks) == len(bundle.coverage) == len(_UNITS) == 18

    offset, line = 0, 1
    fragments = (fragment for chunk in bundle.chunks for fragment in chunk.fragments)
    for unit, block, span, fragment in zip(
        _UNITS, bundle.blocks, bundle.coverage, fragments, strict=True,
    ):
        assert type(fragment) is provenance.SourceFragment
        assert (block.anchor, block.text, block.text_sha256) == (
            f"section:1/line:{line}", unit, _digest(unit.encode("utf-8")),
        )
        assert (fragment.block_id, fragment.start, fragment.end, fragment.copied_text) == (
            block.block_id, 0, len(unit), unit,
        )
        assert (span.block_id, span.start, span.end) == (block.block_id, offset, offset + len(unit))
        offset += len(unit)
        line += unit.count("\n")
    assert offset == len(_RAW.decode("utf-8"))
    assert "".join(chunk.text for chunk in bundle.chunks).encode("utf-8") == _RAW

    header = json.loads(bundle.metadata_json)["chunking"]
    assert header["policy"] == policy
    definition = json.dumps(dict(
        version=1, kind="observed-local-native", policy=policy,
        definitions=[native_chunking._identity(item) for item in definitions],
        query_input_sha256=_digest(b'["",null]'),
        serialization=native_chunking._SERIALIZATION,
    ), sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert header["query"] == "" and header["policy_definition"] == definition
    expected_policy_id = provenance.policy_id(definition)
    ids = tuple(chunk.chunk_id for chunk in bundle.chunks)
    assert len(set(ids)) == len(ids)
    assert len(bundle.receipts) == 3 * len(ids)
    assert len(bundle.neighbors) == len(ids)
    for index, (chunk, link) in enumerate(zip(bundle.chunks, bundle.neighbors, strict=True)):
        assert chunk.policy_id == expected_policy_id
        assert chunk.chunk_id == provenance.chunk_id(chunk)
        assert (link.chunk_id, link.previous_chunk_id, link.next_chunk_id) == (
            ids[index], ids[index - 1] if index else None,
            ids[index + 1] if index + 1 < len(ids) else None,
        )
        receipts = bundle.receipts[3 * index:3 * index + 3]
        assert [receipt.chunk_id for receipt in receipts] == [chunk.chunk_id] * 3
        assert [receipt.count.role for receipt in receipts] == [item.role for item in definitions]
        assert [receipt.count.count for receipt in receipts] == [
            item.count for item in chunk.counts
        ]
        assert all(item.provenance.startswith("OBSERVED_LOCAL_NATIVE_TOKENIZATION:")
                   for item in chunk.counts)


def test_legacy_fragment_layout_and_plan_ceiling(authored, monkeypatch):
    assert asdict(chunking.Policy(**_LEGACY_POLICY)) == _LEGACY_POLICY
    legacy = _prepare(authored, _LEGACY_POLICY)
    with _reopen(authored, legacy) as bundle:
        _check_bundle(authored, bundle, _LEGACY_POLICY, [18])
        chunk, = bundle.chunks
        assert jobs.MAX_FRAGMENTS == 16 < len(chunk.fragments)
        real_build = document_job.plans.build_job_plan
        rejected = []

        def observe(request, target, **kwargs):
            try:
                return real_build(request, target, **kwargs)
            except document_job.plans.JobPlanError:
                rejected.append((target.chunk_id, len(target.fragments)))
                raise

        with monkeypatch.context() as trace:
            trace.setattr(document_job.plans, "build_job_plan", observe)
            assert_refused((*authored[1], legacy["bundle_id"], chunk.chunk_id))
        assert rejected == [(chunk.chunk_id, 18)]
    assert _prepare(authored, _LEGACY_POLICY) == legacy
    with _reopen(authored, legacy) as again:
        assert again.metadata_json == bundle.metadata_json
        assert again.chunks == bundle.chunks


def test_opt_in_fragment_layout_reopens_and_prepares_both_plans(authored):
    legacy_summary = _prepare(authored, _LEGACY_POLICY)
    with _reopen(authored, legacy_summary) as legacy:
        _check_bundle(authored, legacy, _LEGACY_POLICY, [18])

    limit = _LEGACY_POLICY | {"max_source_fragments": 16}
    summary = _prepare(authored, limit)
    assert summary["bundle_id"] != legacy_summary["bundle_id"]
    with _reopen(authored, summary) as bundle:
        _check_bundle(authored, bundle, limit, [16, 2])
        for chunk in bundle.chunks:
            assert chunk.policy_id != legacy.chunks[0].policy_id
            assert chunk.chunk_id != legacy.chunks[0].chunk_id
            prepared = prepare((*authored[1], summary["bundle_id"], chunk.chunk_id))
            spec = jobs.make_spec(prepared.plan.plan_bytes)
            target, = jobs._plan(prepared.plan.plan_bytes)["targets"]
            assert spec.job_id == prepared.plan.job_id and spec.purpose == "prepare"
            assert target["chunk_id"] == chunk.chunk_id
            assert len(target["fragments"]) == len(chunk.fragments)
            for declared, actual in zip(target["fragments"], chunk.fragments, strict=True):
                assert declared == dict(
                    block_id=actual.block_id, start=actual.start, end=actual.end,
                    text_sha256=_digest(actual.copied_text.encode("utf-8")),
                )
    with _reopen(authored, legacy_summary) as again:
        assert again.metadata_json == legacy.metadata_json and again.chunks == legacy.chunks
