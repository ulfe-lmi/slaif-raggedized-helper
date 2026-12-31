"""Loopback HTTP evidence for the private citation page route."""

import socket
import struct
import zlib
from dataclasses import replace
from hashlib import sha256
from unittest.mock import Mock

import pytest
import test_private_online_page_read as pages
import test_private_online_serving_connection as serving
import test_private_source_read as policy
from test_private_online_page_read import prepare as prepare

from slaif_raggedized_helper import private_online_revision_binding as revisions
from slaif_raggedized_helper.source_admission import OriginalStore


@pytest.fixture
def loopback(monkeypatch):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        with socket.create_connection(listener.getsockname(), timeout=2) as peer:
            owner, _ = listener.accept()
            try:
                def exchange(image_id, supplied, **dependencies):
                    fields = [(b"Host", b"synthetic-014")]
                    if supplied is not None:
                        fields.append((b"Authorization", b"Bearer " + supplied))
                    peer.sendall(serving._raw_head("GET", f"/v1/images/{image_id}", fields))
                    with monkeypatch.context() as transport:
                        closes = serving._counting_close(transport)
                        try:
                            outcome = serving._call(owner, serving._end(), **dependencies)
                        finally:
                            assert owner.fileno() == -1
                            assert closes["close"] == 1
                    assert outcome.kind == serving.conn.KIND_COMPLETE and outcome.reason is None
                    with peer.makefile("rb") as response:
                        return response.read()

                yield exchange
            finally:
                if owner.fileno() != -1:
                    owner.close()


@pytest.mark.parametrize("case", [
    "success", "default", "missing-page", "missing-form", "unknown-form", "unauthorized",
    "stale", "missing-binding", "mismatched-revision", "mismatched-scope", "wrong-page",
    "restrictions", "withdrawal", "original-cap", "png-cap", "interruption",
    "exact-separate-caps",
])
def test_original_citation_page_over_loopback(prepare, loopback, monkeypatch, case):
    reopen, record, other, events, root, _ = prepare(
        principal_corpus="b" if case == "unauthorized" else "a",
    )
    reader = reopen.keywords["reader"]
    originals = reopen.keywords["originals"]
    image_id = record.binding.image_ref.image_id
    revision_id = record.revision.revision_id
    binding = revisions._binding_from_verified_revision(record.revision, revision_id)
    other_binding = revisions._binding_from_verified_revision(
        other.revision, other.revision.revision_id,
    )
    pdf_size = record.revision.source.size
    counter = Mock(name="token counter")
    generator = Mock(name="generator")
    rank = Mock(name="search")
    admit_slot = Mock(name="slot admission")
    monkeypatch.setattr(serving.pssr, "_execute_connected_serving_search_operation", rank)
    monkeypatch.setattr(serving.sots, "admit_serving_operation", admit_slot)
    deps = dict(
        reader=reader, originals=originals, revision_bindings={revision_id: binding},
        page_records={image_id: record}, byte_ceiling=pdf_size,
        count_sequence=counter, generator=generator,
    )
    supplied = pages.SUPPLIED
    if case == "success":
        deps["body_cap_bytes"] = len(record.png)
    elif case == "default":
        del deps["page_records"]
    elif case == "missing-page":
        deps["page_records"] = {other.binding.image_ref.image_id: other}
    elif case == "missing-form":
        supplied = None
    elif case == "unknown-form":
        supplied = pages.SUPPLIED[:-1] + b"b"
    elif case == "missing-binding":
        deps["revision_bindings"] = {}
    elif case == "mismatched-revision":
        deps["revision_bindings"] = {revision_id: other_binding}
    elif case == "mismatched-scope":
        deps["page_records"] = {image_id: replace(record, scope_bytes=other.scope_bytes)}
    elif case == "wrong-page":
        deps["page_records"] = {image_id: other}
    elif case == "restrictions":
        deps["restrictions"] = pages.admit_record(
            "Restrictions", {"schema_version": 1, "corpora": ["b"], "versions": ["v1"]},
        )
    elif case in {"stale", "withdrawal"}:
        withdrawn = policy.encode_policy([
            (pages.PRINCIPAL_ID, pages.VERIFIER, pages.OPERATIONS_SRC,
             ("a",), ("v1",), ("shared",)),
        ], [])
        receipt = policy.payload_install.install_policy_payload(
            withdrawn, directory=str(root), deadline_ms=30000,
        )
        assert receipt.outcome is policy.payload_install.PayloadInstallOutcome.INSTALLED
        if case == "stale":
            pages._publish_selection(root, 2, withdrawn)
        else:
            verified_read = OriginalStore.read_verified

            def read_then_withdraw(*args, **kwargs):
                result = verified_read(*args, **kwargs)
                pages._publish_selection(root, 2, withdrawn)
                return result

            monkeypatch.setattr(OriginalStore, "read_verified", read_then_withdraw)
    elif case == "original-cap":
        deps["byte_ceiling"] = pdf_size - 1
    elif case in {"png-cap", "exact-separate-caps"}:
        png = record.png
        repeats = pdf_size // 10 + 1 if case == "exact-separate-caps" else 20
        padded_png = png[:33] + _text_chunk(repeats) + png[33:]
        record = replace(record, png=padded_png, binding=replace(
            record.binding, png_sha256=sha256(padded_png).hexdigest(),
        ))
        image_id = record.binding.image_ref.image_id
        deps["page_records"] = {image_id: record}
        if case == "exact-separate-caps":
            assert len(padded_png) > pdf_size
            deps["body_cap_bytes"] = len(padded_png)
        else:
            # The fixed JSON refusal fits this cap, while the valid PNG exceeds it.
            deps["body_cap_bytes"] = len(padded_png) - 1
    elif case == "interruption":
        signal = KeyboardInterrupt()

        def interrupted(*args, **kwargs):
            raise signal

        monkeypatch.setattr(OriginalStore, "read_verified", interrupted)
        with pytest.raises(KeyboardInterrupt) as caught:
            loopback(image_id, supplied, **deps)
        assert caught.value is signal
        assert all(spy.mock_calls == [] for spy in (rank, admit_slot, counter, generator))
        return

    response = loopback(image_id, supplied, **deps)
    succeeds = case in {"success", "exact-separate-caps"}
    if succeeds:
        assert response == (
            b"HTTP/1.1 200 OK\r\nContent-Type: image/png\r\n"
            + f"Content-Length: {len(record.png)}\r\n".encode("ascii")
            + b"Cache-Control: private, no-store\r\nX-Content-Type-Options: nosniff\r\n"
            + b"Connection: close\r\n\r\n" + record.png
        )
    else:
        body = serving._refusal_document(404, "source-unavailable", "resource unavailable")
        assert response == serving._head_bytes(404, serving.hpr.CONTENT_JSON, len(body)) + body
    verified_read = succeeds or case == "withdrawal"
    assert events.count("original") == int(verified_read)
    if verified_read:
        assert events[-3:] == ["selection", "original", "selection"]
    if case in {"default", "missing-page", "missing-binding", "original-cap", "png-cap"}:
        assert events == []
    assert all(spy.mock_calls == [] for spy in (rank, admit_slot, counter, generator))


def _text_chunk(repeats):
    kind = b"tEXt"
    text = b"Comment\x00" + b"synthetic " * repeats
    return struct.pack(">I", len(text)) + kind + text + struct.pack(">I", zlib.crc32(kind + text))
