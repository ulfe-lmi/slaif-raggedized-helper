"""Refusals across the owned scan stage and original-store settlement."""

from contextlib import closing
from copy import copy
from dataclasses import replace
import json
from time import monotonic
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import private_scan_profile as profile
from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_slots import ServingOperationSlots
from slaif_raggedized_helper.private_online_serving_stores import (
    ExistingStorePair,
    PageStoreCustody,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _QUESTION, scan  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _install, _scope_pair
from test_private_scan_serving import _REQUEST_ID, _handoff


@pytest.mark.parametrize("fault", [
    "holder", "derived-root", "snapshot-root", "inventory", "expired",
    "release", "policy-change", "roots-change", "inventory-change", "interrupt",
])
def test_owned_scan_stage_refusals(scan, tmp_path, monkeypatch, fault):  # noqa: F811
    original_root = str(tmp_path / "originals")
    snapshot_root = tmp_path / "snapshots"
    snapshot_root.mkdir(mode=0o700)
    roots = ServingStoreRootsConfig(
        originals=original_root, derived=scan.root, snapshots=str(snapshot_root),
    )
    revisions = {page.revision.revision_id: page.revision for page in scan.pages}
    with closing(OriginalStore(original_root)) as originals:
        for revision in revisions.values():
            assert originals.admit(tmp_path / "approved", revision.source) == revision

    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    scopes = catalog(tuple(revisions.values()))
    _install(policy_root, 1, scan.grants, _OPERATIONS, [
        (scopes[0].document_id, sorted(_scope_pair(scope) for scope in scopes)),
    ])
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20
    handoff = _handoff(reader, _QUESTION, end)
    bindings = {
        revision_id: _prepare_revision_binding_fixed_end(
            original_root, revision_id, read_cap=4096, end=end,
        )
        for revision_id in revisions
    }

    custody = PageStoreCustody()
    pages = ServingPages(scan.inventory, custody)
    pool = ServingOperationSlots(2, 2)
    interrupt = KeyboardInterrupt("synthetic original release interruption")
    events = []

    def observe(request, payload, attempt, cutoff):
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=attempt,
        )

    post = Mock(return_value=(200, _provider_response(
        json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
    )))
    usage = Mock(return_value=True)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    declaration = profile.ScanProfile(
        root=scan.root, pages=scan.pages, inventory=scan.inventory,
        authorize=lambda *_: True, allow_image=lambda *_: True, approve_citation=lambda *_: True,
        model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
        transport=GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0),
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=usage,
    )

    acquire = ExistingStorePair.acquire_original
    release = ExistingStorePair.release
    settle = custody.settle
    stage = profile._stage_response

    def acquire_original(pair, path):
        assert path == original_root and pair.end is end
        events.append("acquire")
        return acquire(pair, path)

    def stage_response(result, **kwargs):
        assert custody.pair.original.root == tmp_path / "originals"
        assert not custody.pair.original._closed and custody.pair.derived is None
        assert kwargs["end"] is end
        value = stage(result, **kwargs)
        assert value.status == 200 and json.loads(value.body)["answer"] == _LINE
        events.append("stage")
        return value

    def release_original(pair):
        events.append("release")
        if fault == "release":
            raise OSError("synthetic original release refusal")
        release(pair)
        if fault == "interrupt":
            raise interrupt

    def settle_original():
        result = settle()
        events.append("settle")
        if fault == "policy-change":
            _install(policy_root, 2, scan.grants, _OPERATIONS, [])
        elif fault == "roots-change":
            object.__setattr__(roots, "snapshots", str(tmp_path / "changed"))
        elif fault == "inventory-change":
            object.__setattr__(pages, "inventory", copy(scan.inventory))
        return result

    monkeypatch.setattr(ExistingStorePair, "acquire_original", acquire_original)
    monkeypatch.setattr(ExistingStorePair, "release", release_original)
    monkeypatch.setattr(profile, "_stage_response", stage_response)
    monkeypatch.setattr(custody, "settle", settle_original)
    if fault == "holder":
        pages = ServingPages(scan.inventory, object.__new__(PageStoreCustody))
    elif fault == "derived-root":
        declaration = replace(declaration, root=original_root)
    elif fault == "snapshot-root":
        snapshot_root = tmp_path / "other-snapshots"
    elif fault == "inventory":
        pages = ServingPages(copy(scan.inventory), custody)
    elif fault == "expired":
        monkeypatch.setattr(profile, "monotonic", lambda: end)

    def run():
        return profile.stage_owned_profile_answer(
            handoff, scan_profile=declaration, reader=reader, request_id=_REQUEST_ID,
            restrictions=scan.restrictions, end=end, pool=pool, store_roots=roots,
            store_root=str(snapshot_root), page_records=pages, revision_bindings=bindings,
            byte_ceiling=8192, body_cap_bytes=4096,
        )

    if fault == "interrupt":
        with pytest.raises(KeyboardInterrupt) as caught:
            run()
        assert caught.value is interrupt
    else:
        with pytest.raises(ValueError, match="^private scan profile refused$") as caught:
            run()
        assert caught.value.__cause__ is caught.value.__context__ is None

    if fault in {"holder", "derived-root", "snapshot-root", "inventory", "expired"}:
        assert events == []
        post.assert_not_called()
        usage.assert_not_called()
    else:
        assert events == ["acquire", "stage", "release", "settle"]
        post.assert_called_once()
        usage.assert_called_once()
    assert pool._active == pool._answer_active == 0
    assert not custody._reservation.locked()
    if fault == "release":
        assert custody.pair is not None and not custody.pair.original._closed
        monkeypatch.setattr(ExistingStorePair, "release", release)
        custody.retry_release()
    assert custody.pair is None
