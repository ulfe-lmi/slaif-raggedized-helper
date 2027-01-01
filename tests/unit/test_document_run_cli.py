"""Private run command admission and bounded receipt projection."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

import pytest

from slaif_raggedized_helper import cli, private_document_run_cli as command
from slaif_raggedized_helper.context_model_route import RouteBoundaryEvidence
from slaif_raggedized_helper.private_document_job_count import DocumentJobCount
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationReceipt,
)
from slaif_raggedized_helper.schema import UsageMetrics
from test_config import base_config

_JOB = "sha256:" + "a" * 64
_CHUNK = "sha256:" + "b" * 64
_PLAN = "c" * 64
_PAYLOAD = b'{"test":"synthetic"}'
_WIRE = sha256(_PAYLOAD).hexdigest()
_REFUSED = '{"schema":1,"status":"run_refused"}\n'
_MARKER = "synthetic non-authoritative marker"


def _write(path, value):
    raw = value if type(value) is bytes else json.dumps(value).encode()
    path.write_bytes(raw)
    path.chmod(0o600)
    return sha256(raw).hexdigest()


@pytest.fixture
def case(tmp_path, monkeypatch):
    config, selection, approval = (tmp_path / name for name in ("config", "input", "approval"))
    config_pin = _write(config, base_config())
    input_pin = _write(selection, {
        "schema": 1, "original_root": "/synthetic/original", "derived_root": "/synthetic/derived",
        "bundle_id": "d" * 64, "authority_path": "/synthetic/authority",
        "authority_sha256": "e" * 64,
        "model": {"name": "Qwen3.8-27B-Q6", "adapter": "gateway-responses", "revision": None,
                  "declared_capabilities": ["text", "json_mode"]},
        "sampling": {"temperature": 0.1, "top_p": None, "max_output_tokens": 64},
        "output_reserve": 1536, "native_page_sha256": None,
        "targets": [
            {"chunk_id": "sha256:" + "f" * 64, "journal_root": "/synthetic/other",
             "journal_device": 5, "journal_inode": 9},
            {"chunk_id": _CHUNK, "journal_root": "/synthetic/journal",
             "journal_device": 5, "journal_inode": 10},
        ],
    })
    approved = {
        "schema": 1, "input_sha256": input_pin, "review_sha256": "1" * 64, "job_id": _JOB,
        "plan_sha256": _PLAN, "config_path": str(config), "config_sha256": config_pin,
        "expected_runtime_scope": "runtime", "call_allowance": 1,
        "count": {
            "route_identity": "nominal-gateway", "runtime_scope": "runtime",
            "tokenizer_policy": "tokenizer", "template_build_id": "build",
            "context_capacity": 32768, "payload_cap_bytes": 1000, "wire_sha256": _WIRE,
            "input_tokens": 16,
        },
    }
    receipt = ServingDocumentAnnotationReceipt(
        result="COMPLETE", resume_path="dispatch", durable_status="COMPLETE",
        job_id=_JOB, plan_sha256=_PLAN, container_id="sha256:" + "2" * 64,
        member_sha256="3" * 64, count_invocations=1, adapter_invocations=1,
        usage=UsageMetrics(input_tokens=16, output_tokens=0),
        boundary=RouteBoundaryEvidence(0, 1, 0, 1, 0, 0), store_cleanup="clean",
    )
    trace = []

    def measure(path, pin, **kwargs):
        trace.append(("measure", kwargs))
        assert (path, pin) == (str(selection), input_pin)
        assert kwargs["count_declaration"].count_bytes(_PAYLOAD, kwargs["end"]) == 16
        return DocumentJobCount(_JOB, _PLAN, _CHUNK, _WIRE, 16, 1536)

    def run(*args, **kwargs):
        trace.append(("runner", kwargs))
        assert args[-1] == _CHUNK
        assert kwargs["approval"].journal_root == "/synthetic/journal"
        assert kwargs["approval"].journal_device == 5
        assert kwargs["approval"].journal_inode == 10
        counter = kwargs["count_declaration"].count_bytes
        if kwargs["call_allowance"]:
            assert counter(_PAYLOAD, kwargs["end"]) == 16
        return receipt

    monkeypatch.setattr(command, "measure_document_job", measure)
    monkeypatch.setattr(command, "run_serving_document_annotation", run)
    return approved, approval, selection, trace, receipt


def _args(case, *, raw=None, input_pin=None, approval_pin=None):
    approved, approval, selection, _, _ = case
    pin = _write(approval, approved if raw is None else raw)
    return [
        "--input", str(selection), "--input-sha256",
        approved["input_sha256"] if input_pin is None else input_pin,
        "--approval", str(approval), "--approval-sha256",
        pin if approval_pin is None else approval_pin,
    ]


def _assert_refused(status, capsys):
    assert status == 2
    assert capsys.readouterr() == (_REFUSED, "")


@pytest.mark.parametrize("reverse", [False, True])
def test_command_forwards_exact_binding_and_receipt(case, capsys, reverse):
    args = _args(case)
    if reverse:
        args = [value for index in (6, 4, 2, 0) for value in args[index:index + 2]]
    assert cli.main(["document", "run", *args]) == 0
    trace = case[3]
    assert [name for name, _ in trace] == ["measure", "runner"]
    measured, ran = (kwargs for _, kwargs in trace)
    assert measured["end"] == ran["end"]
    assert measured["config"] is ran["config"]
    assert measured["count_declaration"].count_bytes is not ran["count_declaration"].count_bytes
    assert ran["call_allowance"] == 1
    output, errors = capsys.readouterr()
    assert errors == ""
    expected = {
        "schema": 1, "status": "COMPLETE", "resume_path": "dispatch", "durable_status": "COMPLETE",
        "job_id": _JOB, "plan_sha256": _PLAN, "container_id": "sha256:" + "2" * 64,
        "member_sha256": "3" * 64, "count_invocations": 1, "adapter_invocations": 1,
        "usage": {"input_tokens": 16, "output_tokens": 0, "prefill_tokens": None,
                  "cache_hit_tokens": None},
        "boundary": {"attempted_template_work": 0, "attempted_model_calls": 1,
                     "pre_dispatch_failures": 0, "known_responses": 1, "ambiguous_dispatches": 0,
                     "remaining_dispatches": 0},
        "store_cleanup": "clean",
    }
    assert output == json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n"


@pytest.mark.parametrize("args", [[], ["--help", "--input"], ["--input"] * 8, ["--input=x"] * 4])
def test_bad_options_are_fixed_refusals(args, capsys):
    _assert_refused(cli.main(["document", "run", *args]), capsys)


@pytest.mark.parametrize("option", ["-h", "--help"])
def test_help_is_offline(option, capsys, monkeypatch):
    def unexpected(*args):
        pytest.fail("Help accessed run inputs")

    monkeypatch.setattr(command, "_run", unexpected)
    assert cli.main(["document", "run", option]) == 0
    assert capsys.readouterr() == (command._HELP + "\n", "")


@pytest.mark.parametrize("kind", ["oversize", "utf8", "duplicate", "nan", "bool", "extra", "float"])
def test_invalid_approval_never_reaches_measurement(case, capsys, kind):
    raw = json.dumps(case[0]).encode()
    if kind == "oversize":
        raw += b" " * 65536
    elif kind == "utf8":
        raw += b"\xff"
    elif kind == "duplicate":
        raw = raw.replace(b'"schema": 1', br'"schema": 1, "sch\u0065ma": 1')
    else:
        raw = raw.replace(b'"schema": 1', {
            "nan": b'"schema": NaN', "bool": b'"schema": true',
            "extra": b'"schema": 1, "extra": 0', "float": b'"schema": 1.0',
        }[kind])
    _assert_refused(command.main(_args(case, raw=raw)), capsys)
    assert case[3] == []


@pytest.mark.parametrize("kind", ["approval", "input", "config", "input-digest", "budget", "scope"])
def test_bad_pins_and_shape_refuse_before_measurement(case, capsys, kind):
    approved = case[0]
    options = {}
    if kind == "approval":
        options["approval_pin"] = "0" * 64
    elif kind == "input-digest":
        options["input_pin"] = "0" * 64
    elif kind == "input":
        _write(case[2], b"changed")
    elif kind == "config":
        _write(Path(approved["config_path"]), b"changed")
    elif kind == "budget":
        approved["count"]["input_tokens"] = 32768
    else:
        approved["expected_runtime_scope"] = "other"
    _assert_refused(command.main(_args(case, **options)), capsys)
    assert case[3] == []


@pytest.mark.parametrize("kind", ["input", "approval", "config", "measured-wire", "missing-target"])
def test_handoff_requires_fresh_pins_and_matching_measurement(case, capsys, monkeypatch, kind):
    original_measure = command.measure_document_job

    def measure(*args, **kwargs):
        measured = original_measure(*args, **kwargs)
        if kind == "measured-wire":
            return replace(measured, wire_sha256="0" * 64)
        if kind == "missing-target":
            return replace(measured, chunk_id="sha256:" + "0" * 64)
        path = {"approval": case[1], "input": case[2], "config": Path(case[0]["config_path"])}[kind]
        _write(path, b"changed")
        return measured

    monkeypatch.setattr(command, "measure_document_job", measure)
    _assert_refused(command.main(_args(case)), capsys)
    assert [name for name, _ in case[3]] == ["measure"]


@pytest.mark.parametrize("kind", ["input", "approval", "config", "wire", "elapsed"])
def test_dispatch_counter_checks_current_binding(case, capsys, monkeypatch, kind):
    def run(*args, **kwargs):
        callback = kwargs["count_declaration"].count_bytes
        end = kwargs["end"]
        assert callback(_PAYLOAD, end) == 16
        if kind == "wire":
            assert callback(b"changed", end) is None
        else:
            if kind == "elapsed":
                end = 0.0
            else:
                paths = dict(approval=case[1], input=case[2], config=Path(case[0]["config_path"]))
                _write(paths[kind], b"changed")
            with pytest.raises(ValueError):
                callback(_PAYLOAD, end)
        return replace(case[4], result="REFUSED", adapter_invocations=0, usage=None, boundary=None)

    monkeypatch.setattr(command, "run_serving_document_annotation", run)
    assert command.main(_args(case)) == 2
    out, err = capsys.readouterr()
    result = json.loads(out)
    assert err == "" and result["status"] == "REFUSED"
    assert result["count_invocations"] == 1 and result["adapter_invocations"] == 0
    assert result["container_id"] is result["member_sha256"] is result["usage"] is None


@pytest.mark.parametrize("status,late,cleanup,expected", [
    ("RETAINED", False, "clean", ("RETAINED", 3)),
    ("COMPLETE", True, "clean", ("REFUSED", 2)),
    ("COMPLETE", False, "pending", ("REFUSED", 2)),
])
def test_inspection_and_late_receipt(case, capsys, monkeypatch, status, late, cleanup, expected):
    case[0]["call_allowance"] = 0
    calls = []

    def run(*args, **kwargs):
        calls.append(kwargs["call_allowance"])
        return replace(case[4], result=status, store_cleanup=cleanup, resume_path="inspect",
                       count_invocations=0, adapter_invocations=0, usage=None, boundary=None)

    clock = command.monotonic
    monkeypatch.setattr(command, "monotonic", lambda: clock() + (31 if calls and late else 0))
    monkeypatch.setattr(command, "run_serving_document_annotation", run)
    assert command.main(_args(case)) == expected[1]
    result = json.loads(capsys.readouterr().out)
    assert calls == [0] and result["status"] == expected[0]
    assert result["adapter_invocations"] == result["count_invocations"] == 0
    assert result["container_id"] is result["member_sha256"] is result["boundary"] is None


@pytest.mark.parametrize("stage", ["measure_document_job", "run_serving_document_annotation"])
@pytest.mark.parametrize("fault", [OSError(_MARKER), KeyboardInterrupt(_MARKER)])
def test_failure_and_interruption_keep_the_boundary(case, capsys, monkeypatch, stage, fault):
    def fail(*args, **kwargs):
        raise fault

    monkeypatch.setattr(command, stage, fail)
    if isinstance(fault, Exception):
        _assert_refused(command.main(_args(case)), capsys)
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            command.main(_args(case))
        assert caught.value is fault
        assert capsys.readouterr() == ("", "")
