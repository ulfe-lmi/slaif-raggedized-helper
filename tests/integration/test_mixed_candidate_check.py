"""Checked schema 2 plans for an unselected mixed PDF and text candidate."""

from hashlib import sha256
from pathlib import Path
import subprocess
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_job_inputs as job_inputs
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import native_tokenizers, raw_dense_search
from slaif_raggedized_helper import raw_lexical_search
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_encoder import ServingResidentEncoder
from slaif_raggedized_helper.private_online_serving_stores import ExistingStorePair
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from test_contextualization_command_input import _write_private
from test_mixed_corpus_selection import (
    mixed_corpus,  # noqa: F401
    pdf_stores,  # noqa: F401
    publication,
    restore_owned_directories,  # noqa: F401
)
from test_mixed_selected_search import _packet
from test_private_online_serving_native_page import _producer_guards
from test_private_online_serving_job_batch_file import _leaf, _v1_row
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_operator_resources import _write_files
from test_private_online_serving_plan import _wire


def _wire_plan(tmp_path, plan, name, rows):
    # Schema 2 requires at least one pinned native-page row.
    schema = 2 if any(row["native_page_sha256"] is not None for row in rows) else 1
    if schema == 1:
        rows = [{key: value for key, value in row.items() if key != "native_page_sha256"}
                for row in rows]
    raw = _wire({"schema": schema, "jobs": rows})
    batch = dict(path=_leaf(tmp_path, raw, name=f"{name}-batch.json"),
                 sha256=sha256(raw).hexdigest())
    raw = _wire(dict(plan, batch=batch))
    path = _write_private(tmp_path / "plans", f"{name}.json", raw)
    return path, sha256(raw).hexdigest()


@pytest.fixture
def candidate_inputs(mixed_corpus, pdf_stores, app_data, declaration, tmp_path):  # noqa: F811
    corpus = mixed_corpus
    published = publication.publish_enriched_corpus(
        *corpus.stores, corpus.groups, query=corpus.query, active_bundle_ids=corpus.roster,
        withdrawn_revisions=(), **corpus.current_authority(monotonic() + 120.0),
    )
    assert (published.state, published.row_count, published.source_count) == (
        "PUBLISHED_DATA", 2, 2,
    )
    _, original, derived, _ = pdf_stores
    roots = dict(originals=str(original), derived=str(derived), snapshots=str(corpus.root))
    app = dict(app_data, serving_store_roots=roots)
    declared = dict(declaration, expected_snapshot_id=published.snapshot_id, expected_generation=1)
    declaration_path, config_path = _write_files(tmp_path / "approved", declared, app)
    pdf, text = sorted(corpus.documents.values(), key=lambda document: document.pin is None)
    assert pdf.pin is not None and text.pin is None
    packets = tuple(_packet(tmp_path, document, monotonic() + 25.0) for document in (pdf, text))
    references = tuple(packet.reference for packet in packets)
    rows = [_v1_row(ref) | {"native_page_sha256": ref.native_page_sha256} for ref in references]
    assert [row["native_page_sha256"] for row in rows] == [pdf.pin, None]

    # The detached check uses only the declaration, config, batch and
    # annotation authority. These references intentionally stay unopened.
    unused = dict(path=str(tmp_path / "unavailable-runtime.json"), sha256="0" * 64)
    plan = dict(
        schema=1, declaration_path=declaration_path, config_path=config_path,
        annotation=dict(path=pdf.approval.authority_path, sha256=pdf.approval.authority_sha256),
        rerank=unused, gateway_current=unused, rerank_current=unused,
        count=1, budget=4096, output_reserve=16, deadline_ms=20_000,
    )
    batches = {
        "pdf-first": rows, "text-first": rows[::-1], "pdf-only": rows[:1], "text-only": rows[1:],
        "native-drift": [dict(rows[0], native_page_sha256="0" * 64), rows[1]],
    }
    review_roots = (
        Path(original), Path(derived), corpus.root,
        *(Path(ref.journal_root) for ref in references),
    )
    return SimpleNamespace(
        candidate=published.snapshot_id, roots=review_roots,
        plans={name: _wire_plan(tmp_path, plan, name, jobs) for name, jobs in batches.items()},
        pointer=corpus.root / "current.json",
        chunks=[ref.chunk_id for ref in references],
        plan_sizes=[len(packet.plan_bytes) for packet in packets],
    )


def _retained_bytes(roots):
    return {path: path.read_bytes() for root in roots for path in root.rglob("*") if path.is_file()}


def _unexpected(*args, **kwargs):
    pytest.fail("the detached candidate check reached an unrelated operation")


def test_detached_mixed_candidate_coverage(candidate_inputs, monkeypatch):
    from slaif_raggedized_helper.private_online_serving_candidate import check_serving_candidate

    fx = candidate_inputs
    assert not fx.pointer.exists()
    before = _retained_bytes(fx.roots)
    prepared, detached, commands = [], [], []
    directory_failures = []
    prepare_owners = inventory.prepare_serving_owner_inventory
    load_directory = selection.reader.load_enriched_directory
    load_command = job_inputs.commands.load_command_input

    def observe_owners(*args, **kwargs):
        result = prepare_owners(*args, **kwargs)
        prepared.append(tuple(owner.chunk_id for owner in result.owners))
        return result

    def observe_directory(originals, derived, root, snapshot_id, *, owners, **kwargs):
        assert snapshot_id == fx.candidate and Path(root) == fx.pointer.parent
        detached.append(tuple(owner.chunk_id for owner in owners))
        try:
            return load_directory(originals, derived, root, snapshot_id, owners=owners, **kwargs)
        except ValueError:
            directory_failures.append(detached[-1])
            raise

    def observe_command(*args, **kwargs):
        result = load_command(*args, **kwargs)
        commands.append(len(result.plan_bytes))
        return result

    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", observe_owners)
    monkeypatch.setattr(selection.reader, "load_enriched_directory", observe_directory)
    monkeypatch.setattr(job_inputs.commands, "load_command_input", observe_command)
    _producer_guards(monkeypatch)
    for owner, name in (
        (selection._Operation, "pointer"), (selection, "compare_and_select_enriched_data"),
        (subprocess.Popen, "__init__"), (raw_lexical_search, "_score"),
        (raw_dense_search, "search_enriched"), (native_tokenizers, "count"),
        (ServingResidentEncoder, "acquire"),
        (RerankLocalClient, "rerank"), (GatewayGenerator, "generate"),
        (GatewayGenerator, "generate_guarded"), (GatewayTransport, "post_json"),
    ):
        monkeypatch.setattr(owner, name, _unexpected)

    def check(name, expected):
        prepared.clear()
        detached.clear()
        commands.clear()
        directory_failures.clear()
        pair = ExistingStorePair(monotonic() + 25.0)
        assert check_serving_candidate(
            *fx.plans[name], candidate_snapshot_id=fx.candidate, expected_generation=1, pair=pair,
        ) is expected
        for store in (pair.original, pair.derived):
            assert store is None or store._closed
        if expected or detached:
            assert pair.original is not None and pair.derived is not None
        assert not fx.pointer.exists()
        assert _retained_bytes(fx.roots) == before

    for name, chunks in (("pdf-first", fx.chunks), ("text-first", fx.chunks[::-1])):
        check(name, True)
        assert prepared == detached == [tuple(chunks)] and directory_failures == []

    check("native-drift", False)
    assert prepared == detached == [] and commands == fx.plan_sizes[:1]

    # The genuine aggregate gate sees two independently admissible rows.
    # A reduced fixture cap keeps both individual rows admissible.
    cap = max(fx.plan_sizes)
    assert cap < sum(fx.plan_sizes) <= inventory._MAX_PLAN_BYTES
    with monkeypatch.context() as bounded:
        bounded.setattr(inventory, "_MAX_PLAN_BYTES", cap)
        for name, chunk in zip(("pdf-only", "text-only"), fx.chunks, strict=True):
            check(name, False)
            assert prepared == detached == directory_failures == [(chunk,)]
        check("pdf-first", False)
        assert commands == fx.plan_sizes and prepared == detached == []
