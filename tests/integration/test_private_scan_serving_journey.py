"""Private serving composition over a synthetic answer stream and retained scan.

The input, policy, slot, stores, inventory, answer and citation paths are real.
Only the final Gateway transport response is synthetic. No route is registered.
"""

from base64 import b64encode
from contextlib import closing
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_http_envelope import HTTPRouteKind
from slaif_raggedized_helper.private_online_serving_slots import (
    ServingOperationSlot,
    ServingOperationSlots,
    ServingSlotOutcome,
    admit_serving_operation,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import GeneratorPurpose, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_input import _answer_head, _call, _pair
from test_private_page_observation_journey import _provider_response
from test_private_policy_fixed_end_composition import _publish_selection, encode_policy
import test_private_scan_answer_journey as journey
from test_private_scan_follow_journey import _OTHER_SUPPLIED
from test_private_scan_policy_journey import _OPERATIONS, _SUPPLIED, _scope_pair

scan = journey.scan
_REQUEST = "synthetic-scan-serving"


@pytest.fixture
def serving(scan, tmp_path):  # noqa: F811 - shared pytest fixture
    chosen, other, narrow = scan.pages
    scope, = catalog((chosen.revision,))
    narrow_scope, = catalog((narrow.revision,))
    assert catalog((other.revision,)) == (scope,)
    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    principals = [
        ("scan-reader", sha256(_SUPPLIED).digest(), _OPERATIONS,
         ("other", "scans"), ("1", "2"), ("staff",)),
        ("second-reader", sha256(_OTHER_SUPPLIED).digest(), _OPERATIONS,
         ("other", "scans"), ("1", "2"), ()),
    ]

    def select(generation, eligible_scopes):
        documents = [(scope.document_id, sorted(_scope_pair(value) for value in eligible_scopes))]
        payload = encode_policy(principals, documents)
        result = install_policy_payload(payload, directory=str(policy_root), deadline_ms=10000)
        assert result.outcome is PayloadInstallOutcome.INSTALLED
        _publish_selection(policy_root, generation, payload)

    select(1, (scope, narrow_scope))
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20.0

    def handoff(*, supplied=_SUPPLIED, request_id=_REQUEST, **narrowing):
        body = json.dumps({"question": journey._QUESTION, **narrowing}).encode("utf-8")
        owner, peer = _pair()
        with closing(owner), closing(peer):
            peer.sendall(_answer_head(body, auth=b"Bearer " + supplied) + body)
            result = _call(owner, reader, end=end, request_id=request_id)
        assert result.envelope.route is HTTPRouteKind.ANSWER
        assert result.route_admission.request.question == journey._QUESTION
        assert result.supplied_form == supplied and result.unconsumed_suffix == b""
        assert result.end == result.route_admission.end == end
        return result

    return SimpleNamespace(
        scan=scan, chosen=chosen, other=other, scope=scope, narrow_scope=narrow_scope,
        select=select, reader=reader, end=end, handoff=handoff,
        pool=ServingOperationSlots(total=1, per_principal=1),
    )


def _assert_free(pool, admission):
    slot = admit_serving_operation(admission, pool)
    assert type(slot) is ServingOperationSlot
    slot.release()


def test_scan_serving_fixture_admits_answer_and_allocates_real_slot(serving):
    handoff = serving.handoff(corpus_ids=["scans"], product_version="1")
    assert handoff.route_admission.request.corpus_ids == ("scans",)
    assert handoff.route_admission.request.product_version == "1"
    assert handoff.route_admission.operation.required_operations == _OPERATIONS
    _assert_free(serving.pool, handoff.route_admission)
    with closing(OriginalStore._open_existing(serving.scan.root, end=serving.end)) as store:
        revision, data = store.read_verified(serving.chosen.revision.revision_id, max_bytes=4096)
        assert revision == serving.chosen.revision and data == serving.scan.original
        record = serving.scan.inventory.lookup(serving.chosen.work.binding.image_ref.image_id)
        assert record.revision == revision and record.png == journey._PNG


@pytest.mark.parametrize(
    "case", ["answered", "corpus", "version", "second-reader", "full", "withdrawn"],
)
def test_private_scan_serving_journey(serving, monkeypatch, case):
    from slaif_raggedized_helper.private_scan_serving import ServedScan, execute_scan_answer

    scan = serving.scan
    end = serving.end
    chosen = serving.chosen
    binding = chosen.work.binding
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    posts, rendered, reviews = [], [], []
    expected = case in {"answered", "withdrawn"}

    def authorize(pages, cutoff):
        assert expected and pages == (chosen, serving.other) and monotonic() < cutoff <= end
        for page in pages:
            revision, data = originals.read_verified(page.revision.revision_id, max_bytes=4096)
            assert revision == page.revision and data == scan.original
        return True

    def allow_image(page, cutoff):
        assert expected and page == chosen and monotonic() < cutoff <= end
        assert page.work.backend_fingerprint == scan.backend and page.work.model == scan.model
        assert page.work.projector_fingerprint == scan.projector
        return True

    def approve_citation(page, cutoff):
        assert expected and page == chosen and monotonic() < cutoff <= end
        assert len(posts) == 1
        reviews.append(page.manifest_id)
        if case == "withdrawn" and len(reviews) == 1:
            serving.select(2, (serving.narrow_scope,))
        return True

    def observe(request, payload, render_attempt, cutoff):
        assert expected and request.purpose is GeneratorPurpose.ANSWER
        assert request.request_id == _REQUEST and request.images == [binding.image_ref]
        assert request.model == scan.model and monotonic() < cutoff <= end
        rendered.append(payload)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert expected and owner is transport and path == RESPONSES_PATH
        assert rendered == [body] and monotonic() < deadline <= end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": journey._LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    supplied = _OTHER_SUPPLIED if case == "second-reader" else _SUPPLIED
    narrowing = {"corpus_ids": ["other" if case == "corpus" else "scans"],
                 "product_version": "2" if case == "version" else "1"}
    handoff = serving.handoff(supplied=supplied, **narrowing)
    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        def execute():
            return execute_scan_answer(
                handoff, reader=serving.reader, request_id=_REQUEST,
                restrictions=scan.restrictions, end=end, pool=serving.pool,
                root=scan.root, pages=scan.pages, authorize=authorize, allow_image=allow_image,
                approve_citation=approve_citation, inventory=scan.inventory, originals=originals,
                model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
                transport=transport, budget=budget, byte_ceiling=4096, image_ceiling=4096,
            )

        if case == "full":
            held = admit_serving_operation(handoff.route_admission, serving.pool)
            assert type(held) is ServingOperationSlot
            try:
                assert execute() == ServingSlotOutcome("serving-slot-limit")
                assert admit_serving_operation(handoff.route_admission, serving.pool) == (
                    ServingSlotOutcome("serving-slot-limit")
                )
            finally:
                held.release()
        elif case == "withdrawn":
            with pytest.raises(ValueError) as caught:
                execute()
            assert caught.value.__cause__ is caught.value.__context__ is None
            for value in (_SUPPLIED, _OTHER_SUPPLIED):
                assert value.decode("ascii") not in str(caught.value)
            assert journey._LINE not in str(caught.value)
            assert reviews == [chosen.manifest_id]
        else:
            served = execute()
            assert type(served) is ServedScan
            if case == "answered":
                assert served.status == "answered" and type(served.citation) is bytes
                assert served.usage == UsageMetrics(input_tokens=31, output_tokens=0)
                assert reviews and set(reviews) == {chosen.manifest_id}
                _, source_blocks = read_reviewed_page_blocks(
                    scan.root, chosen.manifest_id, chosen.work, revision=chosen.revision,
                    authorize=lambda work, cutoff: work == chosen.work and cutoff == end,
                    end=end,
                )
                block, = (item for item in source_blocks if item.text == journey._LINE)
                citation = json.loads(served.citation)
                assert citation == {
                    "request_id": _REQUEST,
                    "document_id": serving.scope.document_id,
                    "document_revision": serving.scope.revision_id,
                    "product_version": serving.scope.version,
                    "page_number": 1,
                    "image_path": f"/v1/images/{binding.image_ref.image_id}",
                    "excerpt": journey._LINE,
                    "origin": "visual_transcription",
                    "uncertainty": "reviewed visual transcription with unreadable material",
                    "source_span": {
                        "block_id": block.block_id, "anchor": "page:1:line:1",
                        "start": 0, "end": len(journey._LINE),
                    },
                }
                assert all(value not in served.citation for value in (_SUPPLIED, _OTHER_SUPPLIED))
            else:
                assert (served.status, served.citation, served.usage) == ("no_hit", None, None)
                assert not reviews

        revision, data = originals.read_verified(chosen.revision.revision_id, max_bytes=4096)
        assert revision == chosen.revision and data == scan.original

    if case == "withdrawn":
        handoff = serving.handoff(request_id="synthetic-after-withdrawal")
    _assert_free(serving.pool, handoff.route_admission)
    if expected:
        body, = posts
        content = json.loads(body)["input"][0]["content"]
        assert [item["type"] for item in content] == ["input_text", "input_image"]
        assert json.dumps(journey._QUESTION) in content[0]["text"]
        assert all(line not in content[0]["text"] for lines in journey._LINES for line in lines)
        assert content[1]["image_url"] == "data:image/png;base64," + b64encode(
            journey._PNG,
        ).decode("ascii")
        assert all(value not in body for value in (_SUPPLIED, _OTHER_SUPPLIED))
    else:
        assert posts == rendered == []
