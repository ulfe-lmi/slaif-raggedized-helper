"""Checked loopback reads of an approved synthetic page with a known image ID.

The deterministic PNG is a synthetic approved rendering, without external
conversion evidence. The test uses an independently admitted PDF revision.
"""

import json
import signal
import socket
import time
from contextlib import closing
from hashlib import sha256

import pytest
import test_enriched_native_page_snapshot as selected
import test_private_online_page_owned_route as page_http
import test_private_online_serving_connection as serving
import test_private_online_serving_native_page as native
from test_private_online_page_read import _tiny_png
from test_private_online_serving_native_page import (  # noqa: F401
    cpu_query_activity,
    declaration,
    pdf_stores,
)

from slaif_raggedized_helper import (
    derived_store,
    ingestion_prepare,
    ingestion_store,
    private_online_page_original,
    source_evidence,
)
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory
from slaif_raggedized_helper.private_online_page_read import OriginalPageReadRecord
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest


def _publish_allowed_pdf(stores, data):
    source, original, derived, profile = stores
    assert data == native.native_pdf()
    (source / "checked.pdf").write_bytes(data)
    entry = dict(
        logical_id="checked-page",
        relative_path="checked.pdf",
        display_uri="urn:checked-page-pdf",
        corpus="private",
        access_labels=["label"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="application/pdf",
        size=len(data),
        sha256=sha256(data).hexdigest(),
        title=native.TITLE,
        version="v1",
    )
    manifest = parse_manifest(json.dumps(dict(schema_version=1, sources=[entry])).encode())
    with closing(OriginalStore(original)) as originals:
        revision = originals.admit(source, manifest.sources[0])
    bundle_id = ingestion_prepare.prepare(
        original, derived, revision.revision_id, "pdf_extraction", profile, "hello",
    )["bundle_id"]
    with closing(OriginalStore(original)) as originals, derived_store.Store(derived) as bundles:
        verified = ingestion_store.load(originals, bundles, bundle_id)
    assert verified.revision == revision
    return (str(original), str(derived), bundle_id, verified.chunks[0].chunk_id), verified


@pytest.fixture
def checked_page_plan(pdf_stores, declaration, server, tmp_path, monkeypatch):  # noqa: F811
    source, original, derived = (tmp_path / name for name in ("source", "original", "derived"))
    source.mkdir(mode=0o700)
    derived.mkdir(mode=0o700)
    stores = source, original, derived, pdf_stores[3]
    with monkeypatch.context() as setup:
        setup.setattr(selected, "publish_pdf", _publish_allowed_pdf)
        snapshot_fixture = selected.native_page_snapshot.__wrapped__(
            stores, tmp_path, server, monkeypatch,
        )
        with closing(snapshot_fixture):
            snapshot = next(snapshot_fixture)
            snapshot["owner"].close()
            yield from native._native_plan(
                snapshot, stores, declaration, server, tmp_path, monkeypatch,
                ("What does the second page say?", native.SECOND_PAGE_ANSWER, "E2"),
            )
            assert next(snapshot_fixture, None) is None


def _make_page(bundle):
    block = next(block for block in bundle.blocks if block.page_ref == "page:2")
    assert block.text == "BBBBB\n"
    assert bundle.revision.source.redistribution_rights == "allowed"
    png = _tiny_png()
    binding = OriginalPageImageBinding(
        bundle.revision.revision_id, bundle.revision.source.sha256,
        2, 1, 1, "synthetic-approved-page", sha256(png).hexdigest(),
    )
    return OriginalPageReadRecord(
        bundle.revision, bundle.scope.document_id,
        source_evidence._json(bundle.scope.model_dump(mode="json")), binding, png,
    )


def _policy_payload(fixture, source_principal):
    answer = native.answer_fixture
    return answer.encode_policy(
        [("pdf-reader", answer.VERIFIER, answer.FULL_OPERATIONS,
          native.GRANTS.corpora, native.GRANTS.versions, native.GRANTS.labels), source_principal],
        fixture.policy_documents,
    )


def test_checked_native_pdf_page_reads(
    checked_page_plan, tmp_path, monkeypatch, cpu_query_activity,  # noqa: F811
):
    fx = checked_page_plan
    record = _make_page(fx.snapshot["bundle"])
    image_id = record.binding.image_ref.image_id
    unknown = "0" * 64
    assert unknown != image_id
    inventory = prepare_page_inventory(
        (record,), max_pages=1, max_bytes=len(record.png), end=time.monotonic() + 10.0,
    )
    allowed = _policy_payload(fx, native.SOURCE_PRINCIPAL)
    denied = _policy_payload(fx, (*native.SOURCE_PRINCIPAL[:-1], ()))
    for payload, expected in ((allowed, "EXISTING"), (denied, "INSTALLED")):
        receipt = native.policy_payload.install_policy_payload(
            payload, directory=str(fx.policy_root), deadline_ms=30_000,
        )
        assert receipt.outcome.value == expected

    images = (image_id, image_id, unknown, image_id)
    success = page_http._success(record.png)
    plan_call = native.run_serving_plan_with_approved_counts
    supply_call = native.plan_run.lifetime.run_serving_operator_supply
    bootstrap = native.launch.process.pol.bootstrap_private_listener
    turns = native.checked.entry_fixture.turn
    turn = turns.serve_private_serving_turn
    connection = native.checked.connection
    connected = connection.serve_online_serving_connection
    acquire = native.checked.stores.ExistingStorePair.acquire_original
    verify = private_online_page_original.verify_original_read
    listeners, streams, supplies = [], [], []
    reads, acquisitions, responses, errors = [], [], [], []
    peers = []
    gateway_requests = tuple(fx.gateway.requests)

    def with_page(*args, **kwargs):
        return plan_call(*args, **kwargs, page_inventory=inventory)

    def observe_supply(supply):
        supplies.append(supply)
        return supply_call(supply)

    def send(listener, index):
        peer = fx.cleanup.enter_context(socket.create_connection(listener.getsockname(), timeout=2))
        peers.append(peer)
        peer.sendall(native.checked.entry_fixture._raw_head(
            "GET", f"/v1/images/{images[index]}",
            [(b"Host", b"synthetic-pdf"), (b"Authorization", b"Bearer " + native.SOURCE_SUPPLIED)],
        ))

    def observe_listener(*args):
        listener = bootstrap(*args)
        listeners.append(listener)
        fx.cleanup.callback(listener.close)
        send(listener, 0)
        return listener

    def observe_connection(stream, **kwargs):
        streams.append((stream, kwargs["end"], kwargs["request_id"]))
        return connected(stream, **kwargs)

    def observe_acquisition(pair, root):
        result = acquire(pair, root)
        acquisitions.append((pair, root, pair.original))
        return result

    def observe_verification(store, revision, *, end):
        result = verify(store, revision, end=end)
        reads.append((store, revision, end, result))
        return result

    def observe_turn(listener, **kwargs):
        try:
            index = len(responses)
            result = turn(listener, **kwargs)
            assert result.connection.kind == connection.KIND_COMPLETE
            with peers[index].makefile("rb") as response:
                responses.append(response.read())
            if index in (1, 2):
                body = serving._refusal_document(
                    404, "source-unavailable", "resource unavailable", streams[-1][2],
                )
                expected = serving._head_bytes(404, serving.hpr.CONTENT_JSON, len(body)) + body
            else:
                expected = success
            assert responses[index] == expected
            assert streams[-1][0].fileno() == -1
            assert len(acquisitions) == len(reads) == (2 if index == 3 else 1)
            assert all(store._closed for _, _, store in acquisitions)
            custody = supplies[0].page_store_custody
            assert custody.pair is None and not custody._reservation.locked()
            if index < 3:
                if index < 2:
                    native.answer_fixture._publish_selection(
                        fx.policy_root, index + 2, denied if index == 0 else allowed,
                    )
                send(listener, index + 1)
            else:
                signal.raise_signal(signal.SIGTERM)
            return result
        except Exception as error:
            errors.append(error)
            raise

    native._producer_guards(monkeypatch)
    monkeypatch.setattr(native, "run_serving_plan_with_approved_counts", with_page)
    monkeypatch.setattr(native.plan_run.lifetime, "run_serving_operator_supply", observe_supply)
    monkeypatch.setattr(native.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(turns, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(
        native.checked.stores.ExistingStorePair, "acquire_original", observe_acquisition,
    )
    monkeypatch.setattr(private_online_page_original, "verify_original_read", observe_verification)
    with closing(native.ServingEncoderWarmup()) as warmup:
        warmup.warm(fx.encoder_path, read_end=time.monotonic() + 28.0)
        result = native._run_plan(fx, tmp_path, fx.snapshot["native_pin"], warmup=warmup)
    if errors:
        raise errors[0]
    assert result is native.outcome.CLEAN_STOP
    assert len(responses) == len(streams) == 4
    listener, = listeners
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in streams)
    assert len({request_id for _, _, request_id in streams}) == 4
    for index, (pair, root, store), (read_store, revision, end, pdf) in zip(
        (0, 3), acquisitions, reads, strict=True,
    ):
        assert root == str(fx.snapshot["originals"].root)
        assert store is read_store and store is not fx.snapshot["originals"]
        assert revision == record.revision and pair.end is end is streams[index][1]
        assert pdf == native.native_pdf()
        assert pair.derived is None and store._closed
    assert acquisitions[0][0] is not acquisitions[1][0]
    assert acquisitions[0][2] is not acquisitions[1][2]
    supply, = supplies
    assert supply.page_inventory is inventory
    assert supply.page_store_custody.pair is None
    assert not supply.page_store_custody._reservation.locked()
    assert fx.run_owner.pending_supply is None and fx.run_owner.reconcile()
    assert not (fx.collaborator.starts or fx.evidence_calls or fx.gateway_calls)
    assert cpu_query_activity.encodes == []
    assert tuple(fx.gateway.requests) == gateway_requests
    assert fx.transport.live_operations() == ()
