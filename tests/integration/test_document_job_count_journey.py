"""Compare offline document job measurement with an approved synthetic loopback run."""

from contextlib import closing
from dataclasses import FrozenInstanceError, fields
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import ingestion_store
from slaif_raggedized_helper.context_generation import parent_serialization, target_serialization
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
    run_serving_document_annotation,
)
from slaif_raggedized_helper.source_admission import OriginalStore
from test_annotation_command_template import V2
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    authored_pdf as authored_pdf,
    pdf_stores as pdf_stores,
    pinned_pdf as pinned_pdf,
)
from test_contextualization_owned_reuse import (
    POLICY_OTHER,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _message_item,
    _widest_source_fragment,
)
from test_document_job_review_journey import text_bundle as text_bundle
from test_document_review_command import _inventory, _review, _wire, selection as selection
from test_parent_request_seam_composition import TEMPLATE_ID
from test_private_native_annotation_journey import _guard_transport
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    RUNTIME_SCOPE,
    _declaration,
    _gateway_config,
)


@pytest.fixture
def reviewed_job(selection, tmp_path, server, request):  # noqa: F811 - imported fixture
    bundle, targets, options, payload = selection
    template = request.param
    if template == TEMPLATE_ID:
        authority = Path(options["authority_path"])
        raw = _wire(json.loads(authority.read_bytes()) | {"template_id": TEMPLATE_ID})
        authority.write_bytes(raw)
        digest = sha256(raw).hexdigest()
        options["authority_sha256"] = payload["authority_sha256"] = digest

    raw = _wire(payload)
    input_path = _write_private(tmp_path / "input", "selection.json", raw)
    input_sha256 = sha256(raw).hexdigest()
    result = _review(input_path, input_sha256)
    assert (result.returncode, result.stderr) == (0, b""), result.stderr
    review = json.loads(result.stdout)
    assert result.stdout == _wire(review)
    assert [row["chunk_id"] for row in review["jobs"]] == [row[0] for row in targets]
    row = review["jobs"][-1]
    chunk_id, journal, device, inode = targets[-1]
    assert len(targets) == (1 if payload["native_page_sha256"] is not None else 2)
    assert json.loads(row["plan"])["template_id"] == template
    assert (row["journal_device"], row["journal_inode"]) == (device, inode)

    with closing(OriginalStore(bundle[0])) as originals, Store(bundle[1]) as derived:
        stored = ingestion_store.load(originals, derived, bundle[2])
    target = next(chunk for chunk in stored.chunks if chunk.chunk_id == chunk_id)
    if payload["native_page_sha256"] is None:
        fragment = _widest_source_fragment(target)
        context, block_id = _grounded_context(fragment), fragment.block_id
    else:
        context, block_id = "AAAA", stored.blocks[0].block_id
    block = next(block for block in stored.blocks if block.block_id == block_id)
    support = f"B{block.order}" if template == V2 else block_id
    response = _annotation_json(context, [support])
    peer = server(_completed_scenario([_message_item("msg_document_count", response)]))
    config = _gateway_config(peer.port)
    if template == V2:
        generator = config.generator
        route = generator.route
        caps = route.capabilities.model_copy(update={"reasoning_none": True})
        config = config.model_copy(update={"generator": generator.model_copy(
            update={"route": route.model_copy(update={"capabilities": caps})},
        )})
    approval = ServingDocumentAnnotationApproval(
        **options, job_id=row["job_id"], plan_sha256=row["plan_sha256"],
        journal_root=journal, journal_device=device, journal_inode=inode,
    )
    measure = dict(
        input_path=input_path, input_sha256=input_sha256,
        review_sha256=sha256(result.stdout).hexdigest(), job_id=approval.job_id,
        plan_sha256=approval.plan_sha256, config=config, expected_runtime_scope=RUNTIME_SCOPE,
    )
    return bundle, stored, target, approval, payload["native_page_sha256"], peer, measure


def _dispatch(reviewed_job):
    bundle, _, target, approval, pin, peer, measure = reviewed_job
    calls = []

    def count(body, end):
        assert time.monotonic() < end
        calls.append(body)
        return PROMPT_COUNT

    config = measure["config"]
    receipt = run_serving_document_annotation(
        *bundle, target.chunk_id, approval=approval, config=config,
        expected_runtime_scope=RUNTIME_SCOPE, count_declaration=_declaration(config, count),
        call_allowance=1, end=time.monotonic() + 20, native_page_sha256=pin,
    )
    assert receipt.result == receipt.durable_status == "COMPLETE"
    assert (receipt.job_id, receipt.plan_sha256) == (approval.job_id, approval.plan_sha256)
    assert receipt.count_invocations == receipt.boundary.attempted_model_calls == 1
    assert peer.paths == [RESPONSES_PATH]
    assert calls == [peer.requests[0].body]
    return calls[0]


def _snapshot(tmp_path, bundle):
    return _inventory(tmp_path, Path(bundle[0]), Path(bundle[1]))


def _unexpected(*args, **kwargs):
    pytest.fail("the offline count fixture reached a dispatch or publication entry")


@pytest.mark.parametrize(("selection", "reviewed_job"), [
    ("text", TEMPLATE_ID), ("text", V2), ("native-pdf", V2),
], indirect=True)
def test_measured_document_job_matches_the_approved_post(reviewed_job, tmp_path, monkeypatch):
    from slaif_raggedized_helper import private_document_job_count as measurement

    bundle, stored, target, approval, _, peer, measure = reviewed_job
    before = _snapshot(tmp_path, bundle)
    calls = []
    end = time.monotonic() + 20

    def count(body, until):
        assert type(body) is bytes and time.monotonic() < until == end
        calls.append((body, until))
        return PROMPT_COUNT

    with monkeypatch.context() as guards:
        _guard_transport(guards)
        guards.setattr(GatewayGenerator, "generate", _unexpected)
        guards.setattr(GatewayGenerator, "generate_guarded", _unexpected)
        guards.setattr(Store, "publish", _unexpected)
        result = measurement.measure_document_job(
            **measure, count_declaration=_declaration(measure["config"], count), end=end,
        )
    assert not peer.requests and _snapshot(tmp_path, bundle) == before
    (body, observed_end), = calls
    assert observed_end == end
    assert type(result) is measurement.DocumentJobCount
    assert {field.name for field in fields(result)} == {
        "job_id", "plan_sha256", "chunk_id", "wire_sha256", "input_tokens", "output_reserve",
    }
    assert not hasattr(result, "__dict__")
    with pytest.raises(FrozenInstanceError):
        result.input_tokens = 1
    assert result.job_id == approval.job_id and result.plan_sha256 == approval.plan_sha256
    assert result.chunk_id == target.chunk_id and result.wire_sha256 == sha256(body).hexdigest()
    assert type(result.input_tokens) is int and result.input_tokens == PROMPT_COUNT
    assert type(result.output_reserve) is int and result.output_reserve == approval.output_reserve

    assert _dispatch(reviewed_job) == body
    wire = json.loads(body)
    assert wire["input"] == [{
        "type": "message", "role": "user", "content": [
            {"type": "input_text", "text": parent_serialization(
                stored.revision.revision_id, stored.dependency.extraction_id, stored.blocks,
            )},
            {"type": "input_text", "text": target_serialization(target)},
        ],
    }]
    assert wire["max_output_tokens"] == result.output_reserve
    if json.loads(Path(approval.authority_path).read_bytes())["template_id"] == V2:
        assert wire["reasoning"] == {"effort": "none"}
    else:
        assert "reasoning" not in wire


@pytest.mark.parametrize(("selection", "reviewed_job"), [("text", V2)], indirect=True)
@pytest.mark.parametrize("case", [
    "wrong-review", "wrong-plan", "corpus", "authority", "journal", "expired",
    "invalid-count", "counter-error", "interrupted",
])
def test_document_count_refusal_or_interruption_is_read_only(
    reviewed_job, tmp_path, monkeypatch, case,
):
    from slaif_raggedized_helper import private_document_job_count as measurement

    bundle, stored, _, approval, _, peer, original_measure = reviewed_job
    measure = dict(original_measure)
    end = time.monotonic() + 20
    interruption = KeyboardInterrupt("synthetic counter interruption")
    calls = []
    if case == "wrong-review":
        # A digest over the canonical content without its final LF is a different pin.
        reviewed = _review(measure["input_path"], measure["input_sha256"])
        assert reviewed.returncode == 0 and reviewed.stdout.endswith(b"\n")
        measure["review_sha256"] = sha256(reviewed.stdout[:-1]).hexdigest()
    elif case == "wrong-plan":
        measure["plan_sha256"] = "0" * 64
    elif case == "corpus":
        blob = Path(bundle[0]) / "blobs" / stored.revision.blob
        blob.write_bytes(blob.read_bytes() + b"\nsynthetic changed original")
    elif case == "authority":
        authority = Path(approval.authority_path)
        authority.write_bytes(_wire(json.loads(authority.read_bytes()) | {"policy": POLICY_OTHER}))
    elif case == "journal":
        journal = Path(approval.journal_root)
        journal.rename(journal.with_name("previous-journal"))
        journal.mkdir(mode=0o700)
    elif case == "expired":
        end = time.monotonic() - 0.1
    before = _snapshot(tmp_path, bundle)

    def count(body, until):
        calls.append((body, until))
        assert until == end
        if case == "interrupted":
            raise interruption
        if case == "counter-error":
            raise ValueError("synthetic private counter detail")
        return None

    _guard_transport(monkeypatch)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", _unexpected)
    monkeypatch.setattr(Store, "publish", _unexpected)
    error = KeyboardInterrupt if case == "interrupted" else measurement.DocumentJobCountRefused
    with pytest.raises(error) as caught:
        measurement.measure_document_job(
            **measure, count_declaration=_declaration(measure["config"], count), end=end,
        )
    if case == "interrupted":
        assert caught.value is interruption
    else:
        assert type(caught.value) is measurement.DocumentJobCountRefused
        assert caught.value.__cause__ is caught.value.__context__ is None
        assert all(value not in str(caught.value) for value in (
            "synthetic private counter detail", approval.job_id, approval.journal_root,
        ))
    assert len(calls) == int(case in ("invalid-count", "counter-error", "interrupted"))
    assert not peer.requests and _snapshot(tmp_path, bundle) == before
