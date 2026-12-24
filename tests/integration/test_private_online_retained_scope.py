"""Bounded private retained scope narrowing witnesses
(PAR-014-RETAINED-PRODUCT-SCOPE-A).

The small private narrowing step over the already held and validated
retained enriched catalog is witnessed on a bounded synthetic retained
catalog whose canonical row bytes are built with the same record models,
admission parsers and canonical encoders the existing locked synthetic
setup uses (the admitted Source revision metadata parsed through the
same manifest parser, the Scope, Grants and Restrictions records from
the provenance registry, the row declaration from the row map model, and
the retained catalog's own canonical JSON encoders for the declaration,
source and scope bytes):

- two different products sharing the same authorized corpus/version
  partition narrow to their own exact rows under the same admitted
  grants and restrictions, and repeated same-product rows are each
  admitted once in the selection order;
- the exact retained identity is preserved: the result stays tied to
  the same retained catalog and snapshot identity and carries the exact
  row, partition, chunk, revision and representation identity facts of
  the admitted rows, with no new authority conveyed;
- the already narrow version restrictions intersect before the product
  comparison, and a mismatched corpus restriction admits nothing;
- missing product metadata cannot match a requested product, and
  nothing is inferred from the corpus, title or source path;
- a stable empty selection and a genuine empty intersection return the
  fixed empty narrowing without error;
- a mismatched declared row or catalog identity, a malformed selection
  and a malformed boundary shape refuse content-free;
- a spent operation end refuses before any row custody, the same
  absolute end rechecks at each bounded row phase and immediately
  before the result is released, and a synthetic clock crossing during
  row processing refuses without a partial success;
- the verified original Source metadata used for the product is bound
  to the row revision and its admitted scope: an otherwise valid
  approved source carrying the requested product but a different
  revision identity refuses, while the coherent retained revision
  identity of the fixture admits;
- no unvalidated raw source metadata appears in a refusal, and the
  caught decoder or validation error survives neither as the cause nor
  as the context of the content-free refusal.

All synthetic and offline: the bounded synthetic catalog and the
caller-supplied authority records are the only inputs; no store read,
pin work, public route status, model call or index rebuild runs, no
legacy dense or lexical entry behavior is touched, and no representative
measurement, deployed service, GPU, precision or installed-service
qualification is established.  Bounded pytest in owned scratch: wall
120s, CPU 60s, address space 1 GiB, one thread.  Baseline NOT_RUN.
DHA NONE.
"""

from dataclasses import asdict, fields, replace
import hashlib
import json
import time

import pytest

from slaif_raggedized_helper import private_online_retained_scope as scope
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper import raw_snapshot_catalog as catalog
from slaif_raggedized_helper import raw_snapshot_rows as rows_mod
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper.schema import fingerprint

SNAPSHOT_ID = "sha256:" + "ab" * 32
CATALOG_ID = "sha256:" + "cd" * 32
OTHER_CATALOG_ID = "sha256:" + "ef" * 32


def _hex64(seed):
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


def _source(name, product, version, title):
    """One admitted original Source revision through the locked setup's
    own manifest parser."""
    raw = ("body of " + name).encode("utf-8")
    manifest = json.dumps(
        dict(
            schema_version=1,
            sources=[
                dict(
                    logical_id=name,
                    relative_path=name + ".md",
                    display_uri="urn:owned-" + name,
                    corpus="ctx",
                    access_labels=["internal"],
                    processing_approved=True,
                    redistribution_rights="allowed",
                    media_type="text/markdown",
                    version=version,
                    title=title,
                    product=product,
                    size=len(raw),
                    sha256=hashlib.sha256(raw).hexdigest(),
                )
            ],
        )
    ).encode("utf-8")
    return sa.parse_manifest(manifest).sources[0]


def _revision_id(source):
    """The canonical revision identity of the admitted source."""
    return fingerprint(
        {"version": 1, "kind": "source-revision", "source": source.model_dump()}
    )


def _scope(source):
    return p.Scope(
        schema_version=1,
        document_id=source.logical_id,
        revision_id=_revision_id(source),
        corpus=source.corpus,
        version=source.version,
        labels=tuple(source.access_labels),
        processing_approved=True,
        redistribution_rights=source.redistribution_rights,
    )


def _chunk_id(name):
    return fingerprint({"version": 1, "kind": "synthetic-chunk", "name": name})


def _declaration(ordinal, name, source):
    return rows_mod.Row(
        ordinal=ordinal,
        partition_id="sha256:" + _hex64("partition-%d" % ordinal),
        partition_row=ordinal,
        chunk_id=_chunk_id(name),
        revision_id=_revision_id(source),
        extraction_id=_revision_id(source),
        representation_id="rep:" + name,
        rendered_sha256=_hex64("rendered:" + name),
        source_scope_sha256=_hex64("source-scope:" + name),
        input_sha256=_hex64("input:" + name),
        token_count=1,
        bundle_container_id=_hex64("bundle:" + name),
        bundle_metadata_sha256=_hex64("bundle-meta:" + name),
        batch_container_id=_hex64("batch:" + name),
        batch_metadata_sha256=_hex64("batch-meta:" + name),
        batch_row=ordinal,
        execution_fingerprint=_hex64("execution:" + name),
    )


def _row(ordinal, name, source):
    declaration = _declaration(ordinal, name, source)
    return catalog.CatalogRow(
        declaration_bytes=catalog._json(asdict(declaration)),
        chunk_bytes=catalog._json(
            {"chunk_id": _chunk_id(name), "revision_id": _revision_id(source)}
        ),
        source_bytes=catalog._json(source.model_dump(mode="json")),
        scope_bytes=catalog._json(_scope(source).model_dump(mode="json")),
        rendered_bytes=("rendered " + name).encode("utf-8"),
        representation_id="rep:" + name,
        vector_bytes=b"\x00" * 4096,
        terms=(),
    )


def _build_world():
    # Five rows: two different products sharing the same authorized
    # corpus/version partition, a repeated same-product row, a row with
    # missing product metadata whose title carries the requested product
    # text, and a row on an already narrow second version.
    pairs = [
        ("doc-alpha-0", _source("doc-alpha-0", "alpha", "1", "Alpha Manual")),
        ("doc-beta", _source("doc-beta", "beta", "1", "Beta Guide")),
        ("doc-alpha-1", _source("doc-alpha-1", "alpha", "1", "Alpha Addendum")),
        ("doc-none", _source("doc-none", None, "1", "alpha")),
        ("doc-v2", _source("doc-v2", "alpha", "2", "Alpha Second Edition")),
    ]
    catalog_value = catalog.EnrichedCatalog(
        snapshot_id=SNAPSHOT_ID,
        core_bytes=b"core",
        row_map_bytes=b"row-map",
        membership_bytes=b"membership",
        revisions=(),
        dependencies=(),
        blocks=(),
        rows=tuple(_row(i, name, source) for i, (name, source) in enumerate(pairs)),
        catalog_id=CATALOG_ID,
    )
    grants = p.Grants(
        schema_version=1, corpora=("ctx",), versions=("1", "2"), labels=("internal",)
    )
    return dict(
        catalog=catalog_value,
        grants=grants,
        names=[name for name, _ in pairs],
        revision_ids={name: _revision_id(source) for name, source in pairs},
        chunk_ids={name: _chunk_id(name) for name, _ in pairs},
    )


@pytest.fixture
def world():
    return _build_world()


def _call(catalog_value, grants, restrictions, selection, expected, end=None):
    return scope.narrow_retained_enriched_scope(
        catalog_value,
        grants,
        restrictions,
        selection,
        expected_catalog_id=expected,
        end=end if end is not None else time.monotonic() + 5.0,
    )


def test_product_narrowing_keeps_only_the_verified_product_rows(world):
    full = (0, 1, 2, 3, 4)
    result = _call(
        world["catalog"],
        world["grants"],
        None,
        scope.RetainedScopeSelection(full, product="alpha"),
        CATALOG_ID,
    )
    # The exact retained identity, and the repeated same-product rows
    # admitted once each in the selection order.
    assert (result.catalog_id, result.snapshot_id, result.product) == (
        CATALOG_ID,
        SNAPSHOT_ID,
        "alpha",
    )
    assert [r.ordinal for r in result.rows] == [0, 2, 4]
    for row in result.rows:
        name = world["names"][row.ordinal]
        declaration = json.loads(world["catalog"].rows[row.ordinal].declaration_bytes)
        assert (
            row.ordinal,
            row.partition_id,
            row.chunk_id,
            row.revision_id,
            row.representation_id,
        ) == (
            declaration["ordinal"],
            declaration["partition_id"],
            declaration["chunk_id"],
            declaration["revision_id"],
            declaration["representation_id"],
        )
        # The identity facts are the canonical verified ones.
        assert row.chunk_id == world["chunk_ids"][name]
        assert row.revision_id == world["revision_ids"][name]
    # The detached description conveys no new authority: only the
    # catalog tie and the exact row identity facts.
    assert [f.name for f in fields(result)] == [
        "catalog_id",
        "snapshot_id",
        "product",
        "rows",
    ]
    assert [f.name for f in fields(result.rows[0])] == [
        "ordinal",
        "partition_id",
        "chunk_id",
        "revision_id",
        "representation_id",
    ]


def test_second_product_shares_the_same_authorized_partition(world):
    full = (0, 1, 2, 3, 4)
    for product, expected in (
        ("alpha", (0, 2, 4)),
        ("beta", (1,)),
        (None, (0, 1, 2, 3, 4)),
    ):
        result = _call(
            world["catalog"],
            world["grants"],
            None,
            scope.RetainedScopeSelection(full, product=product),
            CATALOG_ID,
        )
        assert [r.ordinal for r in result.rows] == list(expected)
        assert result.product == product


def test_already_narrow_version_restrictions_intersect(world):
    full = (0, 1, 2, 3, 4)
    narrow = p.Restrictions(schema_version=1, versions=("1",))
    for product, expected in ((None, (0, 1, 2, 3)), ("alpha", (0, 2)), ("beta", (1,))):
        result = _call(
            world["catalog"],
            world["grants"],
            narrow,
            scope.RetainedScopeSelection(full, product=product),
            CATALOG_ID,
        )
        assert [r.ordinal for r in result.rows] == list(expected)
    other = p.Restrictions(schema_version=1, corpora=("other",))
    result = _call(
        world["catalog"],
        world["grants"],
        other,
        scope.RetainedScopeSelection(full),
        CATALOG_ID,
    )
    assert result.rows == ()


def test_missing_product_metadata_matches_no_requested_product(world):
    # Row 3 has no product metadata and only its title, corpus and
    # source path could suggest the requested product text: nothing is
    # inferred, and the row is admitted without the product constraint.
    missed = _call(
        world["catalog"],
        world["grants"],
        None,
        scope.RetainedScopeSelection((3,), product="alpha"),
        CATALOG_ID,
    )
    assert missed.rows == ()
    assert missed.product == "alpha"
    plain = _call(
        world["catalog"],
        world["grants"],
        None,
        scope.RetainedScopeSelection((3,)),
        CATALOG_ID,
    )
    assert [r.ordinal for r in plain.rows] == [3]


def test_stable_empty_selection_and_empty_intersection(world):
    first = _call(
        world["catalog"],
        world["grants"],
        None,
        scope.RetainedScopeSelection(()),
        CATALOG_ID,
    )
    second = _call(
        world["catalog"],
        world["grants"],
        None,
        scope.RetainedScopeSelection((), product="beta"),
        CATALOG_ID,
    )
    assert first.rows == () and second.rows == ()
    assert first.product is None and second.product == "beta"
    assert first.catalog_id == second.catalog_id == CATALOG_ID
    assert first.snapshot_id == second.snapshot_id == SNAPSHOT_ID


def test_mismatched_declared_row_or_catalog_refuses(world):
    full = (0, 1, 2, 3, 4)
    with pytest.raises(scope.RetainedScopeError):
        _call(
            world["catalog"],
            world["grants"],
            None,
            scope.RetainedScopeSelection(full),
            OTHER_CATALOG_ID,
        )
    # A tampered declared ordinal no longer matches the held row.
    tampered = dict(world)
    bad_row = world["catalog"].rows[0]
    data = json.loads(bad_row.declaration_bytes)
    data["ordinal"] = 1
    bad_row = replace(bad_row, declaration_bytes=catalog._json(data))
    tampered["catalog"] = replace(
        world["catalog"], rows=(bad_row,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError):
        _call(
            tampered["catalog"],
            world["grants"],
            None,
            scope.RetainedScopeSelection((0,)),
            CATALOG_ID,
        )
    # A declared revision no longer linked to the admitted scope.
    data = json.loads(bad_row.declaration_bytes)
    data["revision_id"] = "sha256:" + "00" * 32
    bad_row = replace(bad_row, declaration_bytes=catalog._json(data))
    tampered["catalog"] = replace(
        world["catalog"], rows=(bad_row,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError):
        _call(
            tampered["catalog"],
            world["grants"],
            None,
            scope.RetainedScopeSelection((0,)),
            CATALOG_ID,
        )


def test_malformed_selection_refuses(world):
    cases = [
        scope.RetainedScopeSelection([0]),
        scope.RetainedScopeSelection((2, 0)),
        scope.RetainedScopeSelection((0, 0)),
        scope.RetainedScopeSelection((True,)),
        scope.RetainedScopeSelection(("0",)),
        scope.RetainedScopeSelection((5,)),
        scope.RetainedScopeSelection((-1,)),
        scope.RetainedScopeSelection(tuple(range(4097))),
        scope.RetainedScopeSelection((0,), product=""),
        scope.RetainedScopeSelection((0,), product="x" * 257),
        scope.RetainedScopeSelection((0,), product=()),
    ]
    for selection in cases:
        with pytest.raises(scope.RetainedScopeError):
            _call(world["catalog"], world["grants"], None, selection, CATALOG_ID)


def test_malformed_boundary_shapes_refuse(world):
    selection = scope.RetainedScopeSelection((0,))
    end = time.monotonic() + 5.0
    cases = [
        (None, world["grants"], None, selection, CATALOG_ID, end),
        (world["catalog"], None, None, selection, CATALOG_ID, end),
        (world["catalog"], {"corpora": ()}, None, selection, CATALOG_ID, end),
        (world["catalog"], world["grants"], "none", selection, CATALOG_ID, end),
        (world["catalog"], world["grants"], None, None, CATALOG_ID, end),
        (world["catalog"], world["grants"], None, ("0",), CATALOG_ID, end),
        (world["catalog"], world["grants"], None, selection, "catalog", end),
        (world["catalog"], world["grants"], None, selection, CATALOG_ID[7:], end),
        (world["catalog"], world["grants"], None, selection, CATALOG_ID.upper(), end),
        (world["catalog"], world["grants"], None, selection, CATALOG_ID, 5),
        (world["catalog"], world["grants"], None, selection, CATALOG_ID, "5.0"),
    ]
    for args in cases:
        with pytest.raises(scope.RetainedScopeError):
            _call(*args)
    # The absent end is not the one exact end of the caller's operation.
    with pytest.raises(scope.RetainedScopeError):
        scope.narrow_retained_enriched_scope(
            world["catalog"],
            world["grants"],
            None,
            selection,
            expected_catalog_id=CATALOG_ID,
            end=None,
        )


def test_spent_operation_end_refuses_before_any_row_custody(world):
    selection = scope.RetainedScopeSelection((0,))
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(
            world["catalog"],
            world["grants"],
            None,
            selection,
            CATALOG_ID,
            end=time.monotonic() - 0.01,
        )
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None
    for bad_end in (float("inf"), float("nan")):
        with pytest.raises(scope.RetainedScopeError):
            _call(world["catalog"], world["grants"], None, selection, CATALOG_ID,
                  end=bad_end)


def test_unvalidated_row_records_refuse_without_leaking(world):
    selection = scope.RetainedScopeSelection((0,))
    name = world["names"][0]
    # The source record is custody-checked for the requested product: a
    # non-canonical source record refuses with the fixed content-free
    # message, no raw source metadata and no cause.
    product_selection = scope.RetainedScopeSelection((0,), product="alpha")
    bad_source = replace(world["catalog"].rows[0], source_bytes=b"{'not': 'canonical'")
    bad_catalog = replace(
        world["catalog"], rows=(bad_source,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(bad_catalog, world["grants"], None, product_selection, CATALOG_ID)
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None
    assert name not in str(exc.value)
    # A source record whose product is not the admitted shape.
    source = json.loads(world["catalog"].rows[0].source_bytes)
    source["product"] = 123
    bad_source = replace(
        world["catalog"].rows[0], source_bytes=catalog._json(source)
    )
    bad_catalog = replace(
        world["catalog"], rows=(bad_source,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(bad_catalog, world["grants"], None, product_selection, CATALOG_ID)
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None
    # A non-canonical scope record refuses as well.
    bad_scope = replace(world["catalog"].rows[0], scope_bytes=b"not-json")
    bad_catalog = replace(
        world["catalog"], rows=(bad_scope,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(bad_catalog, world["grants"], None, selection, CATALOG_ID)
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None
    # An otherwise valid approved source carrying the requested product
    # but a different revision identity cannot supply the label: the
    # source metadata is bound to the row revision and its admitted
    # scope.
    other = _source("doc-alpha-9", "alpha", "1", "Alpha Manual")
    assert _revision_id(other) != world["revision_ids"][name]
    other_row = replace(
        world["catalog"].rows[0],
        source_bytes=catalog._json(other.model_dump(mode="json")),
    )
    other_catalog = replace(
        world["catalog"], rows=(other_row,) + world["catalog"].rows[1:]
    )
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(other_catalog, world["grants"], None, product_selection, CATALOG_ID)
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None


def test_clock_crossing_during_row_processing_refuses(monkeypatch, world):
    # The same absolute end rechecks at each bounded row phase: a
    # synthetic clock crossing during row processing yields the fixed
    # refusal without a partial success.
    base = time.monotonic()
    scripted = iter([base, base + 0.001, base + 0.002, base + 99.0])

    def fake():
        try:
            return next(scripted)
        except StopIteration:
            return base + 99.0

    monkeypatch.setattr(time, "monotonic", fake)
    selection = scope.RetainedScopeSelection((0, 1, 2))
    with pytest.raises(scope.RetainedScopeError) as exc:
        _call(
            world["catalog"],
            world["grants"],
            None,
            selection,
            CATALOG_ID,
            end=base + 5.0,
        )
    assert str(exc.value) == "retained scope refused"
    assert exc.value.__cause__ is None and exc.value.__context__ is None
