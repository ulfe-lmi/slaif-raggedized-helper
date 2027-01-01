"""Offline journey from approved originals to current source authorization."""

from contextlib import closing
from hashlib import sha256
from io import BytesIO
from time import monotonic

import pytest

from slaif_raggedized_helper.private_citation_source import _scope_bytes
from slaif_raggedized_helper.private_operator_policy import stream_policy
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_policy_request import PolicyRequestError
from slaif_raggedized_helper.private_policy_selection import (
    PolicySelectOutcome,
    _initialize_empty_policy,
    select_installed_policy,
)
from slaif_raggedized_helper.private_report_publication import Cleanup, Publication
from slaif_raggedized_helper.private_source_read import _authorize_source_read_fixed_end
from slaif_raggedized_helper.provenance_records import Grants, catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from slaif_raggedized_helper.supplied_policy import DocumentRule, PrincipalSpec
from slaif_raggedized_helper.supplied_policy_wire import admit_policy_bytes


def _operator_bytes(principals, rules):
    with BytesIO() as sink:
        policy_id = stream_policy(principals, rules, sink.write)
        return sink.getvalue(), policy_id


def _capture(reader, wire, policy_id, generation):
    current = reader.capture()
    assert current.selection.generation == generation
    assert current.selection.wire_bytes == len(wire)
    assert current.selection.wire_sha256 == sha256(wire).hexdigest()
    assert current.wire_bytes == wire
    assert admit_policy_bytes(current.wire_bytes).policy_id == policy_id
    return current.selection


def _principal(principal_id, supplied, labels):
    return PrincipalSpec(
        principal_id,
        sha256(supplied).digest(),
        ("sources:read",),
        Grants(schema_version=1, corpora=("synthetic",), versions=("1",), labels=labels),
    )


def test_operator_policy_selection_tracks_current_document_access(tmp_path):
    originals = tmp_path / "approved"
    originals.mkdir(mode=0o700)
    body = b"Shared synthetic original.\n"
    with closing(OriginalStore(tmp_path / "original-store")) as store:
        revisions = []
        for document, labels in (("general", ("staff",)), ("restricted", ("review", "staff"))):
            filename = document + ".txt"
            (originals / filename).write_bytes(body)
            source = Source(
                logical_id=document,
                relative_path=filename,
                display_uri=filename,
                corpus="synthetic",
                version="1",
                access_labels=labels,
                processing_approved=True,
                redistribution_rights="allowed",
                media_type="text/plain",
                size=len(body),
                sha256=sha256(body).hexdigest(),
            )
            admitted = store.admit(originals, source)
            revisions.append(store.inspect(admitted.revision_id))

        assert revisions[0].blob == revisions[1].blob == sha256(body).hexdigest()
        assert revisions[0].revision_id != revisions[1].revision_id
        general, restricted = catalog(tuple(revisions))
        assert general.labels == ("staff",)
        assert restricted.labels == ("review", "staff")
        rules = []
        for scope in (general, restricted):
            digest = fingerprint({
                "kind": "embedding-source-scope-v1",
                "scope": scope.model_dump(mode="json"),
            }).removeprefix("sha256:")
            rules.append(DocumentRule(scope.document_id, ((scope.revision_id, digest),)))
        rules = tuple(rules)

        broad = b"synthetic-operator-input-" + b"a" * 24
        staff = b"synthetic-operator-input-" + b"b" * 24
        broad_spec = _principal("broad", broad, ("review", "staff"))
        staff_spec = _principal("staff", staff, ("staff",))

        root = tmp_path / "policy"
        root.mkdir(mode=0o700)
        reader = PolicyCaptureReader(str(root))
        selector = root / "current-policy.json"

        def install(wire):
            receipt = install_policy_payload(wire, directory=str(root))
            assert receipt.outcome is PayloadInstallOutcome.INSTALLED
            assert receipt.wire_digest == sha256(wire).hexdigest()
            assert (root / (receipt.wire_digest + ".bin")).read_bytes() == wire

        empty_wire, empty_id = _operator_bytes((), ())
        install(empty_wire)
        assert not selector.exists()
        first = _initialize_empty_policy(empty_wire, directory=str(root))
        assert first.outcome is PolicySelectOutcome.SELECTED
        assert first.selection is Publication.DURABLE
        assert first.cleanup is Cleanup.CLEAN
        assert first.generation == 1
        assert first.wire_digest == sha256(empty_wire).hexdigest()
        selection = _capture(reader, empty_wire, empty_id, 1)
        assert selection.selection_bytes == first.selection_bytes == selector.read_bytes()

        def publish(principals, document_rules):
            nonlocal selection
            wire, policy_id = _operator_bytes(principals, document_rules)
            install(wire)
            assert reader.read_selection() == selection
            receipt = select_installed_policy(wire, directory=str(root))
            assert receipt.outcome is PolicySelectOutcome.SELECTED
            assert receipt.generation == selection.generation + 1
            selection = _capture(reader, wire, policy_id, receipt.generation)
            assert selection.selection_bytes == receipt.selection_bytes
            return policy_id

        def authorize(supplied, scope):
            return _authorize_source_read_fixed_end(
                reader, supplied, end=monotonic() + 10,
                document=scope.document_id, revision=scope.revision_id,
                scope_bytes=_scope_bytes(scope),
            )

        def allowed(supplied, principal_id, scope, policy_id, rule):
            authorization = authorize(supplied, scope)
            assert authorization.principal_id == principal_id
            assert authorization.policy_id == policy_id
            assert authorization.selection == selection
            assert authorization.document_id == scope.document_id
            assert (authorization.revision_id, authorization.scope_digest) == rule.admitted[0]
            assert store.read_original(authorization.revision_id) == body
            assert authorization.recheck(deadline_ms=1000)
            return authorization

        def refused(supplied, scope):
            with pytest.raises(PolicyRequestError, match="^private policy request refused$"):
                authorize(supplied, scope)

        refused(broad, general)
        refused(staff, general)
        initial_id = publish((broad_spec, staff_spec), rules)
        allowed(broad, "broad", general, initial_id, rules[0])
        earlier = allowed(broad, "broad", restricted, initial_id, rules[1])
        staff_earlier = allowed(staff, "staff", general, initial_id, rules[0])
        refused(staff, restricted)

        narrowed_id = publish((_principal("broad", broad, ("staff",)), staff_spec), rules)
        assert not earlier.recheck(deadline_ms=1000)
        assert not staff_earlier.recheck(deadline_ms=1000)
        refused(broad, restricted)
        refused(staff, restricted)
        allowed(broad, "broad", general, narrowed_id, rules[0])
        allowed(staff, "staff", general, narrowed_id, rules[0])

        # The broader grant returns while the restricted document pair is withdrawn.
        withdrawn_id = publish((broad_spec, staff_spec), rules[:1])
        refused(broad, restricted)
        refused(staff, restricted)
        allowed(broad, "broad", general, withdrawn_id, rules[0])
        allowed(staff, "staff", general, withdrawn_id, rules[0])
        assert selection.generation == 4
        assert len({empty_id, initial_id, narrowed_id, withdrawn_id}) == 4
        assert tuple(store.inspect(row.revision_id) for row in revisions) == tuple(revisions)
        assert store.read_original(restricted.revision_id) == body
