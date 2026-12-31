"""Private, request-local binding for operator-approved full-page PNGs.

The caller verifies original bytes and revision, current source scope and use
rights, and full-page provenance from a qualified safe renderer before creating
the binding. The trusted operator supplies valid immutable PNG bytes. Header
checks here do not establish PNG validity or prove how the image was rendered.

Use one resolver for one request and discard it at request completion. Its
trusted authorization callback must cooperate with the original monotonic end.
The caller must also recheck current authorization at downstream dispatch,
including retries. The binding identifies evidence. Permission to use that
evidence for generation is separate from permission to redistribute it.
"""

import base64
import hashlib
import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock
from time import monotonic

from .model_clients.gateway import _MAX_IMAGE_MATERIAL_BYTES
from .schema import ImageRef

_HEX = re.compile(r"[0-9a-f]{64}")
_RENDERER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:+-]{0,255}")
_DATA_PREFIX = "data:image/png;base64,"
_MAX_PNG_BYTES = 3 * ((_MAX_IMAGE_MATERIAL_BYTES - len(_DATA_PREFIX)) // 4)
_MAX_DIMENSION = 8192
_MAX_PIXELS = 16_777_216
_FAILURE = "private page image unavailable"


@dataclass(frozen=True, slots=True, repr=False)
class OriginalPageImageBinding:
    """Immutable server record with a content-free representation."""

    source_revision: str
    original_sha256: str
    page_number: int
    width: int
    height: int
    renderer_fingerprint: str
    png_sha256: str

    def __post_init__(self) -> None:
        if (
            type(self.source_revision) is not str
            or len(self.source_revision) != 71
            or not self.source_revision.startswith("sha256:")
            or not _HEX.fullmatch(self.source_revision[7:])
            or type(self.original_sha256) is not str
            or not _HEX.fullmatch(self.original_sha256)
            or type(self.png_sha256) is not str
            or not _HEX.fullmatch(self.png_sha256)
            or type(self.renderer_fingerprint) is not str
            or not _RENDERER.fullmatch(self.renderer_fingerprint)
            or type(self.page_number) is not int
            or not 1 <= self.page_number <= 2**31 - 1
            or type(self.width) is not int
            or type(self.height) is not int
            or not 1 <= self.width <= _MAX_DIMENSION
            or not 1 <= self.height <= _MAX_DIMENSION
            or self.width * self.height > _MAX_PIXELS
        ):
            raise ValueError(_FAILURE)

    @property
    def image_ref(self) -> ImageRef:
        fields = (
            self.source_revision, self.original_sha256, self.page_number,
            self.width, self.height, self.renderer_fingerprint, self.png_sha256,
        )
        preimage = b"slaif:original-page-image:v1\0" + json.dumps(
            fields, separators=(",", ":")
        ).encode("ascii")
        return ImageRef(
            image_id=hashlib.sha256(preimage).hexdigest(),
            source_revision=self.source_revision,
        )


def _matches_page_png(png: bytes, binding: OriginalPageImageBinding) -> bool:
    return (
        png.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR")
        and int.from_bytes(png[16:20], "big") == binding.width
        and int.from_bytes(png[20:24], "big") == binding.height
        and hashlib.sha256(png).hexdigest() == binding.png_sha256
    )


class PrivatePageImageResolver:
    """Resolve the exact bound image under independent current authorization."""

    def __init__(
        self,
        binding: OriginalPageImageBinding,
        png: bytes,
        end: float,
        recheck: Callable[[OriginalPageImageBinding, float], bool],
    ) -> None:
        if (
            type(binding) is not OriginalPageImageBinding
            or type(png) is not bytes
            or not 33 <= len(png) <= _MAX_PNG_BYTES
            or type(end) is not float
            or not math.isfinite(end)
            or not callable(recheck)
        ):
            raise ValueError(_FAILURE)
        self._binding = binding
        self._ref = binding.image_ref
        self._png = png
        self._end = end
        self._recheck = recheck
        self._denied = False
        self._lock = Lock()

    def _require_current(self) -> None:
        # Keep denial latched if the observer fails or is interrupted.
        self._denied = True
        if monotonic() < self._end:
            try:
                allowed = self._recheck(self._binding, self._end)
            except Exception:
                allowed = False
            if allowed is True and monotonic() < self._end:
                self._denied = False
                return
        raise ValueError(_FAILURE)

    def resolve(self, image_ref: ImageRef) -> str:
        if not self._lock.acquire(blocking=False):
            raise ValueError(_FAILURE)
        try:
            if (
                self._denied
                or type(image_ref) is not ImageRef
                or type(image_ref.image_id) is not str
                or type(image_ref.source_revision) is not str
                or image_ref.image_id != self._ref.image_id
                or image_ref.source_revision != self._ref.source_revision
            ):
                raise ValueError(_FAILURE)
            self._require_current()
            png = self._png
            if not _matches_page_png(png, self._binding):
                raise ValueError(_FAILURE)
            material = _DATA_PREFIX + base64.b64encode(png).decode("ascii")
            self._require_current()
            return material
        finally:
            self._lock.release()
