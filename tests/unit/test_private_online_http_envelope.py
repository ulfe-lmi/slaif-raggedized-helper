"""Pure bounded HTTP envelope admission witnesses (objective 014,
PAR-014-SERVING-HTTP-ENVELOPE-A).

Offline and fully synthetic: every method, target, declaration and
identifier is generated here; no listener, body read, network route,
supplied_bytes, policy, model or service is touched.  Witnesses the
exact canonical route kinds and their one allowed method, the
unknown route and method, the malformed target, the missing and
ambiguous body framing, the exact body cap, the above-cap body and
the unexpected nonempty bodies on the body-free routes, the verbatim
preservation of the exact original revision and span identifiers the
server-owned citation path already emits (round-tripped through
``citation_registry.source_path``), the downstream strict body
admission handoff at the declared length, and that every refusal and
representation stays free of supplied header values, target
fragments and request data.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import sys

import pytest

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import provenance_records as provenance

SAFE_MESSAGE = "http envelope refused"
CEILING = 64

REV = "sha256:" + "0" * 64
REV_B = "sha256:" + "f" * 64
REV_UPPER_HEX = "sha256:" + "A" * 64
SPAN = "a" * 64
IMAGE = "img-0001"


def _selector(revision=REV):
    scope = provenance.Scope(
        schema_version=1,
        document_id="doc-0001",
        revision_id=revision,
        corpus="corpus-pub",
        version=None,
        labels=("public",),
        processing_approved=True,
        redistribution_rights="allowed",
    )
    return cr.select_span(
        "doc-0001",
        "sha256:" + "1" * 64,
        revision,
        "blk-0001",
        "ext-0001",
        "sec:3.2",
        10,
        24,
        120,
        "cd" * 32,
        scope,
    )


def _kind(name):
    return hpe.HTTPRouteKind[name]


def _admit(method, target, declarations=(), ceiling=CEILING):
    return hpe.admit_http_envelope(
        method,
        target,
        body_length_declarations=declarations,
        body_ceiling_bytes=ceiling,
    )


def _refuse(method, target, declarations=(), ceiling=CEILING):
    with pytest.raises(hpe.HTTPEnvelopeRefused) as exc:
        hpe.admit_http_envelope(
            method,
            target,
            body_length_declarations=declarations,
            body_ceiling_bytes=ceiling,
        )
    assert str(exc.value) == SAFE_MESSAGE  # content-free outward value
    return exc.value


# -- fixed vocabulary and envelope shape ----------------------------------


def test_fixed_vocabulary_is_closed():
    assert hpe.ENVELOPE_REFUSAL_REASONS == (
        "body-ceiling",
        "unknown-method",
        "malformed-target",
        "unknown-route",
        "method-not-allowed",
        "body-framing-missing",
        "body-framing-ambiguous",
        "body-length-exceeds-cap",
        "unexpected-body",
    )
    assert set(hpe.ROUTE_METHODS) == set(hpe.HTTPRouteKind)
    assert hpe.BODY_ROUTES == {
        hpe.HTTPRouteKind.SEARCH,
        hpe.HTTPRouteKind.ANSWER,
    }
    assert hpe.KNOWN_METHODS == frozenset({"GET", "POST"})
    with pytest.raises(ValueError):
        hpe.HTTPEnvelopeRefused("not-a-cause")


def test_envelope_carries_no_request_identity_or_deadline():
    # The trusted serving owner supplies the server request ID and
    # deadline separately: the envelope admits neither, and it reads
    # no body.
    names = {field.name for field in dataclasses.fields(hpe.AdmittedHTTPEnvelope)}
    assert names == {
        "route",
        "method",
        "revision_id",
        "span_id",
        "image_id",
        "body_length",
    }


# -- known methods and routes ---------------------------------------------


@pytest.mark.parametrize(
    ("method", "target", "kind", "declarations", "body_length"),
    [
        ("GET", "/healthz", "HEALTH", (), None),
        ("GET", "/readyz", "READINESS", (), None),
        ("POST", "/v1/search", "SEARCH", ("7",), 7),
        ("POST", "/v1/answer", "ANSWER", ("0",), 0),
        ("GET", "/v1/sources/" + REV, "REVISION", (), None),
        (
            "GET",
            "/v1/sources/" + REV + "/spans/" + SPAN,
            "RETAINED_SPAN",
            (),
            None,
        ),
        ("GET", "/v1/images/" + IMAGE, "IMAGE", (), None),
    ],
)
def test_known_methods_and_routes_admit(method, target, kind, declarations,
                                        body_length):
    envelope = _admit(method, target, declarations)
    assert envelope.route is _kind(kind)
    assert envelope.method == method
    assert envelope.body_length == body_length


def test_body_free_routes_admit_no_body_expectation():
    for target in (
        "/healthz",
        "/readyz",
        "/v1/sources/" + REV,
        "/v1/sources/" + REV + "/spans/" + SPAN,
        "/v1/images/" + IMAGE,
    ):
        assert _admit("GET", target).body_length is None


def test_body_free_routes_admit_no_or_explicit_empty_declaration():
    assert _admit("GET", "/healthz", ("0",)).body_length is None
    assert _admit("GET", "/v1/sources/" + REV, ()).body_length is None


def test_retained_span_preserves_exact_identifiers():
    envelope = _admit("GET", "/v1/sources/" + REV + "/spans/" + SPAN)
    assert envelope.revision_id == REV
    assert envelope.span_id == SPAN
    assert envelope.image_id is None
    revision = _admit("GET", "/v1/sources/" + REV)
    assert revision.revision_id == REV
    assert revision.span_id is None
    assert revision.image_id is None
    image = _admit("GET", "/v1/images/" + IMAGE)
    assert image.image_id == IMAGE
    assert image.revision_id is None
    assert image.span_id is None


def test_citation_path_round_trips_exact_revision_and_span():
    # The server's own citation path emits the exact retained-span
    # target; the envelope must preserve the exact original revision
    # and span identifiers verbatim.
    for revision in (REV, REV_B):
        selector = _selector(revision=revision)
        path = cr.source_path(selector)
        assert path.startswith("/v1/sources/")
        envelope = _admit("GET", path)
        assert envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
        assert envelope.revision_id == selector.revision_id
        assert envelope.span_id == cr.span_id(selector)


def test_path_shape_grants_no_source_or_image_authority():
    # A shape-valid but unknown span is admitted by the envelope: the
    # path shape grants no source authority, and the enclosing route
    # owner's availability check owns that refusal downstream.
    selector = _selector()
    span = cr.span_id(selector)
    foreign = ("f" if span[0] != "f" else "e") + span[1:]
    target = "/v1/sources/" + selector.revision_id + "/spans/" + foreign
    envelope = _admit("GET", target)
    assert envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
    assert envelope.span_id == foreign
    # The image identity is bounded by shape only as well.
    assert _admit("GET", "/v1/images/" + "x" * 128).image_id == "x" * 128
    assert _refuse("GET", "/v1/images/" + "x" * 129).reason == "unknown-route"


# -- unknown routes ---------------------------------------------------------


@pytest.mark.parametrize(
    "target",
    [
        "/v1/nope",
        "/health",
        "/ready",
        "/v2/search",
        "/v1/sources",
        "/v1/sources/NOT-CANONICAL",
        "/v1/sources/" + REV_UPPER_HEX,
        "/v1/sources/" + REV + "/spans",
        "/v1/sources/" + REV + "/spans/" + SPAN + "/extra",
        "/v1/sources/" + REV + "/spans/" + SPAN.upper(),
        "/v1/sources/" + REV + "/spans/sha256:" + SPAN,
        "/v1/sources/" + REV + "/other/" + SPAN,
        "/v1/images",
        "/v1/images/" + IMAGE + "/" + IMAGE,
        "/v1/search/extra",
    ],
)
def test_unknown_route_refused(target):
    assert _refuse("GET", target).reason == "unknown-route"


# -- unsupported methods ----------------------------------------------------


@pytest.mark.parametrize(
    ("method", "target"),
    [
        ("GET", "/v1/search"),
        ("GET", "/v1/answer"),
        ("POST", "/healthz"),
        ("POST", "/readyz"),
        ("POST", "/v1/sources/" + REV),
        ("POST", "/v1/sources/" + REV + "/spans/" + SPAN),
        ("POST", "/v1/images/" + IMAGE),
    ],
)
def test_method_not_allowed_refused(method, target):
    assert _refuse(method, target).reason == "method-not-allowed"


@pytest.mark.parametrize("method", ["FROB", "get", "post", "Patch", "", "GET "])
def test_unknown_method_refused(method):
    assert _refuse(method, "/healthz").reason == "unknown-method"


def test_non_string_method_refused():
    for method in (123, None, b"GET"):
        assert _refuse(method, "/healthz").reason == "unknown-method"


# -- malformed targets ------------------------------------------------------


@pytest.mark.parametrize(
    "target",
    [
        "",
        "healthz",
        "//healthz",
        "/healthz/",
        "/.",
        "/..",
        "/v1/search?limit=10",
        "/v1/answer#frag",
        "/v1/search%20x",
        "/v1\\search",
        "/v1/search extra",
        "/v1/se\u00e0rch",
        "/" + "x" * 256,
    ],
)
def test_malformed_target_refused(target):
    assert _refuse("GET", target).reason == "malformed-target"


def test_non_string_target_refused():
    for target in (b"/healthz", 42, None):
        assert _refuse("GET", target).reason == "malformed-target"


# -- body framing -----------------------------------------------------------


def test_missing_body_framing_refused():
    for target in ("/v1/search", "/v1/answer"):
        assert _refuse("POST", target, ()).reason == "body-framing-missing"


@pytest.mark.parametrize(
    "declarations",
    [
        ("10", "12"),  # conflicting lengths
        ("10", "10"),  # duplicated declaration
        ("abc",),  # not a length
        ("",),  # empty value
        ("-1",),  # signed
        ("1.5",),  # fractional
        ("1 2",),  # two lengths in one value
        ("0x10",),  # not decimal digits
        (b"10",),  # not a str declaration
        "10",  # not an observation tuple
        None,  # no observation
    ],
)
def test_ambiguous_body_framing_refused(declarations):
    assert _refuse("POST", "/v1/search", declarations).reason == (
        "body-framing-ambiguous"
    )


def test_exact_body_cap_admits():
    body = b'{"question": "q"}'
    envelope = _admit("POST", "/v1/search", (str(len(body)),), len(body))
    assert envelope.body_length == len(body)
    # The answer route applies the same exact ceiling.
    envelope = _admit("POST", "/v1/answer", (str(len(body)),), len(body))
    assert envelope.body_length == len(body)


def test_above_cap_body_refused():
    for target in ("/v1/search", "/v1/answer"):
        exc = _refuse("POST", target, (str(CEILING + 1),), CEILING)
        assert exc.reason == "body-length-exceeds-cap"


@pytest.mark.parametrize(
    "declarations",
    [
        ("1",),
        ("12345",),
        ("0", "0"),
        ("abc",),
        "1",
        None,
    ],
)
def test_unexpected_nonempty_body_refused(declarations):
    for target in (
        "/healthz",
        "/readyz",
        "/v1/sources/" + REV,
        "/v1/sources/" + REV + "/spans/" + SPAN,
        "/v1/images/" + IMAGE,
    ):
        assert _refuse("GET", target, declarations).reason == "unexpected-body"


def test_untrusted_ceiling_refused():
    for ceiling in (0, -1, 1.0, True, None, "64"):
        assert _refuse("GET", "/healthz", (), ceiling).reason == "body-ceiling"


# -- content-free refusals and redacted representations ---------------------


def test_refusal_keeps_no_target_fragment_or_header_value():
    marker = "MARKER-DO-NOT-LEAK-7f3a9c"
    cases = (
        ("GET", "/v1/sources/" + REV + "/spans/" + marker, ()),
        ("POST", "/v1/search", (marker,)),
        ("POST", "/v1/answer", (str(CEILING + 1),)),
        ("GET", "/healthz", ("1",)),
    )
    for method, target, declarations in cases:
        exc = _refuse(method, target, declarations)
        assert marker not in str(exc)
        assert marker not in repr(exc)
        assert exc.__cause__ is None
        assert exc.__context__ is None


def test_success_envelope_representation_is_redacted():
    marker_rev = "sha256:" + "b" * 64
    marker_span = "9" * 64
    target = "/v1/sources/" + marker_rev + "/spans/" + marker_span
    envelope = _admit("GET", target)
    rendered = repr(envelope)
    assert marker_rev not in rendered
    assert marker_span not in rendered
    assert "AdmittedHTTPEnvelope" in rendered
    assert "<redacted>" in rendered
    # str falls back to the same redacted representation.
    assert str(envelope) == rendered


# -- downstream handoff ------------------------------------------------------


def test_declared_length_hands_off_to_strict_body_admission():
    # The envelope checks the declaration before any body read; the
    # downstream owner reads exactly the declared fixed length and
    # applies the existing strict JSON body admission under the same
    # ceiling.
    body = b'{"question": "q"}'
    envelope = _admit("POST", "/v1/search", (str(len(body)),), len(body))
    admitted = rob.admit_online_request_body(
        body,
        route=rob.OnlineRoute.SEARCH,
        body_ceiling_bytes=len(body),
    )
    assert admitted.body_bytes == envelope.body_length
    # And the above-cap declaration never reaches the downstream
    # admission: the envelope refuses it first.
    assert _refuse(
        "POST", "/v1/search", (str(len(body) + 1),), len(body)
    ).reason == "body-length-exceeds-cap"


# -- focused bounds controls ------------------------------------------------


def test_overwide_declaration_refuses_before_decimal_scan(monkeypatch):
    # The supported decimal width is enforced before the declaration
    # is scanned: an overwide declaration never enters the decimal
    # scan or the integer conversion.
    observations = []
    actual_pattern = hpe._LENGTH_DECLARATION_RE

    class ObservedPattern:
        def fullmatch(self, value):
            observations.append(len(value))
            return actual_pattern.fullmatch(value)

    monkeypatch.setattr(hpe, "_LENGTH_DECLARATION_RE", ObservedPattern())
    exc = _refuse("POST", "/v1/search", ("8" * 5000,))
    assert exc.reason == "body-framing-ambiguous"
    assert observations == []


@pytest.mark.parametrize(
    "ceiling",
    [sys.maxsize + 1, 10 ** 19, 2 ** 64, 2 ** 70],
)
def test_above_range_configured_ceiling_refused(ceiling):
    # Only a trusted configured byte ceiling within the supported
    # transport read length range is admitted; an above-range
    # ceiling is an invalid configuration with the existing fixed
    # cause, refused before any declaration is inspected.
    exc = _refuse("GET", "/healthz", (), ceiling)
    assert exc.reason == "body-ceiling"


def test_platform_read_maximum_ceiling_still_admits():
    # The exact platform read maximum, inclusive, stays a trusted
    # configuration: the exact cap behavior is preserved at the
    # bound, and a declaration of the platform maximum admits.
    ceiling = sys.maxsize
    assert _admit("GET", "/healthz", (), ceiling).body_length is None
    envelope = _admit("POST", "/v1/search", (str(ceiling),), ceiling)
    assert envelope.body_length == ceiling
    # And the one value above the platform maximum exceeds every
    # admitted ceiling: the definite cap cause, never a success.
    exc = _refuse("POST", "/v1/search", (str(sys.maxsize + 1),), sys.maxsize)
    assert exc.reason == "body-length-exceeds-cap"


def test_overwide_decimal_declaration_refused_without_conversion():
    # A decimal wider than the bounded transport length width refuses
    # at the framing boundary: no integer conversion runs, no ordinary
    # conversion error escapes, one fixed content-free cause, and no
    # caught cause or context is retained.
    for width in (20, 500, 5000):
        for target in ("/v1/search", "/v1/answer"):
            exc = _refuse("POST", target, ("8" * width,))
            assert exc.reason == "body-framing-ambiguous"
            assert exc.__cause__ is None
            assert exc.__context__ is None
    # A width-bounded value that exceeds the ceiling keeps its
    # definite cap cause: the width gate and the cap stay distinct.
    assert _refuse("POST", "/v1/search", ("9" * 19,)).reason == (
        "body-length-exceeds-cap"
    )
    assert _refuse("POST", "/v1/search", (str(CEILING + 1),)).reason == (
        "body-length-exceeds-cap"
    )


@pytest.mark.parametrize(
    "target",
    [
        "/v1/images/.",
        "/v1/images/..",
        "/./healthz",
        "/../v1/search",
        "/v1/sources/.",
        "/v1/sources/..",
    ],
)
def test_noncanonical_dot_segments_refused_at_target_boundary(target):
    # The noncanonical dot segments refuse at the pure target
    # boundary, before any route resolution, on every route.
    assert _refuse("GET", target).reason == "malformed-target"


def test_path_safe_image_segment_with_dot_admits():
    # A dot inside an image identity is not a dot segment: the
    # literal path-safe shape stays admitted.
    assert _admit("GET", "/v1/images/a.b-1").image_id == "a.b-1"


def test_malformed_unicode_target_retains_no_decoding_exception():
    # A malformed Unicode target refuses with the fixed cause and
    # retains neither a caught cause nor the caught decoding
    # exception as context.
    for target in ("/healthz\ud800", "/v1/se\u00e0rch", "/v1/search\x00"):
        exc = _refuse("GET", target)
        assert exc.reason == "malformed-target"
        assert exc.__cause__ is None
        assert exc.__context__ is None
