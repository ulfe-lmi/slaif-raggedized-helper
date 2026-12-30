"""Synthetic structured-text store and guarded Gateway composition evidence."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import private_online_serving_annotation_authority as authority_reader
from slaif_raggedized_helper import private_online_serving_document_annotation as annotation
from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.jobs import AnnotationJournal, JOURNAL_DIR
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)
from slaif_raggedized_helper.private_online_serving_status import nominal_route_evidence
from slaif_raggedized_helper.provenance_records import Restrictions
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_bundle_inputs import GRANTS_OK, fd_count, namespace
from test_contextualization_command_input import _write_private
from test_contextualization_model_route import make_gateway_config
from test_contextualization_owned_reuse import (
    MODEL_ROUTE,
    POLICY,
    POLICY_OTHER,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _journal_root,
    _message_item,
    _read_journal,
    _widest_source_fragment,
)
from test_parent_request_seam_composition import SAMPLING, TEMPLATE_ID
from test_private_online_serving_document_job import (
    RUNTIME,
    independent_plan,
    text_input,  # noqa: F401 - real structured-text stores
)

RUNTIME_SCOPE = "synthetic-gateway-runtime"
RESPONSES_PATH = "/v1/responses"
CAPACITY = 1024
PROMPT_COUNT = CAPACITY - SAMPLING.max_output_tokens


@pytest.fixture
def document(tmp_path, text_input):  # noqa: F811 - imported fixture
    args, revision, extracted, target = text_input
    restrictions = Restrictions(schema_version=1, versions=("v1",))
    plan = independent_plan(
        revision, extracted.dependency, extracted.blocks, target, GRANTS_OK, restrictions, RUNTIME,
    )
    authority = {
        "schema": 1,
        "grants": GRANTS_OK.model_dump(mode="json"),
        "restrictions": restrictions.model_dump(mode="json"),
        "template_id": TEMPLATE_ID,
        "policy": POLICY,
        "runtime": RUNTIME,
    }
    raw = json.dumps(authority).encode()
    authority_path = _write_private(tmp_path / "authority", "approval.json", raw)
    journal = _journal_root(tmp_path, "annotation-journal")
    pin = journal.stat()
    approval = annotation.ServingDocumentAnnotationApproval(
        authority_path=authority_path,
        authority_sha256=sha256(raw).hexdigest(),
        job_id=plan.job_id,
        plan_sha256=sha256(plan.plan_bytes).hexdigest(),
        model=MODEL_ROUTE,
        sampling=SAMPLING,
        output_reserve=SAMPLING.max_output_tokens,
        journal_root=str(journal),
        journal_device=pin.st_dev,
        journal_inode=pin.st_ino,
    )
    return args, target, plan, approval


def _gateway_config(port):
    config = make_gateway_config(
        port, caps=RouteCapabilities(json_mode=True), max_retries=5,
        reserve=SAMPLING.max_output_tokens,
    )
    generator = config.generator
    route = generator.route.model_copy(update={"model": MODEL_ROUTE.name})
    return config.model_copy(update={
        "generator": generator.model_copy(update={"route": route, "deadline_seconds": 5.0}),
    })


def _peer(server, target, *, on_request=None):
    support = _widest_source_fragment(target)
    payload = _annotation_json(_grounded_context(support), [support.block_id])
    reply = _completed_scenario([_message_item("msg_document", payload)])

    def scenario(handler, request):
        if on_request is not None:
            on_request()
        reply(handler, request)

    return server(scenario)


def _declaration(config, counter):
    return GatewayTextCountDeclaration(
        route_identity=nominal_route_evidence(config.generator.route).route_identity,
        runtime_scope=RUNTIME_SCOPE,
        tokenizer_policy="synthetic-observation-policy",
        template_build_id="synthetic-render-build",
        context_capacity=CAPACITY,
        payload_cap_bytes=64 * 1024,
        count_bytes=GatewayTextCounterWithEnd(counter),
    )


def _run(document, config, counter, **overrides):
    args, _, _, approval = document
    options = dict(
        approval=approval,
        config=config,
        expected_runtime_scope=RUNTIME_SCOPE,
        count_declaration=_declaration(config, counter),
        call_allowance=1,
        end=time.monotonic() + 20.0,
    )
    return annotation.run_serving_document_annotation(*args, **(options | overrides))


def _change_authority(approval):
    path = Path(approval.authority_path)
    raw = json.loads(path.read_bytes())
    raw["policy"] = POLICY_OTHER
    path.write_text(json.dumps(raw))


def _inventory(document):
    args, _, _, _ = document
    return tuple(namespace(root) for root in args[:2])


def _journal(document):
    _, _, plan, approval = document
    return _read_journal(approval.journal_root, plan.plan_bytes)


def _attempts(envelope):
    return {
        event["state"]["attempt_id"] for event in envelope["events"]
        if event["state"]["attempt_id"] is not None
    }


def _refused(receipt):
    assert receipt.result == "REFUSED"
    assert receipt.container_id is None and receipt.member_sha256 is None


def _unexpected_count(*_):
    pytest.fail("the zero-count test reached the counter")


def test_exact_plan_one_post_one_publication_and_same_root_zero_attempt_reuse(
    document, server, monkeypatch,
):
    args, target, plan, approval = document
    peer = _peer(server, target)
    config = _gateway_config(peer.port)
    end = time.monotonic() + 20.0
    reads = []
    counted = []
    original_close = OriginalStore.close
    derived_close = Store.close
    real_open = Store.__init__
    real_publish = Store.publish
    real_authority_read = annotation.read_approved_serving_annotation_authority
    published = []

    def observe_original_close(store):
        original_close(store)
        reads.append("original")

    def observe_derived_close(store):
        derived_close(store)
        if store._existing:
            reads.append("derived")

    def observe_open(store, root):
        assert reads == ["derived", "original"]
        assert root == args[1]
        reads.clear()
        real_open(store, root)

    def observe_publish(store, metadata, members):
        locator = real_publish(store, metadata, members)
        published.append((locator, sha256(members[0].data).hexdigest()))
        return locator

    approval_reads = []

    def observe_authority(path, digest, until):
        approval_reads.append(until)
        return real_authority_read(path, digest, until)

    def count(body, dispatch_end):
        assert time.monotonic() < dispatch_end < end
        counted.append((body, dispatch_end))
        return PROMPT_COUNT

    monkeypatch.setattr(OriginalStore, "close", observe_original_close)
    monkeypatch.setattr(Store, "close", observe_derived_close)
    monkeypatch.setattr(Store, "__init__", observe_open)
    monkeypatch.setattr(Store, "publish", observe_publish)
    # The initial check uses the caller's end. The later observations use
    # authority.bind, which resolves the same checked reader in its own module.
    monkeypatch.setattr(annotation, "read_approved_serving_annotation_authority", observe_authority)
    monkeypatch.setattr(
        authority_reader, "read_approved_serving_annotation_authority", observe_authority,
    )
    fds = fd_count()

    first = _run(document, config, count, end=end)
    assert first.result == first.durable_status == "COMPLETE"
    assert first.resume_path == "dispatch"
    assert first.job_id == plan.job_id == approval.job_id
    assert first.plan_sha256 == sha256(plan.plan_bytes).hexdigest()
    assert first.store_cleanup == "clean"
    assert first.count_invocations == first.adapter_invocations == 1
    assert first.boundary.attempted_template_work == 0
    assert first.boundary.attempted_model_calls == first.boundary.known_responses == 1
    assert first.boundary.remaining_dispatches == 0
    assert first.usage.input_tokens == 111 and first.usage.output_tokens == 6
    assert first.usage.prefill_tokens is None and first.usage.cache_hit_tokens is None
    assert peer.paths == [RESPONSES_PATH]
    body, dispatch_end = counted[0]
    assert approval_reads == [end, end, end, dispatch_end, end, end]
    assert body == peer.requests[0].body
    wire = json.loads(body)
    assert wire["model"] == MODEL_ROUTE.name
    assert wire["temperature"] == SAMPLING.temperature and wire["top_p"] == SAMPLING.top_p
    assert wire["max_output_tokens"] + PROMPT_COUNT == CAPACITY
    assert published == [(first.container_id.removeprefix("sha256:"), first.member_sha256)]
    assert first.member_sha256 not in (first.plan_sha256, published[0][0])
    completed_journal = _journal(document)
    assert len(_attempts(completed_journal)) == len(completed_journal["outputs"]) == 1
    assert completed_journal["events"][-1]["state"]["output"]["ref"] == first.container_id

    second = _run(document, config, _unexpected_count, call_allowance=0)
    assert second.result == second.durable_status == "COMPLETE"
    assert second.resume_path == "reuse"
    assert (second.job_id, second.plan_sha256, second.container_id, second.member_sha256) == (
        first.job_id, first.plan_sha256, first.container_id, first.member_sha256,
    )
    assert second.count_invocations == second.adapter_invocations == 0
    assert second.boundary.attempted_model_calls == second.boundary.remaining_dispatches == 0
    assert second.usage is None and second.store_cleanup == "clean"
    assert peer.paths == [RESPONSES_PATH]
    assert len(published) == 1 and _journal(document) == completed_journal
    assert fd_count() == fds


def test_zero_allowance_inspects_fresh_job_without_attempt(document, server):
    _, target, _, _ = document
    peer = _peer(server, target)
    before = _inventory(document)

    receipt = _run(document, _gateway_config(peer.port), _unexpected_count, call_allowance=0)
    assert receipt.result == "RETAINED" and receipt.durable_status == "PENDING"
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    assert receipt.boundary.attempted_model_calls == receipt.boundary.remaining_dispatches == 0
    assert receipt.store_cleanup == "clean"
    journal = _journal(document)
    assert not _attempts(journal) and not journal["outputs"]
    assert not peer.requests and _inventory(document) == before


@pytest.mark.parametrize("phase", ["entry", "before-attempt", "count", "response", "reuse"])
def test_changed_policy_refusal_leaves_no_new_publication(document, server, monkeypatch, phase):
    args, target, _, approval = document
    peer = _peer(server, target, on_request=lambda: _change_authority(approval)
                 if phase == "response" else None)
    config = _gateway_config(peer.port)
    if phase == "reuse":
        complete = _run(document, config, lambda *_: PROMPT_COUNT)
        assert complete.result == "COMPLETE"
        existing = _journal(document)
        real_load = Store.load

        def observe_member(store, container):
            snapshot = real_load(store, container)
            if container == complete.container_id.removeprefix("sha256:"):
                _change_authority(approval)
            return snapshot

        monkeypatch.setattr(Store, "load", observe_member)
    elif phase == "entry":
        _change_authority(approval)
    elif phase == "before-attempt":
        real_open = Store.__init__

        def observe_open(store, root):
            real_open(store, root)
            assert root == args[1]
            _change_authority(approval)

        monkeypatch.setattr(Store, "__init__", observe_open)

    def count(*_):
        if phase == "count":
            _change_authority(approval)
        return PROMPT_COUNT

    before = _inventory(document)
    fds = fd_count()
    receipt = _run(document, config, count, call_allowance=0 if phase == "reuse" else 1)
    _refused(receipt)
    assert receipt.store_cleanup == (None if phase == "entry" else "clean")
    invoked = int(phase in ("count", "response"))
    dispatched = int(phase == "response")
    assert receipt.count_invocations == receipt.adapter_invocations == invoked
    assert len(peer.requests) == int(phase in ("response", "reuse"))
    if receipt.boundary is not None:
        assert receipt.boundary.attempted_model_calls == dispatched
        assert receipt.boundary.known_responses == dispatched
    if phase == "response":
        assert receipt.usage.input_tokens == 111 and receipt.usage.output_tokens == 6
    else:
        assert receipt.usage is None
    if phase == "entry":
        assert not (Path(approval.journal_root) / JOURNAL_DIR).exists()
    elif phase == "reuse":
        assert _journal(document) == existing
    else:
        journal = _journal(document)
        assert len(_attempts(journal)) == invoked
        assert journal["events"][-1]["state"]["status"] != "COMPLETE"
        assert not journal["outputs"]
    assert _inventory(document) == before
    assert fd_count() == fds


@pytest.mark.parametrize("fault", [
    "allowance", "boolean-allowance", "scope", "unbounded-counter", "job", "plan",
    "journal-inode", "journal-alias", "model", "sampling", "reserve", "expired",
])
def test_bad_approval_or_setup_precedes_dispatch_and_store_writes(document, server, fault):
    args, target, _, approval = document
    peer = _peer(server, target)
    config = _gateway_config(peer.port)
    overrides = {
        "allowance": {"call_allowance": 2},
        "boolean-allowance": {"call_allowance": True},
        "scope": {"expected_runtime_scope": "different-runtime"},
        "unbounded-counter": {
            "count_declaration": replace(_declaration(config, _unexpected_count),
                                         count_bytes=lambda _: PROMPT_COUNT),
        },
        "job": {"approval": replace(approval, job_id="sha256:" + "f" * 64)},
        "plan": {"approval": replace(approval, plan_sha256="f" * 64)},
        "journal-inode": {"approval": replace(approval, journal_inode=approval.journal_inode + 1)},
        "journal-alias": {"approval": replace(
            approval, journal_root=args[1], journal_device=Path(args[1]).stat().st_dev,
            journal_inode=Path(args[1]).stat().st_ino,
        )},
        "model": {
            "approval": replace(approval, model=MODEL_ROUTE.model_copy(update={"name": "other"})),
        },
        "sampling": {"approval": replace(approval, sampling=replace(SAMPLING, temperature=0.1))},
        "reserve": {"approval": replace(approval, output_reserve=approval.output_reserve + 1)},
        "expired": {"end": time.monotonic() - 0.1},
    }[fault]
    before = _inventory(document)
    fds = fd_count()

    receipt = _run(document, config, _unexpected_count, **overrides)
    _refused(receipt)
    assert receipt.job_id is None and receipt.plan_sha256 is None
    assert receipt.store_cleanup is None
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    assert not peer.requests and not (Path(approval.journal_root) / JOURNAL_DIR).exists()
    assert _inventory(document) == before and fd_count() == fds


@pytest.mark.parametrize("counted_tokens", [None, PROMPT_COUNT + 1])
def test_invalid_rendered_budget_keeps_one_attempt_and_zero_posts(document, server, counted_tokens):
    _, target, _, _ = document
    peer = _peer(server, target)
    config = _gateway_config(peer.port)
    before = _inventory(document)
    fds = fd_count()

    receipt = _run(document, config, lambda *_: counted_tokens)
    _refused(receipt)
    assert receipt.store_cleanup == "clean"
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.boundary.attempted_model_calls == 0 and not peer.requests
    first = _journal(document)
    assert len(_attempts(first)) == 1 and not first["outputs"]

    next_receipt = _run(document, config, _unexpected_count)
    assert next_receipt.result == "RETAINED"
    assert next_receipt.count_invocations == next_receipt.adapter_invocations == 0
    assert _journal(document) == first
    assert _inventory(document) == before and fd_count() == fds


def test_transport_failure_has_no_internal_retry_or_new_attempt(document, closed_port):
    before = _inventory(document)
    fds = fd_count()
    config = _gateway_config(closed_port)

    receipt = _run(document, config, lambda *_: PROMPT_COUNT)
    _refused(receipt)
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.boundary.attempted_model_calls == receipt.boundary.pre_dispatch_failures == 1
    assert receipt.boundary.known_responses == 0
    assert receipt.store_cleanup == "clean"
    first = _journal(document)
    assert len(_attempts(first)) == 1 and not first["outputs"]

    next_receipt = _run(document, config, _unexpected_count)
    assert next_receipt.result == "RETAINED" and _journal(document) == first
    assert next_receipt.boundary.attempted_model_calls == 0
    assert _inventory(document) == before and fd_count() == fds


def test_count_interruption_keeps_identity_and_releases_owners(document, server, monkeypatch):
    _, target, plan, approval = document
    peer = _peer(server, target)
    config = _gateway_config(peer.port)
    body_interruption = KeyboardInterrupt("synthetic non-authoritative counter interruption")
    release_interruption = KeyboardInterrupt("synthetic non-authoritative release interruption")
    real_close = Store.close

    def count(*_):
        raise body_interruption

    def close(store):
        real_close(store)
        if not store._existing:
            raise release_interruption

    monkeypatch.setattr(Store, "close", close)
    before = _inventory(document)
    fds = fd_count()
    with pytest.raises(KeyboardInterrupt) as failure:
        _run(document, config, count)
    assert failure.value is body_interruption
    assert not peer.requests
    with AnnotationJournal(approval.journal_root).own(plan.plan_bytes) as journal:
        envelope, _ = journal.read()
    assert len(_attempts(envelope)) == 1 and not envelope["outputs"]
    assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    assert _inventory(document) == before and fd_count() == fds


def test_cleanup_failure_withholds_complete_receipt_and_keeps_usage(document, server, monkeypatch):
    _, target, _, _ = document
    peer = _peer(server, target)
    real_close = Store.close

    def close(store):
        real_close(store)
        if not store._existing:
            raise OSError("synthetic writable-store cleanup fault")

    monkeypatch.setattr(Store, "close", close)
    fds = fd_count()
    receipt = _run(document, _gateway_config(peer.port), lambda *_: PROMPT_COUNT)
    _refused(receipt)
    assert receipt.durable_status == "COMPLETE" and receipt.store_cleanup == "pending"
    assert receipt.usage.input_tokens == 111 and receipt.boundary.known_responses == 1
    assert peer.paths == [RESPONSES_PATH]
    envelope = _journal(document)
    assert len(_attempts(envelope)) == len(envelope["outputs"]) == 1
    assert fd_count() == fds


def test_dispatch_checks_journal_protection_after_counting(document, server):
    _, target, _, approval = document
    peer = _peer(server, target)
    journal_root = Path(approval.journal_root)
    before = _inventory(document)
    fds = fd_count()

    def count(*_):
        journal_root.chmod(0o755)
        return PROMPT_COUNT

    try:
        receipt = _run(document, _gateway_config(peer.port), count)
    finally:
        journal_root.chmod(0o700)

    _refused(receipt)
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.boundary.attempted_model_calls == 0 and not peer.requests
    assert receipt.store_cleanup == "clean"
    envelope = _journal(document)
    assert len(_attempts(envelope)) == 1 and not envelope["outputs"]
    assert _inventory(document) == before and fd_count() == fds


def test_completed_journal_with_missing_member_refuses_reuse(document, server):
    args, target, _, _ = document
    peer = _peer(server, target)
    config = _gateway_config(peer.port)
    complete = _run(document, config, lambda *_: PROMPT_COUNT)
    assert complete.result == "COMPLETE"
    envelope = _journal(document)
    (Path(args[1]) / "derived/v1/objects" / complete.member_sha256).unlink()
    before = _inventory(document)
    fds = fd_count()

    receipt = _run(document, config, _unexpected_count, call_allowance=0)
    _refused(receipt)
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    assert receipt.boundary.attempted_model_calls == 0 and receipt.store_cleanup == "clean"
    assert peer.paths == [RESPONSES_PATH] and _journal(document) == envelope
    assert _inventory(document) == before and fd_count() == fds
