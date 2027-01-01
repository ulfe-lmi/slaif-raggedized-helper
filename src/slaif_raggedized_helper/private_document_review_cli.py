"""Offline terminal review of a pinned private document job selection."""

from hashlib import sha256
import json
from time import monotonic

from . import private_document_job_review as review
from . import private_evaluate_input_file as checked_file
from . import private_online_serving_job_batch_file as batch_file
from .context_generation import Sampling
from .private_online_serving_owner_inventory import _MAX_ROWS
from .schema import Capability

_MAX_INPUT_BYTES = 1024**2
_DEADLINE_SECONDS = 30.0
_FIELDS = {
    "schema", "original_root", "derived_root", "bundle_id", "authority_path",
    "authority_sha256", "model", "sampling", "output_reserve", "native_page_sha256",
    "targets",
}
_SAMPLING_FIELDS = {"temperature", "top_p", "max_output_tokens"}
_TARGET_FIELDS = ("chunk_id", "journal_root", "journal_device", "journal_inode")
_TARGET_KEYS = frozenset(_TARGET_FIELDS)
_OPTIONS = {"--input", "--input-sha256"}
_REFUSED = '{"schema":1,"status":"review_refused"}'
_HELP = "usage: raggedized document review --input PATH --input-sha256 HEX"


def _read_selection(path: str, expected_sha256: str, end: float) -> dict:
    if not review._bare_digest(expected_sha256):
        raise ValueError
    raw = checked_file._read_checked(path, end, _MAX_INPUT_BYTES, review.DocumentJobReviewRefused)
    if sha256(raw).hexdigest() != expected_sha256:
        raise ValueError
    source = raw.decode("utf-8", "strict")
    batch_file._check_structure(source)
    selection = json.loads(
        source, object_pairs_hook=batch_file._unique_members, parse_int=batch_file._unsigned,
        parse_constant=batch_file._reject_number,
    )
    if (type(selection) is not dict or selection.keys() != _FIELDS
            or type(selection["schema"]) is not int or selection["schema"] != 1):
        raise ValueError
    targets = selection["targets"]
    if type(targets) is not list or not 1 <= len(targets) <= _MAX_ROWS:
        raise ValueError
    if any(type(target) is not dict or target.keys() != _TARGET_KEYS for target in targets):
        raise ValueError
    sampling = selection["sampling"]
    if type(sampling) is not dict or sampling.keys() != _SAMPLING_FIELDS:
        raise ValueError
    model = batch_file._model(selection["model"])
    if (model.adapter != "gateway-responses"
            or Capability.JSON_MODE not in model.declared_capabilities):
        raise ValueError
    del selection["schema"]
    return selection | {
        "targets": tuple(tuple(target[key] for key in _TARGET_FIELDS) for target in targets),
        "sampling": Sampling(**sampling),
        "model": model,
    }


def _review_selection(selection: dict, input_sha256: str, end: float) -> str:
    rows = review.prepare_document_job_review(**selection, end=end)
    # The review owner bounds rows and aggregate plan bytes before returning.
    result = {
        "schema": 1,
        "status": "reviewed",
        "input_sha256": input_sha256,
        "bundle_id": selection["bundle_id"],
        "authority_sha256": selection["authority_sha256"],
        "native_page_sha256": selection["native_page_sha256"],
        "jobs": [
            {
                "chunk_id": row.chunk_id,
                "job_id": row.job_id,
                "plan_sha256": row.plan_sha256,
                "plan": row.plan_bytes.decode("utf-8", "strict"),
                "journal_device": row.journal_device,
                "journal_inode": row.journal_inode,
            }
            for row in rows
        ],
    }
    return json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def main(args: list[str]) -> int:
    end = monotonic() + _DEADLINE_SECONDS
    if args in (["--help"], ["-h"], ["review", "--help"], ["review", "-h"]):
        print(_HELP)
        return 0
    try:
        if len(args) != 5 or args[0] != "review" or {args[1], args[3]} != _OPTIONS:
            raise ValueError
        options = dict(zip(args[1::2], args[2::2], strict=True))
        input_sha256 = options["--input-sha256"]
        selection = _read_selection(options["--input"], input_sha256, end)
        line = _review_selection(selection, input_sha256, end)
        if monotonic() >= end:
            raise ValueError
    except Exception:
        print(_REFUSED)
        return 2
    print(line)
    return 0
