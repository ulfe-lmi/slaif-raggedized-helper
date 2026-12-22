"""Admission and verification of durable contextualization annotation jobs.

Data-only plans derive the typed ``JobSpec`` (kind ``annotation``) identity
from the parent view, ordered target chunks/fragments, prompt/template and
instruction, model/adapter semantics, generation parameters and scoped policy
(ARCHITECTURE 8.2).  Runtime observations are recorded separately through the
optional declared runtime digest and never attested as a deployed build.
Annotation leaves the encoder untouched: the required encoder field carries an
explicit versioned absence and claims no model.

Plans carry the real provenance identities: a target chunk is the
``sha256:``-prefixed 64-hex identity the registry assigns to the chunk
record, ordered original source-fragment identities may repeat one block, and
the sampling dependencies (temperature/top_p) use a documented finite
canonical form - a finite JSON number in its shortest round-trip encoding
within the canonical bounds (temperature 0..2, top_p (0,1] or absent,
max_output_tokens 1..160).  Every target carries the exact per-target
generation fingerprint of the canonical whole-parent request builder (010-a):
a versioned ``contextualization-generation`` digest over the parent
fingerprint, the target chunk/text identity, the model/adapter/revision, the
template/instruction and the sampling.  The ``JobSpec`` job_id remains a
distinct identity over the ordered inputs.

The distinct section_plus_references durable wire version (v3) admits
only its explicit mode and shape: it binds the exact section view
identity in place of the parent view identity and the canonical section
generation fingerprints per target, while the established whole-parent
v2 wire keeps its exact meaning (ARCHITECTURE 10.2).

The owned journal follows the embedding journal precedent (CAS envelope,
bounded events/attempts, stage+replace commit) with the annotation-specific
plan/output formats and a bounded durable locator section: the verified
``OutputRef`` bound to the attempt that published the artifact while the job
was still RUNNING.  The owner records that locator through the explicit
bounded attach operation after actual publication and before the terminal
transition; the locator entry is immutable per attempt and the events are
preserved unchanged.  Output metadata is bound to the exact ``JobSpec``
identity: format v3 carries the job_id, so plans with equal generation
identities but different policy derive distinct job identities and refuse
each other's artifacts as unverified.  A fresh owner reopens the journal,
correlates the locator with the exact owned job, attempt and expected
artifact, re-verifies the artifact in the immutable store and finalizes the
predecessor's RUNNING to COMPLETE only through the explicit repair path,
whose final immutable-output recheck is immediately followed by the commit
epoch as close as possible to the exact state CAS.  Ordinary append refuses
a cross-owner completion, and the creator-thread owner rule keeps the exact
state CAS serialized on the live owner.  Public refusals carry fixed
input-free classifications - missing (no retained durable locator),
unavailable (the store cannot produce the container) and unverified (the
container exists but does not bind to the job) - and the journal exit
preserves the earliest interruption even when cleanup also fails
(ARCHITECTURE 8.3, 8.4, 21.1).

A fixed existing-COMPLETE verification route reopens the same durable
journal read-only through the same ownership protocol: it refuses an
absent journal directory or job record without initializing it, refuses
every state other than a verified COMPLETE before any repair, append,
annotation transport or output publication, and re-validates the
retained verified output exactly as the fresh owner does.
"""

import functools
import hashlib
import json
import math
import os
import re
import secrets
import stat
import sys
import threading
import time
from dataclasses import dataclass
from types import MappingProxyType

from . import derived_store, embedding_job_ownership as ownership
from . import job_records as records
from .schema import fingerprint

PLAN_FORMAT = "annotation-job-plan-v2"
SECTION_PLAN_FORMAT = "annotation-job-plan-v3"
JOURNAL_FORMAT = "annotation-job-journal-v2"
OUTPUT_FORMAT = "annotation-job-output-v3"
JOURNAL_DIR = "annotation_job_journals"
MAX_TARGETS = 16
MAX_FRAGMENTS = 16
MAX_IDENTITY = 256
MAX_FRAGMENT_END = 2**31 - 1
PLAN_BYTES = 131072
ENVELOPE_BYTES = 524288
METADATA_BYTES = 131072
MAX_TEMPERATURE = 2.0
MAX_TOP_P = 1.0
MAX_OUTPUT_TOKENS = 160
# Mirrors the canonical whole-parent request builder (010-a) exactly.
GENERATION_FINGERPRINT_VERSION = 1
# Mirrors the canonical section request builder (010) exactly: the distinct
# durable section_plus_references mode and the section generation payload
# version (ARCHITECTURE 10.2).
SECTION_PLAN_MODE = "section_plus_references"
SECTION_GENERATION_FINGERPRINT_VERSION = 1

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_OPAQUE = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")

# Explicit versioned absence for the encoder field: annotation does not
# touch the encoder and this digest claims no model.
ENCODER_ABSENT = fingerprint({"kind": "annotation-job-encoder-v1", "mode": "encoder-absent"})


class JobError(ValueError):
    """Job operation refused without exposing input data."""


@dataclass(frozen=True, slots=True)
class AnnotationRepairResult:
    output: records.OutputRef
    revision: str
    old_attempt_id: str
    old_owner_id: str
    repair_owner_id: str
    epoch: str
    observation_ms: int
    materialization: str = "REPAIRED_VALID_OUTPUT"
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    accounting: str = "UNKNOWN"
    physical_drain: str = "UNKNOWN"
    qualification: str = "NOT_QUALIFIED"


def _observation_ms(previous_ms):
    observed = time.time_ns() // 1000000
    if observed < previous_ms:
        raise ValueError
    return observed


def _first_fault(earlier, later):
    """Select the earliest non-Exception; otherwise keep the earliest fault.

    Mirrors the embedding staging precedent so the earliest interruption
    identity is preserved through cleanup.
    """
    if earlier is None:
        return later
    if later is None:
        return earlier
    if not isinstance(earlier, Exception):
        return earlier
    if not isinstance(later, Exception):
        return later
    return earlier


def _private(fn):
    @functools.wraps(fn)
    def wrapped(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            error = JobError("job refused")
            if getattr(exc, "cleanup_owner", None) is not None:
                error.cleanup_owner = exc.cleanup_owner
            if getattr(exc, "classification", None) is not None:
                error.classification = exc.classification
            raise error from None

    return wrapped


def _classified(classification):
    error = JobError("job refused")
    error.classification = classification
    return error


def _json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _thaw(value):
    if isinstance(value, MappingProxyType):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


def _parse(data, limit):
    if type(data) is not bytes or not 1 <= len(data) <= limit:
        raise ValueError

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError
            result[key] = value
        return result

    def reject(_):
        raise ValueError

    def number(text):
        value = float(text)
        if not math.isfinite(value):
            raise ValueError
        # Documented finite canonical form: the shortest round-trip encoding.
        if json.dumps(value, allow_nan=False) != text:
            raise ValueError
        return value

    obj = json.loads(
        data.decode("utf-8"),
        object_pairs_hook=unique,
        parse_float=number,
        parse_constant=reject,
        parse_int=lambda s: int(s) if len(s) <= 20 else reject(s),
    )
    stack = [(obj, 1)]
    nodes = 0
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > 20000 or depth > 32:
            raise ValueError
        if type(item) is dict:
            stack.extend((v, depth + 1) for v in item.values())
        elif type(item) is list:
            stack.extend((v, depth + 1) for v in item)
        elif item is not None and type(item) not in (str, int, bool, float):
            raise ValueError
    return obj


def _digest(value):
    return type(value) is str and bool(_DIGEST.fullmatch(value))


def _hex(value):
    return type(value) is str and bool(_HEX.fullmatch(value))


def _identity(value):
    return type(value) is str and 1 <= len(value) <= MAX_IDENTITY


def _sampling(plan):
    """The documented finite canonical form of the sampling dependencies."""
    temperature = plan["temperature"]
    if (
        type(temperature) not in (int, float)
        or not math.isfinite(float(temperature))
        or not 0.0 <= float(temperature) <= MAX_TEMPERATURE
    ):
        raise ValueError
    top_p = plan["top_p"]
    if top_p is not None and (
        type(top_p) not in (int, float)
        or not math.isfinite(float(top_p))
        or not 0.0 < float(top_p) <= MAX_TOP_P
    ):
        raise ValueError
    if (
        type(plan["max_output_tokens"]) is not int
        or not 1 <= plan["max_output_tokens"] <= MAX_OUTPUT_TOKENS
    ):
        raise ValueError


def _plan(data):
    obj = _parse(data, PLAN_BYTES)
    if (
        type(obj) is not dict
        or set(obj)
        != {
            "format",
            "purpose",
            "parent_view_fingerprint",
            "targets",
            "model",
            "adapter",
            "model_revision",
            "template_id",
            "instruction_sha256",
            "temperature",
            "top_p",
            "max_output_tokens",
            "policy",
            "runtime",
        }
        or obj["format"] != PLAN_FORMAT
        or obj["purpose"] not in ("prepare", "evaluate")
    ):
        raise ValueError
    for key in ("parent_view_fingerprint", "instruction_sha256", "policy"):
        if not _digest(obj[key]):
            raise ValueError
    if obj["runtime"] is not None and not _digest(obj["runtime"]):
        raise ValueError
    for key in ("model", "template_id"):
        if not _identity(obj[key]):
            raise ValueError
    for key in ("adapter", "model_revision"):
        if obj[key] is not None and not _identity(obj[key]):
            raise ValueError
    _sampling(obj)
    targets = obj["targets"]
    if type(targets) is not list or not 1 <= len(targets) <= MAX_TARGETS:
        raise ValueError
    seen_chunks = set()
    for target in targets:
        if (
            type(target) is not dict
            or set(target) != {"chunk_id", "target_text_sha256", "fragments"}
            or not _digest(target["chunk_id"])
            or not _hex(target["target_text_sha256"])
            or target["chunk_id"] in seen_chunks
        ):
            raise ValueError
        seen_chunks.add(target["chunk_id"])
        fragments = target["fragments"]
        if type(fragments) is not list or not 1 <= len(fragments) <= MAX_FRAGMENTS:
            raise ValueError
        for fragment in fragments:
            if (
                type(fragment) is not dict
                or set(fragment) != {"block_id", "start", "end", "text_sha256"}
                or not _identity(fragment["block_id"])
                or not _hex(fragment["text_sha256"])
                or type(fragment["start"]) is not int
                or type(fragment["end"]) is not int
                or not 0 <= fragment["start"] < fragment["end"] <= MAX_FRAGMENT_END
            ):
                raise ValueError
    return obj


def _section_plan(data):
    """The exact distinct v3 section wire shape (explicit mode admitted)."""
    obj = _parse(data, PLAN_BYTES)
    if (
        type(obj) is not dict
        or set(obj)
        != {
            "format",
            "purpose",
            "mode",
            "section_view_fingerprint",
            "revision_id",
            "extraction_id",
            "targets",
            "model",
            "adapter",
            "model_revision",
            "template_id",
            "instruction_sha256",
            "temperature",
            "top_p",
            "max_output_tokens",
            "policy",
            "runtime",
        }
        or obj["format"] != SECTION_PLAN_FORMAT
        or obj["mode"] != SECTION_PLAN_MODE
        or obj["purpose"] not in ("prepare", "evaluate")
    ):
        raise ValueError
    for key in ("section_view_fingerprint", "instruction_sha256", "policy"):
        if not _digest(obj[key]):
            raise ValueError
    if obj["runtime"] is not None and not _digest(obj["runtime"]):
        raise ValueError
    for key in ("model", "template_id"):
        if not _identity(obj[key]):
            raise ValueError
    # The genuine tagged revision/extraction shapes: the registry assigns
    # both as versioned canonical digests.
    for key in ("revision_id", "extraction_id"):
        if not _digest(obj[key]):
            raise ValueError
    for key in ("adapter", "model_revision"):
        if obj[key] is not None and not _identity(obj[key]):
            raise ValueError
    _sampling(obj)
    targets = obj["targets"]
    if type(targets) is not list or len(targets) != 1:
        raise ValueError
    seen_chunks = set()
    for target in targets:
        if (
            type(target) is not dict
            or set(target) != {"chunk_id", "target_text_sha256", "fragments"}
            or not _digest(target["chunk_id"])
            or not _hex(target["target_text_sha256"])
            or target["chunk_id"] in seen_chunks
        ):
            raise ValueError
        seen_chunks.add(target["chunk_id"])
        fragments = target["fragments"]
        if type(fragments) is not list or not 1 <= len(fragments) <= MAX_FRAGMENTS:
            raise ValueError
        for fragment in fragments:
            if (
                type(fragment) is not dict
                or set(fragment) != {"block_id", "start", "end", "text_sha256"}
                or not _identity(fragment["block_id"])
                or not _hex(fragment["text_sha256"])
                or type(fragment["start"]) is not int
                or type(fragment["end"]) is not int
                or not 0 <= fragment["start"] < fragment["end"] <= MAX_FRAGMENT_END
            ):
                raise ValueError
    return obj


def _target_generation_fingerprint(plan, target):
    """The exact per-target generation fingerprint of the canonical 010-a builder.

    The stored v2 plan field carries the admitted tagged digest; the V1
    generation payload binds it in the exact bare form the canonical
    whole-parent request builder uses, so the derived digest is the
    builder's actual value.
    """
    return fingerprint(
        {
            "version": GENERATION_FINGERPRINT_VERSION,
            "kind": "contextualization-generation",
            "parent": plan["parent_view_fingerprint"],
            "target_chunk_id": target["chunk_id"],
            "target_text_sha256": target["target_text_sha256"],
            "model": plan["model"],
            "adapter": plan["adapter"],
            "model_revision": plan["model_revision"],
            "template_id": plan["template_id"],
            "instruction_sha256": plan["instruction_sha256"].removeprefix("sha256:"),
            "temperature": float(plan["temperature"]),
            "top_p": float(plan["top_p"]) if plan["top_p"] is not None else None,
            "max_output_tokens": plan["max_output_tokens"],
        }
    )


def _section_target_generation_fingerprint(plan, target):
    """The exact per-target section generation fingerprint of the canonical 010 builder.

    The stored v3 plan field carries the admitted tagged digest; the V1
    section generation payload binds it in the exact bare form the
    canonical section request builder uses, over the distinct section
    view identity, so the derived digest is the builder's actual value.
    """
    return fingerprint(
        {
            "version": SECTION_GENERATION_FINGERPRINT_VERSION,
            "kind": "contextualization-generation-section",
            "section": plan["section_view_fingerprint"],
            "target_chunk_id": target["chunk_id"],
            "target_text_sha256": target["target_text_sha256"],
            "model": plan["model"],
            "adapter": plan["adapter"],
            "model_revision": plan["model_revision"],
            "template_id": plan["template_id"],
            "instruction_sha256": plan["instruction_sha256"].removeprefix("sha256:"),
            "temperature": float(plan["temperature"]),
            "top_p": float(plan["top_p"]) if plan["top_p"] is not None else None,
            "max_output_tokens": plan["max_output_tokens"],
        }
    )


def plan_generation_fingerprints(plan):
    """Ordered exact per-target generation fingerprints of the canonical builder."""
    try:
        checked = _plan(_json(plan))
        if checked != plan:
            raise ValueError
        return tuple(
            _target_generation_fingerprint(checked, target) for target in checked["targets"]
        )
    except Exception:
        raise JobError("job refused") from None


def section_plan_generation_fingerprints(plan):
    """Ordered exact per-target section generation fingerprints of the canonical builder."""
    try:
        checked = _section_plan(_json(plan))
        if checked != plan:
            raise ValueError
        return tuple(
            _section_target_generation_fingerprint(checked, target)
            for target in checked["targets"]
        )
    except Exception:
        raise JobError("job refused") from None


def make_spec(plan_bytes):
    """Validate a data-only plan and derive the immutable annotation job identity."""
    try:
        plan = _plan(plan_bytes)
        inputs = [
            {
                "kind": "artifact",
                "ref": plan["parent_view_fingerprint"],
                "fingerprint": plan["parent_view_fingerprint"],
            }
        ]
        for target in plan["targets"]:
            target_fp = fingerprint({"kind": "annotation-job-target-v2", "target": target})
            inputs.append({"kind": "artifact", "ref": target_fp, "fingerprint": target_fp})
            generation_fp = _target_generation_fingerprint(plan, target)
            inputs.append({"kind": "artifact", "ref": generation_fp, "fingerprint": generation_fp})
        spec = {
            "version": 1,
            "kind": "annotation",
            "purpose": plan["purpose"],
            "inputs": inputs,
            "configuration": {
                "policy": plan["policy"],
                "model": fingerprint(
                    {
                        "kind": "annotation-job-model-v1",
                        "name": plan["model"],
                        "adapter": plan["adapter"],
                        "model_revision": plan["model_revision"],
                    }
                ),
                "prompt": fingerprint(
                    {
                        "kind": "annotation-job-prompt-v2",
                        "template_id": plan["template_id"],
                        "instruction_sha256": plan["instruction_sha256"],
                        "temperature": float(plan["temperature"]),
                        "top_p": float(plan["top_p"]) if plan["top_p"] is not None else None,
                        "max_output_tokens": plan["max_output_tokens"],
                    }
                ),
                "encoder": ENCODER_ABSENT,
                "runtime": plan["runtime"],
            },
        }
        return records.admit(records.JobSpec, spec)
    except Exception:
        raise JobError("job refused") from None


def make_section_spec(plan_bytes):
    """Validate a data-only section plan and derive the immutable annotation job identity.

    The distinct durable wire version binds the exact section view
    identity in place of the parent view identity, and it also binds the
    declared revision/extraction identities and the explicit v3 mode into
    the job identity; the per-target generation input is the canonical
    section generation fingerprint, so a materially different section,
    prompt or policy derives a distinct job identity.
    """
    try:
        plan = _section_plan(plan_bytes)
        mode_fp = fingerprint(
            {"kind": "annotation-job-section-mode-v1", "mode": plan["mode"]}
        )
        inputs = [
            {
                "kind": "artifact",
                "ref": plan["section_view_fingerprint"],
                "fingerprint": plan["section_view_fingerprint"],
            },
            {
                "kind": "artifact",
                "ref": plan["revision_id"],
                "fingerprint": plan["revision_id"],
            },
            {
                "kind": "artifact",
                "ref": plan["extraction_id"],
                "fingerprint": plan["extraction_id"],
            },
            {
                "kind": "artifact",
                "ref": mode_fp,
                "fingerprint": mode_fp,
            }
        ]
        for target in plan["targets"]:
            target_fp = fingerprint({"kind": "annotation-job-target-v2", "target": target})
            inputs.append({"kind": "artifact", "ref": target_fp, "fingerprint": target_fp})
            generation_fp = _section_target_generation_fingerprint(plan, target)
            inputs.append({"kind": "artifact", "ref": generation_fp, "fingerprint": generation_fp})
        spec = {
            "version": 1,
            "kind": "annotation",
            "purpose": plan["purpose"],
            "inputs": inputs,
            "configuration": {
                "policy": plan["policy"],
                "model": fingerprint(
                    {
                        "kind": "annotation-job-model-v1",
                        "name": plan["model"],
                        "adapter": plan["adapter"],
                        "model_revision": plan["model_revision"],
                    }
                ),
                "prompt": fingerprint(
                    {
                        "kind": "annotation-job-prompt-v2",
                        "template_id": plan["template_id"],
                        "instruction_sha256": plan["instruction_sha256"],
                        "temperature": float(plan["temperature"]),
                        "top_p": float(plan["top_p"]) if plan["top_p"] is not None else None,
                        "max_output_tokens": plan["max_output_tokens"],
                    }
                ),
                "encoder": ENCODER_ABSENT,
                "runtime": plan["runtime"],
            },
        }
        return records.admit(records.JobSpec, spec)
    except Exception:
        raise JobError("job refused") from None


def _any_plan(data):
    """The durable plan in its exact wire format: v2 whole-parent or v3 section."""
    try:
        return _plan(data)
    except ValueError:
        return _section_plan(data)


def _output_metadata(data):
    obj = _parse(data, METADATA_BYTES)
    if (
        type(obj) is not dict
        or set(obj) != {"format", "job_id", "results"}
        or obj["format"] != OUTPUT_FORMAT
        or not _digest(obj["job_id"])
        or type(obj["results"]) is not list
        or not 1 <= len(obj["results"]) <= MAX_TARGETS
    ):
        raise ValueError
    for result in obj["results"]:
        if (
            type(result) is not dict
            or set(result) != {"chunk_id", "generation_fingerprint", "accepted", "payload_sha256"}
            or not _digest(result["chunk_id"])
            or not _digest(result["generation_fingerprint"])
            or type(result["accepted"]) is not bool
        ):
            raise ValueError
        payload = result["payload_sha256"]
        if result["accepted"] != (payload is not None) or (
            payload is not None and not _digest(payload)
        ):
            raise ValueError
    if _json(obj) != data:
        raise ValueError
    return obj


def _checked_file(st, mode, kind):
    if st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) != mode or not kind(st.st_mode):
        raise ValueError


class AnnotationJournal:
    def __init__(self, root):
        self.root = root

    def own(self, plan_bytes):
        try:
            plan = _any_plan(plan_bytes)
            if plan["format"] == PLAN_FORMAT:
                spec = make_spec(_json(plan))
            else:
                spec = make_section_spec(_json(plan))
            return _AnnotationOwned(self.root, plan, spec)
        except Exception:
            raise JobError("job refused") from None

    def verify_complete(self, plan_bytes):
        """The fixed existing-COMPLETE verification route (read-only).

        The journal directory and the job record must already exist;
        they are never initialized.  The state must already be
        COMPLETE; every other terminal or in-flight state refuses
        before any repair, append, annotation transport or output
        publication.  Lease acquisition and cleanup follow the
        existing ownership protocol.
        """
        try:
            plan = _any_plan(plan_bytes)
            if plan["format"] == PLAN_FORMAT:
                spec = make_spec(_json(plan))
            else:
                spec = make_section_spec(_json(plan))
            return _AnnotationVerified(self.root, plan, spec)
        except Exception:
            raise JobError("job refused") from None


class _AnnotationOwned:
    def __init__(self, root, plan, spec):
        self.root, self.plan, self.spec = root, plan, spec
        self.lease = None
        self.rootfd = self.dirfd = None
        self.pid = os.getpid()
        self.creator_thread = None
        self.active = False
        self.complete_only = False
        self.name = spec.job_id[7:]
        self.cleanup_attempts = []
        self.pending_owners = []
        self.pending = False
        self.first_interruption = None
        self._cleanup_started = False
        if plan["format"] == PLAN_FORMAT:
            self._generation_fps = plan_generation_fingerprints(plan)
        else:
            self._generation_fps = section_plan_generation_fingerprints(plan)

    def _set_pending(self, error):
        if not self.pending:
            self.first_interruption = error
        self.pending = True

    @_private
    def __enter__(self):
        try:
            self.lease = ownership.claim(self.root, self.spec.job_id)
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
            self.rootfd = os.open(self.root, flags)
            root_st = os.fstat(self.rootfd)
            _checked_file(root_st, 0o700, stat.S_ISDIR)
            lease_root = os.fstat(self.lease._rootfd)
            if (root_st.st_dev, root_st.st_ino) != (lease_root.st_dev, lease_root.st_ino):
                raise ValueError
            if not self.complete_only:
                try:
                    os.mkdir(JOURNAL_DIR, 0o700, dir_fd=self.rootfd)
                except FileExistsError:
                    pass
            self.dirfd = os.open(JOURNAL_DIR, flags, dir_fd=self.rootfd)
            st = os.fstat(self.dirfd)
            _checked_file(st, 0o700, stat.S_ISDIR)
            self.dir_identity = (st.st_dev, st.st_ino)
            self.active = True
            self.creator_thread = threading.get_ident()
            self._assert()
            os.fsync(self.rootfd)
            try:
                envelope, _revision = self._read()
            except FileNotFoundError:
                # Existing only: the job record is never initialized.
                if self.complete_only:
                    raise
                initial = {
                    "version": 1,
                    "format": JOURNAL_FORMAT,
                    "plan": self.plan,
                    "spec": self.spec.model_dump(mode="json"),
                    "outputs": [],
                    "events": [
                        {
                            "state": {
                                "version": 1,
                                "job_id": self.spec.job_id,
                                "status": "PENDING",
                                "attempt_id": None,
                                "owner_id": None,
                                "updated_ms": time.time_ns() // 1000000,
                                "output": None,
                            },
                            "attempt": None,
                        }
                    ],
                }
                self._commit(initial, None)
            else:
                # COMPLETE only: every other terminal or in-flight
                # state refuses before any repair, append, annotation
                # transport or output publication.
                if self.complete_only and envelope["events"][-1]["state"]["status"] != "COMPLETE":
                    raise ValueError
            return self
        except BaseException as exc:
            nested = getattr(exc, "cleanup_owner", None)
            if nested is not None:
                if nested is not self:
                    self.pending_owners.append(nested)
                self._set_pending(exc)
            try:
                self._close()
            except BaseException as cleanup:
                exc.add_note("journal cleanup failed")
                if _first_fault(exc, cleanup) is not exc:
                    self._attach(cleanup)
                    raise cleanup from None
            self._attach(exc)
            raise

    def _attach(self, error):
        if self.pending:
            error.cleanup_owner = self

    def __exit__(self, typ, exc, tb):
        try:
            self._close()
        except BaseException as failure:
            if exc is not None:
                exc.add_note("journal cleanup failed")
                self._attach(exc)
                if _first_fault(exc, failure) is not exc:
                    self._attach(failure)
                    raise failure from None
            elif isinstance(failure, Exception):
                error = JobError("job refused")
                self._attach(error)
                raise error from None
            else:
                self._attach(failure)
                raise

    def _close(self):
        self.active = False
        if self._cleanup_started:
            if self.pending:
                error = JobError("journal cleanup pending or unknown")
                self._attach(error)
                raise error
            return
        self._cleanup_started = True
        failures = []
        if self.lease is not None:
            try:
                self.lease.close()
            except BaseException as exc:
                failures.append(exc)
                self.cleanup_attempts.append(("lease", "unknown"))
                nested = getattr(exc, "cleanup_owner", None)
                if nested is not None:
                    self.pending_owners.append(nested)
            else:
                self.cleanup_attempts.append(("lease", "done"))
                self.lease = None
        for name in ("dirfd", "rootfd"):
            fd = getattr(self, name)
            if fd is None:
                continue
            # A failed close has an unknown outcome. Never retry the number: it
            # may already identify a different open description of the same inode.
            try:
                os.close(fd)
            except BaseException as exc:
                failures.append(exc)
                self.cleanup_attempts.append((name, fd, "unknown"))
            else:
                self.cleanup_attempts.append((name, fd, "done"))
            finally:
                setattr(self, name, None)
        if failures:
            self._set_pending(failures[0])
            failure = next((e for e in failures if not isinstance(e, Exception)), failures[0])
            self._attach(failure)
            raise _first_fault(self.first_interruption, failure)
        if self.pending:
            error = JobError("journal cleanup pending or unknown")
            self._attach(error)
            raise error

    def _close_file(self, fd, label):
        try:
            os.close(fd)
        except BaseException as exc:
            self.cleanup_attempts.append((label, fd, "unknown"))
            self._set_pending(exc)
            self._attach(exc)
            raise
        else:
            self.cleanup_attempts.append((label, fd, "done"))

    def _finish_cleanup(self, original, failures):
        if not failures:
            return
        failure = next((e for e in failures if not isinstance(e, Exception)), failures[0])
        if original is not None:
            original.add_note("journal cleanup failed")
            self._attach(original)
            if not isinstance(original, Exception) or isinstance(failure, Exception):
                return
        self._attach(failure)
        raise failure from None

    def _assert(self):
        if (
            not self.active
            or self.pending
            or os.getpid() != self.pid
            or threading.get_ident() != self.creator_thread
        ):
            raise JobError("job refused")
        self.lease.assert_owned()
        _checked_file(os.fstat(self.rootfd), 0o700, stat.S_ISDIR)
        _checked_file(os.fstat(self.dirfd), 0o700, stat.S_ISDIR)
        st = os.stat(JOURNAL_DIR, dir_fd=self.rootfd, follow_symlinks=False)
        _checked_file(st, 0o700, stat.S_ISDIR)
        if (st.st_dev, st.st_ino) != self.dir_identity:
            raise JobError("job refused")

    @property
    @_private
    def owner_id(self):
        self._assert()
        return self.lease.owner_id

    def _validate(self, raw):
        obj = _parse(raw, ENVELOPE_BYTES)
        if (
            type(obj) is not dict
            or set(obj) != {"version", "format", "plan", "spec", "outputs", "events"}
            or type(obj["version"]) is not int
            or obj["version"] != 1
            or obj["format"] != JOURNAL_FORMAT
            or _json(obj) != raw
            or _any_plan(_json(obj["plan"])) != self.plan
            or records.admit(records.JobSpec, obj["spec"]) != self.spec
            or obj["spec"] != self.spec.model_dump(mode="json")
        ):
            raise ValueError
        outputs = obj["outputs"]
        if type(outputs) is not list or len(outputs) > MAX_TARGETS:
            raise ValueError
        seen_attempts = set()
        for entry in outputs:
            if type(entry) is not dict or set(entry) != {"attempt_id", "output"}:
                raise ValueError
            if (
                type(entry["attempt_id"]) is not str
                or not _OPAQUE.fullmatch(entry["attempt_id"])
                or entry["attempt_id"] in seen_attempts
            ):
                raise ValueError
            seen_attempts.add(entry["attempt_id"])
            if records.admit(records.OutputRef, entry["output"]).availability != "verified":
                raise ValueError
        events = obj["events"]
        if type(events) is not list or not 1 <= len(events) <= 64:
            raise ValueError
        previous = None
        attempts = set()
        for event in events:
            if type(event) is not dict or set(event) != {"state", "attempt"}:
                raise ValueError
            state = records.admit(records.JobState, event["state"])
            records.serialize(state)
            attempt = (
                None
                if event["attempt"] is None
                else records.admit(records.Attempt, event["attempt"])
            )
            if attempt is not None:
                records.serialize(attempt)
            if state.job_id != self.spec.job_id:
                raise ValueError
            if state.status == "COMPLETE" and (
                state.output is None or state.output.availability != "verified"
            ):
                raise ValueError
            if previous is None:
                if state.status != "PENDING" or state.attempt_id is not None or attempt is not None:
                    raise ValueError
            else:
                records.transition(previous, state, attempt)
                if state.status == "CLAIMED":
                    if state.attempt_id in attempts:
                        raise ValueError
                    attempts.add(state.attempt_id)
            if len(attempts) > 16:
                raise ValueError
            previous = state
        return obj

    def _locator(self, envelope, state):
        """The bounded durable locator bound to the state's attempt, if any."""
        for entry in envelope["outputs"]:
            if entry["attempt_id"] == state.attempt_id:
                return records.admit(records.OutputRef, entry["output"])
        return None

    @_private
    def read(self):
        return self._read()

    def _read(self):
        """Return (validated envelope, SHA-256 revision); historical labels are not fresh proof."""
        self._assert()
        fd = os.open(
            self.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK, dir_fd=self.dirfd
        )
        try:
            st = os.fstat(fd)
            _checked_file(st, 0o600, stat.S_ISREG)
            if st.st_nlink != 1 or st.st_size > ENVELOPE_BYTES:
                raise ValueError
            raw = bytearray()
            while len(raw) <= ENVELOPE_BYTES:
                chunk = os.read(fd, min(65536, ENVELOPE_BYTES + 1 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
            raw = bytes(raw)
            self._assert()
            entry = os.stat(self.name, dir_fd=self.dirfd, follow_symlinks=False)
            if (entry.st_dev, entry.st_ino) != (st.st_dev, st.st_ino):
                raise ValueError
            obj = self._validate(raw)
            return obj, hashlib.sha256(raw).hexdigest()
        finally:
            original = sys.exception()
            failures = []
            try:
                self._close_file(fd, "read")
            except BaseException as exc:
                failures.append(exc)
            self._finish_cleanup(original, failures)

    def _commit(self, envelope, expected):
        raw = _json(envelope)
        self._validate(raw)
        name = ".stage-" + secrets.token_hex(24)
        fd = None
        stage_identity = None
        try:
            self._assert()
            fd = os.open(
                name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                0o600,
                dir_fd=self.dirfd,
            )
            stage_st = os.fstat(fd)
            stage_identity = (stage_st.st_dev, stage_st.st_ino)
            view = memoryview(raw)
            while view:
                n = os.write(fd, view)
                if n <= 0:
                    raise OSError("short write")
                view = view[n:]
            os.fsync(fd)
            closing, fd = fd, None
            self._close_file(closing, "stage")
            self._assert()
            stage_st = os.stat(name, dir_fd=self.dirfd, follow_symlinks=False)
            if (stage_st.st_dev, stage_st.st_ino) != stage_identity:
                raise ValueError
            try:
                _, revision = self._read()
            except FileNotFoundError:
                revision = None
            if revision != expected:
                raise JobError("stale journal revision")
            os.replace(name, self.name, src_dir_fd=self.dirfd, dst_dir_fd=self.dirfd)
            os.fsync(self.dirfd)
            return self.read()
        finally:
            original = sys.exception()
            failures = []
            if fd is not None:
                try:
                    self._close_file(fd, "stage")
                except BaseException as exc:
                    failures.append(exc)
            try:
                st = os.stat(name, dir_fd=self.dirfd, follow_symlinks=False)
                if stage_identity is not None and (st.st_dev, st.st_ino) == stage_identity:
                    os.unlink(name, dir_fd=self.dirfd)
            except FileNotFoundError:
                pass
            except BaseException as exc:
                self.cleanup_attempts.append(("stage-unlink", "unknown"))
                self._set_pending(exc)
                failures.append(exc)
            self._finish_cleanup(original, failures)

    def _bind(self, metadata, snapshot):
        """Bind verified output metadata to this job and its ordered targets."""
        if metadata["job_id"] != self.spec.job_id:
            raise ValueError
        if [result["chunk_id"] for result in metadata["results"]] != [
            target["chunk_id"] for target in self.plan["targets"]
        ]:
            raise ValueError
        for result, generation_fp in zip(metadata["results"], self._generation_fps, strict=True):
            if result["generation_fingerprint"] != generation_fp:
                raise ValueError
        accepted = [result for result in metadata["results"] if result["accepted"]]
        if [member.name for member in snapshot.members] != [
            "t%d" % index for index in range(len(accepted))
        ]:
            raise ValueError
        for member, result in zip(snapshot.members, accepted, strict=True):
            if hashlib.sha256(member.data).hexdigest() != result["payload_sha256"][7:]:
                raise ValueError

    def _output(self, store, metadata_bytes, container_id):
        """Verify a freshly supplied artifact against the job; return the verified ref.

        A store that cannot produce the container is ``unavailable``; a
        container that exists but does not bind to the job is ``unverified``.
        """
        if type(store) is not derived_store.Store:
            raise ValueError
        metadata = _output_metadata(metadata_bytes)
        try:
            snapshot = store.load(container_id)
        except derived_store.StoreError:
            raise _classified("unavailable") from None
        try:
            if _json(_thaw(snapshot.metadata)) != metadata_bytes:
                raise ValueError
            self._bind(metadata, snapshot)
        except ValueError:
            raise _classified("unverified") from None
        return records.admit(
            records.OutputRef,
            {
                "ref": "sha256:" + container_id,
                "fingerprint": "sha256:" + hashlib.sha256(metadata_bytes).hexdigest(),
                "availability": "verified",
            },
        )

    def _output_durable(self, store, expected):
        """Verify a store artifact against a durable locator; return the verified ref.

        A missing artifact (the store cannot produce the container) and an
        unverified artifact (the container exists but does not match the
        locator fingerprint or the job) are distinct refusals.
        """
        if type(store) is not derived_store.Store:
            raise ValueError
        try:
            snapshot = store.load(expected.ref[7:])
        except derived_store.StoreError:
            raise _classified("unavailable") from None
        try:
            metadata_bytes = _json(_thaw(snapshot.metadata))
            if "sha256:" + hashlib.sha256(metadata_bytes).hexdigest() != expected.fingerprint:
                raise ValueError
            metadata = _output_metadata(metadata_bytes)
            self._bind(metadata, snapshot)
        except ValueError:
            raise _classified("unverified") from None
        return records.admit(
            records.OutputRef,
            {
                "ref": expected.ref,
                "fingerprint": expected.fingerprint,
                "availability": "verified",
            },
        )

    @_private
    def verified_output(self, store):
        """Verify the retained next-owner locator from durable journal data."""
        envelope, _ = self.read()
        state = records.admit(records.JobState, envelope["events"][-1]["state"])
        if state.status != "COMPLETE":
            raise JobError("job refused")
        if state.output is None:
            raise _classified("missing")
        if state.output.availability != "verified":
            raise JobError("job refused")
        output = self._output_durable(store, state.output)
        if output != state.output:
            raise JobError("job refused")
        return output

    @_private
    def repair_running_output(
        self,
        expected_revision,
        expected_state_bytes,
        *,
        store,
        validate_current,
        deadline_ms=5000,
    ):
        """Repair a predecessor's stale RUNNING from the journal's durable locator.

        The expected artifact is the verified OutputRef bound to the running
        attempt in the journal itself; the supplied store is re-verified
        against it and the job.  The first verification is followed by the
        final immutable-output recheck and then the commit epoch, as close as
        possible to the exact state CAS; a changed epoch refuses the repair
        without a commit.
        """
        start = time.monotonic_ns()
        if (
            type(expected_revision) is not str
            or not _HEX.fullmatch(expected_revision)
            or type(expected_state_bytes) is not bytes
            or not 1 <= len(expected_state_bytes) <= records.MAX_BYTES
            or type(deadline_ms) is not int
            or not 1 <= deadline_ms <= 120000
            or not callable(validate_current)
        ):
            raise ValueError
        expected = records.admit(records.JobState, expected_state_bytes)
        if records.serialize(expected) != expected_state_bytes:
            raise ValueError
        plan_bytes = _json(self.plan)

        def deadline():
            if time.monotonic_ns() - start >= deadline_ms * 1000000:
                raise ValueError

        def current():
            deadline()
            envelope, revision = self._read()
            state = records.admit(records.JobState, envelope["events"][-1]["state"])
            locator = self._locator(envelope, state)
            if (
                revision != expected_revision
                or records.serialize(state) != expected_state_bytes
                or state.status != "RUNNING"
                or state.job_id != self.spec.job_id
                or not state.attempt_id
                or not state.owner_id
                or state.owner_id == self.owner_id
            ):
                raise ValueError
            if locator is None:
                raise _classified("missing")
            return envelope, state, locator

        def epoch(stage):
            deadline()
            value = validate_current(plan_bytes, stage)
            deadline()
            if type(value) is not str or not _HEX.fullmatch(value):
                raise ValueError
            return value

        envelope, state, locator = current()
        repair_owner = self.owner_id
        first_epoch = epoch("before_repair_validation")
        output = self._output_durable(store, locator)
        if self._output_durable(store, locator) != output:
            raise ValueError
        second_epoch = epoch("before_repair_commit")
        if first_epoch != second_epoch:
            raise ValueError
        # Second current-state observation after the final immutable-output
        # recheck and the commit epoch, as close as possible to the exact
        # state CAS.
        envelope, state, locator = current()
        claimed = [
            event["state"]
            for event in envelope["events"]
            if event["state"]["status"] == "CLAIMED"
            and event["state"]["attempt_id"] == state.attempt_id
        ]
        if len(claimed) != 1:
            raise ValueError
        observed = _observation_ms(state.updated_ms)
        terminal = records.admit(
            records.JobState,
            {
                "version": 1,
                "job_id": state.job_id,
                "status": "COMPLETE",
                "attempt_id": state.attempt_id,
                "owner_id": None,
                "updated_ms": observed,
                "output": output.model_dump(mode="json"),
            },
        )
        attempt = records.admit(
            records.Attempt,
            {
                "version": 1,
                "job_id": state.job_id,
                "attempt_id": state.attempt_id,
                "request_id": None,
                "outcome": "COMPLETE",
                "started_ms": claimed[0]["updated_ms"],
                "ended_ms": observed,
                "input_tokens": None,
                "output_tokens": None,
                "diagnostic_code": "RECOVERED_VALID_OUTPUT",
                "output": output.model_dump(mode="json"),
            },
        )
        records.transition(state, terminal, attempt)
        envelope["events"].append(
            {
                "state": json.loads(records.serialize(terminal)),
                "attempt": json.loads(records.serialize(attempt)),
            }
        )
        deadline()
        self._assert()
        committed, revision = self._commit(envelope, expected_revision)
        deadline()
        if records.admit(records.JobState, committed["events"][-1]["state"]) != terminal:
            raise ValueError
        verified = self.verified_output(store)
        deadline()
        if verified != output:
            raise ValueError
        return AnnotationRepairResult(
            output, revision, state.attempt_id, state.owner_id, repair_owner, first_epoch, observed
        )

    @_private
    def attach_running_locator(
        self,
        expected_revision,
        expected_state_bytes,
        *,
        store,
        metadata_bytes,
        container_id,
    ):
        """Bind the verified durable locator to the current RUNNING attempt.

        The current owner only: the exact revision and prior-state CAS
        serialize on the live owner.  The artifact is verified first and the
        immutable locator entry for the attempt is appended to the outputs
        section; the events are preserved unchanged.  A fresh owner repairs
        the predecessor's RUNNING against this retained locator.
        """
        if (
            type(expected_revision) is not str
            or not _HEX.fullmatch(expected_revision)
            or type(expected_state_bytes) is not bytes
            or not 1 <= len(expected_state_bytes) <= records.MAX_BYTES
            or type(store) is not derived_store.Store
            or type(metadata_bytes) is not bytes
            or not 1 <= len(metadata_bytes) <= METADATA_BYTES
            or type(container_id) is not str
            or not _HEX.fullmatch(container_id)
        ):
            raise ValueError
        expected = records.admit(records.JobState, expected_state_bytes)
        if records.serialize(expected) != expected_state_bytes:
            raise ValueError
        envelope, revision = self.read()
        if revision != expected_revision:
            raise JobError("stale journal revision")
        state = records.admit(records.JobState, envelope["events"][-1]["state"])
        if (
            records.serialize(state) != expected_state_bytes
            or state.status != "RUNNING"
            or state.job_id != self.spec.job_id
            or state.owner_id != self.owner_id
            or not state.attempt_id
            or any(entry["attempt_id"] == state.attempt_id for entry in envelope["outputs"])
        ):
            raise JobError("job refused")
        output = self._output(store, metadata_bytes, container_id)
        envelope["outputs"].append(
            {
                "attempt_id": state.attempt_id,
                "output": json.loads(records.serialize(output)),
            }
        )
        return self._commit(envelope, expected_revision)

    @_private
    def append(
        self,
        state_bytes,
        attempt_bytes,
        expected_revision,
        *,
        store=None,
        metadata_bytes=None,
        container_id=None,
    ):
        """CAS an admitted transition; completion and publication verify the store.

        A RUNNING publication records the bounded durable locator for the
        attempt.  A completion on an attempt that already carries that
        locator is bound to the retained ref, which the supplied store is
        re-verified against.  A cross-owner completion is refused: the
        explicit repair path alone owns a predecessor's RUNNING to COMPLETE.
        """
        if (
            type(state_bytes) is not bytes
            or (attempt_bytes is not None and type(attempt_bytes) is not bytes)
            or type(expected_revision) is not str
            or not _HEX.fullmatch(expected_revision)
            or (
                container_id is not None
                and (type(container_id) is not str or not _HEX.fullmatch(container_id))
            )
        ):
            raise ValueError
        envelope, revision = self.read()
        if revision != expected_revision:
            raise JobError("stale journal revision")
        state = records.admit(records.JobState, state_bytes)
        attempt = None if attempt_bytes is None else records.admit(records.Attempt, attempt_bytes)
        previous = records.admit(records.JobState, envelope["events"][-1]["state"])
        records.transition(previous, state, attempt)
        if state.status in ("CLAIMED", "RUNNING") and state.owner_id != self.owner_id:
            raise JobError("job refused")
        if state.status == "COMPLETE":
            if (
                state.output is None
                or previous.owner_id is not None
                and previous.owner_id != self.owner_id
            ):
                raise JobError("job refused")
            retained = self._locator(envelope, state)
            if retained is not None:
                # The retained durable locator binds the completion; the
                # caller's publication is ignored.
                if state.output != retained:
                    raise _classified("unverified")
                if self._output_durable(store, state.output) != state.output:
                    raise _classified("unverified")
            else:
                output = self._output(store, metadata_bytes, state.output.ref[7:])
                if output != state.output:
                    raise _classified("unverified")
        if state.status == "RUNNING":
            published = store is not None
            if published != (metadata_bytes is not None) or published != (container_id is not None):
                raise ValueError
            if published:
                output = self._output(store, metadata_bytes, container_id)
                if any(entry["attempt_id"] == state.attempt_id for entry in envelope["outputs"]):
                    raise JobError("job refused")
                envelope["outputs"].append(
                    {
                        "attempt_id": state.attempt_id,
                        "output": json.loads(records.serialize(output)),
                    }
                )
        envelope["events"].append(
            {
                "state": json.loads(records.serialize(state)),
                "attempt": None if attempt is None else json.loads(records.serialize(attempt)),
            }
        )
        return self._commit(envelope, expected_revision)


class _AnnotationVerified(_AnnotationOwned):
    """The fixed existing-COMPLETE verification handle.

    The existing-only route never initializes the journal directory or
    the job record, and the COMPLETE-only route refuses every state
    other than a verified COMPLETE before any repair, append,
    annotation transport or output publication.  Lease acquisition and
    cleanup follow the existing ownership protocol unchanged; the
    mutation entries are structural refusals, so this handle is
    read-only.
    """

    def __init__(self, root, plan, spec):
        super().__init__(root, plan, spec)
        self.complete_only = True

    def repair_running_output(self, *args, **kwargs):
        raise JobError("job refused")

    def attach_running_locator(self, *args, **kwargs):
        raise JobError("job refused")

    def append(self, *args, **kwargs):
        raise JobError("job refused")
