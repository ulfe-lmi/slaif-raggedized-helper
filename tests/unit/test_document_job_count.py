"""Offline count boundaries with synthetic reviewed job and Gateway payloads."""

from dataclasses import fields, replace
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_document_job_count as measurement
from slaif_raggedized_helper.config import RaggedizedConfig
from slaif_raggedized_helper.context_generation import ANNOTATION_TEMPLATE_ID_V1
from slaif_raggedized_helper.context_order_labels import ANNOTATION_TEMPLATE_ID_V2
from slaif_raggedized_helper.model_clients.gateway import build_responses_envelope
from slaif_raggedized_helper.private_document_job_review import DocumentJobReview
from slaif_raggedized_helper.private_online_serving_status import nominal_route_evidence
from slaif_raggedized_helper.schema import Capability, GeneratorRequest, TextItem
from test_config import base_config

_JOB = "sha256:" + "1" * 64
_CHUNK = "sha256:" + "2" * 64
_PLAN = b'{"fixture":"plan"}'
_PLAN_SHA = sha256(_PLAN).hexdigest()
_RESERVE = 128
_SCOPE = "synthetic-runtime"
_MARKER = "synthetic non-authoritative marker"


def _private_json(path, data):
    raw = json.dumps(data).encode()
    path.write_bytes(raw)
    path.chmod(0o600)
    return sha256(raw).hexdigest()


@pytest.fixture
def case(tmp_path, monkeypatch):
    authority, journal, original, derived = (
        tmp_path / name for name in ("approval", "journal", "original", "derived")
    )
    for root in (tmp_path, journal, original, derived):
        root.mkdir(mode=0o700, exist_ok=True)
        root.chmod(0o700)
    authority_sha = _private_json(authority, {
        "schema": 1,
        "grants": {"schema_version": 1, "corpora": ["fixture"], "versions": ["v1"], "labels": []},
        "restrictions": None,
        "template_id": ANNOTATION_TEMPLATE_ID_V1,
        "policy": "sha256:" + "3" * 64,
        "runtime": None,
    })
    config_data = base_config()
    generator = config_data["generator"]
    generator["context_expected_tokens"] = 65_536
    generator["output_reserve_tokens"] = _RESERVE
    generator["route"]["capabilities"] = {"json_mode": True}
    config = RaggedizedConfig.model_validate(config_data)
    device, inode = journal.stat().st_dev, journal.stat().st_ino
    source = {
        "schema": 1,
        "original_root": str(original),
        "derived_root": str(derived),
        "bundle_id": "4" * 64,
        "authority_path": str(authority),
        "authority_sha256": authority_sha,
        "model": {"name": generator["route"]["model"], "adapter": "gateway-responses",
                  "revision": None, "declared_capabilities": ["text", "json_mode"]},
        "sampling": {"temperature": 0.25, "top_p": None, "max_output_tokens": 64},
        "output_reserve": _RESERVE,
        "native_page_sha256": None,
        "targets": [
            {"chunk_id": _CHUNK, "journal_root": str(journal),
             "journal_device": device, "journal_inode": inode},
        ],
    }
    source_path = tmp_path / "selection"
    input_sha = _private_json(source_path, source)
    rows = [DocumentJobReview(_CHUNK, _JOB, _PLAN, _PLAN_SHA, str(journal), device, inode, None)]
    monkeypatch.setattr(measurement.review, "prepare_document_job_review",
                        lambda **options: tuple(rows))

    end = monotonic() + 30.0
    selection = measurement.review_cli._read_selection(str(source_path), input_sha, end)
    line = measurement.review_cli._review_selection(selection, input_sha, end)
    request = GeneratorRequest(
        request_id="synthetic-document-job", purpose="annotation", items=[TextItem(text="Č")],
        model=selection["model"], max_output_tokens=64, deadline_seconds=5,
        required_capabilities=frozenset({Capability.JSON_MODE}), response_format="json_object",
    )
    rebuilds = []

    def prepare(*args, **kwargs):
        rebuilds.append((args, kwargs))
        row = rows[0]
        return SimpleNamespace(
            plan=SimpleNamespace(job_id=row.job_id, plan_bytes=row.plan_bytes),
            inputs=SimpleNamespace(
                blocks=(), target=SimpleNamespace(revision_id="revision", extraction_id="extract"),
            ),
            builder=SimpleNamespace(build_request=lambda *args: SimpleNamespace(request=request)),
        )

    monkeypatch.setattr(measurement, "prepare_serving_document_job", prepare)

    calls = []

    def count_bytes(payload, until):
        calls.append((payload, until))
        return 32_768 - _RESERVE

    def unexpected_transport(*args, **kwargs):
        pytest.fail("Measurement crossed into transport setup")

    monkeypatch.setattr(measurement.GatewayGenerator, "_transport_instance", unexpected_transport)
    declaration = measurement.GatewayTextCountDeclaration(
        route_identity=nominal_route_evidence(config.generator.route).route_identity,
        runtime_scope=_SCOPE, tokenizer_policy="synthetic-count",
        template_build_id="synthetic-build",
        context_capacity=65_536, payload_cap_bytes=1_048_576,
        count_bytes=measurement.GatewayTextCounterWithEnd(count_bytes),
    )
    kwargs = dict(
        input_path=str(source_path), input_sha256=input_sha,
        review_sha256=sha256((line + "\n").encode()).hexdigest(), job_id=_JOB,
        plan_sha256=_PLAN_SHA, config=config, expected_runtime_scope=_SCOPE,
        count_declaration=declaration, end=end,
    )
    return SimpleNamespace(
        kwargs=kwargs, calls=calls, rebuilds=rebuilds, request=request,
        declaration=declaration, authority=authority, journal=journal, original=original,
        rows=rows,
    )


def test_counts_exact_preflight_bytes_once(case):
    actual = measurement.measure_document_job(**case.kwargs)
    config = case.kwargs["config"]
    envelope = build_responses_envelope(case.request, config.generator.route, stream=False)
    payload = json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode()
    assert case.calls == [(payload, case.kwargs["end"])]
    assert len(case.rebuilds) == 2
    assert case.rebuilds[0] == case.rebuilds[1]
    assert case.rebuilds[0][0][-1] == _CHUNK
    assert case.rebuilds[0][1]["end"] == case.kwargs["end"]
    assert {field.name for field in fields(actual)} == {
        "job_id", "plan_sha256", "chunk_id", "wire_sha256", "input_tokens", "output_reserve",
    }
    assert actual == measurement.DocumentJobCount(
        _JOB, _PLAN_SHA, _CHUNK, sha256(payload).hexdigest(), 32_640, _RESERVE,
    )


@pytest.mark.parametrize("changes", [
    {"input_sha256": "0" * 64}, {"input_sha256": "X" * 64},
    {"review_sha256": "0" * 64}, {"plan_sha256": "a" * 64},
    {"job_id": _JOB[7:]}, {"job_id": "sha256:" + "0" * 64},
    {"plan_sha256": True}, {"config": {}}, {"expected_runtime_scope": "wrong-runtime"},
    {"count_declaration": {}}, {"end": float("inf")}, {"end": 0.0}, {"end": True},
])
def test_bad_inputs_refuse_before_counter(case, changes):
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**(case.kwargs | changes))
    assert case.calls == []


@pytest.mark.parametrize("changes", [
    {"route_identity": "wrong-route"}, {"payload_cap_bytes": 1},
    {"count_bytes": lambda payload: 1}, {"context_capacity": _RESERVE},
])
def test_wrong_count_declaration_never_calls_counter(case, changes):
    declaration = replace(case.declaration, **changes)
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**(case.kwargs | {"count_declaration": declaration}))
    assert case.calls == []


@pytest.mark.parametrize("value", [None, True, 0, -1, 3.5, 32_641])
def test_invalid_count_is_called_once(case, value):
    def counter(payload, end):
        case.calls.append((payload, end))
        return value

    declaration = replace(
        case.declaration, count_bytes=measurement.GatewayTextCounterWithEnd(counter),
    )
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**(case.kwargs | {"count_declaration": declaration}))
    assert len(case.calls) == 1


@pytest.mark.parametrize("change", ["authority", "journal", "root", "plan"])
def test_callback_state_changes_withhold_receipt(case, change):
    def counter(payload, end):
        case.calls.append((payload, end))
        if change == "authority":
            case.authority.write_text(_MARKER)
        elif change == "journal":
            case.journal.chmod(0o755)
        elif change == "root":
            case.original.rename(case.original.with_name("old-original"))
            case.original.mkdir(mode=0o700)
        else:
            case.rows[0] = replace(case.rows[0], plan_bytes=b"changed-plan")
        return 10

    declaration = replace(
        case.declaration, count_bytes=measurement.GatewayTextCounterWithEnd(counter),
    )
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**(case.kwargs | {"count_declaration": declaration}))
    assert len(case.calls) == 1


@pytest.mark.parametrize("fault", [OSError(_MARKER), KeyboardInterrupt(_MARKER)])
def test_callback_fault_contract(case, fault):
    def counter(payload, end):
        raise fault

    declaration = replace(
        case.declaration, count_bytes=measurement.GatewayTextCounterWithEnd(counter),
    )
    kwargs = case.kwargs | {"count_declaration": declaration}
    if isinstance(fault, Exception):
        with pytest.raises(measurement.DocumentJobCountRefused) as caught:
            measurement.measure_document_job(**kwargs)
        assert _MARKER not in str(caught.value)
        assert caught.value.__cause__ is caught.value.__context__ is None
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            measurement.measure_document_job(**kwargs)
        assert caught.value is fault


def test_entire_review_and_final_lf_are_pinned(case):
    selection = measurement.review_cli._read_selection(
        case.kwargs["input_path"], case.kwargs["input_sha256"], case.kwargs["end"],
    )
    line = measurement.review_cli._review_selection(
        selection, case.kwargs["input_sha256"], case.kwargs["end"],
    )
    without_lf = sha256(line.encode()).hexdigest()
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**(case.kwargs | {"review_sha256": without_lf}))
    case.rows.append(replace(case.rows[0], chunk_id="sha256:" + "5" * 64))
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**case.kwargs)
    assert case.calls == []


@pytest.mark.parametrize("change", ["model-capabilities", "output-reserve", "v2-reasoning"])
def test_mismatched_reviewed_route_inputs_refuse(case, change, monkeypatch):
    if change == "v2-reasoning":
        read = measurement.read_approved_serving_annotation_authority

        def read_v2(*args):
            return replace(read(*args), template_id=ANNOTATION_TEMPLATE_ID_V2)

        monkeypatch.setattr(measurement, "read_approved_serving_annotation_authority", read_v2)
    else:
        read = measurement.review_cli._read_selection

        def read_changed(*args):
            selection = read(*args)
            if change == "output-reserve":
                return selection | {"output_reserve": _RESERVE + 1}
            model = selection["model"].model_copy(update={
                "declared_capabilities": frozenset({Capability.JSON_MODE}),
            })
            return selection | {"model": model}

        monkeypatch.setattr(measurement.review_cli, "_read_selection", read_changed)
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**case.kwargs)
    assert case.calls == []


def test_elapsed_after_count_withholds_receipt(case, monkeypatch):
    original_remaining = measurement._remaining

    def remaining(end):
        return original_remaining(0.0 if case.calls else end)

    monkeypatch.setattr(measurement, "_remaining", remaining)
    with pytest.raises(measurement.DocumentJobCountRefused):
        measurement.measure_document_job(**case.kwargs)
    assert len(case.calls) == 1
