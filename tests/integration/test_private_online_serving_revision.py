"""Serving document-revision route witnesses (objective 014,
PAR-014-SERVING-REVISION-INPUT-A).

One owned synthetic journey: an actual approved original admitted
into the existing private ``OriginalStore`` over the real creation
path, the one private fixed-end preparation yielding the verified
original revision binding, the genuine body-free document-revision
serving input over an actual test-owned connected stream, and the
one private bounded join of that admitted input with the reviewed
metadata owner under the same exact original end, one request
selecting only the exact immutable revision from its admitted
envelope over the finite trusted lookup, with no original data read
during the binding lookup.  The bounded controls - the unknown
original revision, the current denial, the absent supplied form,
the wrong input route, the mismatched or incomplete handoff, the
unrelated, ambiguous or incomplete lookup values, the definite
observed end crossing, the over-ceiling original end and the
malformed trusted setup - keep the
existing fixed content-free route results, the unknown and denied
cases and the absent supplied form keep the existing no-payload
source result, and the lookup values stay away from the metadata
owner.  The genuine following bytes remain with the input owner,
the current policy and the store stay reusable after every
refusal, and the primary interruption propagates by identity with
the raw supplied bytes and the handoff aliases cleared from the
retained module frames.  All synthetic and offline: no live store,
deployment, service or model work.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import os
import socket
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_citation_source as pcs
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_revision_binding as prv
from slaif_raggedized_helper import private_online_revision_metadata as prvm
from slaif_raggedized_helper import private_online_source_route as ors
from slaif_raggedized_helper import private_online_serving_input as sio
from slaif_raggedized_helper import private_online_serving_revision as srv
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import private_source_read as psr
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.schema import fingerprint

MODULE = "slaif_raggedized_helper.private_online_serving_revision"
CEILING = 4096
HEAD_BOUND = 8192
READ_BOUND = 1024
REQUEST_ID = "synthetic-request-014"
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})
_UNSET = object()

# The bounded policy fixture: the exact test-side wire emitter of
# the reviewed operation admission evidence.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
AUTH = b"Bearer " + SUPPLIED
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS_SRC = ("sources:read",)
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a", "label-b")
DOC_ID = "doc-1"
FOLLOWING = b"synthetic-following-bytes"
OTHER_REVISION_ID = "sha256:" + "1" * 64
DATA = "Synthetic revised original body v1".encode("utf-8")
FOREIGN_DATA = DATA + b" - a distinct approved original"


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    return _u32(len(text.encode("utf-8"))) + text.encode("utf-8")


def encode_principal(principal_id, verifier, operations, corpora=(),
                     versions=(), labels=()):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
    """Independent test-side wire framing per the typed component
    grammar."""
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(encode_principal(*principal))
    parts.append(_u32(len(documents)))
    for document_id, pairs in documents:
        parts.append(_s(document_id))
        parts.append(_u32(len(pairs)))
        for revision_id, scope_digest in pairs:
            parts.append(_s(revision_id))
            parts.append(_s(scope_digest))
    return b"".join(parts)


def _render_selection(generation, wire_bytes, wire_sha256):
    return json.dumps(
        {
            "generation": generation,
            "kind": _KIND,
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _write_private(path, data, mode=0o400):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)


def _install_policy(base, name, principals, documents):
    # The real current-policy writer installs the exact admitted
    # wire bytes at their immutable digest name; selection remains
    # a separate trusted-writer publication.
    root = base / name
    root.mkdir(mode=0o700)
    os.chmod(str(root), 0o700)
    payload = encode_policy(principals, documents)
    receipt = payload_install.install_policy_payload(
        payload, directory=str(root), deadline_ms=30000
    )
    assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
    return root, payload


def _publish_selection(root, generation, payload):
    # Trusted-writer fixture role: publish one new selected record.
    repl = Path(root).parent / ("swap-" + str(generation) + ".json")
    _write_private(repl, _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _grants(corpora, versions, labels):
    return sp.admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions,
         "labels": labels},
    )


def _source(data):
    return sa.parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    dict(
                        logical_id=DOC_ID,
                        relative_path="a",
                        display_uri="urn:fixture",
                        corpus=CORPORA[0],
                        access_labels=list(reversed(LABELS)),
                        processing_approved=True,
                        redistribution_rights="prohibited",
                        media_type="text/plain",
                        size=len(data),
                        sha256=hashlib.sha256(data).hexdigest(),
                        title="Synthetic title",
                        language="sl",
                        product="fixture",
                        version=VERSIONS[0],
                        date="2026-01-02",
                        authority="fixture authority",
                    )
                ],
            )
        ).encode()
    ).sources[0]


def _make_binding(tmp_path, data=DATA):
    # The existing private store with one actual approved original
    # over the real creation path; the creation store is closed
    # before the private preparation opens it through the fixed
    # existing-only path, yielding the verified original revision
    # binding.
    root = tmp_path / "input"
    root.mkdir()
    (root / "a").write_bytes(data)
    store = sa.OriginalStore(tmp_path / "store")
    revision = store.admit(root, _source(data))
    store.close()
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(data),
        end=time.monotonic() + 20.0,
    )
    return revision, binding


def _scope_digest(binding):
    # The existing policy digest convention over the exact
    # validated scope mapping of the binding's original provenance
    # Scope.
    scope_value = binding.scope.model_dump(mode="json")
    return fingerprint({"kind": "embedding-source-scope-v1", "scope": scope_value})[7:]


def _documents(binding, pairs):
    return [(binding.scope.document_id, pairs)]


def _counts():
    return {"capture": 0, "read_selection": 0, "admit": 0, "match": 0,
            "match_operations": []}


def _seen():
    return {"scope_bytes": [], "rechecks": 0, "recheck_ends": [],
            "recheck_invalid": []}


def _install_counting(monkeypatch, reader, counts, seen):
    # Counting wrappers that delegate the real functions at the
    # intended boundaries; the real bound methods are always taken
    # from the class, so reinstalls never wrap a prior wrapper.  No
    # production hook is added.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )
    real_admit = spw.admit_policy_bytes
    real_match = sp.match_supplied
    real_admit_record = psr.admit_record
    real_recheck = psr.SourceReadAuthorization.recheck

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, supplied_bytes, operations)

    def counting_admit_record(kind, value):
        if kind == "Scope":
            seen["scope_bytes"].append(value)
        return real_admit_record(kind, value)

    def counting_recheck(self, *, deadline_ms):
        seen["rechecks"] += 1
        seen["recheck_ends"].append(self._end)
        outcome = real_recheck(self, deadline_ms=deadline_ms)
        seen["recheck_invalid"].append(self._invalid)
        return outcome

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)
    monkeypatch.setattr(psr, "admit_record", counting_admit_record)
    monkeypatch.setattr(psr.SourceReadAuthorization, "recheck", counting_recheck)


def _fixture(tmp_path, monkeypatch, name, principal, documents):
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = capture.PolicyCaptureReader(str(root))
    counts = _counts()
    seen = _seen()
    _install_counting(monkeypatch, reader, counts, seen)
    end = time.monotonic() + 20.0
    return root, payload, reader, counts, seen, end


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _head(method, target, fields):
    raw = (method + " " + target + " HTTP/1.1\r\n").encode("ascii")
    for name, value in fields:
        raw += name + b": " + value + b"\r\n"
    return raw + b"\r\n"


def _revision_head(revision_id, auth=AUTH, following=b""):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _head("GET", "/v1/sources/" + revision_id, fields) + following


def _serving_input(stream, reader, *, end, request_id=REQUEST_ID):
    return sio.read_online_serving_input(
        stream,
        end=end,
        head_bound_bytes=HEAD_BOUND,
        read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=CEILING,
        request_id=request_id,
        reader=reader,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES,
    )


def _route(handoff, bindings, reader, *, request_id=REQUEST_ID, end=None,
           byte_ceiling=CEILING, restrictions=None):
    return srv.route_online_serving_revision(
        handoff,
        bindings,
        reader,
        byte_ceiling,
        request_id=request_id,
        end=handoff.end if end is None else end,
        restrictions=restrictions,
    )


def _expected_document(binding, request_id):
    return json.dumps(
        {
            "request_id": request_id,
            "document_id": binding.scope.document_id,
            "revision_id": binding.revision.revision_id,
            "media_type": binding.revision.source.media_type,
        },
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _is_success(result, binding, request_id=REQUEST_ID):
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == request_id
    assert result.status == ors.STATUS_SUCCESS
    assert result.payload == _expected_document(binding, request_id)
    assert SUPPLIED not in result.payload
    assert DATA not in result.payload
    assert FOLLOWING not in result.payload
    assert repr(result) == "OnlineSourceRouteResult(<redacted>)"
    return result


def _is_source_unavailable(result, request_id=REQUEST_ID):
    # The existing non-disclosing source-unavailable result: the
    # exact admitted request identity, the fixed status and no
    # payload, with the redacted fixed outward surface.
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == request_id
    assert result.status == ors.STATUS_SOURCE_UNAVAILABLE
    assert result.payload == b""
    assert SUPPLIED not in result.payload
    assert DATA not in result.payload
    assert repr(result) == "OnlineSourceRouteResult(<redacted>)"
    return result


def _is_route_failed(result, request_id=REQUEST_ID):
    # The content-free setup failure: the exact admitted request
    # identity when it passed bounded admission, the fixed status
    # and no partial payload.
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == request_id
    assert result.status == ors.STATUS_ROUTE_FAILED
    assert result.payload == b""
    assert SUPPLIED not in result.payload
    assert DATA not in result.payload
    assert repr(result) == "OnlineSourceRouteResult(<redacted>)"
    return result


def _no_reader_work(counts, seen):
    assert counts == {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
    }
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert seen["recheck_ends"] == []
    assert seen["recheck_invalid"] == []


def _principal():
    return (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)


def _admitted(tmp_path, monkeypatch, name, *, principal=None, documents=None,
              auth=AUTH, following=b""):
    # The real store binding, the real current-policy publication
    # and the genuine body-free document-revision serving input over
    # an actual test-owned connected stream under the trusted end.
    if principal is None:
        principal = _principal()
    revision, binding = _make_binding(tmp_path)
    if documents is None:
        documents = _documents(binding, [(revision.revision_id,
                                          _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, name, principal, documents
    )
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_revision_head(revision.revision_id, auth=auth,
                                following=following))
    handoff = _serving_input(owner, reader, end=end)
    return SimpleNamespace(
        revision=revision,
        binding=binding,
        reader=reader,
        counts=counts,
        seen=seen,
        end=end,
        owner=owner,
        peer=peer,
        handoff=handoff,
    )


def _module_frames(exc):
    seen = []
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_globals.get("__name__") == MODULE:
            seen.extend(tb.tb_frame.f_locals.values())
        tb = tb.tb_next
    return seen


# -- fixed vocabulary and API surface ------------------------------------------


def test_public_api_surface():
    assert srv.__all__ == ["route_online_serving_revision"]
    params = list(
        inspect.signature(srv.route_online_serving_revision).parameters
    )
    assert params == [
        "handoff",
        "revision_bindings",
        "reader",
        "byte_ceiling",
        "request_id",
        "end",
        "restrictions",
    ]


# -- the ordinary synthetic socket case ----------------------------------------


def test_ordinary_synthetic_socket_result(tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "root", following=FOLLOWING)
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen, end = admitted.reader, admitted.counts, admitted.seen, admitted.end
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # The admitted body-free envelope under the same exact original
    # end, zero body work and zero route admission, the exact
    # converted supplied form and the genuine following bytes
    # retained for the enclosing owner.
    assert handoff.envelope.route is hpe.HTTPRouteKind.REVISION
    assert handoff.envelope.revision_id == revision.revision_id
    assert handoff.envelope.body_length is None
    assert handoff.end == end
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.supplied_form == SUPPLIED
    assert handoff.unconsumed_suffix == FOLLOWING
    # The bounded lookup over the finite trusted mapping and the
    # current metadata owner, with the exact server request
    # identity and the unchanged original end.
    result = _route(handoff, {revision.revision_id: binding}, reader, end=end)
    # The one genuine fresh source-read admission cycle and the
    # single terminal observation of that original authorization.
    assert counts == {
        "capture": 1,
        "read_selection": 2,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }
    assert reader._latched is False
    assert reader._retained_slot is None
    # The binding's original provenance Scope through the existing
    # canonical scope serialization, through the actual admission,
    # and the single terminal observation under the same exact
    # original end, without latching.
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    assert seen["rechecks"] == 1
    assert seen["recheck_ends"] == [end]
    assert seen["recheck_invalid"] == [False]
    # The complete four-field metadata document of the actually
    # approved original under the exact unchanged deadline.
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == REQUEST_ID
    assert result.status == ors.STATUS_SUCCESS
    assert result.payload == _expected_document(binding, REQUEST_ID)
    # The genuine following bytes remain with the input owner: the
    # enclosing owner retains them, and no following byte, raw
    # supplied byte or original body reaches the outward result.
    assert handoff.unconsumed_suffix == FOLLOWING
    assert FOLLOWING not in result.payload
    assert SUPPLIED not in result.payload
    assert DATA not in result.payload
    # The current policy and the store stay reusable: a second
    # routing of the same admitted input under the same exact
    # original end admits again, with the single terminal
    # observation under the same original end.
    again = _route(handoff, {revision.revision_id: binding}, reader, end=end)
    assert again.status == ors.STATUS_SUCCESS
    assert again.request_id == REQUEST_ID
    assert counts["capture"] == 2
    assert counts["read_selection"] == 4
    assert seen["rechecks"] == 2
    assert seen["recheck_ends"] == [end, end]
    assert seen["recheck_invalid"] == [False, False]
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- the unknown revision and the current denial -------------------------------


def test_unknown_original_revision_keeps_source_result(tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "unknown")
    revision = admitted.revision
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # The exact admitted revision is absent from the finite trusted
    # lookup: the unknown original revision keeps the existing
    # no-payload source result, with no reader work and no lookup
    # value reaching the metadata owner.
    _is_source_unavailable(_route(handoff, {}, reader))
    _no_reader_work(counts, seen)
    # A finite lookup holding only another exact immutable revision
    # never selects under the admitted envelope: the same no-payload
    # source result, still with no reader work.
    foreign_root = tmp_path / "unrelated"
    foreign_root.mkdir(mode=0o700)
    os.chmod(str(foreign_root), 0o700)
    foreign_revision, foreign_binding = _make_binding(foreign_root, FOREIGN_DATA)
    assert foreign_revision.revision_id != revision.revision_id
    _is_source_unavailable(
        _route(handoff, {foreign_revision.revision_id: foreign_binding}, reader)
    )
    _no_reader_work(counts, seen)
    assert reader._latched is False
    assert reader._retained_slot is None
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_current_denial_keeps_source_result(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    # The reader allowance holds, but the document rule admits a
    # different revision/scope pair: the exact expected pair is
    # absent, so the delegated genuine admission denies.
    documents = _documents(binding, [(OTHER_REVISION_ID, "e" * 64)])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "denial", _principal(), documents
    )
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_revision_head(revision.revision_id))
    handoff = _serving_input(owner, reader, end=end)
    _is_source_unavailable(_route(handoff, {revision.revision_id: binding}, reader))
    # The genuine phases ran; the denial is at the bound or the
    # rule, and the single terminal observation is never reached.
    assert counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None
    owner.close()
    peer.close()


def test_absent_supplied_form_keeps_owner_result(tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "absent-form", auth=None)
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # The absent authorization is carried as the absent converted
    # form for the later source owner.
    assert handoff.supplied_form is None
    # The absent form reaches the genuine matcher through the
    # delegated composition, which keeps the existing non-
    # disclosing source-unavailable result, with the single
    # terminal observation never reached.
    _is_source_unavailable(_route(handoff, {revision.revision_id: binding}, reader))
    assert counts["capture"] == 1
    assert counts["read_selection"] == 0
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert seen["rechecks"] == 0
    assert reader._latched is False
    owner.close()
    peer.close()


# -- the wrong input route -------------------------------------------------------


def test_incorrect_input_route_keeps_setup_failure(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "route", _principal(), documents
    )
    # The genuine body-free retained-span serving input: the wrong
    # input route keeps the fixed setup failure, with no reader
    # work and no lookup value reaching the metadata owner.
    span = "cd" * 32
    target = "/v1/sources/%s/spans/%s" % (revision.revision_id, span)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_head("GET", target, [(b"Authorization", AUTH)]))
    handoff = _serving_input(owner, reader, end=end)
    assert handoff.envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
    _is_route_failed(_route(handoff, {revision.revision_id: binding}, reader))
    _no_reader_work(counts, seen)
    owner.close()
    peer.close()
    # The genuine body-free readiness serving input: the same fixed
    # setup failure.
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_head("GET", "/readyz", []))
    handoff = _serving_input(owner, reader, end=end)
    assert handoff.envelope.route is hpe.HTTPRouteKind.READINESS
    _is_route_failed(_route(handoff, {}, reader))
    _no_reader_work(counts, seen)
    assert reader._latched is False
    owner.close()
    peer.close()


# -- the mismatched or incomplete handoff ----------------------------------------


@pytest.mark.parametrize(
    "case",
    [
        "foreign-handoff",
        "foreign-envelope",
        "inconsistent-method",
        "end-mismatch",
        "foreign-end",
        "route-admission",
        "consumed-prefix",
        "str-form",
        "str-suffix",
        "non-canonical-revision",
        "span-on-revision",
    ],
)
def test_mismatched_or_incomplete_handoff_keeps_setup_failure(
    case, tmp_path, monkeypatch
):
    admitted = _admitted(tmp_path, monkeypatch, "mismatch")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen, end = admitted.reader, admitted.counts, admitted.seen, admitted.end
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    envelope = handoff.envelope
    if case == "foreign-handoff":
        bad = SimpleNamespace(
            envelope=envelope,
            end=handoff.end,
            route_admission=None,
            consumed_prefix_bytes=0,
            supplied_form=SUPPLIED,
            unconsumed_suffix=b"",
        )
    elif case == "foreign-envelope":
        bad = dataclasses.replace(handoff, envelope=object())
    elif case == "inconsistent-method":
        bad = dataclasses.replace(
            handoff,
            envelope=hpe.AdmittedHTTPEnvelope(
                route=hpe.HTTPRouteKind.REVISION,
                method="POST",
                revision_id=revision.revision_id,
                span_id=None,
                image_id=None,
                body_length=None,
            ),
        )
    elif case == "end-mismatch":
        bad = dataclasses.replace(handoff, end=handoff.end + 1.0)
    elif case == "foreign-end":
        bad = dataclasses.replace(handoff, end=20)
    elif case == "route-admission":
        bad = dataclasses.replace(handoff, route_admission=object())
    elif case == "consumed-prefix":
        bad = dataclasses.replace(handoff, consumed_prefix_bytes=1)
    elif case == "str-form":
        bad = dataclasses.replace(handoff, supplied_form="synthetic")
    elif case == "str-suffix":
        bad = dataclasses.replace(handoff, unconsumed_suffix="synthetic")
    elif case == "non-canonical-revision":
        bad = dataclasses.replace(
            handoff,
            envelope=hpe.AdmittedHTTPEnvelope(
                route=hpe.HTTPRouteKind.REVISION,
                method="GET",
                revision_id="sha256:zz",
                span_id=None,
                image_id=None,
                body_length=None,
            ),
        )
    else:  # span-on-revision
        bad = dataclasses.replace(
            handoff,
            envelope=hpe.AdmittedHTTPEnvelope(
                route=hpe.HTTPRouteKind.REVISION,
                method="GET",
                revision_id=revision.revision_id,
                span_id="cd" * 32,
                image_id=None,
                body_length=None,
            ),
        )
    # The mismatched or incomplete handoff keeps the fixed setup
    # failure under the trusted original end, with no reader work
    # and no lookup value reaching the metadata owner.
    _is_route_failed(_route(bad, {revision.revision_id: binding}, reader, end=end))
    _no_reader_work(counts, seen)
    assert reader._latched is False
    owner.close()
    peer.close()


# -- the unrelated, ambiguous or incomplete lookup values ------------------------


@pytest.mark.parametrize(
    "case",
    [
        "incomplete-none",
        "incomplete-foreign",
        "ambiguous-sequence",
        "unrelated-binding",
        "foreign-scope",
        "missing-revision",
        "missing-scope",
    ],
)
def test_lookup_values_stay_away_from_the_metadata_owner(case, tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "lookup")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    if case == "incomplete-none":
        value = None
    elif case == "incomplete-foreign":
        value = "synthetic"
    elif case == "ambiguous-sequence":
        value = (binding, binding)
    elif case == "unrelated-binding":
        # A fully consistent binding for another canonical revision.
        value = prv._assemble(
            binding.revision.model_copy(
                update={"revision_id": OTHER_REVISION_ID}
            ),
            binding.scope.model_copy(update={"revision_id": OTHER_REVISION_ID}),
        )
    elif case == "foreign-scope":
        value = prv._assemble(
            binding.revision,
            binding.scope.model_copy(update={"revision_id": OTHER_REVISION_ID}),
        )
    elif case == "missing-revision":
        value = prv._assemble(None, binding.scope)
    else:  # missing-scope
        value = prv._assemble(binding.revision, None)
    # The unrelated, ambiguous or incomplete lookup value keeps the
    # fixed setup failure and never reaches the metadata owner,
    # with no reader work at all.
    _is_route_failed(_route(handoff, {revision.revision_id: value}, reader))
    _no_reader_work(counts, seen)
    assert seen["scope_bytes"] == []
    assert reader._latched is False
    owner.close()
    peer.close()


# -- the definite expiry and the malformed setup ---------------------------------


def test_definite_expiry_keeps_established_result(tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "expiry")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # A definite observed crossing of the one original end before
    # the lookup: the established fixed result, the exact admitted
    # request identity and no payload, with no reader work at all
    # and the metadata owner never reached.
    expired = time.monotonic() - 1.0
    bad = dataclasses.replace(handoff, end=expired)
    before = dict(counts)
    result = _route(bad, {revision.revision_id: binding}, reader, end=expired)
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == REQUEST_ID
    assert result.status == ors.STATUS_DEADLINE_EXPIRED
    assert result.payload == b""
    assert counts == before
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    # The definite observed crossing is observed before the lookup,
    # so an expired unknown revision keeps the fixed deadline
    # result instead of the no-payload source result, still with no
    # reader work at all.
    _is_route = _route(bad, {}, reader, end=expired)
    assert _is_route.status == ors.STATUS_DEADLINE_EXPIRED
    assert _is_route.request_id == REQUEST_ID
    assert _is_route.payload == b""
    assert counts == before
    assert seen["rechecks"] == 0
    # The two-path order: the malformed trusted setup keeps its
    # established content-free failure even with the end crossed,
    # because the shape admission precedes the deadline
    # observation.
    perturbed = _route(bad, {revision.revision_id: binding}, object(),
                       end=expired)
    assert perturbed.status == ors.STATUS_ROUTE_FAILED
    assert perturbed.request_id == REQUEST_ID
    assert perturbed.payload == b""
    assert counts == before
    owner.close()
    peer.close()


def test_over_ceiling_original_end_keeps_setup_failure(tmp_path, monkeypatch):
    admitted = _admitted(tmp_path, monkeypatch, "over-ceiling-end")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # A remaining budget beyond the existing whole-request ceiling
    # is a malformed trusted end, observed before the lookup and
    # after every setup shape check: the fixed setup failure, the
    # exact admitted request identity and no payload, with no
    # reader work at all and the metadata owner never reached,
    # keeping the definite expiry and the fixed setup distinct.
    over = time.monotonic() + 45.0
    bad = dataclasses.replace(handoff, end=over)
    before = dict(counts)
    _is_route_failed(_route(bad, {revision.revision_id: binding}, reader,
                            end=over))
    # The unknown revision under the over-ceiling original end
    # keeps the fixed setup failure instead of the no-payload
    # source result, still with no reader work at all.
    _is_route_failed(_route(bad, {}, reader, end=over))
    _no_reader_work(counts, seen)
    assert counts == before
    assert reader._latched is False
    owner.close()
    peer.close()


def test_perturbed_delegated_result_keeps_setup_failure(
    tmp_path, monkeypatch
):
    admitted = _admitted(tmp_path, monkeypatch, "perturbed")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    document = _expected_document(binding, REQUEST_ID)
    # The success with the empty identity, the failure carrying a
    # payload, the success under a foreign identity and the
    # foreign result type: the delegated phase handoff is verified
    # before creating outward state, so each keeps the fixed setup
    # failure under the exact admitted request identity.
    cases = (
        ors.OnlineSourceRouteResult(
            request_id="", status=ors.STATUS_SUCCESS, payload=document
        ),
        ors.OnlineSourceRouteResult(
            request_id=REQUEST_ID, status=ors.STATUS_SOURCE_UNAVAILABLE,
            payload=document,
        ),
        ors.OnlineSourceRouteResult(
            request_id=REQUEST_ID, status=ors.STATUS_DEADLINE_EXPIRED,
            payload=b"synthetic",
        ),
        ors.OnlineSourceRouteResult(
            request_id="foreign-identity", status=ors.STATUS_SUCCESS,
            payload=document,
        ),
        SimpleNamespace(
            request_id=REQUEST_ID, status=ors.STATUS_SUCCESS,
            payload=document,
        ),
    )
    for perturbed_result in cases:
        monkeypatch.setattr(
            prvm,
            "_compose_revision_metadata_fixed_end",
            lambda *args, **kwargs: perturbed_result,
        )
        _is_route_failed(_route(handoff, {revision.revision_id: binding},
                                reader))
    # The non-primitive result identity and status carrying equal
    # text, and the success over the trusted byte ceiling: the exact
    # result primitives and the complete configured byte ceiling are
    # checked before accepting a delegated success, so each keeps
    # the fixed setup failure under the exact admitted request
    # identity.
    class _Text(str):
        pass

    boundary_cases = (
        ors.OnlineSourceRouteResult(
            request_id=_Text(REQUEST_ID), status=ors.STATUS_SUCCESS,
            payload=document,
        ),
        ors.OnlineSourceRouteResult(
            request_id=REQUEST_ID, status=_Text(ors.STATUS_SUCCESS),
            payload=document,
        ),
    )
    for perturbed_result in boundary_cases:
        monkeypatch.setattr(
            prvm,
            "_compose_revision_metadata_fixed_end",
            lambda *args, **kwargs: perturbed_result,
        )
        _is_route_failed(_route(handoff, {revision.revision_id: binding},
                                reader))
    monkeypatch.setattr(
        prvm,
        "_compose_revision_metadata_fixed_end",
        lambda *args, **kwargs: ors.OnlineSourceRouteResult(
            request_id=REQUEST_ID, status=ors.STATUS_SUCCESS,
            payload=document,
        ),
    )
    _is_route_failed(_route(handoff, {revision.revision_id: binding},
                            reader, byte_ceiling=8))
    _no_reader_work(counts, seen)
    assert reader._latched is False
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "case, identity",
    [
        ("empty-identity", ""),
        ("long-identity", ""),
        ("foreign-identity", ""),
        ("int-end", REQUEST_ID),
        ("str-end", REQUEST_ID),
        ("zero-ceiling", REQUEST_ID),
        ("negative-ceiling", REQUEST_ID),
        ("float-ceiling", REQUEST_ID),
        ("foreign-reader", REQUEST_ID),
        ("foreign-restrictions", REQUEST_ID),
        ("non-dict-lookup", REQUEST_ID),
    ],
)
def test_malformed_setup_keeps_established_result(
    case, identity, tmp_path, monkeypatch
):
    admitted = _admitted(tmp_path, monkeypatch, "setup")
    revision, binding = admitted.revision, admitted.binding
    reader, counts, seen = admitted.reader, admitted.counts, admitted.seen
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    bindings = {revision.revision_id: binding}
    reader_arg = reader
    kwargs = {}
    if case == "empty-identity":
        kwargs["request_id"] = ""
    elif case == "long-identity":
        kwargs["request_id"] = "x" * 129
    elif case == "foreign-identity":
        kwargs["request_id"] = 123
    elif case == "int-end":
        kwargs["end"] = 20
    elif case == "str-end":
        kwargs["end"] = "20.0"
    elif case == "zero-ceiling":
        kwargs["byte_ceiling"] = 0
    elif case == "negative-ceiling":
        kwargs["byte_ceiling"] = -1
    elif case == "float-ceiling":
        kwargs["byte_ceiling"] = 4096.0
    elif case == "foreign-reader":
        reader_arg = object()
    elif case == "foreign-restrictions":
        kwargs["restrictions"] = ("corpus-a",)
    else:  # non-dict-lookup
        bindings = [(revision.revision_id, binding)]
    # The malformed trusted setup keeps the content-free failure,
    # carrying the exact admitted request identity when it passed
    # bounded admission and the fixed empty value otherwise, with
    # no reader work at all.
    _is_route_failed(_route(handoff, bindings, reader_arg, **kwargs), identity)
    _no_reader_work(counts, seen)
    assert reader._latched is False
    owner.close()
    peer.close()


# -- the primary interruption ------------------------------------------------------


def test_interruption_keeps_identity_and_clears_frames(tmp_path, monkeypatch):
    admitted = _admitted(
        tmp_path, monkeypatch, "interrupt", following=FOLLOWING
    )
    revision, binding = admitted.revision, admitted.binding
    reader = admitted.reader
    owner, peer, handoff = admitted.owner, admitted.peer, admitted.handoff
    # The primary interruption at the delegated metadata boundary
    # propagates by identity; no fixed outward result is released
    # over it.
    marker = GeneratorExit()

    def interrupted(*args, **kwargs):
        raise marker

    monkeypatch.setattr(prvm, "_compose_revision_metadata_fixed_end", interrupted)
    with pytest.raises(GeneratorExit) as exc:
        _route(handoff, {revision.revision_id: binding}, reader)
    assert exc.value is marker
    # The original stream state is preserved.
    assert owner.gettimeout() == 1.25
    # The retained module frames stay free of the raw supplied
    # bytes, the genuine following bytes and the handoff aliases.
    for value in _module_frames(exc.value):
        assert value is not handoff
        assert value is not SUPPLIED
        assert value is not binding
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert FOLLOWING not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    # The primary interruption inside the validating helper, at the
    # deadline observation before the lookup, keeps its identity
    # and clears the helper's owned aliases from the retained
    # frame.
    marker = GeneratorExit()

    class _InterruptedClock:
        def monotonic(self):
            raise marker

        def __getattr__(self, name):
            return getattr(time, name)

    monkeypatch.setattr(srv, "time", _InterruptedClock())
    with pytest.raises(GeneratorExit) as exc:
        _route(handoff, {revision.revision_id: binding}, reader)
    assert exc.value is marker
    assert owner.gettimeout() == 1.25
    for value in _module_frames(exc.value):
        assert value is not handoff
        assert value is not SUPPLIED
        assert value is not binding
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert FOLLOWING not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    owner.close()
    peer.close()
