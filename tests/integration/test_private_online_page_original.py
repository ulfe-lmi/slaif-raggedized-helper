"""Synthetic original, current policy and release-side page admission tests."""

import hashlib
import json
import time
from dataclasses import replace
from functools import partial

import pytest
from test_pdf_extraction_composition import tiny_pdf
from test_private_source_read import (
    OPERATIONS_SRC,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _install_policy,
    _publish_selection,
    _reader,
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401

from slaif_raggedized_helper import private_online_page_original as page
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_source_read import _authorize_source_read_fixed_end
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest


@pytest.fixture
def prepare(tmp_path, monkeypatch):
    stores = []

    def make(*, rights="allowed", media_type="application/pdf", same_file=False, policy_corpus="a"):
        data = tiny_pdf()
        digest = hashlib.sha256(data).hexdigest()
        inputs = tmp_path / "inputs"
        inputs.mkdir(mode=0o700)
        (inputs / "synthetic.pdf").write_bytes(data)
        source = {
            "logical_id": "doc-a",
            "relative_path": "synthetic.pdf",
            "display_uri": "synthetic.pdf",
            "corpus": "a",
            "access_labels": ["shared"],
            "processing_approved": True,
            "redistribution_rights": rights,
            "media_type": media_type,
            "size": len(data),
            "sha256": digest,
            "version": "v1",
        }
        sources = [source]
        if same_file:
            sources.append(dict(source, logical_id="doc-b", corpus="b"))
        manifest = parse_manifest(json.dumps({"schema_version": 1, "sources": sources}).encode())
        store = OriginalStore(tmp_path / "originals")
        stores.append(store)
        revision, *others = [store.admit(inputs, item) for item in manifest.sources]
        scope = {
            "schema_version": 1,
            "document_id": "doc-a",
            "revision_id": revision.revision_id,
            "corpus": policy_corpus,
            "version": "v1",
            "labels": ["shared"],
            "processing_approved": True,
            "redistribution_rights": rights,
        }
        scope_bytes = json.dumps(scope, sort_keys=True, separators=(",", ":")).encode()
        scope_digest = fingerprint({"kind": "embedding-source-scope-v1", "scope": scope})[7:]
        principals = [
            (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, (policy_corpus,), ("v1",), ("shared",))
        ]
        root, payload = _install_policy(
            tmp_path, "policy", principals, [("doc-a", [(revision.revision_id, scope_digest)])]
        )
        _publish_selection(root, 1, payload)
        reader = _reader(root)
        end = time.monotonic() + 20.0
        auth = _authorize_source_read_fixed_end(
            reader,
            SUPPLIED,
            end=end,
            document="doc-a",
            revision=revision.revision_id,
            scope_bytes=scope_bytes,
        )
        assert auth.operations == OPERATIONS_SRC and auth._end == end
        binding = OriginalPageImageBinding(
            revision.revision_id, digest, 1, 100, 100, "test", "a" * 64
        )
        check = partial(
            page.recheck_original_page,
            store,
            auth,
            revision=revision,
            document_id="doc-a",
            scope_bytes=scope_bytes,
            binding=binding,
            image_ref=binding.image_ref,
        )
        events = []
        real_read = OriginalStore.read_verified
        real_select = reader.read_selection

        def observe(**kwargs):
            events.append("selection")
            return real_select(**kwargs)

        def read(instance, revision_id, *, max_bytes):
            events.append("original")
            assert instance is store and revision_id == revision.revision_id
            assert max_bytes == len(data)
            stored_revision, contents = real_read(instance, revision_id, max_bytes=max_bytes)
            assert stored_revision == revision and contents == data
            assert hashlib.sha256(contents).hexdigest() == digest
            return stored_revision, contents

        monkeypatch.setattr(reader, "read_selection", observe)
        monkeypatch.setattr(OriginalStore, "read_verified", read)
        return check, binding, events, root, payload, others

    yield make
    for store in stores:
        store.close()


def test_exact_original_and_two_current_observations(prepare):
    check, _, events, *_ = prepare()
    assert check() is True
    assert events == ["selection", "original", "selection"]


@pytest.mark.parametrize("rights", ["prohibited", "unknown"])
def test_whole_page_rights_required_before_read(prepare, rights):
    check, _, events, *_ = prepare(rights=rights)
    assert check() is False
    assert events == []


def test_non_pdf_refuses_before_read(prepare):
    check, _, events, *_ = prepare(media_type="text/plain")
    assert check() is False
    assert events == []


def test_mismatched_ref_binding_document_and_scope_refuse_before_read(prepare):
    check, binding, events, *_ = prepare()
    wrong_page = replace(binding, page_number=2)
    wrong_digest = replace(binding, original_sha256="b" * 64)
    assert check(image_ref=wrong_page.image_ref) is False
    assert check(binding=wrong_digest, image_ref=wrong_digest.image_ref) is False
    assert check(document_id="doc-b") is False
    assert check(scope_bytes=check.keywords["scope_bytes"] + b" ") is False
    assert events == []


def test_same_file_different_scope_confers_no_authority(prepare):
    check, binding, events, _, _, [other] = prepare(same_file=True)
    assert other.source.sha256 == binding.original_sha256
    other_binding = replace(binding, source_revision=other.revision_id)
    scope = json.loads(check.keywords["scope_bytes"])
    scope.update(document_id="doc-b", revision_id=other.revision_id, corpus="b")
    assert (
        check(
            revision=other,
            binding=other_binding,
            image_ref=other_binding.image_ref,
            document_id="doc-b",
            scope_bytes=json.dumps(scope, sort_keys=True, separators=(",", ":")).encode(),
        )
        is False
    )
    assert events == []


def test_selection_changes_during_verified_read(prepare, monkeypatch):
    check, _, events, root, payload, _ = prepare()
    read = OriginalStore.read_verified

    def changed(*args, **kwargs):
        result = read(*args, **kwargs)
        _publish_selection(root, 2, payload)
        return result

    monkeypatch.setattr(OriginalStore, "read_verified", changed)
    assert check() is False
    assert events == ["selection", "original", "selection"]
    assert check() is False
    assert events == ["selection", "original", "selection"]


def test_stale_selection_refuses_before_original_read(prepare):
    check, _, events, root, payload, _ = prepare()
    _publish_selection(root, 2, payload)
    assert check() is False
    assert events == ["selection"]


@pytest.mark.parametrize("during_read", [False, True])
def test_original_deadline_applies_through_release(prepare, monkeypatch, during_read):
    check, _, events, *_ = prepare()
    deadline = check.args[1]._end
    expired = not during_read
    read = OriginalStore.read_verified
    real_clock = time.monotonic

    def clock():
        return deadline + 1 if expired else real_clock()

    def late(*args, **kwargs):
        nonlocal expired
        result = read(*args, **kwargs)
        expired = True
        return result

    monkeypatch.setattr(page, "monotonic", clock)
    monkeypatch.setattr(time, "monotonic", clock)
    monkeypatch.setattr(OriginalStore, "read_verified", late)
    assert check() is False
    assert events == (["selection", "original"] if during_read else [])


def test_missing_blob_refuses_with_real_store(prepare, monkeypatch):
    read = OriginalStore.read_verified
    check, binding, events, *_ = prepare()
    store = check.args[0]
    (store.root / "blobs" / binding.original_sha256).unlink()
    monkeypatch.setattr(OriginalStore, "read_verified", read)
    assert check() is False
    assert events == ["selection"]


@pytest.mark.parametrize("interrupt", [False, True])
def test_read_failure_and_interruption(prepare, monkeypatch, interrupt):
    check, _, events, *_ = prepare()
    failure = KeyboardInterrupt() if interrupt else OSError()

    def fault(*args, **kwargs):
        raise failure

    monkeypatch.setattr(OriginalStore, "read_verified", fault)
    if interrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            check()
        assert caught.value is failure
    else:
        assert check() is False
    assert events == ["selection"]


def test_policy_scope_must_match_canonical_original_scope(prepare):
    check, _, events, *_ = prepare(policy_corpus="b")
    assert check() is False
    assert events == []
