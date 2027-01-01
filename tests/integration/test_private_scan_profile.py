"""Trusted scan profile checks through a real policy, handoff and serving slot.

Connected staging cases use the actual response sibling in the joint tree.
The isolated proof exercises refusal cases that finish before staging. The
Gateway transport is synthetic in both runs.
"""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from time import monotonic
from traceback import walk_tb

import pytest

from slaif_raggedized_helper import private_scan_profile as profile
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.private_online_serving_slots import (
    ServingOperationSlots,
    admit_serving_operation,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.private_scan_selection_profile import guard_selected_profile
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_citation_source import _write_private
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION, scan as scan_fixture  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _SUPPLIED, _install, _scope_pair
from test_private_scan_serving import _REQUEST_ID, _handoff


@pytest.mark.parametrize("case", [
    "answer", "miss", "capacity", "wrong-root", "closed-store", "other-record",
    "wrong-revision", "original-cap", "image-cap", "withdraw-in-usage",
    "record-drift-in-usage", "usage-interrupt", "usage-refusal", "withdraw-in-stage",
    "result-forwarded", "bad-result", "result-drift", "guarded-result-drift",
])
def test_scan_profile(scan_fixture, tmp_path, monkeypatch, case):  # noqa: F811
    scan = scan_fixture
    chosen, other, narrow = scan.pages
    scope, = catalog((chosen.revision,))
    narrow_scope, = catalog((narrow.revision,))
    documents = [(scope.document_id, sorted((_scope_pair(scope), _scope_pair(narrow_scope))))]
    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    _install(policy_root, 1, scan.grants, _OPERATIONS, documents)
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20
    question = "MISSING99" if case == "miss" else _QUESTION
    handoff = _handoff(reader, question, end)
    pool = ServingOperationSlots(2, 2)
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    records = {page.work.binding.image_ref.image_id:
               scan.inventory.lookup(page.work.binding.image_ref.image_id) for page in scan.pages}
    revisions = {
        revision_id: _prepare_revision_binding_fixed_end(
            scan.root, revision_id, read_cap=4096, end=end,
        )
        for revision_id in {page.revision.revision_id for page in scan.pages}
    }
    image_id = chosen.work.binding.image_ref.image_id
    other_id = other.work.binding.image_ref.image_id
    if case == "other-record":
        records[image_id] = records[other_id]
    elif case == "wrong-revision":
        revisions[scope.revision_id] = revisions[narrow_scope.revision_id]
    events, forwarded, swaps = [], [], []
    fault = KeyboardInterrupt("synthetic usage interruption")

    def withdraw():
        _install(policy_root, 2, scan.grants, _OPERATIONS, [])

    def post(owner, path, body, *, deadline):
        events.append(("post", owner, path, body, deadline))
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def observe(request, payload, render_attempt, cutoff):
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def approve(phase, expected):
        def check(value, admitted_question, cutoff):
            events.append((phase, admitted_question, cutoff, pool._active))
            if case == "result-drift" and phase == "authorize":
                object.__setattr__(scan_profile, "record_result", None)
                swaps.append(scan_profile.record_result)
            return value == expected

        return check

    def usage(request_id, status, observed, cutoff):
        events.append(("usage", request_id, status, observed, cutoff, pool._active))
        if case == "withdraw-in-usage":
            withdraw()
        elif case == "record-drift-in-usage":
            records[image_id] = records[other_id]
        elif case == "usage-interrupt":
            raise fault
        return 1 if case == "usage-refusal" else True

    stage_response = profile._stage_response

    def stage(result, *, request_id, end, byte_ceiling):
        events.append(("stage", request_id, end, byte_ceiling))
        staged = stage_response(result, request_id=request_id, end=end, byte_ceiling=byte_ceiling)
        if case == "withdraw-in-stage":
            withdraw()
        return staged

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(profile, "_stage_response", stage)
    scan_profile = profile.ScanProfile(
        root=scan.root, pages=scan.pages, inventory=scan.inventory,
        authorize=approve("authorize", (chosen, other)), allow_image=approve("image", chosen),
        approve_citation=approve("citation", chosen), model=scan.model,
        projector_fingerprint=scan.projector, config=scan.config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=usage,
    )

    def receipt(*args):
        pytest.fail("the profile invoked the quote result observer directly")

    if case in {"result-forwarded", "result-drift", "guarded-result-drift", "bad-result"}:
        observer = object() if case == "bad-result" else receipt
        scan_profile = replace(scan_profile, record_result=observer)

    if case == "guarded-result-drift":
        roster_path = policy_root / "roster.json"
        reviewed_pages = (chosen, other)
        raw = scan_roster_bytes(reviewed_pages, generation=1, end=end)
        _write_private(roster_path, raw)
        selection = ScanSelection(
            path=str(roster_path), expected_sha256=sha256(raw).hexdigest(),
            generation=1,
            authorize_review=lambda page, cutoff: page in reviewed_pages and cutoff == end,
        )
        original_profile = replace(scan_profile, pages=reviewed_pages)
        scan_profile = guard_selected_profile(original_profile, selection, end=end)
        assert scan_profile.record_result is receipt
        object.__setattr__(original_profile, "record_result", None)

    execute = profile.execute_scan_answer
    omitted = object()

    def execute_at_boundary(*args, **kwargs):
        forwarded.append((kwargs.pop("record_result", omitted), kwargs["end"]))
        return execute(*args, **kwargs)

    monkeypatch.setattr(profile, "execute_scan_answer", execute_at_boundary)
    store_root = scan.root
    if case == "wrong-root":
        store_root = str(tmp_path / "other-store")
        with closing(OriginalStore(store_root)):
            pass
    with closing(OriginalStore._open_existing(store_root, end=end)) as originals:
        if case == "closed-store":
            originals.close()

        def run():
            return profile.stage_profile_answer(
                handoff, scan_profile=scan_profile, reader=reader, request_id=_REQUEST_ID,
                restrictions=scan.restrictions, end=end, pool=pool, originals=originals,
                page_records=records, revision_bindings=revisions,
                byte_ceiling=len(scan.original) - 1 if case == "original-cap" else 8192,
                body_cap_bytes=len(_PNG) - 1 if case == "image-cap" else 4096,
            )

        if case in {"answer", "miss", "result-forwarded"}:
            staged = run()
            payload = json.loads(staged.body)
            assert staged.status == 200 and payload["evidence_kind"] == "reviewed_scan"
            assert payload["request_id"] == _REQUEST_ID
            assert set(payload) == {"request_id", "evidence_kind", "status", "answer", "citations"}
            if case in {"answer", "result-forwarded"}:
                assert payload["status"] == "answered" and payload["answer"] == _LINE
                citation, = payload["citations"]
                assert citation["image_path"] == f"/v1/images/{image_id}"
            else:
                assert payload["status"] == "insufficient_evidence"
                assert payload["answer"] is None and payload["citations"] == []
        elif case == "capacity":
            slot = admit_serving_operation(handoff.route_admission, pool)
            try:
                assert run().status == 429
                assert pool._active == 1
            finally:
                slot.release()
        elif case == "usage-interrupt":
            with pytest.raises(KeyboardInterrupt) as caught:
                run()
            assert caught.value is fault
            for frame, _ in walk_tb(caught.value.__traceback__):
                if frame.f_globals.get("__name__") == profile.__name__:
                    assert not any(v is handoff or v is _SUPPLIED for v in frame.f_locals.values())
        else:
            with pytest.raises(ValueError, match="^private scan profile refused$") as caught:
                run()
            assert caught.value.__cause__ is caught.value.__context__ is None

    assert pool._active == 0
    early = {
        "wrong-root", "closed-store", "other-record", "wrong-revision", "original-cap", "image-cap",
        "bad-result",
    }
    if case in early:
        assert events == [] and forwarded == []
        return
    with_observer = {"result-forwarded", "result-drift", "guarded-result-drift"}
    assert forwarded == [(receipt if case in with_observer else omitted, end)]
    if case in {"result-drift", "guarded-result-drift"}:
        if case == "result-drift":
            assert swaps == [None] and scan_profile.record_result is None
        else:
            assert original_profile.record_result is None
            assert scan_profile.record_result is receipt
        assert not any(event[0] in {"post", "usage", "stage"} for event in events)
        return
    for phase, *args in events:
        if phase in {"authorize", "image", "citation"}:
            admitted_question, cutoff, active = args
            assert admitted_question == question and cutoff <= end and active == 1
    posted = [event for event in events if event[0] == "post"]
    accounted = [event for event in events if event[0] == "usage"]
    if case == "capacity":
        assert posted == accounted == []
    else:
        (_, request_id, status, observed, cutoff, active), = accounted
        assert request_id == _REQUEST_ID and cutoff == end and active == 0
        if case == "miss":
            assert status == "no_hit" and observed is None and posted == []
        else:
            assert status == "answered" and observed.input_tokens == 31
            (_, owner, path, body, cutoff), = posted
            assert owner is transport and path == RESPONSES_PATH and cutoff <= end
            assert _SUPPLIED not in body
    stages = [event for event in events if event[0] == "stage"]
    if case in {"answer", "miss", "capacity", "withdraw-in-stage", "result-forwarded"}:
        assert stages == [("stage", _REQUEST_ID, end, 4096)]
    else:
        assert stages == []
