"""Retained citation access follows the current reader through snapshot rollback."""

import time

from slaif_raggedized_helper import private_citation_source as pcs
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_source_read as prs
from test_enriched_snapshot_selection_composition import readback, select
from test_private_citation_source import (
    CORPORA,
    DOC_ID,
    LABELS,
    OPERATIONS_SRC,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _after_cycle,
    _digest,
    _documents,
    _forbidden_session,
    _owners,
    _publish_selection,
    cited_world,  # noqa: F401
    encode_policy,
)
from test_private_online_historical_source_pin import _counting_full_loads
from test_private_online_source_route import (
    _counting_owner_closes,
    _expected_wire_payload,
    _owned_hist_route,
    _owner_setup,
    _source_result,
    psor,
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401


def test_replacement_retained_address_stays_denied_after_rollback(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    model_reached = _forbidden_session(monkeypatch)
    (
        old, peer, snapshot_root, first, policy_root, original_policy, reader, counts,
        retained, _, pack, address_owner, binding, reads, second, advanced, _,
    ) = _owner_setup(cited_world, tmp_path, monkeypatch)

    def read_address(span_id):
        return _owned_hist_route(
            old, snapshot_root, address_owner, binding.revision_id, span_id,
            reader, end=time.monotonic() + 20.0)

    try:
        assert first != second
        assert (advanced.pointer.generation, advanced.pointer.snapshot_id) == (2, second)
        assert readback(peer, snapshot_root, owners=_owners(peer)).pointer == advanced.pointer
        assert reader.read_selection().generation == 1
        selector = pack._registry.pack.selectors[0]
        success = read_address(binding.span_id)
        assert type(success) is psor.OnlineSourceRouteResult
        assert success.status == psor.STATUS_SUCCESS
        assert success.payload == _expected_wire_payload(old, selector, first)

        principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1", "2"), LABELS)
        restrictive = encode_policy([principal], _documents(cited_world["worlds"], (1,)))
        assert restrictive != original_policy
        installed = payload_install.install_policy_payload(
            restrictive, directory=str(policy_root), deadline_ms=30000)
        assert installed.outcome is payload_install.PayloadInstallOutcome.INSTALLED
        _publish_selection(policy_root, 2, restrictive)
        current_policy = reader.read_selection()
        assert (current_policy.generation, current_policy.wire_sha256) == (
            2, _digest(restrictive))
        peer_access = prs._authorize_source_read_fixed_end(
            reader, SUPPLIED, end=time.monotonic() + 20.0, document=DOC_ID,
            revision=peer["revision"].revision_id, scope_bytes=pcs._scope_bytes(peer["scope"]))
        assert peer_access.revision_id == peer["revision"].revision_id

        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)

        def assert_denied(*, check_miss=False):
            before = len(reads)
            before_loads = loads["full"]
            before_closes = closes[:]
            expected = _after_cycle(counts)
            if check_miss:
                before_miss = dict(counts)
                _source_result(read_address("f" * 64))
                assert counts == before_miss
            _source_result(read_address(binding.span_id))
            assert counts == expected
            assert reads[before:] == []
            assert loads["full"] == before_loads
            assert closes == before_closes
            assert retained.state == "ACTIVE"

        assert_denied(check_miss=True)
        assert readback(peer, snapshot_root, owners=_owners(peer)).pointer == advanced.pointer
        reselection = select(old, snapshot_root, first, advanced.pointer.pointer_bytes,
                             owners=_owners(old))
        assert (reselection.pointer.generation, reselection.pointer.snapshot_id) == (3, first)
        assert readback(old, snapshot_root, owners=_owners(old)).pointer == reselection.pointer
        assert reader.read_selection() == current_policy
        assert_denied()
        assert reader.read_selection() == current_policy
        assert not model_reached
    finally:
        retained.close()
        assert retained.state == "CLOSED"
