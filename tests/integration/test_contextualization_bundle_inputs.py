"""Owned witnesses for the verified one-target structured-text bundle input.

The fixture is a genuine approved synthetic Markdown original admitted into
a real OriginalStore with its exactly verified native bundle published to a
real derived store; only the native counting Session is deterministic and
test-owned, and only during bundle production.  Every load, registry, scope
and builder observation afterwards runs unpatched production code.
"""

import json
import os
import time
from dataclasses import replace
from hashlib import sha256
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import context_bundle_inputs as cbi
from slaif_raggedized_helper import derived_store, ingestion_store
import slaif_raggedized_helper.raw_snapshot_directory  # noqa: E402,F401  # warm the lazy ctypes dlopen
from slaif_raggedized_helper import native_chunking as nc, native_tokenizers as nt
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_generation import ContextualizationError
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
from test_parent_request_seam_composition import make_builder
from test_retrieval_representation_composition import make_bundle

GRANTS_OK = p.Grants(schema_version=1, corpora=("fixture",), versions=("v1",), labels=("typed",))
RAW = (
    "# First\n\n"
    + "The fixture describes a bounded source record. " * 92
    + "\n\n# Second\n\n"
    + "The fixture contains another distinct paragraph. " * 92
)


class FixtureSession:
    """Deterministic word-count observation used only during bundle production."""

    def __init__(self, definitions, runtime):
        self.by_role = {item.role: item for item in definitions}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def count(self, role, text, pair=None):
        definition = self.by_role[role]
        count = len(text.split()) + (0 if pair is None else len(pair.split())) + 2
        return nt.Count(
            count,
            definition.sha256,
            definition.backend_version,
            definition.role,
            definition.model_revision,
            definition.preprocessing,
            nc._input_digest(text, pair),
            "single" if pair is None else "pair",
        )


def fixture(tmp_path):
    """Genuine approved synthetic original with its exactly verified bundle."""
    source = tmp_path / "source"
    source.mkdir(mode=0o700)
    raw = RAW.encode()
    (source / "a.md").write_bytes(raw)
    entry = dict(
        logical_id="a",
        relative_path="a.md",
        display_uri="urn:owned-a",
        corpus="fixture",
        access_labels=["typed"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        size=len(raw),
        sha256=sha256(raw).hexdigest(),
        version="v1",
    )
    manifest = parse_manifest(json.dumps(dict(schema_version=1, sources=[entry])).encode())
    original_path, derived_path = tmp_path / "originals", tmp_path / "derived"
    original = OriginalStore(original_path)
    derived_path.mkdir(mode=0o700)
    definitions = tuple(
        nt.Definition(
            tmp_path / ("art-" + role),
            sha256(role.encode()).hexdigest(),
            "0.21.4",
            role,
            "synthetic",
            "identity",
        )
        for role in ("bge_body", "bge_representation", "reranker_pair")
    )
    try:
        revision = original.admit(source, manifest.sources[0])
        with patch.object(nc, "Session", FixtureSession):
            metadata, members, extracted, produced = make_bundle(
                original, revision, definitions, nt.Runtime(tmp_path, tmp_path)
            )
        assert len(produced.chunks) >= 2
        with derived_store.Store(derived_path) as derived:
            bundle_id = ingestion_store.publish(original, derived, metadata, members)
    finally:
        original.close()
    return str(original_path), str(derived_path), bundle_id, revision, extracted, produced


def fd_count():
    # The enumeration's own directory fd targets /proc/self/fd and is not custody work.
    count = 0
    for name in os.listdir("/proc/self/fd"):
        try:
            if os.readlink(f"/proc/self/fd/{name}") != "/proc/self/fd":
                count += 1
        except OSError:
            continue
    return count


def namespace(store_root):
    tree = []
    for sub in (
        "",
        "blobs",
        "revisions",
        "derived",
        "derived/v1",
        "derived/v1/objects",
        "derived/v1/manifests",
    ):
        path = store_root + ("/" + sub if sub else "")
        try:
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except FileNotFoundError:
            # Absent layout components are a stable marker in the namespace tuple.
            tree.append(None)
            continue
        try:
            st = os.fstat(fd)
            with os.scandir(path) as entries:
                listed = sorted(
                    (
                        entry.name,
                        entry.stat(follow_symlinks=False).st_ino,
                        entry.stat(follow_symlinks=False).st_mode,
                        entry.stat(follow_symlinks=False).st_mtime_ns,
                        entry.stat(follow_symlinks=False).st_ctime_ns,
                    )
                    for entry in entries
                )
            tree.append(
                (
                    st.st_dev,
                    st.st_ino,
                    st.st_mode,
                    st.st_mtime_ns,
                    st.st_ctime_ns,
                    tuple(listed),
                )
            )
        finally:
            os.close(fd)
    return tuple(tree)


def test_verified_input_yields_admitted_target_without_side_effects(tmp_path, monkeypatch):
    orig, der, bundle_id, revision, extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    baseline = fd_count()
    before = (namespace(orig), namespace(der))
    mkdirs, fsyncs = [], []
    real_mkdir, real_fsync = os.mkdir, os.fsync

    def count_mkdir(*args, **kwargs):
        mkdirs.append(1)
        return real_mkdir(*args, **kwargs)

    def count_fsync(fd):
        fsyncs.append(fd)
        return real_fsync(fd)

    monkeypatch.setattr(os, "mkdir", count_mkdir)
    monkeypatch.setattr(os, "fsync", count_fsync)
    end = time.monotonic() + 25.0
    with cbi.verified_bundle_inputs(
        orig, der, bundle_id, target.chunk_id, grants=GRANTS_OK, restrictions=None, end=end
    ) as inputs:
        assert type(inputs) is cbi.BundleInputs
        assert inputs.revision == revision
        assert inputs.dependency == extracted.dependency
        assert inputs.blocks == extracted.blocks
        assert inputs.target.chunk_id == target.chunk_id
        assert inputs.target.fragments == target.fragments
        assert inputs.registry.bind_chunk(inputs.target) is inputs.scope
        assert p.reader_allows(inputs.scope, GRANTS_OK)
        assert inputs.grants is GRANTS_OK
        assert inputs.restrictions is None
        request = make_builder(
            inputs.registry, grants=inputs.grants, restrictions=inputs.restrictions
        ).build_request(
            revision.revision_id, inputs.dependency.extraction_id, inputs.blocks, inputs.target
        )
        assert request.parent.blocks == inputs.blocks
        assert request.parent.scope == inputs.scope
    assert (namespace(orig), namespace(der)) == before
    assert mkdirs == [] and fsyncs == []
    assert fd_count() == baseline


def test_wrong_and_malformed_targets_refused_before_any_open(tmp_path):
    orig, der, bundle_id, _revision, _extracted, _produced = fixture(tmp_path)
    baseline = fd_count()
    before = (namespace(orig), namespace(der))
    end = time.monotonic() + 25.0
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig, der, bundle_id, "sha256:" + "0" * 64, grants=GRANTS_OK, restrictions=None, end=end
        ):
            pass
    assert exc.value.code == "target"
    assert exc.value.releases == ("clean", "clean")
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig, der, bundle_id, "sha256:" + "0" * 63, grants=GRANTS_OK, restrictions=None, end=end
        ):
            pass
    assert exc.value.code == "identity"
    assert exc.value.releases == ()
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline


def test_changed_current_restriction_refused_and_builder_agrees(tmp_path):
    orig, der, bundle_id, revision, _extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    end = time.monotonic() + 25.0
    changed = p.Restrictions(schema_version=1, corpora=("other",))
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig, der, bundle_id, target.chunk_id, grants=GRANTS_OK, restrictions=changed, end=end
        ):
            pass
    assert exc.value.code == "scope"
    assert exc.value.releases == ("clean", "clean")
    with cbi.verified_bundle_inputs(
        orig,
        der,
        bundle_id,
        target.chunk_id,
        grants=GRANTS_OK,
        restrictions=None,
        end=time.monotonic() + 25.0,
    ) as inputs:
        registry, blocks = inputs.registry, inputs.blocks
        with pytest.raises(ContextualizationError, match="scope refused"):
            make_builder(registry, grants=GRANTS_OK, restrictions=changed).build_request(
                revision.revision_id, inputs.dependency.extraction_id, blocks, inputs.target
            )
        allowing = p.Restrictions(schema_version=1, corpora=("fixture",))
        request = make_builder(registry, grants=GRANTS_OK, restrictions=allowing).build_request(
            revision.revision_id, inputs.dependency.extraction_id, blocks, inputs.target
        )
        assert request.parent.blocks == blocks


def test_expired_admission_and_mid_phase_limit(tmp_path, monkeypatch):
    orig, der, bundle_id, _revision, _extracted, _produced = fixture(tmp_path)
    baseline = fd_count()
    end = time.monotonic() - 0.001
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig, der, bundle_id, "sha256:" + "0" * 64, grants=GRANTS_OK, restrictions=None, end=end
        ):
            pass
    assert exc.value.code == "expired"
    assert exc.value.releases == ()
    assert fd_count() == baseline
    real = time.monotonic
    calls = []

    def fake_clock():
        calls.append(real())
        return real() + 300.0 if len(calls) >= 3 else real()

    monkeypatch.setattr(cbi, "_now", fake_clock)
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            "sha256:" + "0" * 64,
            grants=GRANTS_OK,
            restrictions=None,
            end=real() + 25.0,
        ):
            pass
    assert exc.value.code == "expired"
    assert exc.value.releases == ("clean",)
    assert fd_count() == baseline


def test_acquisition_identity_table_and_cannot_publish(tmp_path):
    orig, der, bundle_id, _revision, _extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    baseline = fd_count()
    before = (namespace(orig), namespace(der))
    end = time.monotonic() + 25.0
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            str(tmp_path / "absent-original"),
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=end,
        ):
            pass
    assert exc.value.code == "store"
    assert exc.value.releases == ()
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            str(tmp_path / "absent-derived"),
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=end,
        ):
            pass
    assert exc.value.code == "store"
    assert exc.value.releases == ("clean",)
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline

    def refuse(**overrides):
        kwargs = dict(
            original_root=orig,
            derived_root=der,
            bundle_id=bundle_id,
            target_chunk_id=target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=time.monotonic() + 25.0,
        )
        kwargs.update(overrides)
        with pytest.raises(cbi.BundleInputError) as caught:
            with cbi.verified_bundle_inputs(**kwargs):
                pass
        return caught.value

    ident = refuse(original_root="relative/path")
    assert ident.code == "identity" and ident.releases == ()
    assert refuse(original_root=b"/absolute").code == "identity"
    assert refuse(bundle_id="0" * 63).code == "identity"
    assert refuse(target_chunk_id="0" * 64).code == "identity"
    assert (
        refuse(grants=dict(corpora=("fixture",), versions=("v1",), labels=("typed",))).code
        == "identity"
    )
    assert refuse(restrictions="fixture").code == "identity"
    assert refuse(end=60).code == "identity"
    assert refuse(end=float("nan")).code == "identity"
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline
    holder = derived_store.Store._open_existing(der, end=time.monotonic() + 15.0)
    try:
        with pytest.raises(derived_store.StoreError):
            holder.publish(b"{}", ())
    finally:
        holder.close()
    assert fd_count() == baseline


def test_malformed_nominal_dto_refused_without_opening_stores(tmp_path):
    orig, der, bundle_id, _revision, _extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    baseline = fd_count()
    before = (namespace(orig), namespace(der))
    bad_grants = p.Grants(
        schema_version=1, corpora=("fixture",), versions=("v1",), labels=("typed",)
    ).model_copy(update={"labels": ("typed", 5)})
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=bad_grants,
            restrictions=None,
            end=time.monotonic() + 25.0,
        ):
            pass
    assert exc.value.code == "identity"
    assert exc.value.releases == ()
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline
    bad_restrictions = p.Restrictions(schema_version=1, corpora=("fixture",)).model_copy(
        update={"versions": ("v1", 2)}
    )
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=bad_restrictions,
            end=time.monotonic() + 25.0,
        ):
            pass
    assert exc.value.code == "identity"
    assert exc.value.releases == ()
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline


def test_unsupported_media_refused_with_clean_release(tmp_path, monkeypatch):
    orig, der, bundle_id, _revision, _extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    real_load = ingestion_store.load

    def fake_load(originals, derived, container_id):
        value = real_load(originals, derived, container_id)
        return replace(value, adapter="pdf_extraction", status="pdf_pages", pages=(value.revision,))

    monkeypatch.setattr(cbi.ingestion_store, "load", fake_load)
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=time.monotonic() + 25.0,
        ):
            pass
    assert exc.value.code == "media"
    assert exc.value.releases == ("clean", "clean")


class _Control(BaseException):
    pass


def test_peer_release_failure_and_interruption_identity(tmp_path, monkeypatch):
    orig, der, bundle_id, _revision, _extracted, produced = fixture(tmp_path)
    target = produced.chunks[1]
    baseline = fd_count()
    before = (namespace(orig), namespace(der))
    real_close = derived_store.Store._close_existing
    state = {"armed": True}

    def fail_first(self):
        if state["armed"]:
            state["armed"] = False
            real_close(self)
            raise derived_store.StoreError("store close refused")
        return real_close(self)

    monkeypatch.setattr(derived_store.Store, "_close_existing", fail_first)
    with pytest.raises(cbi.BundleInputError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=time.monotonic() + 25.0,
        ):
            pass
    assert exc.value.code == "release"
    assert exc.value.releases == ("refused", "clean")
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline
    marker = _Control()
    with pytest.raises(_Control) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=time.monotonic() + 25.0,
        ):
            raise marker
    assert exc.value is marker
    assert fd_count() == baseline
    boom = ValueError("caller ordinary")
    with pytest.raises(ValueError) as exc:
        with cbi.verified_bundle_inputs(
            orig,
            der,
            bundle_id,
            target.chunk_id,
            grants=GRANTS_OK,
            restrictions=None,
            end=time.monotonic() + 25.0,
        ):
            raise boom
    assert exc.value is boom
    assert (namespace(orig), namespace(der)) == before
    assert fd_count() == baseline
