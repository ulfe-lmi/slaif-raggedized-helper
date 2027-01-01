"""Installed document run witness with synthetic stores and an owned recording peer."""

from dataclasses import fields
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper.config import load_config
from slaif_raggedized_helper.context_generation import parent_serialization, target_serialization
from slaif_raggedized_helper.context_model_route import RouteBoundaryEvidence
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.jobs import AnnotationJournal
from slaif_raggedized_helper.private_document_job_count import measure_document_job
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationReceipt,
)
from test_annotation_command_template import V2
from test_contextualization_command_input import _write_private
from test_contextualization_owned_reuse import _read_journal
from test_document_job_count_journey import (
    _snapshot,
    authored_pdf as authored_pdf,
    pdf_stores as pdf_stores,
    pinned_pdf as pinned_pdf,
    reviewed_job as reviewed_job,
    selection as selection,
    text_bundle as text_bundle,
)
from test_document_review_command import _invoke, _review, _wire
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _attempts,
    _declaration,
)

_REFUSED = b'{"schema":1,"status":"run_refused"}\n'


def _approved(reviewed_job, tmp_path, *, config=None):
    bundle, _, target, approval, _, peer, measure = reviewed_job
    before = _snapshot(tmp_path, bundle)
    payloads = []
    end = time.monotonic() + 20

    def count(body, until):
        assert time.monotonic() < until == end
        payloads.append(body)
        return PROMPT_COUNT

    config = measure["config"] if config is None else config
    declaration = _declaration(config, count)
    measured = measure_document_job(
        **(measure | {"config": config}), count_declaration=declaration, end=end,
    )
    (wire,) = payloads
    assert (measured.job_id, measured.plan_sha256, measured.chunk_id) == (
        approval.job_id, approval.plan_sha256, target.chunk_id,
    )
    assert measured.wire_sha256 == sha256(wire).hexdigest()
    assert measured.input_tokens == PROMPT_COUNT and not peer.requests
    assert _snapshot(tmp_path, bundle) == before

    config_raw = _wire(config.model_dump(mode="json"))
    config_path = _write_private(tmp_path / "run-config", "config.json", config_raw)
    assert load_config(config_path) == config
    approved = {
        "schema": 1, "input_sha256": measure["input_sha256"],
        "review_sha256": measure["review_sha256"], "job_id": approval.job_id,
        "plan_sha256": approval.plan_sha256, "config_path": config_path,
        "config_sha256": sha256(config_raw).hexdigest(),
        "expected_runtime_scope": measure["expected_runtime_scope"], "call_allowance": 1,
        "count": {
            name: getattr(declaration, name)
            for name in (
                "route_identity", "runtime_scope", "tokenizer_policy", "template_build_id",
                "context_capacity", "payload_cap_bytes",
            )
        } | {"wire_sha256": measured.wire_sha256, "input_tokens": measured.input_tokens},
    }
    # The fixture acts as the independent operator and writes this separate approval.
    return approved, wire


def _command(tmp_path, measure, approved):
    raw = _wire(approved)
    path = _write_private(tmp_path / "run-approval", "approval.json", raw)
    return (
        "document", "run", "--approval", path, "--input-sha256", measure["input_sha256"],
        "--approval-sha256", sha256(raw).hexdigest(), "--input", measure["input_path"],
    )


def _receipt(result, status, code, approval):
    assert (result.returncode, result.stderr) == (code, b""), result.stderr
    value = json.loads(result.stdout)
    assert result.stdout == _wire(value)
    keys = {field.name for field in fields(ServingDocumentAnnotationReceipt)} - {"result"}
    assert value.keys() == keys | {"schema", "status"}
    assert type(value["schema"]) is int and value["schema"] == 1
    assert (value["status"], value["job_id"], value["plan_sha256"]) == (
        status, approval.job_id, approval.plan_sha256,
    )
    assert value["store_cleanup"] == "clean"
    assert value["boundary"].keys() == {field.name for field in fields(RouteBoundaryEvidence)}
    assert all(type(count) is int and count >= 0 for count in value["boundary"].values())
    if status != "COMPLETE":
        assert value["container_id"] is value["member_sha256"] is None
    return value


def _account(value, *, calls, responses):
    assert value["count_invocations"] == value["adapter_invocations"] == calls
    assert value["boundary"] == {
        "attempted_template_work": 0, "attempted_model_calls": calls,
        "pre_dispatch_failures": 0, "known_responses": responses,
        "ambiguous_dispatches": 0, "remaining_dispatches": 0,
    }


def _plan_bytes(measure):
    result = _review(measure["input_path"], measure["input_sha256"])
    assert result.returncode == 0 and sha256(result.stdout).hexdigest() == measure["review_sha256"]
    row, = [row for row in json.loads(result.stdout)["jobs"] if row["job_id"] == measure["job_id"]]
    return row["plan"].encode("utf-8")


@pytest.mark.parametrize(("selection", "reviewed_job"), [("text", V2), ("native-pdf", V2)],
                         indirect=True)
def test_document_run_posts_exact_approved_wire_and_reuses(reviewed_job, tmp_path):
    bundle, stored, target, approval, _, peer, measure = reviewed_job
    approved, measured_wire = _approved(reviewed_job, tmp_path)
    plan = _plan_bytes(measure)
    zero = _command(tmp_path, measure, approved | {"call_allowance": 0})
    stores_before = _snapshot(Path(bundle[0]), bundle)
    fresh = _receipt(_invoke(*zero), "RETAINED", 3, approval)
    assert (fresh["resume_path"], fresh["durable_status"], fresh["usage"]) == (
        "inspect", "PENDING", None,
    )
    _account(fresh, calls=0, responses=0)
    journal = _read_journal(approval.journal_root, plan)
    assert not _attempts(journal) and not journal["outputs"] and not peer.requests
    assert _snapshot(Path(bundle[0]), bundle) == stores_before

    manifests = Path(bundle[1]) / "derived" / "v1" / "manifests"
    before = set(manifests.iterdir())
    first = _receipt(_invoke(*_command(tmp_path, measure, approved)), "COMPLETE", 0, approval)
    assert (first["resume_path"], first["durable_status"]) == ("dispatch", "COMPLETE")
    _account(first, calls=1, responses=1)
    assert first["usage"] == {
        "input_tokens": 111, "output_tokens": 6, "prefill_tokens": None, "cache_hit_tokens": None,
    }
    assert peer.paths == [RESPONSES_PATH] and peer.requests[0].body == measured_wire
    wire = json.loads(measured_wire)
    assert wire["reasoning"] == {"effort": "none"}
    assert wire["input"] == [{
        "type": "message", "role": "user", "content": [
            {"type": "input_text", "text": parent_serialization(
                stored.revision.revision_id, stored.dependency.extraction_id, stored.blocks,
            )},
            {"type": "input_text", "text": target_serialization(target)},
        ],
    }]
    locator = first["container_id"].removeprefix("sha256:")
    assert {path.name for path in set(manifests.iterdir()) - before} == {locator}
    assert before <= set(manifests.iterdir())
    with Store._open_existing(bundle[1], end=time.monotonic() + 10) as store:
        with AnnotationJournal(approval.journal_root).verify_complete(plan) as owner:
            assert owner.verified_output(store).ref == first["container_id"]
            (member,) = store.load(locator).members
            assert sha256(member.data).hexdigest() == first["member_sha256"]
    journal = _read_journal(approval.journal_root, plan)
    assert len(_attempts(journal)) == len(journal["outputs"]) == 1

    zero = _command(tmp_path, measure, approved | {"call_allowance": 0})
    after_dispatch = _snapshot(tmp_path, bundle)
    reused = _receipt(_invoke(*zero), "COMPLETE", 0, approval)
    assert (reused["resume_path"], reused["durable_status"], reused["usage"]) == (
        "reuse", "COMPLETE", None,
    )
    _account(reused, calls=0, responses=0)
    assert reused["container_id"] == first["container_id"]
    assert reused["member_sha256"] == first["member_sha256"]
    assert peer.paths == [RESPONSES_PATH] and _snapshot(tmp_path, bundle) == after_dispatch


@pytest.mark.parametrize(("selection", "reviewed_job"), [("text", V2)], indirect=True)
def test_document_run_preflight_refusals_leave_no_attempt(reviewed_job, tmp_path):
    bundle, _, _, annotation, _, peer, measure = reviewed_job
    approved, _ = _approved(reviewed_job, tmp_path)
    wrong = "0" * 64
    for changes in (
        {"input_sha256": wrong}, {"review_sha256": wrong}, {"config_sha256": wrong},
        {"count": approved["count"] | {"wire_sha256": wrong}},
        {"count": approved["count"] | {"input_tokens": PROMPT_COUNT + 1}},
    ):
        command = _command(tmp_path, measure, approved | changes)
        before = _snapshot(tmp_path, bundle)
        denied = _invoke(*command)
        assert (denied.returncode, denied.stdout, denied.stderr) == (2, _REFUSED, b"")
        assert not peer.requests and _snapshot(tmp_path, bundle) == before

    journal = Path(annotation.journal_root)
    journal.rename(journal.with_name("previous-journal"))
    journal.mkdir(mode=0o700)
    command = _command(tmp_path, measure, approved)
    before = _snapshot(tmp_path, bundle)
    denied = _invoke(*command)
    assert (denied.returncode, denied.stdout, denied.stderr) == (2, _REFUSED, b"")
    assert not peer.requests and _snapshot(tmp_path, bundle) == before


@pytest.mark.parametrize(("selection", "reviewed_job"), [("text", V2)], indirect=True)
def test_document_run_failed_post_retains_accounting_without_retry(reviewed_job, tmp_path, server):
    bundle, _, _, approval, _, unused_peer, measure = reviewed_job

    def rejected(handler, request):
        handler._send_json(503, {"error": {"message": "synthetic private backend detail"}})

    peer = server(rejected)
    config = measure["config"]
    generator = config.generator
    route = generator.route.model_copy(update={"base_url": f"{peer.url}/v1"})
    config = config.model_copy(update={"generator": generator.model_copy(update={"route": route})})
    approved, wire = _approved(reviewed_job, tmp_path, config=config)
    plan = _plan_bytes(measure)
    before = _snapshot(Path(bundle[0]), bundle)
    command = _command(tmp_path, measure, approved)
    failed = _receipt(_invoke(*command), "REFUSED", 2, approval)
    assert failed["resume_path"] == "dispatch" and failed["usage"] is None
    _account(failed, calls=1, responses=1)
    assert peer.paths == [RESPONSES_PATH] and peer.requests[0].body == wire
    assert not unused_peer.requests and _snapshot(Path(bundle[0]), bundle) == before
    journal = _read_journal(approval.journal_root, plan)
    assert len(_attempts(journal)) == 1 and not journal["outputs"]

    afterward = _snapshot(tmp_path, bundle)
    retained = _receipt(_invoke(*command), "RETAINED", 3, approval)
    assert (retained["resume_path"], retained["durable_status"]) == (
        "inspect", journal["events"][-1]["state"]["status"],
    )
    assert retained["count_invocations"] == retained["adapter_invocations"] == 0
    assert retained["boundary"]["attempted_model_calls"] == 0 and retained["usage"] is None
    assert peer.paths == [RESPONSES_PATH] and _snapshot(tmp_path, bundle) == afterward
