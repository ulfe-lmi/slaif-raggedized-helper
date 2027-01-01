"""Bounded normal retained evidence pack owner over the actual ordered
rerank composition (PAR-013-NORMAL-PACK-OWNER-A).

The bounded normal retained evidence pack entry
(``private_evidence_pack.project_normal_evidence_pack``) reuses the
reviewed ranked-selection projection, the reviewed original support
owner, the coherent evidence-budget accounting and the exact citation
pack owner adapter over the actual ordered rerank composition output
and its retained snapshot, holding one actual enriched pin, one
current authority boundary and one existing absolute end:

- the primary always constitutes one required evidence group: without
  a support expansion the group is the primary's own ordered native
  spans, so the released pack binds the exact retained source
  identities, the literal original bytes proven by an independent
  oracle over the retained original provenance, the real stage label,
  the approved accounted total under an independently supplied trusted
  count and the exact request-local registry associations, with the
  trusted provider receiving the explicit bounded source identity at
  the entry's own release check after the projection's release;
- the required whole group keeps its identity under a competing
  optional group: the complete ordered candidate is retained only when
  the trusted count fits the exact budget, otherwise exactly the
  required group is admitted and the optional group's contributors
  stay outside the pack and its release check;
- the competing-version group classification through the entry's
  shared pure helper, over the real projected groups' bounded
  document/revision pairs: the primary-document pair and the
  three-hit case - an unrelated primary and a later document
  carrying two distinct retained revisions, the second revision
  modeled on the real second record re-bound as a synthetic helper
  input, not a fixture admission - each promote every version
  group of the multi-revision document while the unrelated
  single-revision later group stays optional; the exact fit,
  one-under and split controls then run through the helper's
  returned groups at the budget step, with the typed
  insufficient-evidence outcome whenever the coherent required
  set's joint cost does not fit (no admission admits one revision
  with its counterpart shed, no partial required group), and the
  unrelated group dropped whole when the complete candidate does
  not fit and retained in final order when it does;
- one count under the exact budget yields the typed
  insufficient-evidence outcome before any citation allocation or
  generator work, the bound and citation-ceiling insufficiencies carry
  through the projection with no authority boundary observed, the
  distinct empty successful query carries the distinct unavailable
  result, and the admitted stage prefix exposes no unstaged tail;
- the explicitly authorized RRF-only stage preserves its stage label
  and fixed reason on the released pack;
- the entire retained rerank result re-binds to the held pin and the
  verified catalog: a foreign query snapshot identity, pointer
  generation, pointer bytes or fusion catalog identity carrying
  otherwise matching per-row values refuses content-free with no
  released pack;
- the release check keeps one fresh observation per source key and
  compares its authority digest and immutable scope admission against
  every selected excerpt carrying that key, then revalidates the held
  pin after the final provider call under the original end: a
  same-key differing-digest release observation, a foreign source
  identity or an invalid observation at the entry's own release stage
  refuses with the same held pin intact, without trusting detached
  evidence;
- malformed count, request identity, budget, counter, query, support
  plan shape, owner or end values refuse with the fixed content-safe
  vocabulary before any retained read, and a trusted counter that
  itself fails refuses at the budget step after the projection work.

The fixture is the actual retained rerank result and original store
over the exact dual world (and the bounded lower-span two-source
witness), reusing the reviewed projection, rank and support fixtures
unchanged, with the cached synthetic CPU fixture and the short local
AF_UNIX scratch; the actual pin and encoder are closed on every exit
path of each focused test.  All synthetic and offline: no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in
owned scratch in separate bounded groups: wall 120s, CPU 60s, address
space 1 GiB, one thread per targeted run.  Baseline NOT_RUN. DHA
NONE.
"""
import hashlib
import sys
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_private_ranked_originals as rank_test  # noqa: E402

from test_private_ranked_originals import (  # noqa: E402
    _assert_oracle,
    _excerpt_authority,
    _excerpt_provider,
    _transport,
    retained,  # noqa: F401
    short_retained,  # noqa: F401
    titled_dual,  # noqa: F401
    short_titled_dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_pack_budget as ebp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_pack as nep,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)

DEADLINE_MS = rank_test.DEADLINE_MS
END_LEASE = rank_test.END_LEASE
DOC = rank_test.DOC
REQUEST_ID = "req-013-npo-1"


def _character_count(sequence):
    """The trusted count operation: the strict UTF-8 character count
    of the complete exact ordered candidate evidence sequence."""
    return sum(len(text) for group in sequence for text in group)


def _group_count(sequence):
    """The trusted count operation: the number of complete coherent
    groups in the complete ordered candidate sequence."""
    return len(sequence)


def _search(d, root, owner, encoder, composition, pair_cap=2):
    """The real retained synthetic rerank interaction under the held
    pin and the exact private composition (the degradation policy and
    collaborator flags are set on the transport setup)."""
    provider = rank_test.projection_test._provider(
        [rank_test.projection_test._authority()])
    return q.search_retained_rerank_data(
        d["store"], d["derived"], str(root), owner, encoder, DOC,
        provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
        pair_cap=pair_cap, composition=composition)


def _tri(key):
    return [("before_read", key), ("before_read", key),
            ("before_return", key)]


def test_no_support_primary_is_the_required_group_and_releases_the_pack(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        kernel_hits = result.query.hybrid.fusion.hits
        # The controlled two-row tie: fused rank one is the
        # ordinal-0 hit, and the executed stage scores fully reverse
        # that fused order.
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert result.stage.hits[0].hit is kernel_hits[1]
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        # The primary without a support expansion is still one
        # required group: the primary's own ordered native spans.
        assert type(pack_result) is nep.NormalEvidencePack
        assert pack_result.kind == nep.KIND_PACK
        assert pack_result.request_id == REQUEST_ID
        assert (pack_result.stage_kind, pack_result.reason) == (
            ordering.KIND_RERANKED, None)
        assert pack_result.snapshot_id == final1
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root),
            deadline_ms=DEADLINE_MS)
        assert pack_result.catalog_id == source.catalog_id
        assert len(pack_result.groups) == 1
        group = pack_result.groups[0]
        assert group.required is True
        excerpts = group.excerpts()
        assert len(excerpts) == 12
        assert pack_result.pack.excerpts == excerpts
        assert pack_result.admitted_total == sum(
            len(record.excerpt_bytes.decode("utf-8", errors="strict"))
            for record in excerpts)
        assert (pack_result.support_reason,
                pack_result.neighbor_chunk_ids,
                pack_result.warning_status,
                pack_result.warning_reason,
                pack_result.qualifier_bytes) == (None, (), None, None,
                                                 None)
        # The exact literal original bytes, offsets and identities,
        # independent of the retrieval or model-facing render.
        hit = result.stage.hits[0].hit
        _assert_oracle(d, hit, list(excerpts), "c")
        bound_scope = p.admit_record("Scope", held_rows[1].scope_bytes)
        assert all(record.document_id == "c" for record in excerpts)
        assert all(record.title == "Sigma Original" for record in excerpts)
        assert all(record.snapshot_id == final1 for record in excerpts)
        assert all(record.catalog_id == source.catalog_id
                   for record in excerpts)
        assert all(record.scope == bound_scope for record in excerpts)
        assert all(
            record.representation_id
            == held_rows[1].declaration.representation_id
            for record in excerpts)
        assert all(
            record.source_sha256 == hashlib.sha256(
                rank_test.DOC_C.encode()).hexdigest()
            for record in excerpts)
        assert pack_result.sources == ((
            bound_scope.document_id, bound_scope.revision_id,
            bound_scope.version,
            hashlib.sha256(held_rows[1].scope_bytes).hexdigest()),)
        # The exact request-local registry associations: the
        # deterministic ordered short IDs validate only against the
        # exact request and pack identities.
        allocated = pack_result.pack.allocate()
        assert len(allocated) == 12
        verified = pack_result.pack.validate_returned(
            REQUEST_ID, pack_result.pack.pack_id,
            tuple(association.short_id for association in allocated))
        assert len(verified) == 12
        for citation, record in zip(verified, excerpts):
            assert citation.evidence is record
        # The exact keys received at every stage under the same end:
        # the projection's baseline, per-excerpt seam and release
        # observations, then this entry's own release observation for
        # the one admitted contributor.
        assert ep.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(12) for entry in _tri(key_c)]
            + [("before_return", key_c), ("before_return", key_c)])
        # The held pin and the untouched ordinary fusion stay
        # intact.
        assert owner.check() == held
        assert len(kernel_hits) == 2
        assert not reached


def test_one_count_under_the_budget_is_insufficient_before_allocation(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=1,
            count_sequence=_character_count)
        # The complete required set is indivisible and wholly
        # unaffordable one count under: the typed insufficiency
        # before any citation allocation or generator work, with the
        # release check never reached.
        assert type(pack_result) is nep.NormalEvidenceInsufficient
        assert pack_result.kind == nep.KIND_INSUFFICIENT
        assert pack_result.reason == nep.INSUFF_EVIDENCE
        assert ep.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(12) for entry in _tri(key_c)]
            + [("before_return", key_c)])
        assert owner.check() == held
        assert not reached


def test_required_group_keeps_identity_under_competing_optional_group(short_retained, tmp_path):  # noqa: B950, F811
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        kernel_hits = result.query.hybrid.fusion.hits
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        auth_a = _excerpt_authority(held_rows[0])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        spans_c = [f for f in
                   p.admit_record("Chunk",
                                  kernel_hits[1].original_chunk_bytes)
                   .fragments if type(f) is p.SourceFragment]
        spans_a = [f for f in
                   p.admit_record("Chunk",
                                  kernel_hits[0].original_chunk_bytes)
                   .fragments if type(f) is p.SourceFragment]
        n = len(spans_c)
        assert n == len(spans_a) < 12
        assert 2 * n <= 16
        # One count under the complete candidate: exactly the
        # required group is admitted, the competing optional group
        # stays whole outside the pack, and its contributors are
        # outside the admitted result and its release check.
        ep = _excerpt_provider({key_c: auth_c, key_a: auth_a})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=1,
            count_sequence=_group_count)
        assert type(pack_result) is nep.NormalEvidencePack
        assert pack_result.admitted_total == 1
        assert len(pack_result.groups) == 1
        assert pack_result.groups[0].required is True
        assert len(pack_result.pack.excerpts) == n
        assert all(record.document_id == "c"
                   for record in pack_result.pack.excerpts)
        assert len(pack_result.sources) == 1
        assert pack_result.sources[0][0] == "c"
        assert ep.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(n) for entry in _tri(key_c)]
            + [("before_read", key_a)]
            + [entry for _ in range(n) for entry in _tri(key_a)]
            + [("before_return", key_c), ("before_return", key_a)]
            + [("before_return", key_c)])
        # The complete ordered candidate fits at two: both complete
        # groups are retained in final order, the required group
        # first.
        ep2 = _excerpt_provider({key_c: auth_c, key_a: auth_a})
        complete = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep2,
            count=2, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=2,
            count_sequence=_group_count)
        assert type(complete) is nep.NormalEvidencePack
        assert complete.admitted_total == 2
        assert len(complete.groups) == 2
        assert complete.groups[0].required is True
        assert complete.groups[1].required is False
        assert len(complete.pack.excerpts) == 2 * n
        assert all(record.document_id == "c"
                   for record in complete.pack.excerpts[:n])
        assert all(record.document_id == "a"
                   for record in complete.pack.excerpts[n:])
        assert len(complete.sources) == 2
        assert complete.sources[0][0] == "c"
        assert complete.sources[1][0] == "a"
        assert ep2.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(n) for entry in _tri(key_c)]
            + [("before_read", key_a)]
            + [entry for _ in range(n) for entry in _tri(key_a)]
            + [("before_return", key_c), ("before_return", key_a)]
            + [("before_return", key_c), ("before_return", key_a)])
        assert owner.check() == held
        assert not reached


@pytest.mark.parametrize(
    ("phase", "call_sizes"),
    (
        ("spent", ()),
        ("required-fit", (1,)),
        ("required-over", (1,)),
        ("complete", (1, 2)),
        ("allocation", (1, 2)),
        ("ordinary-error", (1,)),
        ("interruption", (1,)),
    ),
)
def test_held_end_at_count_and_allocation_boundaries(
    short_retained, tmp_path, monkeypatch, phase, call_sizes  # noqa: F811
):
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_a = _excerpt_authority(held_rows[0])
        auth_c = _excerpt_authority(held_rows[1])
        key_a, key_c = (
            (auth.document_id, auth.revision_id, auth.scope_sha256)
            for auth in (auth_a, auth_c)
        )
        provider = _excerpt_provider({key_a: auth_a, key_c: auth_c})
        held_end = time.monotonic() + END_LEASE
        expired = False
        clock = SimpleNamespace(monotonic=lambda: held_end if expired else time.monotonic())
        monkeypatch.setattr(nep.projo, "time", clock)
        monkeypatch.setattr(ebp, "time", clock)
        select_budget = ebp.select_evidence_pack_budget
        group_sizes = []
        calls = []
        allocations = []
        interruption = KeyboardInterrupt("synthetic count interruption")

        def select(groups, budget, counter, *, end):
            nonlocal expired
            assert [group.required for group in groups] == [True, False]
            assert end is held_end
            group_sizes.extend(len(group.excerpts()) for group in groups)
            if phase == "spent":
                expired = True
            selection = select_budget(groups, budget, counter, end=end)
            if phase == "allocation":
                assert type(selection) is ebp.EvidenceBudgetSelection
                assert selection.admitted_total == 2
                expired = True
            return selection

        def measure(sequence):
            nonlocal expired
            calls.append(sequence)
            assert not expired
            if phase == "ordinary-error":
                raise OSError("synthetic count failure")
            if phase == "interruption":
                raise interruption
            if phase in ("required-fit", "required-over"):
                expired = True
                return 3 if phase == "required-over" else 2
            if phase == "complete" and len(sequence) == 2:
                expired = True
            return len(sequence)

        def project():
            return nep.project_normal_evidence_pack(
                result, d["store"], d["derived"], str(root), owner, provider,
                count=2, end=held_end, request_id=REQUEST_ID, budget=2,
                count_sequence=measure,
            )

        monkeypatch.setattr(ebp, "select_evidence_pack_budget", select)
        monkeypatch.setattr(
            nep.ecp, "build_evidence_citation_pack", lambda *args: allocations.append(args)
        )
        if phase == "interruption":
            with pytest.raises(KeyboardInterrupt) as caught:
                project()
            assert caught.value is interruption
        else:
            expected_reason = "counter refused" if phase == "ordinary-error" else "end refused"
            assert project() == nep.NormalEvidenceRefused("REFUSED", expected_reason)

        assert tuple(map(len, calls)) == call_sizes
        if len(calls) == 2:
            assert calls[1][:1] == calls[0]
        assert allocations == []
        n_c, n_a = group_sizes
        assert provider.calls == (
            [("before_read", key_c)] + n_c * _tri(key_c)
            + [("before_read", key_a)] + n_a * _tri(key_a)
            + [("before_return", key_c), ("before_return", key_a)]
        )
        assert owner.check() == held
        assert not reached


def test_competing_versions_are_a_coherent_required_set_at_the_budget_step(  # noqa: B950, F811
        short_retained, tmp_path):  # noqa: F811
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        auth_a = _excerpt_authority(held_rows[0])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c, key_a: auth_a})
        complete = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        # Two real complete groups with real records: the required
        # primary and the unrelated different-document later group.
        assert type(complete) is nep.NormalEvidencePack
        group_c, group_a = complete.groups
        assert group_c.required is True
        assert group_a.required is False
        n_c = sum(len(r.excerpt_bytes.decode("utf-8", errors="strict"))
                  for r in group_c.excerpts())
        n_a = sum(len(r.excerpt_bytes.decode("utf-8", errors="strict"))
                  for r in group_a.excerpts())
        assert n_c >= 1 and n_a >= 1
        # The exact production promotion: the entry's shared pure
        # group-classification helper over the bounded
        # document/revision pairs of the real projected groups -
        # the normal later groups start optional, and the helper's
        # returned groups carry the exact required flags.  The
        # second revision of the later document is modeled on the
        # real second record re-bound, a synthetic helper input
        # rather than a fixture admission claim.
        excerpts_a = group_a.excerpts()
        assert len(excerpts_a) >= 2
        n_p1 = len(excerpts_a[0].excerpt_bytes.decode(
            "utf-8", errors="strict"))
        n_p2 = len(excerpts_a[1].excerpt_bytes.decode(
            "utf-8", errors="strict"))
        other_revision = "sha256:" + "1" * 64
        pair_second_record = replace(
            excerpts_a[1], revision_id=other_revision)
        three = nep.build_coherent_evidence_groups((
            (auth_c.document_id, auth_c.revision_id,
             group_c.primary, group_c.support),
            (auth_a.document_id, auth_a.revision_id,
             excerpts_a[0], ()),
            (auth_a.document_id, other_revision,
             pair_second_record, ()),
        ))
        # The three-hit case: the promotion requires both revisions
        # of the later document, on top of the required primary.
        assert [group.required for group in three] == [
            True, True, True]
        # The primary-document pair: the later group is a second
        # retained revision of the primary's own document.
        pair = nep.build_coherent_evidence_groups((
            (auth_c.document_id, auth_c.revision_id,
             group_c.primary, group_c.support),
            (auth_c.document_id, other_revision,
             excerpts_a[0], ()),
        ))
        assert [group.required for group in pair] == [True, True]
        # The unrelated single-revision control stays optional.
        unrelated = nep.build_coherent_evidence_groups((
            (auth_c.document_id, auth_c.revision_id,
             group_c.primary, group_c.support),
            (auth_a.document_id, auth_a.revision_id,
             group_a.primary, group_a.support),
        ))
        assert [group.required for group in unrelated] == [
            True, False]
        # The exact fit and one-under controls through the
        # helper's returned groups.
        three_joint = ebp.select_evidence_pack_budget(
            three, n_c + n_p1 + n_p2, _character_count)
        assert type(three_joint) is ebp.EvidenceBudgetSelection
        assert three_joint.admitted_total == n_c + n_p1 + n_p2
        assert three_joint.groups == three
        assert three_joint.excerpts == (
            group_c.excerpts()
            + (excerpts_a[0], pair_second_record))
        three_short = ebp.select_evidence_pack_budget(
            three, n_c + n_p1 + n_p2 - 1, _character_count)
        assert type(three_short) is ebp.EvidenceBudgetInsufficient
        # The three-hit control: the budget admits the unrelated
        # primary and exactly one revision of the later document -
        # the coherent required set is indivisible, so no
        # admission may admit one revision with its counterpart
        # shed.
        three_split = ebp.select_evidence_pack_budget(
            three, n_c + n_p1, _character_count)
        assert type(three_split) is ebp.EvidenceBudgetInsufficient
        # The primary-document pair controls through its returned
        # groups.
        pair_joint = ebp.select_evidence_pack_budget(
            pair, n_c + n_p1, _character_count)
        assert type(pair_joint) is ebp.EvidenceBudgetSelection
        assert pair_joint.admitted_total == n_c + n_p1
        assert pair_joint.groups == pair
        pair_short = ebp.select_evidence_pack_budget(
            pair, n_c + n_p1 - 1, _character_count)
        assert type(pair_short) is ebp.EvidenceBudgetInsufficient
        # The unrelated control: the optional group is dropped
        # whole when the complete candidate does not fit and
        # retained in final order when it does.
        unrelated_dropped = ebp.select_evidence_pack_budget(
            unrelated, n_c, _character_count)
        assert type(unrelated_dropped) is ebp.EvidenceBudgetSelection
        assert unrelated_dropped.groups == (unrelated[0],)
        assert unrelated_dropped.admitted_total == n_c
        unrelated_kept = ebp.select_evidence_pack_budget(
            unrelated, n_c + n_a, _character_count)
        assert type(unrelated_kept) is ebp.EvidenceBudgetSelection
        assert unrelated_kept.groups == unrelated
        assert owner.check() == held
        assert not reached


def test_stage_cap_tail_stays_outside_the_pack(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition,
                         pair_cap=1)
        kernel_hits = result.query.hybrid.fusion.hits
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert len(result.stage.hits) == 1
        assert result.stage.hits[0].hit is kernel_hits[0]
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        # The requested count above the admitted prefix returns only
        # that prefix: the admitted stage's undelivered tail (the
        # ordinal-1 hit) stays outside the pack.
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        assert type(pack_result) is nep.NormalEvidencePack
        assert len(pack_result.groups) == 1
        assert pack_result.groups[0].required is True
        assert len(pack_result.pack.excerpts) == 12
        assert all(record.document_id == "a"
                   for record in pack_result.pack.excerpts)
        assert len(pack_result.sources) == 1
        assert pack_result.sources[0][0] == "a"
        assert ep.calls == (
            [("before_read", key_a)]
            + [entry for _ in range(12) for entry in _tri(key_a)]
            + [("before_return", key_a), ("before_return", key_a)])
        assert owner.check() == held
        assert not reached


def test_authorized_rrf_only_stage_preserves_label_reason_and_releases(retained, tmp_path):  # noqa: B950, F811
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")])
    with _transport(retained, tmp_path, policy=policy,
                    collaborator_flags={"worker_crash": True}) as (
        d, root, encoder, identity, final1, first, owner, held,
        reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        stage = result.stage
        assert type(stage) is ordering.RrfOnlyResult
        assert stage.kind == ordering.KIND_RRF_ONLY
        assert stage.reason == "reranker unavailable"
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        # The real stage label and the explicit authorized
        # degradation reason are preserved on the released pack.
        assert type(pack_result) is nep.NormalEvidencePack
        assert (pack_result.stage_kind, pack_result.reason) == (
            ordering.KIND_RRF_ONLY, "reranker unavailable")
        assert len(pack_result.groups) == 1
        assert pack_result.groups[0].required is True
        assert len(pack_result.pack.excerpts) == 12
        assert all(record.document_id == "a"
                   for record in pack_result.pack.excerpts)
        assert len(pack_result.sources) == 1
        assert pack_result.sources[0][0] == "a"
        assert ep.calls == (
            [("before_read", key_a)]
            + [entry for _ in range(12) for entry in _tri(key_a)]
            + [("before_return", key_a), ("before_return", key_a)])
        assert owner.check() == held
        assert not reached


def test_distinct_empty_query_carries_the_distinct_empty_result(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        # The genuinely empty retained result: the current
        # authorization restricts every row of the held snapshot.
        restrictions = p.Restrictions(schema_version=1, corpora=(),
                                      versions=())
        provider = rank_test.projection_test._provider(
            [rank_test.projection_test._authority(restrictions=restrictions)])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        assert result.stage is None
        assert result.query.hybrid.fusion.hits == ()
        ep = _excerpt_provider({})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        # The distinct unavailable result: not a pack, a refusal or
        # an insufficiency, with no authority boundary or excerpt
        # exposure.
        assert type(pack_result) is nep.NormalEvidenceEmpty
        assert pack_result.kind == nep.KIND_EMPTY
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_zero_requested_evidence_is_the_bound_insufficiency(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        assert len(result.query.hybrid.fusion.hits) == 2
        ep = _excerpt_provider({})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=0, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        assert type(pack_result) is nep.NormalEvidenceInsufficient
        assert pack_result.reason == nep.INSUFF_BOUND
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_two_selected_hits_exceed_the_citation_ceiling(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        ep = _excerpt_provider({})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        # Both complete selected hits project twelve spans each: the
        # group above the existing citation selector ceiling is a
        # typed insufficiency with no authority boundary observed and
        # no released partial pack.
        assert 12 * 2 > 16
        assert type(pack_result) is nep.NormalEvidenceInsufficient
        assert pack_result.reason == nep.INSUFF_CEILING
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_forged_result_identity_refuses_the_binding(retained, tmp_path):  # noqa: F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        ep = _excerpt_provider({})
        # A foreign query snapshot identity, pointer generation and
        # pointer bytes - carrying otherwise matching per-row values -
        # refuses at the binding with no released pack.
        foreign_query = replace(
            result.query,
            snapshot_id="0" * 64,
            generation=2,
            pointer_bytes=(bytes([result.query.pointer_bytes[0] ^ 1])
                           + result.query.pointer_bytes[1:]))
        pack_result = nep.project_normal_evidence_pack(
            replace(result, query=foreign_query),
            d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        assert type(pack_result) is nep.NormalEvidenceRefused
        assert pack_result.reason == nep.REASON_BINDING
        # A foreign fusion catalog identity refuses the same way.
        foreign_fusion = replace(result.query.hybrid.fusion,
                                 catalog_id="1" * 64)
        foreign_query2 = replace(result.query,
                                 hybrid=replace(
                                     result.query.hybrid,
                                     fusion=foreign_fusion))
        pack_result2 = nep.project_normal_evidence_pack(
            replace(result, query=foreign_query2),
            d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=_character_count)
        assert type(pack_result2) is nep.NormalEvidenceRefused
        assert pack_result2.reason == nep.REASON_BINDING
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def _release_case(result, d, root, owner, held, override_value,
                  release_index=38):
    """One release-stage case: the projection completes, and only the
    per-identity observation at the entry's own release index is
    overridden.  Returns the entry result, the provider and the bound
    key of the selected source."""
    held_rows = rank_test.projection_test._held_by_ordinal(held)
    top = held_rows[1]
    auth_c = _excerpt_authority(top)
    auth_a = _excerpt_authority(held_rows[0])
    key_c = (auth_c.document_id, auth_c.revision_id,
             auth_c.scope_sha256)
    ep = _excerpt_provider(
        {key_c: auth_c,
         (auth_a.document_id, auth_a.revision_id,
          auth_a.scope_sha256): auth_a},
        override={(key_c, release_index): override_value})
    pack_result = nep.project_normal_evidence_pack(
        result, d["store"], d["derived"], str(root), owner, ep,
        count=1, end=time.monotonic() + END_LEASE,
        request_id=REQUEST_ID, budget=10 ** 6,
        count_sequence=_character_count)
    return pack_result, ep, key_c


def test_release_authority_must_agree_with_the_carried_digest(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        top = held_rows[1]
        auth_a = _excerpt_authority(held_rows[0])
        for override_value in (
                _excerpt_authority(
                    top,
                    restrictions=p.Restrictions(
                        schema_version=1, corpora=(), versions=())),
                auth_a):
            # A same-key differing-digest release observation (the
            # fresh observation's authority digest differs from every
            # carried digest of the key) or a foreign source identity
            # at this entry's own release stage refuses the release
            # with the same held pin intact: no pack is released.
            pack_result, ep, key_c = _release_case(
                result, d, root, owner, held, override_value)
            assert type(pack_result) is nep.NormalEvidenceRefused
            assert pack_result.reason == nep.REASON_RELEASE
            assert ep.calls == (
                [("before_read", key_c)]
                + [entry for _ in range(12) for entry in _tri(key_c)]
                + [("before_return", key_c), ("before_return", key_c)])
        assert owner.check() == held
        assert not reached


def test_release_invalid_observation_refuses_the_release(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        # An observation that is not an authority at this entry's own
        # release stage refuses with the fixed release reason.
        pack_result, ep, key_c = _release_case(
            result, d, root, owner, held, "not-an-authority")
        assert type(pack_result) is nep.NormalEvidenceRefused
        assert pack_result.reason == nep.REASON_RELEASE
        assert ep.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(12) for entry in _tri(key_c)]
            + [("before_return", key_c), ("before_return", key_c)])
        assert owner.check() == held
        assert not reached


def test_failing_counter_is_the_fixed_counter_refusal(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        held_rows = rank_test.projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        pack_result = nep.project_normal_evidence_pack(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE,
            request_id=REQUEST_ID, budget=10 ** 6,
            count_sequence=lambda sequence: "not-a-count")
        # The trusted counter is consulted only at the budget step,
        # after the projection work: its own failure refuses with the
        # fixed counter reason, no citation allocation.
        assert type(pack_result) is nep.NormalEvidenceRefused
        assert pack_result.reason == nep.REASON_COUNTER
        assert ep.calls == (
            [("before_read", key_c)]
            + [entry for _ in range(12) for entry in _tri(key_c)]
            + [("before_return", key_c)])
        assert owner.check() == held
        assert not reached


def test_malformed_inputs_refuse_before_any_retained_read(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        result = _search(d, root, owner, encoder, composition)
        ep = _excerpt_provider({})
        base = dict(request_id=REQUEST_ID, budget=4,
                    count_sequence=_character_count)
        cases = []
        for bad_count in (True, "1", -1):
            cases.append((dict(count=bad_count), nep.REASON_COUNT))
        for bad_request in ("", "r" * 129, "r\ud800"):
            cases.append((dict(request_id=bad_request),
                          nep.REASON_REQUEST))
        for bad_budget in (0, True, "4"):
            cases.append((dict(budget=bad_budget), nep.REASON_BUDGET))
        for bad_counter in (None, 5):
            cases.append((dict(count_sequence=bad_counter),
                          nep.REASON_COUNTER))
        for bad_query in (None, object()):
            cases.append((dict(composition=bad_query),
                          nep.REASON_QUERY))
        for bad_support in (dict(support_plan=object()),
                            dict(annotation_owner=object()),
                            dict(warning=object())):
            cases.append((bad_support, nep.REASON_SUPPORT))
        cases.append((dict(owner=None), nep.REASON_OWNER))
        # The monotonic clock has an arbitrary origin.
        for bad_end in (time.monotonic() + 200.0, time.monotonic(),
                        time.monotonic() - 1.0):
            cases.append((dict(end=bad_end), nep.REASON_END))
        for overrides, expected in cases:
            kwargs = dict(base, count=1,
                          end=time.monotonic() + END_LEASE)
            kwargs.update(overrides)
            count = kwargs.pop("count")
            end = kwargs.pop("end")
            request_id = kwargs.pop("request_id")
            budget = kwargs.pop("budget")
            count_sequence = kwargs.pop("count_sequence")
            composition = kwargs.pop("composition", result)
            owner_arg = kwargs.pop("owner", owner)
            got = nep.project_normal_evidence_pack(
                composition, d["store"], d["derived"], str(root),
                owner_arg, ep, count=count, end=end,
                request_id=request_id, budget=budget,
                count_sequence=count_sequence, **kwargs)
            assert type(got) is nep.NormalEvidenceRefused, (
                overrides, got)
            assert got.reason == expected, (overrides, got)
        # Content-free before any retained read: no authority
        # boundary is observed and the held pin stays intact.
        assert ep.calls == []
        assert owner.check() == held
        assert not reached
