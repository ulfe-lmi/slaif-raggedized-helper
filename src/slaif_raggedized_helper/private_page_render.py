"""Optional offline rendering of one page from a verified stored original."""

from hashlib import sha256
import math
import re
from time import monotonic

from . import private_page_render_png, private_page_render_process
from .private_online_page_image import OriginalPageImageBinding
from .private_policy_capture import _root_path_ok
from .provenance_records import catalog
from .schema import fingerprint
from .source_admission import OriginalStore

_HEX = re.compile(r"[0-9a-f]{64}")
_MAX_PDF_BYTES = 2_000_000
_FAILURE = "private stored citation render unavailable"


def _check_end(end: float) -> None:
    if not monotonic() < end:
        raise ValueError


def render_stored_citation_page(
    root: str,
    revision_id: str,
    page: int,
    *,
    tool_sha256: str,
    runtime_sha256: str,
    end: float,
) -> tuple[OriginalPageImageBinding, bytes]:
    """Prepare a PNG and binding for an exact approved PDF revision and page.

    The operator independently verifies the approved runtime, including
    system libraries and fonts, and supplies its pin and the renderer pin.
    The fixed process verifies the renderer pin and renders at 72 DPI. The
    runtime pin records the operator's approval. The caller retains the
    original absolute deadline and remains responsible for authorization.
    """
    try:
        if (
            not _root_path_ok(root)
            or type(revision_id) is not str
            or len(revision_id) != 71
            or not revision_id.startswith("sha256:")
            or not _HEX.fullmatch(revision_id[7:])
            or type(page) is not int
            or not 1 <= page <= 32
            or type(tool_sha256) is not str
            or not _HEX.fullmatch(tool_sha256)
            or type(runtime_sha256) is not str
            or not _HEX.fullmatch(runtime_sha256)
            or type(end) is not float
            or not math.isfinite(end)
            or not 0.0 < end - monotonic() <= 30.0
        ):
            raise ValueError

        store = OriginalStore._open_existing(root, end=end)
        with private_page_render_process._owned_cleanup(store.close):
            revision, pdf = store.read_verified(revision_id, max_bytes=_MAX_PDF_BYTES)
            _check_end(end)
            (scope,) = catalog((revision,))
            if (
                scope.revision_id != revision_id
                or revision.source.media_type != "application/pdf"
                or scope.redistribution_rights != "allowed"
            ):
                raise ValueError

        _check_end(end)
        png = private_page_render_process.render_page_bytes(
            pdf, page, tool_sha256=tool_sha256, end=end,
        )
        _check_end(end)
        width, height = private_page_render_png.validate_rendered_png(png, end=end)
        binding = OriginalPageImageBinding(
            source_revision=revision_id,
            original_sha256=revision.blob,
            page_number=page,
            width=width,
            height=height,
            renderer_fingerprint=fingerprint({
                "kind": "stored-citation-page-render",
                "version": 1,
                "tool": "poppler-pdftoppm",
                "tool_sha256": tool_sha256,
                "runtime_sha256": runtime_sha256,
                "dpi": 72,
                "page_mode": "single-full-page",
                "output": "png-rgb8-noninterlaced",
            }),
            png_sha256=sha256(png).hexdigest(),
        )
        _check_end(end)
        return binding, png
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
