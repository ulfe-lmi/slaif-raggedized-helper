"""Run one independently approved private document job."""

from dataclasses import asdict
from hashlib import sha256
import json
from time import monotonic

from . import private_document_review_cli as review_cli
from . import private_evaluate_input_file as checked_file
from . import private_online_serving_job_batch_file as batch_file
from .config import RaggedizedConfig
from .context_command_input import _digest
from .private_document_job_count import measure_document_job
from .private_document_job_review import _bare_digest
from .private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
    run_serving_document_annotation,
)
from .private_online_serving_document_job import _remaining
from .private_online_serving_gateway_budget import (
    _MAX_IDENTITY_CHARS,
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)
from .private_online_serving_plan import _MAX_TOTAL_BUDGET

_OPTIONS = {"--input", "--input-sha256", "--approval", "--approval-sha256"}
_APPROVAL_CAP = 65_536
_APPROVAL_DIGESTS = ("input_sha256", "review_sha256", "plan_sha256", "config_sha256")
_APPROVAL_FIELDS = {
    *_APPROVAL_DIGESTS, "schema", "job_id", "config_path", "expected_runtime_scope",
    "call_allowance", "count",
}
_COUNT_IDENTITIES = ("route_identity", "runtime_scope", "tokenizer_policy", "template_build_id")
_COUNT_NUMBERS = ("context_capacity", "payload_cap_bytes")
_COUNT_FIELDS = {*_COUNT_IDENTITIES, *_COUNT_NUMBERS, "wire_sha256", "input_tokens"}
_CODES = {"COMPLETE": 0, "RETAINED": 3, "REFUSED": 2}
_REFUSED = '{"schema":1,"status":"run_refused"}'
_HELP = (
    "usage: raggedized document run --input PATH --input-sha256 HEX "
    "--approval PATH --approval-sha256 HEX"
)


def _require_pin(raw: bytes, digest: str) -> bytes:
    if sha256(raw).hexdigest() != digest:
        raise ValueError
    return raw


def _read_pinned(path: str, digest: str, cap: int, end: float) -> bytes:
    raw = checked_file._read_checked(path, end, cap, checked_file.InputFileError)
    return _require_pin(raw, digest)


def _approval(raw: bytes, input_sha256: str) -> dict:
    text = raw.decode("utf-8", "strict")
    batch_file._check_structure(text)
    approval = json.loads(
        text, object_pairs_hook=batch_file._unique_members, parse_int=batch_file._unsigned,
        parse_float=batch_file._reject_number, parse_constant=batch_file._reject_number,
    )
    if (type(approval) is not dict or approval.keys() != _APPROVAL_FIELDS
            or type(approval["schema"]) is not int or approval["schema"] != 1
            or type(approval["call_allowance"]) is not int
            or approval["call_allowance"] not in (0, 1)
            or not all(_bare_digest(approval[key]) for key in _APPROVAL_DIGESTS)
            or approval["input_sha256"] != input_sha256 or not _digest(approval["job_id"])):
        raise ValueError
    count = approval["count"]
    if (type(count) is not dict or count.keys() != _COUNT_FIELDS
            or not _bare_digest(count["wire_sha256"])
            or any(type(count[name]) is not int or count[name] <= 0
                   for name in (*_COUNT_NUMBERS, "input_tokens"))
            or any(type(count[name]) is not str or not 0 < len(count[name]) <= _MAX_IDENTITY_CHARS
                   for name in _COUNT_IDENTITIES)
            or type(approval["expected_runtime_scope"]) is not str
            or approval["expected_runtime_scope"] != count["runtime_scope"]):
        raise ValueError
    for name in _COUNT_IDENTITIES:
        count[name].encode("utf-8", "strict")
    return approval


def _run(options, end):
    input_path, input_pin = options["--input"], options["--input-sha256"]
    approval_path, approval_pin = options["--approval"], options["--approval-sha256"]
    if not _bare_digest(input_pin) or not _bare_digest(approval_pin):
        raise ValueError
    approved = _approval(_read_pinned(approval_path, approval_pin, _APPROVAL_CAP, end), input_pin)
    config_path, config_pin = approved["config_path"], approved["config_sha256"]

    def read_config(until):
        return _require_pin(checked_file.read("config", config_path, until), config_pin)

    config = RaggedizedConfig.model_validate(json.loads(
        read_config(end).decode("utf-8", "strict"), object_pairs_hook=batch_file._unique_members,
        parse_constant=batch_file._reject_number,
    ))
    selection = review_cli._read_selection(input_path, input_pin, end)
    count = approved["count"]
    reserve = selection["output_reserve"]
    if (type(reserve) is not int or reserve <= 0
            or reserve + count["input_tokens"] > min(count["context_capacity"], _MAX_TOTAL_BUDGET)):
        raise ValueError

    def reobserve(until):
        if until > end:
            raise ValueError
        _remaining(until)
        _read_pinned(approval_path, approval_pin, _APPROVAL_CAP, until)
        _read_pinned(input_path, input_pin, review_cli._MAX_INPUT_BYTES, until)
        read_config(until)
        _remaining(until)

    def approved_count(payload, until):
        _remaining(until)
        if until > end or sha256(payload).hexdigest() != count["wire_sha256"]:
            return None
        return count["input_tokens"]

    def dispatch_count(payload, until):
        tokens = approved_count(payload, until)
        if tokens is not None:
            reobserve(until)
        return tokens

    def declaration(counter):
        return GatewayTextCountDeclaration(
            **{name: count[name] for name in (*_COUNT_IDENTITIES, *_COUNT_NUMBERS)},
            count_bytes=GatewayTextCounterWithEnd(counter),
        )

    measured = measure_document_job(
        input_path, input_pin, review_sha256=approved["review_sha256"], job_id=approved["job_id"],
        plan_sha256=approved["plan_sha256"], config=config,
        expected_runtime_scope=approved["expected_runtime_scope"],
        count_declaration=declaration(approved_count), end=end,
    )
    if (measured.job_id != approved["job_id"] or measured.plan_sha256 != approved["plan_sha256"]
            or measured.wire_sha256 != count["wire_sha256"]
            or measured.input_tokens != count["input_tokens"]
            or measured.output_reserve != reserve):
        raise ValueError
    (chunk, journal, device, inode), = (
        row for row in selection["targets"] if row[0] == measured.chunk_id
    )
    approval = ServingDocumentAnnotationApproval(
        authority_path=selection["authority_path"], authority_sha256=selection["authority_sha256"],
        job_id=approved["job_id"], plan_sha256=approved["plan_sha256"],
        model=selection["model"], sampling=selection["sampling"], output_reserve=reserve,
        journal_root=journal, journal_device=device, journal_inode=inode,
    )
    reobserve(end)
    return run_serving_document_annotation(
        selection["original_root"], selection["derived_root"], selection["bundle_id"], chunk,
        approval=approval, config=config, expected_runtime_scope=approved["expected_runtime_scope"],
        count_declaration=declaration(dispatch_count), call_allowance=approved["call_allowance"],
        end=end, native_page_sha256=selection["native_page_sha256"],
    )


def main(args: list[str]) -> int:
    end = monotonic() + 30.0
    if args in (["--help"], ["-h"]):
        print(_HELP)
        return 0
    try:
        if len(args) != 8 or set(args[::2]) != _OPTIONS:
            raise ValueError
        receipt = _run(dict(zip(args[::2], args[1::2], strict=True)), end)
    except Exception:
        print(_REFUSED)
        return 2

    result = asdict(receipt)
    status = result.pop("result")
    result["schema"] = 1
    result["usage"] = None if receipt.usage is None else receipt.usage.model_dump(mode="json")
    if status == "COMPLETE" and (
        receipt.store_cleanup != "clean" or not _digest(receipt.container_id)
        or not _bare_digest(receipt.member_sha256)
    ):
        status = "REFUSED"
    result["status"] = status
    if status != "COMPLETE":
        result.update(container_id=None, member_sha256=None)
    line = json.dumps(result, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    if status == "COMPLETE" and monotonic() >= end:
        status = "REFUSED"
        result.update(status=status, container_id=None, member_sha256=None)
        line = json.dumps(result, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    print(line)
    return _CODES[status]
