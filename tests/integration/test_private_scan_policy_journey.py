"""Private scan answers through real selected policy and retained observations.

The joint proof includes the policy sibling and replaces only the final Gateway
POST with a synthetic response. These cases do not exercise serving or release.
"""

from base64 import b64encode
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallError,
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer
from slaif_raggedized_helper.private_scan_policy import answer_current_scan_line
from slaif_raggedized_helper.provenance_records import Grants, catalog, reader_allows
from slaif_raggedized_helper.schema import fingerprint
from test_private_page_observation_journey import _provider_response
from test_private_policy_fixed_end_composition import _publish_selection, encode_policy
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION, scan as scan_fixture  # noqa: F401

_SUPPLIED = b"synthetic-supp-bytes-" + b"p" * 22
_OPERATIONS = ("answer", "sources:read")
_REQUEST_ID = "synthetic-scan-policy"


def _scope_pair(scope):
    digest = fingerprint({
        "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
    })
    return scope.revision_id, digest[7:]


def _install(root, generation, grants, operations, documents):
    principal = (
        "scan-reader", sha256(_SUPPLIED).digest(), operations,
        grants.corpora, grants.versions, grants.labels,
    )
    payload = encode_policy([principal], documents)
    result = install_policy_payload(payload, directory=str(root), deadline_ms=10000)
    assert result.outcome is PayloadInstallOutcome.INSTALLED
    _publish_selection(root, generation, payload)


def test_policy_publication_requires_source_read_for_answer(tmp_path):
    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    grants = Grants(schema_version=1, corpora=("scans",), versions=("1",), labels=("staff",))

    with pytest.raises(PayloadInstallError):
        _install(policy_root, 1, grants, ("answer",), [])
    assert not (policy_root / "current-policy.json").exists()


@pytest.mark.parametrize("case", [
    "answer", "missing-rule", "wrong-digest", "missing-answer", "withdrawn",
])
def test_selected_policy_scan_answer(scan_fixture, tmp_path, monkeypatch, case):  # noqa: F811
    scan = scan_fixture
    assert scan.inventory is not None
    chosen, other, narrow = scan.pages
    scope = catalog((chosen.revision,))[0]
    narrow_scope = catalog((narrow.revision,))[0]
    assert chosen.revision.blob == narrow.revision.blob
    assert scope.document_id == narrow_scope.document_id
    assert scope.revision_id != narrow_scope.revision_id
    assert not reader_allows(narrow_scope, scan.grants, scan.restrictions)

    grants = scan.grants
    pages = scan.pages
    documents = [(scope.document_id, sorted((_scope_pair(scope), _scope_pair(narrow_scope))))]
    operations = _OPERATIONS
    if case in {"missing-rule", "wrong-digest"}:
        grants = Grants(schema_version=1, corpora=("scans",), versions=("1",),
                        labels=("review", "staff"))
        assert reader_allows(narrow_scope, grants, scan.restrictions)
        pages = (narrow,)
        wrong_digest = "0" * 64
        assert wrong_digest != _scope_pair(narrow_scope)[1]
        documents = [] if case == "missing-rule" else [
            (scope.document_id, sorted((
                _scope_pair(scope), (narrow_scope.revision_id, wrong_digest),
            ))),
        ]
    elif case == "missing-answer":
        operations = ("sources:read",)

    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    _install(policy_root, 1, grants, operations, documents)
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 15.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    events = []
    real_load = Store.load
    real_lookup = PageInventory.lookup

    def load(owner, manifest):
        events.append(("load", manifest))
        return real_load(owner, manifest)

    def lookup(owner, image_id):
        events.append(("lookup", image_id))
        return real_lookup(owner, image_id)

    def authorize(reviewed, cutoff):
        events.append(("authorize", reviewed))
        return monotonic() < cutoff <= end and reviewed == (chosen, other)

    def allow_image(page, cutoff):
        events.append(("allow_image", page))
        return monotonic() < cutoff <= end and page == chosen

    def observe(request, payload, render_attempt, cutoff):
        events.append(("render", (request.request_id, payload, cutoff)))
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        events.append(("post", (owner, path, body, deadline)))
        if case == "withdrawn":
            _install(policy_root, 2, grants, operations, [])
            events.append(("selected", 2))
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    monkeypatch.setattr(Store, "load", load)
    monkeypatch.setattr(PageInventory, "lookup", lookup)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    try:
        result = answer_current_scan_line(
            scan.root, pages, _QUESTION, reader=reader, supplied_bytes=_SUPPLIED,
            restrictions=scan.restrictions, authorize=authorize, inventory=scan.inventory,
            allow_image=allow_image, request_id=_REQUEST_ID, model=scan.model,
            projector_fingerprint=scan.projector, config=scan.config, transport=transport,
            budget=budget, end=end,
        )
    except ValueError as exc:
        if case == "answer":
            raise
        assert exc.__cause__ is exc.__context__ is None
        assert _SUPPLIED.decode() not in str(exc)
        result = None

    if case not in {"answer", "withdrawn"}:
        assert result is None and events == []
        return

    image_id = chosen.work.binding.image_ref.image_id
    assert [value for phase, value in events if phase == "load"] == [
        chosen.manifest_id, other.manifest_id,
    ]
    assert {value for phase, value in events if phase == "lookup"} == {image_id}
    assert [value for phase, value in events if phase == "authorize"]
    assert all(value == (chosen, other) for phase, value in events if phase == "authorize")
    assert [value for phase, value in events if phase == "allow_image"]
    assert all(value == chosen for phase, value in events if phase == "allow_image")
    assert events.index(("allow_image", chosen)) < events.index(("lookup", image_id))
    (owner, path, body, deadline), = [value for phase, value in events if phase == "post"]
    assert owner is transport and path == RESPONSES_PATH
    assert [value for phase, value in events if phase == "render"] == [
        (_REQUEST_ID, body, deadline),
    ]
    assert _SUPPLIED not in body
    content = json.loads(body)["input"][0]["content"]
    assert [item["type"] for item in content] == ["input_text", "input_image"]
    assert _QUESTION in content[0]["text"] and _LINE not in content[0]["text"]
    assert content[1]["image_url"] == "data:image/png;base64," + b64encode(_PNG).decode("ascii")

    if case == "withdrawn":
        assert ("selected", 2) in events and result is None
    else:
        assert type(result) is ScanLineAnswer
        assert result.hit.manifest_id == chosen.manifest_id and result.hit.image_id == image_id
        assert result.hit.scope == scope and result.hit.page_number == 1
        assert result.block.revision_id == scope.revision_id
        assert result.block.origin == "visual_transcription"
        assert result.block.anchor == "page:1:line:1" and result.block.text == _LINE
        assert result.observation.binding == chosen.work.binding
        assert result.observation.quote == _LINE and result.observation.request_id == _REQUEST_ID
        assert result.observation.usage.input_tokens == 31
