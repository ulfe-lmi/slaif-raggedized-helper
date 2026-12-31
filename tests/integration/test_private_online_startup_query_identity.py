"""Bounded startup CPU query identity check witnesses over the
resident query encoder owner (objective 014,
PAR-014-STARTUP-QUERY-IDENTITY-A).

Offline and fully synthetic: the resident CPU query encoder is the
existing real owner over the manifest-verified locked synthetic
fixture tree of ``test_cpu_embedding_backend`` under a private
disposable scratch root, with the native tokenizer and CPU worker
boundaries controlled in-process exactly as the retained query
embedding unit world does, and the admitted request admission is a
real factory-produced ``PolicyRequestAdmission`` over the attributed
009-z supplied-policy fixture pattern re-derived test-locally.
Witnesses the bounded startup identity check confirming the exact
observed session declaration claimed from the validated retained
product once under the trusted exact finite original observation
end, with zero encoding, model dispatch, request admission and
encoder close work, the caller-owned encoder left available for
normal use, and the bounded controls: the foreign or spent end
refused before session work, the wrong embedding space, definition,
query policy or execution identity, the source artifact read fault,
the busy custody, the closed encoder, the final clock crossing and
the confirmation-construction cutoff keeping the existing fixed
content-free refusal stable with borrowed custody released, the
interruption identity preserved, and the same validated test world
keeping the existing admitted request path under its own original
deadline.  Baseline NOT_RUN. DHA NONE.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_cpu_embedding_backend import make_tree  # noqa: E402
from test_isolated_cpu_embedding import (FIXED_CLOCK_START,  # noqa: E402
                                         FixedClock)

from slaif_raggedized_helper import (  # noqa: E402
    cpu_embedding_worker as cpu,
    embedding_space,
    embedding_tokenizer as tokenizer,
    native_tokenizers,
    private_policy_capture as capture,
    private_policy_payload as payload_install,
    private_policy_request as ppr,
    query_embedding as q,
)

# Attributed re-derivation of the 009-z current-view lane fixture
# (tests/unit/test_private_policy_request.py; used by
# tests/integration/test_guarded_encoder_transport_composition.py):
# the exact supplied-policy wire, installation and attributed atomic
# selection publication, test-locally.  Never a product resource.
_MAGIC = b"slaif-supplied-policy-view-v1\n"
_SELECTION = "current-policy.json"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43 synthetic bytes
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("one", "two")
VERSIONS = ("v1",)
LABELS = ("secret",)
PRINCIPAL = (PRINCIPAL_ID, VERIFIER, OPERATIONS, CORPORA, VERSIONS, LABELS)
_DOCUMENTS = (
    (
        "doc-one",
        (
            (
                "sha256:" + hashlib.sha256(b"revision-one").hexdigest(),
                hashlib.sha256(b"scope-one").hexdigest(),
            ),
        ),
    ),
)


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def _encode_principal(principal_id, verifier, operations, corpora, versions,
                      labels):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def _encode_policy(principals, documents):
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(_encode_principal(*principal))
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
            "kind": "slaif-current-policy-selection-v1",
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _publish_selection(root, generation, payload):
    # Trusted-writer fixture role: one atomic selected-record
    # publication.
    root = Path(root)
    repl = root.parent / ("swap-" + str(generation) + ".json")
    fd = os.open(str(repl), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(
            fd,
            _render_selection(
                generation, len(payload), hashlib.sha256(payload).hexdigest()
            ),
        )
    finally:
        os.close(fd)
    os.chmod(str(repl), 0o400)
    os.replace(str(repl), str(root / _SELECTION))


def _install_policy(tmp_base, name, documents):
    payload = _encode_policy([PRINCIPAL], documents)
    policy_root = Path(tmp_base) / name
    policy_root.mkdir(mode=0o700)
    os.chmod(str(policy_root), 0o700)
    receipt = payload_install.install_policy_payload(
        payload, directory=str(policy_root), deadline_ms=30000
    )
    assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
    _publish_selection(policy_root, 1, payload)
    return policy_root, payload


def _policy_reader(tmp_path):
    # The real operator-owned reader over the installed attributed
    # publication.
    root, _payload = _install_policy(tmp_path, "policy", _DOCUMENTS)
    return capture.PolicyCaptureReader(str(root))


def _startup_world(tmp_path, monkeypatch):
    # The same validated controlled real-session world of the
    # retained query embedding unit suite: the manifest-verified
    # locked synthetic fixture tree, the placeholder runtime and
    # the in-process controlled native/CPU delegation boundaries.
    _, raw, inv, definition, token = make_tree(tmp_path / "tree")
    runtime = native_tokenizers.Runtime(Path("/runtime"), Path("/packages"),
                                        "python3.12")
    calls = []

    class Native:
        # Controlled delegation boundary: the native tokenizer
        # session child.
        def __init__(self, token_definition, native_runtime):
            self._policy = tokenizer.Policy()
            self._definition = token_definition
            self._child = None
            self._deadline = time.monotonic() + 600
            self._calls = 0
            self._input = 0
            self._output = 0

        def encode(self, text):
            calls.append("native")
            d = self._definition
            digest = hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True,
                           separators=(",", ":")).encode()
            ).hexdigest()
            return tokenizer.TokenIDReceipt(
                (1, 2), 2, d.sha256, d.backend_version, d.role,
                d.model_revision, d.preprocessing, digest, "a" * 32)

        def close(self):
            calls.append("native-close")

    class Worker:
        # Controlled delegation boundary: the CPU embedding worker
        # child.
        vocab_size = 20
        _child = None

        def __init__(self, manifest_bytes, path, definition, token_definition,
                     inventory, cpu_runtime, policy):
            self.space = embedding_space.admit(
                manifest_bytes, path, definition, token_definition, inventory)
            self.policy = policy
            self.profile = "a" * 64
            self.code_fingerprint = "b" * 64
            self.policy_fingerprint = cpu._policy_identity(policy)

        def forward_cls(self, rows):
            calls.append("forward")
            return ((1.0,) + (0.0,) * 1023,)

        def close(self):
            calls.append("worker-close")

    monkeypatch.setattr(tokenizer, "TokenIDSession", Native)
    monkeypatch.setattr(cpu, "CPUEmbeddingWorker", Worker)
    encoder = q.ResidentQueryEncoder(raw, tmp_path / "tree", definition, token,
                                     inv.inventory_id, runtime, runtime)
    encoder.__enter__()
    s = encoder.cleanup_owner
    assert s._state == "open" and encoder._state == "open"
    assert s.execution_record == s._record_snapshot
    assert s.execution_fingerprint == s._fingerprint_snapshot
    assert s._identity == s._worker_identity()
    return encoder, s, calls


def _expected_tuple(s):
    # The exact observed session declaration of the validated
    # retained product, in the existing downstream declaration
    # order.
    return (s.space.space_id, s.definition.fingerprint(), q._POLICY_DIGEST,
            s.execution_fingerprint[7:])


def test_startup_check_confirms_the_exact_observed_declaration_once(
        tmp_path, monkeypatch):
    # The positive synthetic fixture: the existing resident CPU
    # query encoder opened over the validated retained product and
    # the exact observed session declaration claimed from it; the
    # compatibility check admits it once under the original end and
    # leaves the caller-owned encoder available for normal use,
    # tracing zero encoding, model dispatch, request admission and
    # encoder close work from the check.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    reader = _policy_reader(tmp_path)
    admission = ppr.request_current_view(reader, SUPPLIED, deadline_ms=30000)
    assert type(admission) is ppr.PolicyRequestAdmission
    real_read = capture.PolicyCaptureReader.read_selection
    reads = []

    def counting(self):
        reads.append(1)
        return real_read(self)

    monkeypatch.setattr(capture.PolicyCaptureReader, "read_selection",
                        counting)
    expected = _expected_tuple(s)
    end = time.monotonic() + 30.0
    confirmed = encoder._check_startup_identity(end, expected)
    assert type(confirmed) is q.QueryIdentityConfirmed
    assert (confirmed.space_id, confirmed.definition_fingerprint,
            confirmed.query_policy_id, confirmed.execution_fingerprint) \
        == expected
    # Zero encoding, model dispatch, request admission and encoder
    # close work from the compatibility check.
    assert calls == []
    assert reads == []
    assert encoder._state == "open" and s._state == "open"
    # The caller-owned encoder stays available for normal use: the
    # existing admitted request check and the ordinary encode path
    # both run unchanged on the same opened session.
    encoder._check_declared_identities((expected,), admission)
    result = encoder._encode_expected_identity("hello", expected)
    assert type(result) is q.QueryEmbedding
    assert result.execution_fingerprint == "sha256:" + expected[3]
    assert result.query_policy_id == expected[2]
    assert calls == ["native", "forward"]
    assert reads == []
    assert encoder._state == "open" and s._state == "open"


@pytest.mark.parametrize("end", [None, True, b"x", 30, "1.0", float("nan"),
                                 float("inf")],
                         ids=("none", "bool", "bytes", "int", "str", "nan",
                              "inf"))
def test_foreign_end_refused_before_session_work(tmp_path, monkeypatch, end):
    # The foreign end - never the exact finite float - is refused
    # before any custody or session work, the existing fixed
    # content-free refusal staying stable, and the same trusted end
    # still confirms afterwards.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    with pytest.raises(q.QueryRefused, match="refused") as caught:
        encoder._check_startup_identity(end, expected)
    assert str(caught.value) == "query encoder refused"
    assert calls == []
    assert encoder._state == "open" and s._state == "open"
    assert type(encoder._check_startup_identity(time.monotonic() + 30.0,
                                                expected)) \
        is q.QueryIdentityConfirmed


def test_spent_end_refused_before_session_work(tmp_path, monkeypatch):
    # The spent end - the observed clock already at or past the
    # trusted original observation end - is refused before any
    # session work with no confirmation released, and the encoder
    # stays available for the unspent end.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    now = time.monotonic()
    for end in (now, now - 1.0):
        with pytest.raises(q.QueryRefused, match="refused"):
            encoder._check_startup_identity(end, expected)
        assert calls == []
        assert encoder._state == "open" and s._state == "open"
    assert type(encoder._check_startup_identity(time.monotonic() + 30.0,
                                                expected)) \
        is q.QueryIdentityConfirmed


@pytest.mark.parametrize("expected", [None, True, "x", ["a" * 64] * 4,
                                      ("a" * 64,) * 3,
                                      ("a" * 64, "b" * 64, "c" * 64,
                                       "d" * 64),
                                      ("g" * 64, "sha256:" + "a" * 64,
                                       "c" * 64, "d" * 64)],
                         ids=("none", "bool", "str", "list", "short",
                              "no-definition-prefix", "non-hex"))
def test_foreign_declaration_refused_before_session_work(
        tmp_path, monkeypatch, expected):
    # The foreign declaration shape - not the exact four-field
    # trusted string tuple - is refused by the existing identity
    # grammar before the session comparison, content-free, with the
    # encoder left available for the exact declaration.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    with pytest.raises(q.QueryRefused, match="refused") as caught:
        encoder._check_startup_identity(time.monotonic() + 30.0, expected)
    assert str(caught.value) == "query encoder refused"
    assert calls == []
    assert encoder._state == "open" and s._state == "open"
    assert type(encoder._check_startup_identity(time.monotonic() + 30.0,
                                                _expected_tuple(s))) \
        is q.QueryIdentityConfirmed


@pytest.mark.parametrize("field", [0, 1, 2, 3],
                         ids=("space", "definition", "policy", "execution"))
def test_wrong_identity_field_refused_and_owner_stays_available(
        tmp_path, monkeypatch, field):
    # The wrong embedding space, definition, query policy or
    # execution identity keeps the existing fixed content-free
    # refusal: the genuine identity comparison runs under the
    # session, no session encode occurs, the refusal is stable and
    # echoes no declared content, and the caller-owned encoder
    # stays available - a retried exact declaration still confirms.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = list(_expected_tuple(s))
    if field == 0:
        expected[0] = ("c" if expected[0][0] != "c" else "d") + expected[0][1:]
    elif field == 1:
        expected[1] = "sha256:" + "f" * 64
    elif field == 2:
        expected[2] = "f" * 64
    else:
        expected[3] = expected[3][:-1] + ("0" if expected[3][-1] != "0"
                                          else "1")
    wrong = tuple(expected)
    assert wrong != _expected_tuple(s)
    end = time.monotonic() + 30.0
    with pytest.raises(q.QueryRefused, match="refused") as caught:
        encoder._check_startup_identity(end, wrong)
    assert str(caught.value) == "query encoder refused"
    assert wrong[field] not in str(caught.value)
    assert calls == []
    assert encoder._state == "open" and s._state == "open"
    with pytest.raises(q.QueryRefused, match="refused"):
        encoder._check_startup_identity(end, wrong)
    assert type(encoder._check_startup_identity(end, _expected_tuple(s))) \
        is q.QueryIdentityConfirmed


def test_busy_custody_refused_and_released(tmp_path, monkeypatch):
    # The busy custody - the encoder lock already held - refuses
    # before any session work and releases no custody it never
    # borrowed; the same check confirms once the custody frees.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    end = time.monotonic() + 30.0
    encoder._lock.acquire()
    try:
        with pytest.raises(q.QueryRefused, match="busy or unavailable"):
            encoder._check_startup_identity(end, expected)
        assert calls == []
    finally:
        encoder._lock.release()
    assert type(encoder._check_startup_identity(end, expected)) \
        is q.QueryIdentityConfirmed


def test_closed_encoder_refused_stably(tmp_path, monkeypatch):
    # The closed encoder refuses the startup check with the
    # existing fixed content-free refusal, stable across repeats,
    # and no session work or close is repeated.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    end = time.monotonic() + 30.0
    encoder.close()
    assert encoder._state == "closed"
    assert calls == ["native-close", "worker-close"]
    for _ in range(2):
        with pytest.raises(q.QueryRefused, match="refused"):
            encoder._check_startup_identity(end, expected)
        assert calls == ["native-close", "worker-close"]


def test_final_clock_crossing_refuses_the_confirmation(tmp_path, monkeypatch):
    # The final cutoff: the original observation end crosses after
    # the genuine identity comparison completes, so no
    # confirmation is released, the refusal is the fixed
    # content-free refusal, the session state stays untouched and
    # the borrowed custody is released - the unspent end still
    # confirms.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(time, "monotonic", clock)
    expected = _expected_tuple(s)
    end = FIXED_CLOCK_START + 5.0
    real_identity = s._worker_identity

    def crossing_identity():
        clock.advance(6.0)
        return real_identity()

    s._worker_identity = crossing_identity
    try:
        with pytest.raises(q.QueryRefused, match="refused"):
            encoder._check_startup_identity(end, expected)
        assert calls == []
        assert encoder._state == "open" and s._state == "open"
    finally:
        s._worker_identity = real_identity
    assert type(encoder._check_startup_identity(FIXED_CLOCK_START + 20.0,
                                                expected)) \
        is q.QueryIdentityConfirmed


def test_source_read_fault_stays_content_free_and_owner_available(
        tmp_path, monkeypatch):
    # The ordinary owner read path - the existing source artifact
    # check - can raise OSError; the startup check keeps that
    # ordinary failure behind the fixed content-free refusal with no
    # diagnostic, releases the borrowed custody, and leaves the
    # caller-owned encoder open and available for the trusted end.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    end = time.monotonic() + 30.0
    real_source_hash = q._source_hash

    def fault():
        raise OSError("synthetic source artifact metadata fault")

    monkeypatch.setattr(q, "_source_hash", fault)
    try:
        with pytest.raises(q.QueryRefused, match="refused") as caught:
            encoder._check_startup_identity(end, expected)
        assert str(caught.value) == "query encoder refused"
        assert "metadata fault" not in str(caught.value)
        assert calls == []
        assert encoder._state == "open" and s._state == "open"
        # the borrowed custody is released: the encoder lock is available
        assert encoder._lock.acquire(blocking=False)
    finally:
        encoder._lock.release()
        q._source_hash = real_source_hash
    assert type(encoder._check_startup_identity(time.monotonic() + 30.0,
                                                expected)) \
        is q.QueryIdentityConfirmed


def test_confirmation_construction_cutoff_refuses_before_release(
        tmp_path, monkeypatch):
    # The confirmation-construction cutoff: the original observation
    # end crosses while the fully constructed confirmation is being
    # assembled, so the original end is re-checked immediately before
    # release and no confirmation is emitted; the refusal is the
    # fixed content-free refusal, the borrowed custody is released
    # and the caller-owned encoder stays open and available.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(time, "monotonic", clock)
    expected = _expected_tuple(s)
    end = FIXED_CLOCK_START + 5.0
    real_confirmed = q.QueryIdentityConfirmed

    class CutoffConfirmed(q.QueryIdentityConfirmed):
        def __init__(self, *fields):
            super().__init__(*fields)
            clock.advance(10.0)

    monkeypatch.setattr(q, "QueryIdentityConfirmed", CutoffConfirmed)
    try:
        with pytest.raises(q.QueryRefused, match="refused") as caught:
            encoder._check_startup_identity(end, expected)
        assert str(caught.value) == "query encoder refused"
        assert calls == []
        assert encoder._state == "open" and s._state == "open"
        # the borrowed custody is released: the encoder lock is available
        assert encoder._lock.acquire(blocking=False)
    finally:
        encoder._lock.release()
        q.QueryIdentityConfirmed = real_confirmed
    assert type(encoder._check_startup_identity(FIXED_CLOCK_START + 20.0,
                                                expected)) \
        is q.QueryIdentityConfirmed


def test_interrupt_identity_preserved_and_custody_released(tmp_path,
                                                           monkeypatch):
    # The non-Exception interruption of the genuine identity
    # verification preserves its original identity across the
    # startup check, the borrowed custody is released and the
    # session state stays open.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    end = time.monotonic() + 30.0

    class Uncooperative(BaseException):
        def __setattr__(self, name, value):
            raise RuntimeError("attributes rejected")

    interrupt = Uncooperative()
    real_identity = s._worker_identity

    def fail():
        raise interrupt

    s._worker_identity = fail
    try:
        with pytest.raises(Uncooperative) as caught:
            encoder._check_startup_identity(end, expected)
        assert caught.value is interrupt
    finally:
        s._worker_identity = real_identity
    assert calls == []
    assert encoder._state == "open" and s._state == "open"
    assert type(encoder._check_startup_identity(end, expected)) \
        is q.QueryIdentityConfirmed


def test_admitted_request_path_keeps_its_own_original_deadline(
        tmp_path, monkeypatch):
    # The same validated test world keeps the existing admitted
    # request path and its original deadline semantics: the
    # admitted check is bound to the admission's own original end,
    # never to the startup observation end, and crossing the
    # admission's end while the startup end still stands refuses
    # only the admitted path.
    encoder, s, calls = _startup_world(tmp_path, monkeypatch)
    reader = _policy_reader(tmp_path)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(time, "monotonic", clock)
    admission = ppr.request_current_view(reader, SUPPLIED, deadline_ms=30000)
    assert type(admission) is ppr.PolicyRequestAdmission
    expected = _expected_tuple(s)
    startup_end = FIXED_CLOCK_START + 60.0
    encoder._check_declared_identities((expected,), admission)
    assert type(encoder._check_startup_identity(startup_end, expected)) \
        is q.QueryIdentityConfirmed
    # The admission's own original end (30 s) is crossed while the
    # startup end (60 s) still stands.
    clock.advance(40.0)
    with pytest.raises(q.QueryRefused, match="refused"):
        encoder._check_declared_identities((expected,), admission)
    assert type(encoder._check_startup_identity(startup_end, expected)) \
        is q.QueryIdentityConfirmed
    assert encoder._state == "open" and s._state == "open"
