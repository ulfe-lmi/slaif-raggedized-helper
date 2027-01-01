"""Synthetic PDF comparison and parser-free verified bundle input witnesses."""

import json
import time
from contextlib import closing
from dataclasses import FrozenInstanceError
from hashlib import sha256

import pytest

from slaif_raggedized_helper import chunking, derived_store, ingestion_prepare, ingestion_store
from slaif_raggedized_helper import context_bundle_inputs as cbi
from slaif_raggedized_helper import native_chunking as nc
from slaif_raggedized_helper import pdf_extraction as pdf
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.ingestion_profile import Profile
from slaif_raggedized_helper.private_native_page_comparison import NativePageComparisonError
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
from test_contextualization_bundle_inputs import GRANTS_OK
from test_contextualization_bundle_inputs import fixture as publish_text
from test_native_tokenizers import make_native
from test_pdf_extraction_composition import configured_runtime
from test_private_native_page_comparison import native_pdf

TITLE = "Owned service manual"
GRANTS = p.Grants(schema_version=1, corpora=("private",), versions=("v1",), labels=("label",))


@pytest.fixture(scope="module")
def pdf_stores(tmp_path_factory):
    root = tmp_path_factory.mktemp("pinned-pdf")
    source, original, derived = root / "source", root / "original", root / "derived"
    source.mkdir(mode=0o700)
    derived.mkdir(mode=0o700)
    paths, runtime, make = make_native(root)
    profile = Profile(
        runtime,
        make(paths[0], "bge_body"),
        make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
        configured_runtime(),
        chunking.Policy(pair_max=1280),
    )
    return source, original, derived, profile


def publish_pdf(stores, data, *, title=TITLE, version="v1", query="hello"):
    source, original, derived, profile = stores
    digest = sha256(data).hexdigest()
    (source / digest).write_bytes(data)
    entry = dict(
        logical_id="owned",
        relative_path=digest,
        display_uri="urn:owned-pdf",
        corpus="private",
        access_labels=["label"],
        processing_approved=True,
        redistribution_rights="prohibited",
        media_type="application/pdf",
        size=len(data),
        sha256=digest,
        title=title,
        version=version,
    )
    manifest = parse_manifest(json.dumps(dict(schema_version=1, sources=[entry])).encode())
    with closing(OriginalStore(original)) as originals:
        revision = originals.admit(source, manifest.sources[0])
    bundle_id = ingestion_prepare.prepare(
        original, derived, revision.revision_id, "pdf_extraction", profile, query
    )["bundle_id"]
    with closing(OriginalStore(original)) as originals, derived_store.Store(derived) as bundles:
        verified = ingestion_store.load(originals, bundles, bundle_id)
    return (str(original), str(derived), bundle_id, verified.chunks[0].chunk_id), verified


def compare_offline(args, profile):
    original, derived, bundle_id, _ = args
    with (
        closing(OriginalStore(original)) as originals,
        derived_store.Store(derived) as bundles,
    ):
        return cbi.native_page_pin(
            originals, bundles, bundle_id, profile.pdf_runtime, policy=pdf.PdfPolicy()
        )


@pytest.fixture(scope="module")
def authored_pdf(pdf_stores):
    return publish_pdf(pdf_stores, native_pdf())


@pytest.fixture(scope="module")
def pinned_pdf(authored_pdf, pdf_stores):
    args, verified = authored_pdf
    return args, verified, compare_offline(args, pdf_stores[3])


def no_pdf_work(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("the PDF input recheck launched producer work")

    monkeypatch.setattr(cbi, "verify_native_pages", unexpected)
    monkeypatch.setattr(pdf, "extract", unexpected)
    monkeypatch.setattr(pdf, "_run", unexpected)
    monkeypatch.setattr(nc, "build", unexpected)


def open_input(args, *, grants=GRANTS, restrictions=None, end=None, **options):
    return cbi.verified_bundle_inputs(
        *args,
        grants=grants,
        restrictions=restrictions,
        end=time.monotonic() + 25.0 if end is None else end,
        **options,
    )


def assert_refused(args, code, releases=("clean", "clean"), **options):
    with pytest.raises(cbi.BundleInputError, match=f"^bundle input refused: {code}$") as error:
        with open_input(args, **options):
            pytest.fail("the input test yielded a refused bundle")
    assert error.value.code == code
    assert error.value.releases == releases


def test_fresh_comparison_and_exact_parser_free_binding(authored_pdf, pdf_stores, monkeypatch):
    args, expected = authored_pdf
    worker = pdf._run
    producer_calls = []

    def track_worker(*worker_args):
        producer_calls.append(1)
        return worker(*worker_args)

    monkeypatch.setattr(pdf, "_run", track_worker)
    pin = compare_offline(args, pdf_stores[3])
    assert producer_calls == [1]
    assert len(pin) == 64 and all(char in "0123456789abcdef" for char in pin)
    no_pdf_work(monkeypatch)
    load = ingestion_store.load
    seen = []

    def track_load(originals, derived, bundle_id):
        assert bundle_id == args[2]
        result = load(originals, derived, bundle_id)
        assert originals.read_original(result.revision.revision_id) == native_pdf()
        seen.append(result)
        return result

    monkeypatch.setattr(ingestion_store, "load", track_load)
    with open_input(args, native_page_sha256=pin) as inputs:
        binding = inputs.native_page
        assert type(binding) is cbi.NativePageBinding
        assert (binding.bundle_id, binding.native_page_sha256) == (args[2], pin)
        assert binding.revision is inputs.revision is seen[0].revision
        assert binding.dependency is inputs.dependency is seen[0].dependency
        assert binding.blocks is inputs.blocks is seen[0].blocks
        assert binding.target is inputs.target is seen[0].chunks[0]
        assert inputs.registry.bind_chunk(binding.target) is inputs.scope
        source = binding.revision.source
        assert (source.title, source.version, source.sha256) == (
            TITLE, "v1", sha256(native_pdf()).hexdigest()
        )
        assert inputs.scope.redistribution_rights == "prohibited"
        assert binding.target == expected.chunks[0]
        assert [(block.page_ref, block.text) for block in binding.blocks] == [
            ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
        ]
        assert all(text not in repr(binding) for text in (TITLE, "AAAA", "BBBBB"))
        with pytest.raises(FrozenInstanceError):
            binding.bundle_id = "different"
        assert not hasattr(binding, "__dict__")
    assert len(seen) == 1


def test_pin_and_target_are_required(pinned_pdf, monkeypatch):
    args, _, pin = pinned_pdf
    no_pdf_work(monkeypatch)
    assert_refused(args, "media")
    wrong = ("0" if pin[0] != "0" else "1") + pin[1:]
    assert_refused(args, "media", native_page_sha256=wrong)
    assert_refused((*args[:3], "sha256:" + "0" * 64), "target", native_page_sha256=pin)

    def unexpected(*args, **kwargs):
        pytest.fail("the malformed pin test opened an original store")

    monkeypatch.setattr(OriginalStore, "_open_existing", unexpected)
    for bad in (b"0" * 64, "A" * 64, "0" * 63, "0" * 64 + "\n", "sha256:" + pin):
        assert_refused(args, "identity", (), native_page_sha256=bad)


def test_pin_refuses_other_bundle_with_same_original_and_extraction(pinned_pdf, pdf_stores,
                                                                   monkeypatch):
    args, original, pin = pinned_pdf
    alternate_args, alternate = publish_pdf(pdf_stores, native_pdf(), query="café")
    assert alternate_args[2] != args[2]
    assert alternate.revision == original.revision and alternate.dependency == original.dependency
    other_pin = compare_offline(alternate_args, pdf_stores[3])
    assert other_pin != pin
    no_pdf_work(monkeypatch)
    assert_refused(alternate_args, "media", native_page_sha256=pin)
    with open_input(alternate_args, native_page_sha256=other_pin) as inputs:
        assert inputs.native_page.bundle_id == alternate_args[2]
        assert inputs.target == alternate.chunks[0]


def test_mixed_coverage_refuses_even_with_matching_synthetic_identity(pdf_stores, monkeypatch):
    second_stream = b"BT /F1 12 Tf 90 600 Td (BBBBB) Tj ET\n"
    # Equal stream lengths preserve the fixture's xref offsets.
    vector_stream = b"100 100 m 150 150 l S".ljust(len(second_stream) - 1) + b"\n"
    args, verified = publish_pdf(pdf_stores, native_pdf().replace(second_stream, vector_stream))
    assert verified.pages == ((1, "native_text"), (2, "visual_needed"))
    assert verified.blocks and verified.status == "partial_visual_needed"
    with pytest.raises(NativePageComparisonError, match="^native page comparison refused$"):
        compare_offline(args, pdf_stores[3])
    no_pdf_work(monkeypatch)
    synthetic_identity = cbi._native_page_digest(args[2], verified)
    assert_refused(args, "media", native_page_sha256=synthetic_identity)


@pytest.mark.parametrize("title,version", [(None, "v1"), ("  ", "v1"), (TITLE, None), (TITLE, "")])
def test_pinned_pdf_requires_title_and_explicit_version(pdf_stores, monkeypatch, title, version):
    args, _ = publish_pdf(pdf_stores, native_pdf(), title=title, version=version)
    pin = compare_offline(args, pdf_stores[3])
    no_pdf_work(monkeypatch)
    assert_refused(args, "media", native_page_sha256=pin)


def test_pinned_pdf_still_checks_current_scope_and_end(pinned_pdf, monkeypatch):
    args, _, pin = pinned_pdf
    no_pdf_work(monkeypatch)
    restrictions = p.Restrictions(schema_version=1, versions=("v2",))
    assert_refused(args, "scope", native_page_sha256=pin, restrictions=restrictions)
    assert_refused(args, "scope", native_page_sha256=pin, grants=GRANTS.model_copy(update={
        "labels": (),
    }))
    assert_refused(args, "expired", (), native_page_sha256=pin, end=time.monotonic() - 1.0)

    load = ingestion_store.load
    end = time.monotonic() + 25.0

    def finish_at_end(*args):
        result = load(*args)
        monkeypatch.setattr(cbi, "_now", lambda: end)
        return result

    monkeypatch.setattr(ingestion_store, "load", finish_at_end)
    assert_refused(args, "expired", native_page_sha256=pin, end=end)


def test_ordinary_text_yields_no_binding_and_refuses_a_pdf_pin(tmp_path, pinned_pdf, monkeypatch):
    original, derived, bundle_id, revision, extracted, produced = publish_text(tmp_path)
    target = produced.chunks[1]
    args = original, derived, bundle_id, target.chunk_id
    no_pdf_work(monkeypatch)
    with open_input(args, grants=GRANTS_OK) as inputs:
        assert inputs.native_page is None
        assert inputs.revision == revision and inputs.blocks == extracted.blocks
        assert inputs.target == target
    assert_refused(args, "media", grants=GRANTS_OK, native_page_sha256=pinned_pdf[2])
