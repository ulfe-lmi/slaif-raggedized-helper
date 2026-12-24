"""Bounded pre-acquisition source span admission witnesses
(objective 014, PAR-014-SOURCE-SPAN-ADMISSION-A).

The private pre-acquisition seam
(``private_online_source_read.admit_source_span``) composes the
reviewed bounded revision/span address lookup and retained context
checks of the existing source span registry with the actual existing
fixed-end source-only policy admission before any pin acquisition,
over one exact operator-supplied trusted current policy reader under
one already fixed original monotonic end.  The focused witness
reuses the reviewed retained source test setup of
``test_private_citation_source`` directly (the actual staged enriched
worlds over the shared verified blob, the trusted fixture policy and
the reader counting) and adds only the original excerpt/citation
pack path of ``test_private_answer_citation_source`` and the bounded
address registry of ``test_private_online_source_address`` over it:
the exact authorized old revision admits through the genuine
fixed-end source-only cycle and releases the factory-owned immutable
result binding the exact registered selector, snapshot, catalog,
chunk and representation to that actual fresh admission with its
record of the precise document, revision and canonical policy scope;
the currently denied
exact old revision beside an allowed newer peer refuses after its
genuine full admission cycle while the allowed newer peer admits
from its own verified released association and its own address; a
source-only principal admits where a search-only principal refuses
the same exact address; a trusted restriction excluding the scope
refuses while the same admission without it and with a matching
restriction admit; a no-read unknown identity performs no policy
read at all; and a real admission whose synthetic clock crosses
the fixed end only when the complete immutable result assembly has
itself completed - observed directly at the assembly's last
binding - refuses at the seam's final post-assembly cutoff
observation with no usable authorization, with the genuine current
admission and zero original reads.  The seam
owns no pin acquisition, original or catalog I/O, transport,
configuration, or release, the borrowed-pin read keeps its exact
normal behavior through the shared private address gate, and the
raw supplied wire bytes are cleared from the seam's own frames.
A busy actual registry lock held by an unrelated holder finishes the
short original end of both the fresh admission and the borrowed read
under the same fixed content-free refusal with zero policy and store
work, and a separate bounded witness checks the fixed-end lookup's
identical stored object and stable miss before the end, the end
expiry on lock acquisition and after the complete immutable lookup,
and the lock available to a later caller.  The same busy lock with
an explicitly invalid end value refuses in both fixed-end entries
before any registry wait, releasing no usable result for the exact
registered pair.
All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the existing retained original test
setup are the only execution; no canonical, live, supplied-policy or
service resource is touched and no production hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import builtins
import dataclasses
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    CORPORA,
    DOC_ID,
    LABELS,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _acquire,
    _after_cycle,
    _counts,
    _documents,
    _forbidden_session,
    _install_counting,
    _install_policy,
    _install_policy_world,
    _policy_scope_digest,
    _publish_selection,
    _read_trace,
    _reader,
    _stage,
    cited_world,  # noqa: F401
    v2,
)
from test_private_answer_citation_source import (  # noqa: E402
    _excerpt,
    _released_answer,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_source_read as prs,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as prov,
)

REQUEST_ID = "request-014-source-span-admission"


def _cycles(n):
    # The genuine full view cycle of one original excerpt: one
    # capture, the authorization's fresh selected reread and the
    # release recheck's reread, one genuine sources:read-only match.
    return {
        "capture": n,
        "read_selection": 2 * n,
        "admit": n,
        "match": n,
        "match_operations": [("sources:read",)] * n,
    }


def _registered(result, count):
    assert type(result) is osa.SourceAddressRegistration
    assert result.kind == osa.KIND_REGISTERED
    assert len(result.bindings) == count
    return result


def _refused(result):
    # One fixed content-free refusal of the pre-acquisition
    # admission: no usable authorization and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


def _admitted(result):
    assert type(result) is psr.SourceSpanAdmission
    assert type(result.selector) is citation_registry.CitationSpanSelector
    assert type(result.authorization) is prs.SourceReadAuthorization
    return result


def _registered_address(w, d, root, final, owner, reader):
    # One actual approved retained excerpt (one genuine full policy
    # cycle), the exact trusted approved pack over it under the
    # established request identity, and the bounded registry
    # registration of the released citation.
    excerpt = _excerpt(w, root, d, final, owner, reader, SUPPLIED,
                       time.monotonic() + 20.0)
    pack = ecp.build_evidence_citation_pack(
        (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
        REQUEST_ID)
    answer = _released_answer(pack, ("E1",), REQUEST_ID)
    owner_addr = osa.SourceAddressOwner(1)
    binding = _registered(
        osa.register_answer_citations(
            owner_addr, answer, pack, REQUEST_ID, ("E1",)), 1
    ).bindings[0]
    return excerpt, pack, owner_addr, binding


def test_exact_authorized_old_revision_admits_fresh_authorization(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    pre_counts = da["handle"][5].count("/v1/responses")

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        selector = pack._registry.pack.selectors[0]
        assert binding.selector is selector
        assert binding.span_id == citation_registry.span_id(selector)
        assert binding.revision_id == da["revision"].revision_id
        assert binding.snapshot_id == final_a
        assert binding.catalog_id == excerpt.catalog_id
        # The exact authorized old revision: the actual fresh
        # source-only admission under the same one exact end, before
        # any pin acquisition.
        result = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 20.0)
        _admitted(result)
        # One genuine fixed-end source-only view cycle over the
        # excerpt's: one capture, one decode, one fresh selected
        # reread and one genuine sources:read-only match.
        assert counts == {
            "capture": 2,
            "read_selection": 3,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The factory-owned immutable result binds the exact
        # registered selector, snapshot, catalog, chunk and
        # representation to the actual fresh admission under its
        # original end.
        assert result.selector is selector
        assert result.snapshot_id == binding.snapshot_id
        assert result.catalog_id == binding.catalog_id
        assert result.chunk_id == binding.chunk_id
        assert result.representation_id == binding.representation_id
        assert repr(result) == "SourceSpanAdmission(<redacted>)"
        # The admission's record of the precise document, revision
        # and canonical policy scope.
        authorization = result.authorization
        assert authorization.document_id == DOC_ID
        assert authorization.revision_id == da["revision"].revision_id
        assert authorization.scope_bytes == pcs._scope_bytes(selector.scope)
        assert authorization.scope_digest == _policy_scope_digest(
            da["scope"])
        assert authorization.operations == ("sources:read",)
        assert authorization.authorization_status == \
            "SUPPLIED_POLICY_MATCH_ONLY"
        assert authorization.principal_id == PRINCIPAL_ID
        assert authorization.restrictions is None
        # Factory-owned: the constructor cannot confer authority.
        with pytest.raises(ValueError) as excinfo:
            psr.SourceSpanAdmission(
                selector, binding.snapshot_id, binding.catalog_id,
                authorization)
        assert excinfo.value.args == (psr.REASON_REFUSED,)
        # The seam performs no original I/O: no verified read at
        # all, and the held pin and the durable evidence are
        # unchanged.
        assert reads == []
        assert owner_a.state == "ACTIVE"
        assert da["handle"][5].count("/v1/responses") == pre_counts
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_denied_old_revision_beside_allowed_newer_peer(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    root_b = tmp_path / "enriched-root-b"
    root_b.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    final_b = _stage(db, root_b)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    owner_b = _acquire(db, root_b, final_b, [v2.POLICY])
    try:
        # The released citation of the older revision, registered
        # under the trusted fixture policy admitting both revisions.
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        reads = _read_trace(w, monkeypatch)
        # Fresh policy permitting only the identical-content newer
        # peer: the two revisions share the one verified blob, but
        # the current admission carries only the newer revision/
        # scope pair.
        _, _, new_reader, new_counts = _install_policy_world(
            tmp_path, monkeypatch, "policy-newer-only",
            versions=("1", "2"),
            documents=_documents(w["worlds"], (1,)),
        )
        before = len(reads)
        expected = _after_cycle(new_counts)
        _refused(psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, new_reader,
            SUPPLIED, end=time.monotonic() + 20.0))
        # The genuine full admission of the fresh request ran, but
        # the exact older pair is absent from the current admission:
        # no verified read, no pin effect and no usable
        # authorization.
        assert new_counts == expected
        assert reads == reads[:before]
        assert owner_a.state == "ACTIVE"
        # The allowed newer peer admits from its own verified
        # released association and its own address, under the same
        # fresh policy.
        excerpt_b, pack_b, owner_b_addr, binding_b = _registered_address(
            w, db, root_b, final_b, owner_b, new_reader)
        result = psr.admit_source_span(
            owner_b_addr, binding_b.revision_id, binding_b.span_id,
            new_reader, SUPPLIED, end=time.monotonic() + 20.0)
        _admitted(result)
        selector_b = pack_b._registry.pack.selectors[0]
        assert result.selector is selector_b
        assert result.snapshot_id == final_b
        assert result.catalog_id == excerpt_b.catalog_id
        assert result.chunk_id == binding_b.chunk_id
        assert result.representation_id == binding_b.representation_id
        assert result.authorization.document_id == DOC_ID
        assert result.authorization.revision_id == \
            db["revision"].revision_id
        assert result.authorization.scope_digest == \
            _policy_scope_digest(db["scope"])
        # The fresh reader's exact protocol: the refused admission's
        # one view cycle plus the replacement excerpt and its
        # admission genuine full cycles.
        assert new_counts == {
            "capture": 3,
            "read_selection": 4,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
        }
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()


def test_source_only_principal_admits_search_only_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        # The source-only principal - the fixture world's own
        # admitted authority - admits the exact authorized address.
        result = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 20.0)
        _admitted(result)
        selector = pack._registry.pack.selectors[0]
        assert result.selector is selector
        assert result.snapshot_id == final_a
        assert result.catalog_id == excerpt.catalog_id
        assert result.authorization.principal_id == PRINCIPAL_ID
        assert result.authorization.operations == ("sources:read",)
        assert result.authorization.authorization_status == \
            "SUPPLIED_POLICY_MATCH_ONLY"
        assert counts == {
            "capture": 2,
            "read_selection": 3,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert reads == []
        # A search-only principal over the same exact address: the
        # genuine fullscan match admits the supplied_bytes, but the
        # required sources:read operation set is not contained in
        # the principal's operations.
        root_s, payload_s = _install_policy(
            tmp_path, "policy-search-only",
            [(PRINCIPAL_ID, VERIFIER, ("search",), CORPORA,
              ("1", "2"), LABELS)],
            _documents(w["worlds"], (0, 1)),
        )
        _publish_selection(root_s, 1, payload_s)
        search_reader = _reader(root_s)
        search_counts = _counts()
        _install_counting(monkeypatch, search_reader, search_counts)
        _refused(psr.admit_source_span(
            owner, binding.revision_id, binding.span_id,
            search_reader, SUPPLIED, end=time.monotonic() + 20.0))
        # The genuine admission ran to the required-operation check
        # and refused there: one capture, one decode and one genuine
        # sources:read-required match, but no fresh selected reread
        # and no usable authorization.
        assert search_counts == {
            "capture": 1,
            "read_selection": 0,
            "admit": 1,
            "match": 1,
            "match_operations": [("sources:read",)],
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_trusted_restriction_exclusion_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        # A trusted nominal restriction excluding the scope's
        # corpus: the grants and the document rule still permit the
        # pair, but the reader allowance refuses on the excluded
        # corpus.
        excluded = prov.Restrictions(schema_version=1,
                                     corpora=("elsewhere",))
        expected = _after_cycle(counts)
        _refused(psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 20.0,
            restrictions=excluded))
        # The genuine full admission ran to the allowance check: one
        # capture, one decode, one fresh selected reread and one
        # genuine sources:read-only match, and the fixed refusal
        # releases no usable authorization.
        assert counts == expected
        assert reads == []
        # The same admission without the restriction admits, and
        # the matching restriction admits with its admitted identity
        # retained on the record.
        result = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 20.0)
        _admitted(result)
        selector = pack._registry.pack.selectors[0]
        assert result.selector is selector
        assert result.snapshot_id == final_a
        assert result.catalog_id == excerpt.catalog_id
        assert result.chunk_id == binding.chunk_id
        assert result.representation_id == binding.representation_id
        assert result.authorization.restrictions is None
        matching = prov.Restrictions(schema_version=1,
                                     corpora=(CORPORA[0],))
        result_m = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 20.0,
            restrictions=matching)
        _admitted(result_m)
        assert result_m.authorization.restrictions == matching
        assert counts == {
            "capture": 4,
            "read_selection": 5,
            "admit": 4,
            "match": 4,
            "match_operations": [("sources:read",)] * 4,
        }
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_no_read_unknown_identity_performs_no_policy_read(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        reads = _read_trace(w, monkeypatch)
        base = dict(counts)
        # The other revision with the same derived span ID: an
        # unknown well-formed pair.
        _refused(psr.admit_source_span(
            owner, db["revision"].revision_id, binding.span_id,
            reader, SUPPLIED, end=time.monotonic() + 20.0))
        # Malformed pair shapes: one stable content-free miss inside
        # the same fixed refusal.
        for revision, span_id in (
            ("sha256:0", binding.span_id),
            ("sha256:" + "0" * 63, binding.span_id),
            (binding.revision_id, "0" * 63),
            (binding.revision_id, "sha256:" + "0" * 64),
        ):
            _refused(psr.admit_source_span(
                owner, revision, span_id, reader, SUPPLIED,
                end=time.monotonic() + 20.0))
        # No policy read for any of them: zero reader effects and no
        # source read.
        assert counts == base
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_admission_observation_refuses_release(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        # A genuine successful admission first witnesses the
        # complete positive result: the exact scope, the complete
        # registered row and no original read.
        clock = time.monotonic
        result = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=clock() + 20.0)
        _admitted(result)
        # The complete registered binding of the genuine admission,
        # including the verified chunk and representation IDs, with
        # its record of the precise document, revision and
        # canonical policy scope.
        selector = pack._registry.pack.selectors[0]
        assert result.selector is selector
        assert result.snapshot_id == final_a
        assert result.catalog_id == excerpt.catalog_id
        assert result.chunk_id == binding.chunk_id
        assert result.representation_id == binding.representation_id
        assert result.authorization.document_id == DOC_ID
        assert result.authorization.revision_id == \
            da["revision"].revision_id
        assert result.authorization.scope_bytes == pcs._scope_bytes(
            selector.scope)
        assert result.authorization.scope_digest == _policy_scope_digest(
            da["scope"])
        # The genuine completed admission ran its full fixed-end
        # protocol, with no original read and the held pin intact.
        assert counts == {
            "capture": 2,
            "read_selection": 3,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert reads == []
        # The synthetic clock crosses the fixed end only when the
        # result assembly itself has completed: a scoped module-
        # local object observer preserves the real assembly and
        # flags the moment the authorization field, the assembly's
        # last binding, is set, so the crossing directly observes
        # assembly completion instead of counting clock calls.
        witness_end = clock() + 20.0
        assembly = {"complete": False}

        class ObserveAssembly:
            __new__ = staticmethod(builtins.object.__new__)

            @staticmethod
            def __setattr__(instance, name, value):
                builtins.object.__setattr__(instance, name, value)
                if (type(instance) is psr.SourceSpanAdmission
                        and name == "authorization"):
                    assembly["complete"] = True

        def crossed_clock():
            if assembly["complete"]:
                return max(clock(), witness_end)
            return clock()

        expected = _after_cycle(counts)
        with monkeypatch.context() as point:
            point.setattr(psr, "object", ObserveAssembly, raising=False)
            point.setattr(time, "monotonic", crossed_clock)
            result_late = psr.admit_source_span(
                owner, binding.revision_id, binding.span_id, reader,
                SUPPLIED, end=witness_end)
        # The complete immutable result assembly finished, and only
        # then did the synthetic clock cross the fixed end: the
        # seam's final post-assembly cutoff observation is what
        # refused the late result with no usable authorization.
        assert assembly["complete"]
        _refused(result_late)
        # The genuine completed admission observation ran its full
        # fixed-end protocol (one more view cycle over the
        # excerpt's), but the late result released no usable
        # authorization and the seam performed no original I/O.
        assert counts == expected
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def _crossing_clock(end, after):
    # A synthetic trusted clock: the first ``after`` observations are
    # the real monotonic time, and every later observation is the
    # fixed end itself, so the crossing happens at the counted
    # observation directly.
    real = time.monotonic
    state = {"calls": 0}

    def crossed():
        state["calls"] += 1
        if state["calls"] <= after:
            return real()
        return end

    return crossed


def _end_refused(result):
    # The fixed request-end refusal of the bounded registry lookup:
    # the same content-free vocabulary, no partial result.
    assert type(result) is osa.SourceAddressRefused
    assert result.kind == osa.KIND_REFUSED
    assert result.reason == osa.REASON_END
    return result


@pytest.mark.parametrize("operation", ("admit", "borrowed"))
def test_busy_registry_lock_finishes_under_its_own_end(
        operation, cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        # One real registration in the bounded registry, and the
        # unrelated holder occupying the actual registry lock.
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        base = dict(counts)
        # Any policy or store work beyond the bounded gate fails the
        # witness: the timed-out read must perform none.
        downstream = []

        def _downstream(*_args, **_kwargs):
            downstream.append((_args, _kwargs))
            raise AssertionError("no downstream work past the gate")

        monkeypatch.setattr(
            psr.prs, "_authorize_source_read_fixed_end", _downstream)
        monkeypatch.setattr(
            psr.pcs, "open_cited_original_source", _downstream)
        # The unknown well-formed pair: registered nowhere, so only
        # the occupied lock and the short original end decide.
        revision_id = "sha256:" + "a" * 64
        span_id = "b" * 64

        def invoke(end_):
            assert time.monotonic() < end_
            if operation == "admit":
                return psr.admit_source_span(
                    owner, revision_id, span_id, reader, SUPPLIED,
                    end=end_)
            return psr.read_source_span(
                owner, revision_id, span_id, None, None, None, None,
                None, b"synthetic fixture", end=end_)

        with ThreadPoolExecutor(1) as pool:
            with owner._lock:
                end = time.monotonic() + 0.3
                entering = threading.Event()

                def entering_call(end_):
                    entering.set()
                    return invoke(end_)

                future = pool.submit(entering_call, end)
                assert entering.wait(1.0)
                # Hold the actual registry lock past the caller's
                # short original end, and observe the timed-out read
                # finish while the lock is still held.
                time.sleep(max(0.0, end - time.monotonic()) + 0.25)
                completed_under_held_lock = future.done()
        assert completed_under_held_lock
        # The fixed content-free refusal, with zero downstream
        # policy or store work and the world unchanged.
        _refused(future.result(timeout=1.0))
        assert downstream == []
        assert counts == base
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_fixed_end_lookup_expiry_cutoffs_keep_lock_available(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        end = time.monotonic() + 20.0
        # The ordinary exact lookup before the end: the same address
        # type, the identical stored object, and the stable content-
        # free miss for the unknown well-formed pair.
        found = osa.read_source_address_at_end(
            owner, binding.revision_id, binding.span_id, end)
        assert type(found) is osa.SourceAddressBinding
        assert found is binding
        unknown = osa.read_source_address_at_end(
            owner, "sha256:" + "a" * 64, "b" * 64, end)
        assert type(unknown) is osa.SourceAddressMiss
        # The expiry on lock acquisition: the trusted clock crosses
        # the end exactly at the locked-state cutoff observation.
        with monkeypatch.context() as point:
            point.setattr(osa, "_monotonic",
                          _crossing_clock(end, after=2))
            _end_refused(osa.read_source_address_at_end(
                owner, binding.revision_id, binding.span_id, end))
        # The expiry after the complete immutable lookup: the clock
        # crosses exactly at the post-retrieval cutoff observation.
        with monkeypatch.context() as point:
            point.setattr(osa, "_monotonic",
                          _crossing_clock(end, after=3))
            _end_refused(osa.read_source_address_at_end(
                owner, binding.revision_id, binding.span_id, end))
        # The lock is released on every path: it is available to a
        # later caller, and the ordinary exact lookup is unchanged.
        assert owner._lock.acquire(timeout=1.0)
        owner._lock.release()
        found_again = osa.read_source_address_at_end(
            owner, binding.revision_id, binding.span_id, end)
        assert type(found_again) is osa.SourceAddressBinding
        assert found_again is binding
        assert owner.remaining == 0
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


@pytest.mark.parametrize("operation", ("admit", "borrowed"))
def test_busy_registry_lock_invalid_end_refuses_under_held_lock(
        operation, cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        # One real registration in the bounded registry, and the
        # unrelated holder occupying the actual registry lock.
        excerpt, pack, owner, binding = _registered_address(
            w, da, root_a, final_a, owner_a, reader)
        assert counts == _cycles(1)
        reads = _read_trace(w, monkeypatch)
        base = dict(counts)
        # Any policy or store work beyond the bounded gate fails the
        # witness: the invalid-end entry must perform none.
        downstream = []

        def _downstream(*_args, **_kwargs):
            downstream.append((_args, _kwargs))
            raise AssertionError("no downstream work past the gate")

        monkeypatch.setattr(
            psr.prs, "_authorize_source_read_fixed_end", _downstream)
        monkeypatch.setattr(
            psr.pcs, "open_cited_original_source", _downstream)
        # The exact registered pair: the ordinary exact result
        # exists for a valid end, but the explicitly invalid end
        # must refuse before any registry wait or downstream work.
        revision_id = binding.revision_id
        span_id = binding.span_id

        def invoke():
            if operation == "admit":
                return psr.admit_source_span(
                    owner, revision_id, span_id, reader, SUPPLIED,
                    end=None)
            return psr.read_source_span(
                owner, revision_id, span_id, None, None, None, None,
                None, b"synthetic fixture", end=None)

        with ThreadPoolExecutor(1) as pool:
            with owner._lock:
                entering = threading.Event()

                def entering_call():
                    entering.set()
                    return invoke()

                future = pool.submit(entering_call)
                assert entering.wait(1.0)
                # Hold the actual registry lock while the explicitly
                # invalid end must refuse: the fixed-end validation
                # precedes any registry wait, so the entry finishes
                # while the lock is still held.
                time.sleep(0.5)
                completed_under_held_lock = future.done()
        assert completed_under_held_lock
        # The fixed content-free refusal, with zero downstream
        # policy or store work and the world unchanged: no usable
        # admission or span is released for the registered pair.
        _refused(future.result(timeout=1.0))
        assert downstream == []
        assert counts == base
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
