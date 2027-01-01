"""Reopen a selected mixed corpus from copied stores and fresh path approvals."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from shutil import copytree
import subprocess
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_launch as launch
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)
from slaif_raggedized_helper.private_online_serving_candidate import check_serving_candidate
from slaif_raggedized_helper.private_online_serving_plan import read_approved_serving_plan
from slaif_raggedized_helper.private_online_serving_stores import ExistingStorePair
from test_contextualization_command_input import _write_private
from test_mixed_candidate_check import _retained_bytes, _wire_plan
from test_mixed_corpus_selection import (
    mixed_corpus,  # noqa: F401
    pdf_stores,  # noqa: F401
    publication,
    restore_owned_directories,  # noqa: F401
)
from test_mixed_selected_search import _packet
from test_private_online_serving_job_batch_file import _v1_row
from test_private_online_serving_native_page import _producer_guards
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_operator_resources import _write_files


def _unexpected(*args, **kwargs):
    pytest.fail("the restored selection test reached producer or listener work")


def _member_identities(data):
    return {
        data.row_map.rows[ref.ordinal].bundle_container_id: (
            ref.job_id, ref.plan_sha256, ref.member_sha256,
        )
        for ref in data.membership.references
    }


def _rows(packets):
    return [
        _v1_row(packet.reference) | {"native_page_sha256": packet.reference.native_page_sha256}
        for packet in packets
    ]


def _restored_documents(documents, sources, destination, authority_path):
    restored = []
    for doc, source in zip(documents, sources, strict=True):
        target = destination / f"journal-{doc.bundle.scope.corpus}"
        copytree(source, target)
        identity = target.stat()
        assert (identity.st_dev, identity.st_ino) != (
            doc.approval.journal_device, doc.approval.journal_inode,
        )
        approval = replace(
            doc.approval, authority_path=authority_path, journal_root=str(target),
            journal_device=identity.st_dev, journal_inode=identity.st_ino,
        )
        restored.append(SimpleNamespace(
            args=(str(destination / "originals"), str(destination / "derived"), *doc.args[2:]),
            approval=approval, bundle=doc.bundle, pin=doc.pin,
        ))
    return restored


def test_relocated_mixed_selection(
    mixed_corpus, pdf_stores, app_data, declaration, tmp_path, monkeypatch,  # noqa: F811
):
    corpus = mixed_corpus
    published = publication.publish_enriched_corpus(
        *corpus.stores, corpus.groups, query=corpus.query, active_bundle_ids=corpus.roster,
        withdrawn_revisions=(), **corpus.current_authority(monotonic() + 120.0),
    )
    selected = selection.compare_and_select_enriched_data(
        *corpus.stores, published.snapshot_id, None,
        owners=tuple(owners[0] for _, _, owners in corpus.groups),
        **corpus.current_authority(monotonic() + 30.0),
    )
    assert selected.pointer.generation == 1
    assert selected.data.snapshot_id == published.snapshot_id
    documents = tuple(sorted(corpus.documents.values(), key=lambda doc: doc.pin is None))
    staged = tuple(_packet(tmp_path, doc, monotonic() + 25.0) for doc in documents)
    members = {
        doc.args[2]: (doc.receipt.job_id, doc.receipt.plan_sha256, doc.receipt.member_sha256)
        for doc in documents
    }
    assert _member_identities(selected.data) == members

    _, original, derived, _ = pdf_stores
    sources = (Path(original), Path(derived), corpus.root)
    journals = tuple(Path(doc.approval.journal_root) for doc in documents)
    authority_file = Path(documents[0].approval.authority_path)
    assert all(doc.approval.authority_path == str(authority_file) for doc in documents)
    prior_roots = (*sources, *journals, authority_file.parent)
    initial = _retained_bytes(prior_roots)
    destination = tmp_path / "restored"
    destination.mkdir(mode=0o700)
    for name, source in zip(("originals", "derived", "snapshots"), sources, strict=True):
        copytree(source, destination / name)
    authority_bytes = authority_file.read_bytes()
    authority_path = _write_private(destination / "authority", "approval.json", authority_bytes)
    authority_digest = sha256(authority_bytes).hexdigest()
    assert all(doc.approval.authority_sha256 == authority_digest for doc in documents)
    restored = _restored_documents(documents, journals, destination, authority_path)
    roots = {name: str(destination / name) for name in ("originals", "derived", "snapshots")}
    pointer = Path(roots["snapshots"]) / "current.json"
    assert pointer.read_bytes() == selected.pointer.pointer_bytes

    _producer_guards(monkeypatch)
    for owner, method in (
        (subprocess.Popen, "__init__"), (GatewayGenerator, "generate"),
        (GatewayGenerator, "generate_guarded"), (GatewayTransport, "post_json"),
        (process, "serve_private_serving_process"),
        (selection, "compare_and_select_enriched_data"),
    ):
        monkeypatch.setattr(owner, method, _unexpected)

    with ExitStack() as hidden:
        for index, source in enumerate(prior_roots):
            held = tmp_path / f"staged-away-{index}"
            source.rename(held)
            hidden.callback(held.rename, source)
        assert not any(path.exists() for path in prior_roots)

        packets = tuple(_packet(destination, doc, monotonic() + 25.0) for doc in restored)
        for old, new in zip(staged, packets, strict=True):
            assert new.plan_bytes == old.plan_bytes
            assert new.reference.plan_sha256 == old.reference.plan_sha256
            assert new.reference.job_id == old.reference.job_id
            assert new.reference.native_page_sha256 == old.reference.native_page_sha256

        declared = dict(
            declaration, expected_snapshot_id=published.snapshot_id,
            expected_generation=selected.pointer.generation,
            policy_root=str(destination / "policy"),
            encoder_declaration=str(destination / "encoder"),
        )
        declaration_path, config_path = _write_files(
            destination / "approved", declared, dict(app_data, serving_store_roots=roots),
        )
        unused = dict(path=str(destination / "unused.json"), sha256="0" * 64)
        plan = dict(
            schema=1, declaration_path=declaration_path, config_path=config_path,
            annotation=dict(path=authority_path, sha256=authority_digest),
            rerank=unused, gateway_current=unused, rerank_current=unused,
            count=1, budget=4096, output_reserve=16, deadline_ms=20_000,
        )
        rows = _rows(packets)
        valid_path, valid_pin = _wire_plan(destination, plan, "current", rows)
        stale = [dict(rows[0], journal_identity=staged[0].reference.journal_identity), rows[1]]
        stale_path, stale_pin = _wire_plan(destination, plan, "stale", stale)
        durable = (*(Path(path) for path in roots.values()),
                   *(Path(doc.approval.journal_root) for doc in restored))
        before = _retained_bytes(durable)
        seen = []
        check_journals = inventory._check_journal_roots

        def observe_journals(identities, end):
            seen.append(dict(identities))
            return check_journals(identities, end)

        monkeypatch.setattr(inventory, "_check_journal_roots", observe_journals)

        def candidate(path, pin, expected):
            pair = ExistingStorePair(monotonic() + 25.0)
            with monkeypatch.context() as guards:
                guards.setattr(selection._Operation, "pointer", _unexpected)
                assert check_serving_candidate(
                    path, pin, candidate_snapshot_id=published.snapshot_id,
                    expected_generation=selected.pointer.generation, pair=pair,
                ) is expected
            if expected:
                assert pair.original._closed and pair.derived._closed
            else:
                assert pair.original is pair.derived is None

        candidate(stale_path, stale_pin, False)
        assert seen == [{row["journal_root"]: row["journal_identity"] for row in stale}]
        assert _retained_bytes(durable) == before
        candidate(valid_path, valid_pin, True)
        assert seen[-1] == {row["journal_root"]: row["journal_identity"] for row in rows}

        end = monotonic() + 25.0
        authority = read_approved_serving_annotation_authority(
            authority_path, authority_digest, end,
        )
        assert authority is not None
        scope = dict(
            grants=authority.grants, restrictions=authority.restrictions,
            template_id=authority.template_id, policy=authority.policy, runtime=authority.runtime,
            policy_observation=authority.bind(end),
        )
        approved = read_approved_serving_plan(valid_path, valid_pin, end)
        prepared = launch.prepare_private_serving_launch(
            declaration_path, config_path, approved.batch.path, approved.batch.sha256,
            startup_end=end, **scope,
        )
        assert prepared.inventory.generation == selected.pointer.generation
        assert prepared.inventory.snapshot_id == published.snapshot_id
        assert [owner.plan_bytes for owner in prepared.inventory.owners] == [
            packet.plan_bytes for packet in staged
        ]
        pair = ExistingStorePair(end).acquire(roots["originals"], roots["derived"])
        try:
            reopened = selection.read_selected_enriched_data(
                pair.original, pair.derived, roots["snapshots"],
                owners=prepared.inventory.owners, **scope,
            )
            assert reopened.pointer == selected.pointer
            assert reopened.pointer.pointer_bytes == pointer.read_bytes()
            assert reopened.data.snapshot_id == published.snapshot_id
            assert len(reopened.data.partitions) == 2
            assert _member_identities(reopened.data) == members
            for doc in documents:
                assert pair.original.read_original(doc.bundle.revision.revision_id) == doc.raw
        finally:
            pair.release()
        assert pair.original._closed and pair.derived._closed
        assert _retained_bytes(durable) == before
    assert _retained_bytes(prior_roots) == initial
