"""Installed target discovery over verified synthetic Markdown and native PDF bundles.

Preparation uses the existing local tokenizer and PDF fixtures. Discovery
returns private metadata. The discovered text target still requires scoped
grants, and native PDF use has its own pin requirement.
"""

from contextlib import closing
from hashlib import sha256
import json
import shutil
import subprocess
from time import monotonic

import pytest

from slaif_raggedized_helper import ingestion_prepare, ingestion_store
from slaif_raggedized_helper.chunking import Policy
from slaif_raggedized_helper.context_bundle_inputs import BundleInputError, verified_bundle_inputs
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.ingestion_profile import Profile
from slaif_raggedized_helper.provenance_records import Grants
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_native_tokenizers import make_native
from test_pdf_extraction_composition import configured_runtime, tiny_pdf

_MARKDOWN = "".join(
    f"# Section {index}\n\n" + "hello café 世界 " * 12 + "\n\n"
    for index in range(1, 5)
).encode()


@pytest.fixture(scope="module")
def prepared_bundles(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("prepared-targets")
    paths, runtime, definition = make_native(tmp)
    profile = Profile(
        runtime, definition(paths[0], "bge_body"), definition(paths[0], "bge_representation"),
        definition(paths[1], "reranker_pair"), configured_runtime(),
        Policy(target=40, soft_max=64, pair_max=1280, deadline_ms=15000),
    )
    root, original, derived = (tmp / name for name in ("input", "original", "derived"))
    root.mkdir()
    derived.mkdir(mode=0o700)
    entries = []
    with closing(OriginalStore(original)) as store:
        for name, body, media, adapter in (
            ("guide.md", _MARKDOWN, "text/markdown", "structured_text"),
            ("manual.pdf", tiny_pdf(2), "application/pdf", "pdf_extraction"),
        ):
            (root / name).write_bytes(body)
            revision = store.admit(root, Source(
                logical_id=name, relative_path=name, display_uri=f"urn:synthetic:{name}",
                corpus="manuals", version="1", access_labels=("staff",),
                processing_approved=True, redistribution_rights="allowed", media_type=media,
                size=len(body), sha256=sha256(body).hexdigest(),
            ))
            entries.append((revision.revision_id, adapter))

    overviews = [
        ingestion_prepare.prepare(str(original), str(derived), revision_id, adapter, profile)
        for revision_id, adapter in entries
    ]
    with closing(OriginalStore(original)) as store, closing(Store(derived)) as artifacts:
        verified = [
            ingestion_store.load(store, artifacts, overview["bundle_id"])
            for overview in overviews
        ]
    return original, derived, tuple(zip(overviews, verified, strict=True))


def _with_target(original, derived, bundle_id, target, grants):
    return verified_bundle_inputs(
        str(original), str(derived), bundle_id, target, grants=grants,
        restrictions=None, end=monotonic() + 10.0,
    )


def _staff_grants(labels=("staff",)):
    return Grants(schema_version=1, corpora=("manuals",), versions=("1",), labels=labels)


def test_prepared_chunk_target_inputs(prepared_bundles):
    original, derived, ((text_summary, text), (pdf_summary, pdf)) = prepared_bundles
    assert (text.adapter, text.status) == ("structured_text", "complete_text")
    assert (pdf.adapter, pdf.status) == ("pdf_extraction", "native_text")
    assert len(text.chunks) >= 2 and pdf.chunks
    assert pdf.pages == ((1, "native_text"), (2, "native_text"))
    with _with_target(original, derived, text_summary["bundle_id"],
                      text.chunks[0].chunk_id, _staff_grants()) as inputs:
        assert inputs.target == text.chunks[0] and inputs.scope == text.scope
    with pytest.raises(BundleInputError, match="media"):
        with _with_target(original, derived, pdf_summary["bundle_id"],
                          pdf.chunks[0].chunk_id, _staff_grants()):
            pytest.fail("native PDF target requires its own pin")


def test_installed_chunk_targets_match_verified_bundle(prepared_bundles, tmp_path):
    original, derived, bundles = prepared_bundles
    executable = shutil.which("raggedized")
    assert executable is not None, "the joined proof requires the installed console script"

    def invoke(command, bundle_id, *page, original_path=original):
        return subprocess.run(
            [executable, "chunk", command, "--original-store", str(original_path),
             "--derived-store", str(derived), "--bundle", bundle_id, *page],
            capture_output=True, timeout=30, check=False,
        )

    def read(command, bundle_id, *page):
        result = invoke(command, bundle_id, *page)
        assert result.returncode == 0, (result.stdout, result.stderr)
        assert result.stderr == b""
        return json.loads(result.stdout)

    for overview, verified in bundles:
        bundle_id = overview["bundle_id"]
        ids = [chunk.chunk_id for chunk in verified.chunks]
        assert 0 < len(ids) <= 128 and len(set(ids)) == len(ids)
        common = dict(
            bundle_id=bundle_id, revision_id=verified.revision.revision_id,
            adapter=verified.adapter, status=verified.status, total=len(ids),
        )
        assert read("inspect", bundle_id) == overview
        all_targets = read("targets", bundle_id)
        assert all_targets == dict(common, offset=0, chunk_ids=ids, next_offset=None)
        offset = 0
        for expected_id in ids:
            page = read("targets", bundle_id, "--limit", "1", "--offset", str(offset))
            assert page == dict(
                common, offset=offset, chunk_ids=[expected_id],
                next_offset=offset + 1 if offset + 1 < len(ids) else None,
            )
            offset = page["next_offset"]
        assert offset is None
        assert read("inspect", bundle_id) == overview

    summary, text = bundles[0]
    bundle_id = summary["bundle_id"]
    selected, = read("targets", bundle_id, "--limit", "1")["chunk_ids"]
    with _with_target(original, derived, bundle_id, selected, _staff_grants()) as inputs:
        assert inputs.target == text.chunks[0] and inputs.scope == text.scope
    with pytest.raises(BundleInputError, match="scope"):
        with _with_target(original, derived, bundle_id, selected, _staff_grants(())):
            pytest.fail("discovery cannot grant access to the target")

    invalid = invoke("targets", bundle_id, "--offset", "01")
    assert invalid.returncode == 2 and invalid.stderr == b""
    assert json.loads(invalid.stdout) == {"error": "invalid_input"}

    mismatch = tmp_path / "mismatched-original"
    shutil.copytree(original, mismatch)
    blob = mismatch / "blobs" / text.revision.blob
    blob.chmod(0o600)
    blob.write_bytes(b"x" * text.revision.source.size)
    failed = invoke("targets", bundle_id, original_path=mismatch)
    assert failed.returncode == 1 and failed.stderr == b""
    assert json.loads(failed.stdout) == {"error": "ingestion_failed"}
