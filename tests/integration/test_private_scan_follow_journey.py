"""Private answer, reviewed citation and original PNG under current policy.

The joint proof uses a disposable, image-only scan with retained reviewed text
and synthetic PNGs. Only the final Gateway POST is replaced. The image read
runs in process through its own source admission, with no HTTP server or model.
"""

from contextlib import closing
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_read import read_original_page
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer
from slaif_raggedized_helper.private_scan_policy import answer_current_scan_line
from slaif_raggedized_helper.private_scan_reopen import reopen_scan_citation
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_page_observation_journey import _provider_response
from test_private_policy_fixed_end_composition import _publish_selection, encode_policy
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION, scan as scan_fixture  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _SUPPLIED, _scope_pair

_OTHER_SUPPLIED = b"synthetic-supp-bytes-" + b"q" * 22
_REQUEST_ID = "synthetic-scan-follow"


def _select(root, generation, grants, documents):
    principals = [
        ("scan-reader", sha256(_SUPPLIED).digest(), _OPERATIONS,
         grants.corpora, grants.versions, grants.labels),
        ("source-reader", sha256(_OTHER_SUPPLIED).digest(), ("sources:read",),
         grants.corpora, grants.versions, ()),
    ]
    payload = encode_policy(principals, documents)
    result = install_policy_payload(payload, directory=str(root), deadline_ms=10000)
    assert result.outcome is PayloadInstallOutcome.INSTALLED
    _publish_selection(root, generation, payload)


def test_current_scan_answer_citation_and_original_image(scan_fixture, tmp_path, monkeypatch):  # noqa: F811
    scan = scan_fixture
    chosen, other, narrow = scan.pages
    scope, = catalog((chosen.revision,))
    narrow_scope, = catalog((narrow.revision,))
    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    _select(policy_root, 1, scan.grants, [
        (scope.document_id, sorted((_scope_pair(scope), _scope_pair(narrow_scope)))),
    ])
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    posts = []

    def observe(request, payload, render_attempt, cutoff):
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        posts.append((owner, path, body, deadline))
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    answer = answer_current_scan_line(
        scan.root, scan.pages, _QUESTION, reader=reader, supplied_bytes=_SUPPLIED,
        restrictions=scan.restrictions,
        authorize=lambda pages, cutoff: pages == (chosen, other) and monotonic() < cutoff <= end,
        inventory=scan.inventory,
        allow_image=lambda page, cutoff: page == chosen and monotonic() < cutoff <= end,
        request_id=_REQUEST_ID, model=scan.model, projector_fingerprint=scan.projector,
        config=scan.config, transport=transport, budget=budget, end=end,
    )
    assert type(answer) is ScanLineAnswer and answer.observation.quote == _LINE
    (owner, path, body, cutoff), = posts
    assert owner is transport and path == RESPONSES_PATH and cutoff <= end
    assert _SUPPLIED not in body and _OTHER_SUPPLIED not in body
    reviewed = []

    def authorize(page, cutoff):
        reviewed.append(page)
        return page == chosen and monotonic() < cutoff <= end

    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        def reopen(page, supplied):
            return reopen_scan_citation(
                scan.root, answer, page, reader=reader, supplied_bytes=supplied,
                restrictions=scan.restrictions, authorize=authorize, inventory=scan.inventory,
                originals=originals, request_id=_REQUEST_ID, byte_ceiling=4096,
                image_ceiling=4096, end=end,
            )

        def image(image_id, supplied, record):
            return read_original_page(
                image_id, supplied, reader, restrictions=scan.restrictions, end=end,
                originals=originals, record=record, max_bytes=4096,
            )

        def expect_refusal(page, supplied):
            with pytest.raises(ValueError) as caught:
                reopen(page, supplied)
            assert caught.value.__cause__ is caught.value.__context__ is None

        wire = reopen(chosen, _SUPPLIED)
        assert type(wire) is bytes
        citation = json.loads(wire)
        image_id = chosen.work.binding.image_ref.image_id
        assert citation == {
            "request_id": _REQUEST_ID,
            "document_id": scope.document_id,
            "document_revision": scope.revision_id,
            "product_version": scope.version,
            "page_number": 1,
            "image_path": f"/v1/images/{image_id}",
            "excerpt": _LINE,
            "origin": "visual_transcription",
            "uncertainty": "reviewed visual transcription with unreadable material",
            "source_span": {
                "block_id": answer.block.block_id,
                "anchor": "page:1:line:1",
                "start": 0,
                "end": len(_LINE),
            },
        }
        assert reviewed and all(page == chosen for page in reviewed)
        followed_id = citation["image_path"].removeprefix("/v1/images/")
        record = scan.inventory.lookup(followed_id)
        assert image(followed_id, _SUPPLIED, record) == _PNG

        reviewed.clear()
        expect_refusal(chosen, _OTHER_SUPPLIED)
        assert reviewed == []
        assert image(followed_id, _OTHER_SUPPLIED, record) is None

        expect_refusal(other, _SUPPLIED)
        expect_refusal(narrow, _SUPPLIED)
        other_record = scan.inventory.lookup(other.work.binding.image_ref.image_id)
        assert image(followed_id, _SUPPLIED, other_record) is None

        _select(policy_root, 2, scan.grants, [
            (scope.document_id, [_scope_pair(narrow_scope)]),
        ])
        reviewed.clear()
        expect_refusal(chosen, _SUPPLIED)
        assert reviewed == []
        assert image(followed_id, _SUPPLIED, record) is None
    assert len(posts) == 1
