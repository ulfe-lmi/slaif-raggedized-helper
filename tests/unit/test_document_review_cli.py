"""Offline checks for the pinned document review command boundary."""

from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import cli, private_document_review_cli as command
from slaif_raggedized_helper.private_document_job_review import (
    DocumentJobReview,
    DocumentJobReviewRefused,
)

_REFUSED = '{"schema":1,"status":"review_refused"}\n'
_PLAN = '{"text":"ž"}\n'.encode()


@pytest.fixture
def selection():
    return {
        "schema": 1,
        "original_root": "/private/original",
        "derived_root": "/private/derived",
        "bundle_id": "a" * 64,
        "authority_path": "/private/authority.json",
        "authority_sha256": "b" * 64,
        "model": {
            "name": "synthetic",
            "adapter": "gateway-responses",
            "revision": None,
            "declared_capabilities": ["json_mode"],
        },
        "sampling": {"temperature": 0.25, "top_p": None, "max_output_tokens": 64},
        "output_reserve": 64,
        "native_page_sha256": None,
        "targets": [
            {
                "chunk_id": "sha256:" + letter * 64,
                "journal_root": "/private/journal",
                "journal_device": 0,
                "journal_inode": 3,
            }
            for letter in ("c", "d")
        ],
    }


def _arguments(tmp_path, raw, *, pin=None, reverse=False):
    path = tmp_path / "input.json"
    path.write_bytes(raw)
    path.chmod(0o600)
    input_option = ["--input", str(path)]
    pin_option = ["--input-sha256", sha256(raw).hexdigest() if pin is None else pin]
    return ["review", *(pin_option + input_option if reverse else input_option + pin_option)]


def _unexpected(*args, **kwargs):
    pytest.fail("Review received inadmissible inputs")


@pytest.mark.parametrize("reverse", [False, True])
def test_review_orders_targets_and_writes_one_exact_line(
    tmp_path, capsys, monkeypatch, selection, reverse,
):
    selection["targets"].reverse()
    raw = json.dumps(selection).encode()
    calls = []

    def prepare(**args):
        calls.append(args)
        return tuple(
            DocumentJobReview(chunk, "sha256:" + "e" * 64, _PLAN,
                              sha256(_PLAN).hexdigest(), root, device, inode, None)
            for chunk, root, device, inode in args["targets"]
        )

    monkeypatch.setattr(command.review, "prepare_document_job_review", prepare)
    started = command.monotonic()
    monkeypatch.setattr(command, "monotonic", lambda: started)
    assert cli.main(["document", *_arguments(tmp_path, raw, reverse=reverse)]) == 0
    (call,) = calls
    assert call["end"] == started + 30.0
    assert call["model"].adapter == "gateway-responses"
    assert call["sampling"].temperature == 0.25
    assert call["targets"] == tuple(tuple(row.values()) for row in selection["targets"])
    output, errors = capsys.readouterr()
    assert errors == ""
    expected = {
        "schema": 1,
        "status": "reviewed",
        "input_sha256": sha256(raw).hexdigest(),
        "bundle_id": selection["bundle_id"],
        "authority_sha256": selection["authority_sha256"],
        "native_page_sha256": None,
        "jobs": [
            {
                "chunk_id": row["chunk_id"],
                "job_id": "sha256:" + "e" * 64,
                "plan_sha256": sha256(_PLAN).hexdigest(),
                "plan": _PLAN.decode(),
                "journal_device": 0,
                "journal_inode": 3,
            }
            for row in selection["targets"]
        ],
    }
    assert output == json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n"
    assert output.isascii()


@pytest.mark.parametrize("raw", [
    b"\xff", b"{", b'{"a":1,"\\u0061":2}', b"[" * 8 + b"]" * 8,
    b" " * (1024**2 + 1), b'{"schema":NaN}', b'{"schema":18446744073709551616}',
])
def test_malformed_input_refuses(tmp_path, capsys, monkeypatch, raw):
    monkeypatch.setattr(command.review, "prepare_document_job_review", _unexpected)
    assert command.main(_arguments(tmp_path, raw)) == 2
    assert capsys.readouterr() == (_REFUSED, "")


@pytest.mark.parametrize("field,value", [
    ("schema", True), ("schema", 1.0), ("extra", None), ("targets", []),
    ("targets", [{}] * 129), ("targets", [{"chunk_id": "synthetic"}]),
    ("sampling", {"temperature": True, "top_p": None, "max_output_tokens": 64}),
    ("sampling", {"temperature": float("inf"), "top_p": None, "max_output_tokens": 64}),
    ("sampling", {"temperature": 0, "top_p": 0, "max_output_tokens": 64}),
    ("sampling", {"temperature": 0, "top_p": None, "max_output_tokens": 161}),
    ("model", {"name": "synthetic", "adapter": "gateway-responses",
               "revision": None, "declared_capabilities": ["text"]}),
])
def test_invalid_selection_refuses(tmp_path, capsys, monkeypatch, selection, field, value):
    monkeypatch.setattr(command.review, "prepare_document_job_review", _unexpected)
    selection[field] = value
    assert command.main(_arguments(tmp_path, json.dumps(selection).encode())) == 2
    assert capsys.readouterr() == (_REFUSED, "")


def test_duplicate_decoded_key_refuses(tmp_path, capsys, monkeypatch, selection):
    monkeypatch.setattr(command.review, "prepare_document_job_review", _unexpected)
    raw = json.dumps(selection).encode().replace(
        b'"schema": 1', br'"schema": 1, "sch\u0065ma": 1',
    )
    assert command.main(_arguments(tmp_path, raw)) == 2
    assert capsys.readouterr() == (_REFUSED, "")


def test_wrong_pin_refuses(tmp_path, capsys, monkeypatch, selection):
    monkeypatch.setattr(command.review, "prepare_document_job_review", _unexpected)
    args = _arguments(tmp_path, json.dumps(selection).encode(), pin="0" * 64)
    assert command.main(args) == 2
    assert capsys.readouterr() == (_REFUSED, "")


def test_journal_types_are_checked_by_review(tmp_path, selection, capsys):
    selection["targets"][0]["journal_device"] = True
    args = _arguments(tmp_path, json.dumps(selection).encode())
    assert command.main(args) == 2
    assert capsys.readouterr() == (_REFUSED, "")


@pytest.mark.parametrize("args", [
    [], ["other"], ["review"], ["review", "--help", "--input"], ["help"],
    ["review", "--input", "a", "--input", "b"],
    ["review", "--input=a", "--input-sha256", "b"],
    ["review", "--input", "a", "--input-sha256", "b", "--other"],
])
def test_malformed_command_refuses_without_reading(args, monkeypatch, capsys):
    monkeypatch.setattr(command.checked_file, "_read_checked", _unexpected)
    assert cli.main(["document", *args]) == 2
    assert capsys.readouterr() == (_REFUSED, "")


@pytest.mark.parametrize("args", [["--help"], ["-h"], ["review", "--help"], ["review", "-h"]])
def test_help_is_offline(args, monkeypatch, capsys):
    monkeypatch.setattr(command.checked_file, "_read_checked", _unexpected)
    assert cli.main(["document", *args]) == 0
    assert capsys.readouterr() == (command._HELP + "\n", "")


@pytest.mark.parametrize("fault", [OSError("private marker"), DocumentJobReviewRefused()])
def test_ordinary_failure_has_fixed_output(tmp_path, capsys, monkeypatch, selection, fault):
    def prepare(**args):
        raise fault

    monkeypatch.setattr(command.review, "prepare_document_job_review", prepare)
    assert command.main(_arguments(tmp_path, json.dumps(selection).encode())) == 2
    assert capsys.readouterr() == (_REFUSED, "")


def test_elapsed_end_refuses_complete_materialization(tmp_path, capsys, monkeypatch, selection):
    started = command.monotonic()
    times = iter((started, started + 30.0))
    monkeypatch.setattr(command, "monotonic", lambda: next(times))
    monkeypatch.setattr(command.review, "prepare_document_job_review", lambda **args: ())
    assert command.main(_arguments(tmp_path, json.dumps(selection).encode())) == 2
    assert capsys.readouterr() == (_REFUSED, "")


def test_interruption_preserves_identity(tmp_path, capsys, monkeypatch, selection):
    interruption = KeyboardInterrupt()

    def prepare(**args):
        raise interruption

    monkeypatch.setattr(command.review, "prepare_document_job_review", prepare)
    with pytest.raises(KeyboardInterrupt) as caught:
        command.main(_arguments(tmp_path, json.dumps(selection).encode()))
    assert caught.value is interruption
    assert capsys.readouterr() == ("", "")
