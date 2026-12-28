"""Bounded private encoder declaration and manifest loading.

This module is under construction and does not expose a product interface.

``load`` takes one exact
:class:`private_evaluate_declaration.NamedDeclaration` - the sole
encoder path authority - and the caller's one original exact finite
float monotonic end, and returns one closed immutable
:class:`EncoderInput` binding the exact admitted
:class:`private_evaluate_encoder_declaration.EncoderDeclaration` and
the held raw embedding manifest bytes.  ``load_approved`` takes the
already-approved encoder declaration reference (one exact str path)
and the caller's one original exact finite float monotonic end, and
runs the identical shared bounded body over that reference for the
private serving caller; it carries no named declaration authority of
its own.  One operation, one encoder declaration and one manifest.
The genuine bounded reader
(``private_evaluate_input_file.read``) acquires the encoder declaration
and the manifest bytes in that order under the identical original end;
the genuine pure encoder declaration parser runs exactly once over the
actual admitted declaration bytes; and the admitted manifest path comes
only from the actual admitted encoder declaration.  It performs no
runtime access, no staging, no child work, no semantic manifest
admission, no plan or pin selection and no external result work; the
later genuine manifest semantic admission and the named command keep
their existing owners.

Safety structure:

1. the declaration must be the exact
   ``private_evaluate_declaration.NamedDeclaration`` type and the one
   original exact finite float end keeps positive remaining time at
   most 30 seconds, both before any file work; the first actual clock
   observation runs inside the fixed named refusal boundary, and the
   genuine bounded reader then admits the exact kind, path and end
   before its own filesystem work;
2. the genuine bounded encoder declaration read (the exact kind
   ``encoder_declaration`` over the sole named encoder path) returns
   under the identical original end, the same end is observed after
   the actual bounded and release-complete read and before the actual
   declaration parser work (a late end there leaves zero declaration
   parses), the genuine pure encoder declaration parser runs exactly
   once, the same end is observed again after the actual parse and
   before the manifest reader invocation (a late end there leaves zero
   manifest reads), and the genuine bounded manifest read uses the
   sole exact kind ``embedding_manifest`` over the admitted manifest
   path under the same original end;
3. the genuine bounded manifest read returns the exact raw bytes only
   after its actual known release and final same-end observation, the
   identical original end is observed after the actual known release
   and before any result (a late end there leaves no result), and the
   closed immutable private record holds the exact admitted encoder
   declaration with its parsed nominal owner types and the exact raw
   manifest bytes intact;
4. every ordinary refusal normalizes to the one fixed content-free
   :class:`EncoderInputLoadingError` with explicit cause and context
   suppression, and the replaced ordinary exception is not retained in
   the outer failure frame; ``BaseException`` subclasses keep their
   actual first interruption identity unchanged, and every failure
   path releases this layer's own retained raw values and partially
   assembled result from all retained loader and helper frames; the
   file reader owns current descriptor release and uncertain state.

Every ordinary refusal, including an invalid or late end, normalizes
to :class:`EncoderInputLoadingError` with the exact fixed message
``private named evaluation encoder input loading refused`` and explicit
context suppression: no raw payload, key, path, digest or traceback
context escapes and no partial result is returned.  ``BaseException``
subclasses (``KeyboardInterrupt``, ``SystemExit`` and the test
sentinels) propagate unchanged and keep identity.
"""

import math
import time
from dataclasses import dataclass

from . import private_evaluate_declaration as declaration
from . import private_evaluate_encoder_declaration as encoder_declaration
from . import private_evaluate_input_file as input_file

__all__ = ("EncoderInput", "EncoderInputLoadingError", "load", "load_approved")

_MESSAGE = "private named evaluation encoder input loading refused"
_MAX_REMAINING = 30.0


class EncoderInputLoadingError(ValueError):
    """Content-free refusal of the entire encoder input loading."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class EncoderInput:
    """One closed immutable named evaluation encoder input loading.

    ``repr=False`` keeps every path, digest and value out of the record
    repr, and slots close the record's own field inventory.
    ``declaration`` is the exact admitted
    :class:`private_evaluate_encoder_declaration.EncoderDeclaration`
    with its parsed nominal owner types, and ``manifest`` the exact
    raw manifest bytes held for the later genuine manifest semantic
    admission in its existing owner.
    """

    declaration: "encoder_declaration.EncoderDeclaration"
    manifest: bytes


def _load_end(end):
    """One cooperative clock check against the original monotonic end.

    The caller's one exact finite float original monotonic end must
    keep positive remaining time at most 30 seconds; invalid and late
    values refuse with the one fixed loading refusal and no reader or
    parser cause.
    """
    if type(end) is not float or not math.isfinite(end):
        raise EncoderInputLoadingError() from None
    remaining = end - time.monotonic()
    if not 0.0 < remaining <= _MAX_REMAINING:
        raise EncoderInputLoadingError() from None


def _load_declaration(declaration_raw):
    """The one actual encoder declaration admission under the fixed refusal.

    The genuine pure encoder declaration parser runs once over the
    exact admitted bytes; every ordinary parser refusal normalizes to
    the one fixed named input loading refusal with suppressed parser
    cause, and ``BaseException`` subclasses propagate unchanged.
    """
    refused = False
    encoder_record = None
    try:
        encoder_record = encoder_declaration.admit(declaration_raw)
    except Exception:
        refused = True
    except BaseException:
        # Release the transient admitted input from this retained
        # helper frame before the actual interruption propagates.
        declaration_raw = None
        encoder_record = None
        raise
    if refused:
        declaration_raw = None
        encoder_record = None
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
        raise EncoderInputLoadingError() from None
    return encoder_record


def _load_body(encoder, end):
    """The shared bounded declaration and manifest load body.

    The body runs under the caller's already-admitted identical
    original end: the genuine bounded reader acquires the encoder
    declaration bytes over the exact approved encoder reference, the
    genuine pure encoder declaration parser runs exactly once, and the
    genuine bounded manifest read uses the sole exact
    ``embedding_manifest`` kind over the admitted manifest path, all
    under the same original end.  The identical original end is
    observed after the actual declaration read and release, after the
    actual parse, and after the actual manifest read and known release,
    before any result.  No runtime access, staging, child work,
    semantic manifest admission, plan or pin selection or external
    result work happens here.  Every ordinary refusal normalizes to
    the one fixed content-free refusal with explicit cause and context
    suppression; ``BaseException`` subclasses keep their actual first
    interruption identity unchanged; the failure paths release this
    layer's own retained raw values and partially assembled result
    from the loader-owned retained frames.
    """
    declaration_raw = None
    encoder_record = None
    manifest = None
    result = None
    error = None
    try:
        # Phase 1: the genuine bounded encoder declaration read under
        # the identical original end; the same end is observed after
        # the actual bounded and release-complete read, before the
        # actual declaration parser work.
        declaration_raw = input_file.read("encoder_declaration", encoder, end)
        _load_end(end)
        encoder_record = _load_declaration(declaration_raw)
        # The identical original end is observed after the actual
        # parse, before the manifest reader invocation.
        _load_end(end)
        # Phase 2: the genuine bounded manifest read under the same
        # original end over the admitted manifest path; no semantic
        # manifest admission, plan, pin or runtime work here.
        manifest = input_file.read("embedding_manifest", encoder_record.manifest, end)
        result = EncoderInput(encoder_record, manifest)
        # The identical original end is observed after the actual
        # known release, before any result.
        _load_end(end)
        return result
    except BaseException as exc:
        error = exc
    # Release this layer's own retained raw values and partially
    # assembled result from this loader-owned retained frame before
    # propagation.
    declaration_raw = None
    encoder_record = None
    manifest = None
    result = None
    if isinstance(error, Exception):
        # One fixed ordinary refusal for every ordinary failure arm,
        # raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context,
        # and the replaced ordinary exception is not retained here.
        error = None
        raise EncoderInputLoadingError() from None
    # The actual first interruption keeps its identity unchanged.
    raise error


def load(named_declaration, end):
    """Load the actual encoder declaration and raw manifest through this owner.

    The exact named declaration type is validated before any file
    work, the original exact finite float end is admitted within the
    existing shared 30-second ceiling before the declaration member is
    observed, and the shared bounded body then runs over the sole
    named encoder path: the genuine bounded reader acquires the
    encoder declaration bytes under the identical original end, the
    genuine pure encoder declaration parser runs exactly once, and the
    genuine bounded manifest read uses the sole exact
    ``embedding_manifest`` kind over the admitted manifest path under
    the same original end.  The identical original end is observed
    after the actual declaration read and release, after the actual
    parse, and after the actual manifest read and known release,
    before any result.  No runtime access, staging, child work,
    semantic manifest admission, plan or pin selection or external
    result work happens here.  Every ordinary refusal normalizes to
    the one fixed content-free refusal with explicit cause and context
    suppression; ``BaseException`` subclasses keep their actual first
    interruption identity unchanged; the failure paths release this
    layer's own retained raw values and partially assembled result
    from the loader-owned retained frames.
    """
    if type(named_declaration) is not declaration.NamedDeclaration:
        raise EncoderInputLoadingError() from None
    encoder = None
    error = None
    try:
        _load_end(end)
        encoder = named_declaration.encoder
        return _load_body(encoder, end)
    except BaseException as exc:
        error = exc
    encoder = None
    if isinstance(error, Exception):
        error = None
        raise EncoderInputLoadingError() from None
    raise error


def load_approved(encoder_declaration, end):
    """Load the actual encoder declaration and raw manifest for the
    already-approved encoder declaration reference.

    The private serving caller carries the already-approved encoder
    declaration reference (one exact str path) through the owned
    no-write load: the original exact finite float monotonic end is
    admitted within the existing shared 30-second ceiling before any
    file work with the initial end observation inside the fixed
    ordinary refusal boundary, and the shared bounded body then runs
    exactly once over that reference under the same original end, with
    the genuine bounded reader, the genuine pure encoder declaration
    parser and the identical original end observations unchanged.  It performs no runtime access, no
    staging, no child work, no semantic manifest admission, no plan or
    pin selection and no external result work; the later genuine
    manifest semantic admission keeps its existing owner.  Every
    ordinary refusal normalizes to the one fixed content-free refusal
    with explicit cause and context suppression; ``BaseException``
    subclasses keep their actual first interruption identity unchanged;
    the failure paths release this layer's own retained raw values and
    partially assembled result from the loader-owned retained frames.
    """
    error = None
    try:
        _load_end(end)
        return _load_body(encoder_declaration, end)
    except BaseException as exc:
        error = exc
    if isinstance(error, Exception):
        error = None
        raise EncoderInputLoadingError() from None
    raise error
