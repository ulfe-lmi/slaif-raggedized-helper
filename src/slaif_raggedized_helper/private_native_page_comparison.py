"""Private offline comparison of native PDF records with their verified original."""

import json

from . import ingestion_store, pdf_extraction


class NativePageComparisonError(ValueError):
    """Content-free refusal of native page comparison."""


def verify_native_pages(originals, derived, bundle_id, runtime, *, policy):
    """Return the validated bundle after exact agreement with a fresh native extraction.

    The trusted offline caller holds both stores immutable, pins the reviewed PDF
    runtime, and retains the exact approved bundle identity. The caller still needs
    current rights and snapshot approval. Native layout agreement preserves the
    producer's reading-order uncertainty. Visual coverage is outside this check.
    """
    try:
        if (
            type(runtime) is not pdf_extraction.PdfRuntime
            or type(policy) is not pdf_extraction.PdfPolicy
        ):
            raise ValueError
        bundle = ingestion_store.load(originals, derived, bundle_id)
        if (
            bundle.adapter != "pdf_extraction"
            or bundle.revision.source.media_type != "application/pdf"
            or bundle.coverage_kind != "pdf_pages"
            or bundle.status != "native_text"
            or not bundle.pages
            or not bundle.blocks
            or any(status != "native_text" for _, status in bundle.pages)
            or bundle.dependency.definition != policy.definition
        ):
            raise ValueError

        expected = pdf_extraction.PdfResult(
            revision=bundle.revision,
            scope=bundle.scope,
            dependency=bundle.dependency,
            blocks=bundle.blocks,
            pages=bundle.pages,
            status=bundle.status,
            uncertainty=json.loads(bundle.metadata_json)["extraction"]["uncertainty"],
        )
        fresh = pdf_extraction.extract(
            originals, bundle.revision.revision_id, runtime, policy=policy
        )
        if fresh != expected:
            raise ValueError
        return bundle
    except Exception:
        raise NativePageComparisonError("native page comparison refused") from None
