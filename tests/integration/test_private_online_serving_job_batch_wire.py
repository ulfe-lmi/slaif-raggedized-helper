"""Private batch preparation and checked readback on disposable fixtures."""

from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_serving_job_batch_file as batch_file
from slaif_raggedized_helper import private_online_serving_job_batch_wire as batch_wire
from slaif_raggedized_helper.private_online_serving_job_inputs import ApprovedServingJobInput
from slaif_raggedized_helper.schema import Capability, ModelIdentity

from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401
    pdf_stores,  # noqa: F401
    pinned_pdf,  # noqa: F401
)
from test_private_online_serving_job_batch_file import (
    _leaf,
    _long_path,
    published_markdown,  # noqa: F401
)

UINT64_MAX = (1 << 64) - 1


def _reference(index):
    digest = f"{index + 1:064x}"
    return ApprovedServingJobInput(
        declaration_path=f"/synthetic/{index}/declaration.json",
        job_id="sha256:" + digest,
        chunk_id="sha256:" + digest,
        bundle_id=digest,
        plan_sha256=digest,
        model=ModelIdentity(name="fixture"),
        output_reserve=256,
        journal_root="/synthetic/journal",
        journal_identity=(0, 1),
    )


def _readback(tmp_path, references):
    raw, digest = batch_wire.prepare_serving_job_batch_wire(references)
    assert type(raw) is bytes and digest == sha256(raw).hexdigest()
    path = _leaf(tmp_path, raw)
    received = batch_file.read_approved_serving_job_batch(path, digest, monotonic() + 15)
    assert type(received) is tuple and received == references
    return raw, json.loads(raw)


def test_text_checked_readback(tmp_path, published_markdown):  # noqa: F811
    bundle_id, records = published_markdown
    text = replace(_reference(0), bundle_id=bundle_id, chunk_id=records.chunks[0].chunk_id)
    _, document = _readback(tmp_path, (text,))
    assert document["schema"] == 1
    assert "native_page_sha256" not in document["jobs"][0]


def test_pinned_pdf_checked_readback(tmp_path, pinned_pdf):  # noqa: F811
    (_, _, bundle_id, chunk_id), _, pin = pinned_pdf
    pdf = replace(_reference(0), bundle_id=bundle_id, chunk_id=chunk_id, native_page_sha256=pin)
    _, document = _readback(tmp_path, (pdf,))
    assert document["schema"] == 2
    assert document["jobs"][0]["native_page_sha256"] == pin


def test_mixed_checked_readback_keeps_row_order(
    tmp_path, pinned_pdf, published_markdown,  # noqa: F811
):
    (_, _, pdf_bundle, pdf_chunk), _, pin = pinned_pdf
    text_bundle, text_records = published_markdown
    pdf = replace(_reference(1), bundle_id=pdf_bundle, chunk_id=pdf_chunk, native_page_sha256=pin)
    text = replace(_reference(0), bundle_id=text_bundle, chunk_id=text_records.chunks[0].chunk_id)
    _, document = _readback(tmp_path, (pdf, text))
    assert document["schema"] == 2
    assert [row["chunk_id"] for row in document["jobs"]] == [pdf_chunk, text.chunk_id]
    assert [row["native_page_sha256"] for row in document["jobs"]] == [pin, None]


@pytest.mark.parametrize("schema", [1, 2])
def test_128_rows_at_scalar_limits(tmp_path, schema):
    model = ModelIdentity(
        name="🟢" * 256, adapter="🔷" * 256, revision="🟠" * 256,
        declared_capabilities=frozenset(Capability),
    )
    references = tuple(
        replace(
            _reference(index), model=model,
            declaration_path=_long_path("🟩", index), journal_root=_long_path("🟦", index),
            output_reserve=UINT64_MAX, journal_identity=(UINT64_MAX, UINT64_MAX - index),
            native_page_sha256=f"{index:064x}" if schema == 2 and index % 2 else None,
        )
        for index in range(128)
    )
    assert all(len(path.encode("utf-8")) == 4096 for row in references
               for path in (row.journal_root, row.declaration_path))
    raw, document = _readback(tmp_path, references)
    assert 4 * 1024**2 < len(raw) <= 5 * 1024**2
    assert document["schema"] == schema
    assert len(document["jobs"]) == 128


def test_deterministic_compact_bytes_across_capability_order(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("in-memory preparation reached a file or transport entry")

    first = ModelIdentity(name='Fixture "č"', adapter="a", revision="r",
                          declared_capabilities=[Capability.VISION, Capability.TEXT])
    second = ModelIdentity(name=first.name, adapter=first.adapter, revision=first.revision,
                           declared_capabilities=[Capability.TEXT, Capability.VISION])
    reference = _reference(2)
    with monkeypatch.context() as patch:
        patch.setattr("builtins.open", unexpected)
        patch.setattr(os, "open", unexpected)
        patch.setattr(socket, "create_connection", unexpected)
        raw, digest = batch_wire.prepare_serving_job_batch_wire((replace(reference, model=first),))
        assert (raw, digest) == batch_wire.prepare_serving_job_batch_wire(
            (replace(reference, model=second),)
        )
    assert raw.isascii() and b"\n" not in raw and b'": ' not in raw and b'", "' not in raw
    assert json.loads(raw)["jobs"][0]["model"] == {
        "name": 'Fixture "č"', "adapter": "a", "revision": "r",
        "declared_capabilities": ["text", "vision"],
    }


def _refuses(references):
    with pytest.raises(batch_wire.ServingJobBatchWireRefused) as caught:
        batch_wire.prepare_serving_job_batch_wire(references)
    assert caught.value.args == ("private serving job batch wire refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert caught.value.__suppress_context__


@pytest.mark.parametrize("references", [
    (), [_reference(0)], (object(),), tuple(_reference(n) for n in range(129)),
], ids=["empty", "list", "wrong-row-type", "129-rows"])
def test_batch_shape_refused(references):
    _refuses(references)


@pytest.mark.parametrize(("field", "value"), [
    ("declaration_path", "synthetic/private"),
    ("journal_root", _long_path("🟦", 0) + "/x"),
    ("job_id", "not-a-job-id"),
    ("native_page_sha256", "F" * 64),
    ("output_reserve", True),
    ("output_reserve", UINT64_MAX + 1),
    ("journal_identity", (UINT64_MAX + 1, 1)),
    ("journal_identity", (0, UINT64_MAX + 1)),
    ("model", ModelIdentity.model_construct(name="x" * 257)),
    ("model", ModelIdentity.model_construct(name="\ud800")),
    ("model", ModelIdentity.model_construct(
        name="fixture", declared_capabilities=frozenset({"text"}),
    )),
], ids=[
    "relative-path", "path-limit", "malformed-job-id", "malformed-pin", "bool-reserve",
    "reserve-limit", "device-limit", "inode-limit", "model-limit", "model-unicode",
    "model-capability",
])
def test_malformed_reference_refused(field, value):
    _refuses((replace(_reference(0), **{field: value}),))


@pytest.mark.parametrize("field", ["declaration_path", "job_id", "chunk_id", "journal_identity"])
def test_duplicate_or_conflicting_references_refused(field):
    first, second = _reference(0), _reference(1)
    if field == "journal_identity":
        changed = (0, 2)
    else:
        changed = getattr(first, field)
    _refuses((first, replace(second, **{field: changed})))


def test_decoder_file_limit_controls_preparation(monkeypatch):
    references = (_reference(0),)
    raw, _ = batch_wire.prepare_serving_job_batch_wire(references)
    monkeypatch.setattr(batch_file, "_MAX_BYTES", len(raw) - 1)
    _refuses(references)


@pytest.mark.parametrize("field", ["model", "journal_identity"])
def test_roundtrip_requires_exact_values(monkeypatch, field):
    decode = batch_file._decode

    def different(raw):
        row, = decode(raw)
        value = ModelIdentity(name="another fixture") if field == "model" else (0, 2)
        return (replace(row, **{field: value}),)

    monkeypatch.setattr(batch_file, "_decode", different)
    _refuses((_reference(0),))


def test_changed_file_refused_by_checked_reader(tmp_path):
    raw, digest = batch_wire.prepare_serving_job_batch_wire((_reference(0),))
    path = _leaf(tmp_path, raw)
    end = monotonic() + 15
    assert batch_file.read_approved_serving_job_batch(path, digest, end) == (_reference(0),)
    changed, _ = batch_wire.prepare_serving_job_batch_wire((_reference(1),))
    assert len(changed) == len(raw) and changed != raw
    Path(path).write_bytes(changed)
    with pytest.raises(batch_file.ServingJobBatchFileRefused) as caught:
        batch_file.read_approved_serving_job_batch(path, digest, end)
    assert caught.value.args == ("private serving job batch file refused",)


def test_decoder_interruption_preserves_identity(monkeypatch):
    interruption = KeyboardInterrupt()

    def interrupted(raw):
        raise interruption

    monkeypatch.setattr(batch_file, "_decode", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        batch_wire.prepare_serving_job_batch_wire((_reference(0),))
    assert caught.value is interruption
