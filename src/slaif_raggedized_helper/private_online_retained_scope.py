"""Private bounded narrowing over a held, validated retained enriched catalog.

The small private narrowing step intersects the caller's bounded typed
narrowing selection with the admitted current restriction and the existing
reader allowance over the retained enriched catalog the caller already
verified and holds.  The canonical row's verified original Source metadata
supplies the optional exact product comparison, and the admitted Scope
supplies the corpus, version and access facts.  The result is a detached,
immutable narrowing description for the later retained query owner: it
carries only the exact row identity facts needed to apply the constraint
before the actual candidate limits, tied to the same retained catalog, and
it conveys no new authority.  This slice performs no store read, pin work,
public route status, model call or index rebuild, and it changes no legacy
dense or lexical entry behavior.  A row outside the admitted current
restriction or the existing reader allowance, or without the requested
product, is excluded from the narrowing; only boundary and record
integrity violations refuse the entire request.  A refusal is content-free
and carries no unvalidated raw source metadata; a genuine empty
intersection stays fixed and safe.
"""

from dataclasses import dataclass
import json
import math
import re
import time

from . import provenance_records as records
from . import source_admission
from .raw_snapshot_catalog import EnrichedCatalog


class RetainedScopeError(ValueError):
    """Content-free refusal of the private retained scope narrowing."""


@dataclass(frozen=True, slots=True)
class RetainedScopeSelection:
    """The bounded typed narrowing selection: the canonical sorted unique
    row ordinals under consideration and the optional exact product.
    It conveys no authority; the caller's admitted grants and restrictions
    decide the reader allowance."""

    ordinals: tuple[int, ...]
    product: str | None = None


@dataclass(frozen=True, slots=True)
class RetainedScopeRow:
    """The exact row identity facts of one admitted retained row."""

    ordinal: int
    partition_id: str
    chunk_id: str
    revision_id: str
    representation_id: str


@dataclass(frozen=True, slots=True)
class RetainedScopeNarrowing:
    """The detached immutable narrowing description for the later retained
    query owner: the exact retained catalog it is tied to, the requested
    product when present, and the admitted row identity facts in the
    selection order.  It conveys no new authority."""

    catalog_id: str
    snapshot_id: str
    product: str | None
    rows: tuple[RetainedScopeRow, ...]


def _check(value):
    if not value:
        raise ValueError


def narrow_retained_enriched_scope(
    catalog_value, grants, restrictions, selection, *, expected_catalog_id, end
):
    """Narrow one held validated retained enriched catalog, in memory only.

    The caller already verified and holds the catalog and supplies its
    currently admitted grants and existing restrictions, the bounded typed
    narrowing selection, the expected catalog identity and its one exact
    end.  This grants no query authority and performs no store read, pin
    work, public route status, model call or index rebuild."""
    try:
        return _narrow(
            catalog_value, grants, restrictions, selection, expected_catalog_id, end
        )
    except Exception:
        pass
    # The fixed refusal is emitted after leaving the handler, so the
    # caught decoder or validation error survives neither as its cause
    # nor as its context.
    raise RetainedScopeError("retained scope refused") from None


def _narrow(catalog_value, grants, restrictions, selection, expected_catalog_id, end):
    # Boundary shapes: content-free, before any row or record custody.
    _check(type(catalog_value) is EnrichedCatalog)
    _check(type(grants) is records.Grants)
    _check(restrictions is None or type(restrictions) is records.Restrictions)
    _check(type(selection) is RetainedScopeSelection)
    _check(
        type(expected_catalog_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", expected_catalog_id) is not None
    )
    _check(type(end) is float and math.isfinite(end) and time.monotonic() < end)
    # The expected catalog identity binds the narrowing to the same
    # retained catalog before any row custody.
    _check(expected_catalog_id == catalog_value.catalog_id)
    ordinals = selection.ordinals
    _check(type(ordinals) is tuple and len(ordinals) <= 4096)
    _check(all(type(o) is int and 0 <= o < len(catalog_value.rows) for o in ordinals))
    _check(tuple(sorted(set(ordinals))) == ordinals)
    product = selection.product
    _check(product is None or type(product) is str and 1 <= len(product) <= 256)
    rows = []
    for ordinal in ordinals:
        _check(time.monotonic() < end)
        row = catalog_value.rows[ordinal]
        # The admitted Scope and the exact declared row identity are
        # custody-checked first; the declared row revision stays linked
        # to the admitted scope.
        scope = records.admit_record("Scope", row.scope_bytes)
        declaration = json.loads(row.declaration_bytes)
        _check(type(declaration) is dict)
        declared_ordinal = declaration.get("ordinal")
        partition_id = declaration.get("partition_id")
        chunk_id = declaration.get("chunk_id")
        revision_id = declaration.get("revision_id")
        representation_id = declaration.get("representation_id")
        _check(
            type(declared_ordinal) is int
            and declared_ordinal == ordinal
            and scope.revision_id == revision_id
            and representation_id == row.representation_id
        )
        _check(
            all(
                type(value) is str and value
                for value in (partition_id, chunk_id, revision_id, representation_id)
            )
        )
        # The admitted current restriction and the existing reader
        # allowance decide the corpus, version and access intersection:
        # a row outside it is excluded from the narrowing.
        if not records.reader_allows(scope, grants, restrictions):
            continue
        if product is not None:
            # The verified original Source metadata of the canonical row
            # is the only product authority, bound to the row revision
            # and its admitted scope: the full admitted Source identity
            # must be the retained revision identity, a missing product
            # cannot match a requested product, and nothing is inferred
            # from the corpus, title or source path.
            source = source_admission.Source.model_validate(
                json.loads(row.source_bytes)
            )
            _check(source_admission._identity(source) == revision_id)
            if source.product != product:
                continue
        rows.append(
            RetainedScopeRow(ordinal, partition_id, chunk_id, revision_id,
                             representation_id)
        )
    _check(time.monotonic() < end)
    return RetainedScopeNarrowing(
        catalog_value.catalog_id, catalog_value.snapshot_id, product, tuple(rows)
    )
