"""Bounded serving retained source span input witnesses
(objective 014, PAR-014-SERVING-RETAINED-SOURCE-INPUT-A).

Connects the genuine body-free retained-span serving input to the
existing historical source route under the original absolute end:
the ordinary synthetic test socket carries the exact registered
span route through the actual accepted input owner
(``private_online_serving_input.read_online_serving_input``), and
the new operation passes the same revision, span, server request
identity and original end to the existing historical source route
(``private_online_source_route.read_historical_source_route``),
whose current source-read admission, retained snapshot and
original-byte proof, terminal check and bounded span wire remain
the output authority.  The focused witnesses reuse the reviewed
retained source test setup of ``test_private_citation_source`` and
the registered address, historical pin and policy world setups of
the reviewed lanes directly: the genuine witness observes one
fresh source-read authorization, the complete verified original
excerpt with its original anchor in the exact staged document, the
owned cleanup and the terminal decision, with the input owner's
ownership of the following bytes preserved (the operation reads
no stream byte); the bounded controls for a foreign or incomplete
input, another route, a mismatched original end and an
inconsistent body-free shape stop before source dispatch with the
established safe fixed refusal and zero source work; a retained
address miss and a currently denied source keep the same existing
no-bytes outcome; a terminal policy change in the existing source
owner withholds the staged span; and the established definite
deadline and malformed trusted setup results are preserved.  All
synthetic and offline: the owned synthetic setup is the only
execution; no canonical, live, supplied-policy or service resource
is touched and no production hook is added.  Baseline NOT_RUN.
DHA NONE.
"""

import dataclasses
import inspect
import json
import socket
import sys
import time
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    SUPPLIED,
    _documents,
    _forbidden_session,
    _install_policy_world,
    _owners,
    _publish_selection,
    _read_trace,
    cited_world,  # noqa: F401
    v2,
)
from test_private_online_source_span_admission import (  # noqa: E402
    _cycles,
    _registered_address,
)
from test_private_online_historical_source_pin import (  # noqa: E402
    _advanced,
    _counting_full_loads,
    _world_setup,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    readback,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_raw_snapshot_directory_composition import (  # noqa: F402
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_online_http_envelope as hpe,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_route as psor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_wire as ssw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_input as sio,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_request_handoff as hsrf,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_source_span as ssin,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_source_read as prs,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)

_WORKTREE = Path(__file__).resolve().parents[2]

REQUEST_ID = "request-014-serving-span"
CEILING = 1048576
HEAD_BOUND = 8192
READ_BOUND = 1024
BODY_CEILING = 4096

SPAN_REVISION = "sha256:" + "ab" * 32
SPAN_ID = "cd" * 32
AUTH = b"Bearer " + SUPPLIED


# -- shared retained world setup -------------------------------------------


def _owner_setup(w, tmp_path, monkeypatch):
    # The shared prefix of every world witness: the locked
    # synthetic world, the real registered source address and the
    # actual selection advance to a different snapshot beside the
    # admitted retained target - with no admission at all: the
    # entry under test owns the one real fresh admission.
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        legacy_reads,
    ) = _world_setup(w, tmp_path, monkeypatch)
    excerpt, pack, owner, binding = _registered_address(
        w, da, root_a, final_a, owner_a, reader)
    assert counts == _cycles(1)
    reads = _read_trace(w, monkeypatch)
    final_b, advanced = _advanced(w, da, db, root_a)
    return (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    )


def _capturing_admissions(monkeypatch):
    # Capture the entry's real fresh admissions without adding any
    # observation, delegating to the real pre-acquisition entry.
    admissions = []
    real_admit = psr.admit_source_span

    def capturing_admit(*args, **kwargs):
        admission = real_admit(*args, **kwargs)
        admissions.append(admission)
        return admission

    monkeypatch.setattr(psr, "admit_source_span", capturing_admit)
    return admissions


def _counting_owner_closes(monkeypatch):
    # Observe each owned pin close at its real completion point,
    # delegating to the real close and recording the actual state
    # around it.
    closes = []
    real_close = pin._Capture.close

    def counting_close(self):
        pre = self.state
        try:
            real_close(self)
        except BaseException:
            closes.append((pre, self.state))
            raise
        closes.append((pre, self.state))

    monkeypatch.setattr(pin._Capture, "close", counting_close)
    return closes


def _pin_start_reads(da):
    # The source-only pin start's verified original reads on the
    # declared revision only.
    return [
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
    ]


def _opener_reads(da, size):
    # The historical opener's verified original reads on the
    # declared revision only.
    return [
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, size),
    ]


def _expected_wire_payload(da, selector, final_a):
    # The exact complete wire document of the exact released span
    # under the exact request identity: the ceiling it occupies,
    # byte for byte.
    return json.dumps({
        "request_id": REQUEST_ID,
        "snapshot_id": final_a,
        "document_id": DOC_ID,
        "revision_id": da["revision"].revision_id,
        "excerpt": da["block"].text[selector.start:selector.end],
        "source_span": {
            "block_id": da["block"].block_id,
            "start": selector.start,
            "end": selector.end,
            "anchor": da["block"].anchor,
        },
    }, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _observing_wire(monkeypatch, da, selector, final_a, on_staged):
    # Observe the genuine wire staging call returning the complete
    # bytes, delegating to the real wire and running the bounded
    # control at the real staging point.  No assertion runs inside
    # the wrapper: an assertion there would be swallowed by the
    # entry's own fixed failure results, so the recorded staged
    # values are asserted after the call.
    staged = []
    real_wire = ssw.stage_source_span_wire

    def observing_wire(*args, **kwargs):
        out = real_wire(*args, **kwargs)
        staged.append(out)
        on_staged()
        return out

    monkeypatch.setattr(ssw, "stage_source_span_wire", observing_wire)
    return staged


def _fixed_refused(result):
    # One fixed content-free refusal of the bounded source span
    # read: no source bytes and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


# -- the ordinary synthetic test socket and the input owner -----------------


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _head(method, target, fields):
    raw = (method + " " + target + " HTTP/1.1\r\n").encode("ascii")
    for name, value in fields:
        raw += name + b": " + value + b"\r\n"
    return raw + b"\r\n"


def _span_head(target, auth):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _head("GET", target, fields)


def _span_target(revision_id, span_id):
    return "/v1/sources/%s/spans/%s" % (revision_id, span_id)


def _input_call(owner, reader, *, end):
    # The actual accepted input owner over the test-owned
    # connected stream, under the one original absolute end.
    return sio.read_online_serving_input(
        owner,
        end=end,
        head_bound_bytes=HEAD_BOUND,
        read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=BODY_CEILING,
        request_id=REQUEST_ID,
        reader=reader,
        max_result_count=2,
        supported_retrieval_modes=frozenset({"hybrid"}),
        supported_response_languages=frozenset({"en"}),
    )


def _op_call(handoff, *, request_id=REQUEST_ID, byte_ceiling=CEILING,
             end, reader=None, address_owner=None, originals=None,
             derived=None, store_root=None, owners=None, grants=None,
             template_id=None, policy=None, policy_observation=None):
    return ssin.read_online_serving_source_span(
        handoff, address_owner, originals, derived, store_root, reader,
        request_id=request_id, byte_ceiling=byte_ceiling, end=end,
        owners=owners, grants=grants, restrictions=None,
        template_id=template_id, policy=policy,
        policy_observation=policy_observation,
    )


def _spy_route(monkeypatch, calls):
    # Count every dispatch of the existing historical source route
    # through the module attribute the entry resolves at call
    # time, delegating to the real route.
    real = psor.read_historical_source_route

    def spy(*args, **kwargs):
        calls.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(psor, "read_historical_source_route", spy)


def _assert_refused(exc):
    assert type(exc) is pra.OnlineRouteRefused
    assert str(exc) == "online route request refused"
    assert exc.reason == pra._REFUSED
    assert exc.field is None
    assert exc.__cause__ is None
    assert exc.__context__ is None


def _span_envelope(route=hpe.HTTPRouteKind.RETAINED_SPAN,
                   revision_id=SPAN_REVISION, span_id=SPAN_ID,
                   method="GET", image_id=None, body_length=None):
    return hpe.AdmittedHTTPEnvelope(
        route=route, method=method, revision_id=revision_id,
        span_id=span_id, image_id=image_id, body_length=body_length)


def _nominal_span_handoff(end, **over):
    fields = dict(
        envelope=_span_envelope(),
        end=end,
        route_admission=None,
        consumed_prefix_bytes=0,
        supplied_form=SUPPLIED,
        unconsumed_suffix=b"",
    )
    fields.update(over)
    return sio.ServingInputHandoff(**fields)


def _absent_slot_handoff(member):
    # The nominal handoff with one owned slot member removed: the
    # exact admitted member is no longer observable.
    handoff = _nominal_span_handoff(1.0)
    object.__delattr__(handoff, member)
    return handoff


def _absent_envelope_slot_handoff(member):
    # The nominal handoff whose admitted envelope has one owned
    # slot member removed: the exact admitted member is no longer
    # observable.
    envelope = _span_envelope()
    object.__delattr__(envelope, member)
    return _nominal_span_handoff(1.0, envelope=envelope)


# -- fixed vocabulary and API surface ----------------------------------------


def test_module_origin_and_public_surface():
    # This lane's product module at its exact path in this
    # worktree, with the closed public surface and the exact
    # parameter order.
    assert ssin.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_serving_source_span.py")
    assert ssin.__all__ == ("read_online_serving_source_span",)
    params = list(inspect.signature(
        ssin.read_online_serving_source_span).parameters)
    assert params == [
        "handoff", "address_owner", "originals", "derived",
        "store_root", "reader", "request_id", "byte_ceiling",
        "end", "owners", "grants", "restrictions", "template_id",
        "policy", "runtime", "policy_observation",
    ]


# -- the bounded controls before source dispatch ----------------------------


@pytest.mark.parametrize(
    "handoff",
    [
        pytest.param(object(), id="foreign-object"),
        pytest.param({"envelope": None}, id="foreign-dict"),
        pytest.param(types.SimpleNamespace(
            envelope=_span_envelope(), end=1.0),
            id="lookalike-namespace"),
        pytest.param(hsrf.ServingRequestHandoff(
            _span_envelope(), 1.0, None, 0),
            id="direct-handoff-type"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope="not-an-envelope"),
            id="foreign-envelope"),
        pytest.param(_nominal_span_handoff(1.0, envelope=
            types.SimpleNamespace(
                route=hpe.HTTPRouteKind.RETAINED_SPAN,
                revision_id=SPAN_REVISION, span_id=SPAN_ID,
                body_length=None)),
            id="lookalike-envelope"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(
                revision_id="sha256:" + "z" * 64)),
            id="malformed-revision"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(span_id="z" * 64)),
            id="malformed-span"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(
                route=hpe.HTTPRouteKind.SEARCH, revision_id=None,
                span_id=None, body_length=7)),
            id="search-route"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(
                route=hpe.HTTPRouteKind.REVISION, span_id=None)),
            id="revision-route"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(
                route=hpe.HTTPRouteKind.IMAGE, revision_id=None,
                span_id=None)),
            id="image-route"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(body_length=7)),
            id="declared-body-on-body-free"),
        pytest.param(_nominal_span_handoff(
            1.0, route_admission=object()),
            id="present-route-admission"),
        pytest.param(_nominal_span_handoff(
            1.0, consumed_prefix_bytes=1),
            id="positive-consumed-prefix"),
        pytest.param(_nominal_span_handoff(
            1.0, consumed_prefix_bytes=0.0),
            id="float-consumed-prefix"),
        pytest.param(_nominal_span_handoff(
            1.0, consumed_prefix_bytes=False),
            id="bool-consumed-prefix"),
        pytest.param(_nominal_span_handoff(
            1.0, unconsumed_suffix="not-bytes"),
            id="non-bytes-suffix"),
        pytest.param(_nominal_span_handoff(
            1.0, supplied_form="not-bytes"),
            id="non-bytes-supplied-form"),
        pytest.param(_nominal_span_handoff(7), id="int-handoff-end"),
        pytest.param(_nominal_span_handoff(float("nan")),
                     id="nan-handoff-end"),
        pytest.param(_absent_slot_handoff("supplied_form"),
                     id="absent-supplied-form-slot"),
        pytest.param(_absent_envelope_slot_handoff("method"),
                     id="absent-envelope-method-slot"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(method="POST")),
            id="inconsistent-route-method"),
        pytest.param(_nominal_span_handoff(
            1.0, envelope=_span_envelope(
                image_id="fixture-image")),
            id="unrelated-image-field"),
    ],
)
def test_foreign_incomplete_or_inconsistent_input_stops_before_dispatch(
        handoff, monkeypatch):
    # A foreign or incomplete input, an unobserved admitted
    # member, an inconsistent admitted shape, another route, or a
    # mismatched body-free shape: the established safe fixed
    # refusal before source dispatch, with zero source work.
    calls = []
    _spy_route(monkeypatch, calls)
    end = time.monotonic() + 5.0
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _op_call(handoff, end=end)
    _assert_refused(exc.value)
    assert calls == []


@pytest.mark.parametrize(
    "handoff_end,caller_end",
    [
        pytest.param(0.001, 0.0, id="handoff-end-ahead"),
        pytest.param(0.0, 0.001, id="handoff-end-behind"),
        pytest.param(0.0, float("inf"), id="non-finite-caller-end"),
        pytest.param(float("inf"), float("inf"),
                     id="non-finite-pair"),
    ],
)
def test_mismatched_original_end_stops_before_dispatch(
        handoff_end, caller_end, monkeypatch):
    # A mismatched original end - the handoff's end different from
    # the trusted caller's original end, or a non-finite end on
    # either side: the established safe fixed refusal before
    # source dispatch, with zero source work.
    calls = []
    _spy_route(monkeypatch, calls)
    base = time.monotonic() + 5.0
    handoff = _nominal_span_handoff(base + handoff_end)
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _op_call(handoff, end=base + caller_end)
    _assert_refused(exc.value)
    assert calls == []


def test_definite_deadline_and_malformed_setup_keep_established_results(
        monkeypatch):
    # The established fixed results of the existing route through
    # the operation: the definite observed crossing of the one
    # original end before any work keeps the established fixed
    # result carrying the exact admitted request identity, and a
    # malformed trusted setup - an original end beyond the existing
    # whole-request ceiling, a non-positive transport byte ceiling
    # or a malformed request identity - keeps the content-free
    # failure, while a malformed caller end keeps the boundary's
    # established safe fixed refusal before source dispatch.
    calls = []
    _spy_route(monkeypatch, calls)
    # The definite observed crossing of the one original end
    # before any work: the established fixed result.
    end = time.monotonic() - 5.0
    result = _op_call(_nominal_span_handoff(end), end=end)
    assert type(result) is psor.OnlineSourceRouteResult
    assert result.request_id == REQUEST_ID
    assert result.status == psor.STATUS_DEADLINE_EXPIRED
    assert result.payload == b""
    assert calls == [1]
    # The original end beyond the existing whole-request ceiling:
    # the content-free failure.
    over = time.monotonic() + 100000.0
    result = _op_call(_nominal_span_handoff(over), end=over)
    assert result.status == psor.STATUS_ROUTE_FAILED
    assert result.request_id == REQUEST_ID
    assert result.payload == b""
    assert calls == [1, 1]
    # The non-positive transport byte ceiling: the content-free
    # failure.
    end = time.monotonic() + 5.0
    result = _op_call(_nominal_span_handoff(end), end=end,
                      byte_ceiling=0)
    assert result.status == psor.STATUS_ROUTE_FAILED
    assert result.request_id == REQUEST_ID
    assert result.payload == b""
    assert calls == [1, 1, 1]
    # The malformed request identity: the content-free failure with
    # the fixed empty value.
    result = _op_call(_nominal_span_handoff(end), end=end,
                      request_id="")
    assert result.status == psor.STATUS_ROUTE_FAILED
    assert result.request_id == ""
    assert result.payload == b""
    assert calls == [1, 1, 1, 1]
    # The malformed caller end: the boundary's established safe
    # fixed refusal before source dispatch.
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _op_call(_nominal_span_handoff(end), end=7)
    _assert_refused(exc.value)
    assert calls == [1, 1, 1, 1]


def test_source_dispatch_interruption_clears_the_owned_input_reference(
        monkeypatch):
    # A non-Exception interruption during the existing source
    # dispatch propagates by identity, the enclosing caller keeps
    # the original handoff and its exact converted supplied form,
    # and the release entry's own frame no longer retains either
    # reference after the dispatch unwinds.
    end = time.monotonic() + 10.0
    handoff = _nominal_span_handoff(end)
    supplied = handoff.supplied_form
    interruption = KeyboardInterrupt()

    def interrupting_route(*_args, **_kwargs):
        raise interruption

    monkeypatch.setattr(
        psor, "read_historical_source_route", interrupting_route)
    with pytest.raises(KeyboardInterrupt) as caught:
        _op_call(handoff, end=end)
    assert caught.value is interruption
    # The caller retains the original handoff and its exact
    # converted supplied form.
    assert handoff.supplied_form is supplied
    # The release entry's own frame after the dispatch unwinds:
    # no retained reference to the handoff or the synthetic
    # converted form.
    seen = []
    trace = caught.value.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code is (
                ssin.read_online_serving_source_span.__code__):
            seen.extend(trace.tb_frame.f_locals.values())
        trace = trace.tb_next
    assert seen
    for value in seen:
        assert value is not handoff
        assert value is not supplied


# -- the genuine joined witness ---------------------------------------------


def test_serving_span_input_releases_exact_retained_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    setup_reads = reads[:]
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        extra = b"following-bytes-beyond-the-current-request"
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        # The ordinary synthetic test socket carries the exact
        # registered span route through the actual accepted input
        # owner, with the exact converted supplied form and the
        # following bytes retained for the enclosing owner.
        peer.sendall(_span_head(
            _span_target(binding.revision_id, binding.span_id),
            AUTH) + extra)
        handoff = _input_call(owner_sock, reader, end=end)
        assert handoff.envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
        assert handoff.envelope.revision_id == binding.revision_id
        assert handoff.envelope.span_id == binding.span_id
        assert handoff.envelope.body_length is None
        assert handoff.end == end
        assert handoff.route_admission is None
        assert handoff.consumed_prefix_bytes == 0
        assert handoff.supplied_form == SUPPLIED
        assert handoff.unconsumed_suffix == extra
        # The body-free input phase performs no current policy or
        # source-store work.
        assert counts == setup
        assert reads == setup_reads
        # The input owner's ownership of the following bytes is
        # preserved through the operation: it reads no stream byte.
        recv_calls = []
        real_recv = socket.socket.recv

        def counting_recv(self, *args, **kwargs):
            recv_calls.append(1)
            return real_recv(self, *args, **kwargs)

        monkeypatch.setattr(socket.socket, "recv", counting_recv)
        # The new operation passes the same revision, span, server
        # request identity and original end to the existing
        # historical source route.
        result = _op_call(
            handoff, end=end, reader=reader, address_owner=owner,
            originals=da["store"], derived=da["derived"],
            store_root=str(root_a), owners=_owners(da),
            grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        entry_closes = list(closes)
        # One fresh source-read authorization: the single real
        # fresh admission cycle over the registered address, bound
        # to the exact registered selector, the actual former
        # selected snapshot and the one original absolute end.
        assert len(admissions) == 1
        admission = admissions[0]
        selector = pack._registry.pack.selectors[0]
        assert type(admission) is psr.SourceSpanAdmission
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        assert admission.authorization._end == end
        assert admission.authorization._invalid is False
        # The released route result: the exact admitted request
        # identity, the fixed safe status and the complete staged
        # bytes of the exact released span.
        assert type(result) is psor.OnlineSourceRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psor.STATUS_SUCCESS
        # The staged bytes are the complete verified original
        # excerpt with its original anchor: the exact public field
        # set of the exact registered original excerpt after the
        # current selection advances.
        assert result.payload == _expected_wire_payload(
            da, selector, final_a)
        document = json.loads(result.payload)
        expected_excerpt = da["block"].text[selector.start:selector.end]
        assert document["excerpt"] == expected_excerpt
        # The exact native bytes: the literal excerpt is a verbatim
        # substring of the original file bytes.
        assert expected_excerpt.encode("utf-8") in w["raw"]
        assert document["source_span"]["anchor"] == da["block"].anchor
        # The full release profile of the composition: all
        # selected rereads of the same one sources:read cycle, no
        # new current authorization cycle.
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 9,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The full release profile's verified original reads on
        # the declared revision only.
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == setup_reads + release_reads
        # The two genuine protected full loads of the source-only
        # pin start.
        assert loads["full"] == 2
        # The actual close before usable release: the owned pin is
        # closed exactly once, at its real completion, before the
        # staged bytes are released.
        assert entry_closes == [("ACTIVE", "CLOSED")]
        # The operation read nothing from the accepted stream, and
        # the remaining buffered bytes still stay with the handoff
        # for the enclosing owner.
        assert recv_calls == []
        assert handoff.unconsumed_suffix == extra
        # No public route or original-span publication: the current
        # selection is still the actual advance, unchanged.
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
        owner_sock.close()
        peer.close()
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_retained_address_miss_and_denied_share_the_no_bytes_result(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    # A fresh policy admitting only the identical-content newer
    # peer: the two revisions share the one verified blob, but the
    # current admission carries only the newer revision/scope pair,
    # so the registered old-revision address is currently denied.
    _, _, new_reader, new_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-newer-only",
        versions=("1", "2"),
        documents=_documents(w["worlds"], (1,)),
    )
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        before = len(reads)
        end = time.monotonic() + 20.0
        # The retained address miss: the same bounded revision
        # through the real input owner with a validly shaped but
        # unregistered span ID.
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        peer.sendall(_span_head(
            _span_target(binding.revision_id, "f" * 64), AUTH))
        miss_handoff = _input_call(owner_sock, reader, end=end)
        assert miss_handoff.envelope.span_id == "f" * 64
        assert miss_handoff.supplied_form == SUPPLIED
        miss = _op_call(
            miss_handoff, end=end, reader=reader, address_owner=owner,
            originals=da["store"], derived=da["derived"],
            store_root=str(root_a), owners=_owners(da),
            grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        owner_sock.close()
        peer.close()
        # The lookup miss performs no current policy or source-
        # store read at all: the one attempted admission is itself
        # the fixed refusal, no pin acquisition and no original
        # work, so the original reader's counters stay exactly at
        # the setup.
        assert counts == setup
        # The currently denied source: the registered span through
        # the real input owner, admitted under the fresh reader
        # whose current selection carries only the newer peer.
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        peer.sendall(_span_head(
            _span_target(binding.revision_id, binding.span_id), AUTH))
        denied_handoff = _input_call(owner_sock, reader, end=end)
        assert denied_handoff.envelope.span_id == binding.span_id
        assert denied_handoff.supplied_form == SUPPLIED
        denied = _op_call(
            denied_handoff, end=end, reader=new_reader,
            address_owner=owner, originals=da["store"],
            derived=da["derived"], store_root=str(root_a),
            owners=_owners(da), grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        entry_closes = list(closes)
        owner_sock.close()
        peer.close()
        # The two outcomes share the same existing no-bytes
        # outcome: the exact admitted server request identity, the
        # non-disclosing source result and no prospective source
        # bytes.
        assert type(miss) is psor.OnlineSourceRouteResult
        assert type(denied) is psor.OnlineSourceRouteResult
        assert dataclasses.asdict(miss) == dataclasses.asdict(denied)
        assert miss.request_id == REQUEST_ID
        assert miss.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert miss.payload == b""
        # The denied admission's effects are bounded by the fresh
        # reader's own counting: one genuine admission cycle, no
        # verified read, no pin acquisition.
        assert new_counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [("sources:read",)],
        }
        assert len(admissions) == 2
        _fixed_refused(admissions[0])
        _fixed_refused(admissions[1])
        assert loads["full"] == 0
        assert reads[before:] == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_terminal_policy_change_withholds_the_staged_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        selector = pack._registry.pack.selectors[0]
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        peer.sendall(_span_head(
            _span_target(binding.revision_id, binding.span_id), AUTH))
        handoff = _input_call(owner_sock, reader, end=end)
        assert handoff.supplied_form == SUPPLIED
        # The current selection changes under the original reader's
        # trusted root at the actual release boundary: the next
        # generation of the selection record over the same installed
        # policy, so the captured selection bytes no longer match -
        # published after the genuine wire staging call returned
        # the complete bytes and the actual pin close, before the
        # entry's terminal observation.
        staged = _observing_wire(
            monkeypatch, da, selector, final_a,
            on_staged=lambda: _publish_selection(root, 2, payload))
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _op_call(
            handoff, end=end, reader=reader, address_owner=owner,
            originals=da["store"], derived=da["derived"],
            store_root=str(root_a), owners=_owners(da),
            grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        entry_closes = list(closes)
        owner_sock.close()
        peer.close()
        # The withdrawal took effect after the real byte staging
        # and the actual close: the genuine wire staging call
        # returned the complete bytes and the owned pin closed, but
        # the terminal observation observed the changed selection,
        # latched the factory-owned authority and withheld the
        # staged span behind the same non-disclosing source result.
        assert type(result) is psor.OnlineSourceRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert result.payload == b""
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert staged[0].kind == ssw.KIND_STAGED
        assert staged[0].payload == _expected_wire_payload(
            da, selector, final_a)
        assert len(admissions) == 1
        admission = admissions[0]
        assert len(calls) == 8
        assert all(c is admission.authorization for c in calls)
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 9,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads
        assert loads["full"] == 2
        assert entry_closes == [("ACTIVE", "CLOSED")]
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
