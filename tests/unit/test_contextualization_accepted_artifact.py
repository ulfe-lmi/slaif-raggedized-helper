"""Boxed unit tests for the bounded accepted contextualization record.

The codec under test (``context_artifacts``) is a nominal data boundary:
``encode_accepted`` accepts exactly the nominal
``context_validation.AcceptedContext`` (nominal ``schema.ModelIdentity``
and nominal ``provenance_records.Scope``) and proves its field types and
bounds; ``decode_accepted`` proves the bounded data shape, reconstructs
those nominal records and refuses any representation that cannot
re-encode to the exact same bytes.  A partial nominal record with missing
fields maps to the documented plain ValueError, as do structural
stand-ins, dicts and malformed nested records (nested key sets are
checked before any indexing).

Joined-archive overlay.  Every exact-object assertion in this module
runs against the exact joined archive assembled externally in a private
scratch and supplied as a normal ``PYTHONPATH`` entry (Root's
``check-accepted-artifact.sh``): the 010-c ``a631df39`` tree with the
corrected ``jobs`` object and ``context_job_plan`` of the ``95f6d4e9``
archive (jobs content SHA256
``7ea525c92c424983c885b29054841a620d5642aeedcbcb5018206a0b68c556ea``,
the sole V1 digest representation correction) plus the two owned files.
The imports below are normal package and regular-directory imports that
resolve to that archive; this test embeds no source bytes and uses no
alternate module loader.  The regular unit fixtures in their regular
directories are reused where they fit: the 010-c fixture builders from
``test_context_validation`` (trusted builder, view, texts, result
construction) and the durable-job helpers from
``test_contextualization_jobs``; the positive plan is the actual
``context_job_plan.build_job_plan`` translation of the trusted builder
construction.

Pure old-base dependency (no pass claimed there).  The old-base
``test_context_validation.fixture`` builds its expected request and
fingerprints with the old-base ``context_validation`` identity API, which
the exact 010-c modules do not define, and the old-base jobs V1 formula
binds the tagged instruction digest, so it cannot equal the builder
generation; this module therefore runs only on the joined archive, and
the test asserts the old tagged formula differs (no distinct generations
are claimed equal).

The composed durable round gates the repair epoch at fixture level: the
typed recheck -- the exact builder/validator over the decoded member, the
entire decoded dataclass compared with the freshly produced trusted record
including original_view_fingerprint -- runs against the member loaded from
the reopened store before the repair epoch is approved, so an invalid inner
member is refused with the journal retaining RUNNING.

Boxed evidence: the Root external joined check runs this file with the
regular joined unit and integration files, one thread, private 0700
scratch under wall 120 s / CPU 60 s / AS 1 GiB, no network, no source
overrides from checked-in literals and no broad suite.  The typed record
verification is distinguished from fresh serving authorization,
entailment and a future end-to-end generator/worker composition.
DHA NONE.
"""

import copy
import hashlib
import json
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

import slaif_raggedized_helper
from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import context_generation as cg
from slaif_raggedized_helper import context_job_plan as cjp
from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import job_records as records
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.schema import (
    CompletionOutcome,
    ModelIdentity,
    fingerprint,
)

from test_context_validation import (
    BLOCK1,
    CTX1,
    call as validation_call,
    digest,
    fixture as validation_fixture,
    payload,
    result_for,
)
from test_contextualization_jobs import (
    locator,
    make_store,
    output_metadata,
    publish,
    raw_state,
    result,
    state,
    wire,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
_FIELDS = (
    "generation_fingerprint",
    "original_view_fingerprint",
    "request_id",
    "model",
    "target_chunk_id",
    "context",
    "support_block_ids",
    "enriched_scope",
)


def canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8"
    )


def variant(accepted, **changes):
    data = {name: getattr(accepted, name) for name in _FIELDS}
    data.update(changes)
    return cv.AcceptedContext(**data)


def fixture():
    fx = validation_fixture()
    out = validation_call(fx)
    assert out.status == "accepted" and out.accepted is not None
    fx["accepted"] = out.accepted
    # The exact built request is the trusted construction (deterministic).
    built = fx["builder"].build_request(
        fx["rev"].revision_id, fx["dep"].extraction_id, fx["view_whole"], fx["target"]
    )
    assert built.request == fx["expected"]
    assert built.generation_fingerprint == fx["gen_fp"]
    assert built.parent.fingerprint == fx["parent_fp"]
    fx["built"] = built
    return fx


def job_plan(fx, target=None):
    target = target if target is not None else fx["target"]
    built = fx["built"] if target is fx["target"] else None
    if built is None:
        built = fx["builder"].build_request(
            fx["rev"].revision_id, fx["dep"].extraction_id, fx["view_whole"], target
        )
    return cjp.build_job_plan(
        built, target, template_id=cg.ANNOTATION_TEMPLATE_ID_V1, policy=POLICY
    )


def recheck(fx, data):
    """Re-run the exact builder/validator over the decoded member bytes.

    The decoded support and context run against the exact approved view,
    and the entire decoded dataclass -- including
    original_view_fingerprint -- must equal the freshly produced trusted
    AcceptedContext.  Returns the decoded record only when it qualifies;
    otherwise None (no qualified record).
    """
    decoded = ca.decode_accepted(data)
    out = validation_call(
        fx,
        result=result_for(
            fx["expected"], payload(decoded.context, list(decoded.support_block_ids))
        ),
    )
    trusted = out.accepted
    if out.status != "accepted" or trusted is None or decoded != trusted:
        return None
    return decoded


def journal_round(tmp_path, root_name, plan_bytes, member, qualifier=None):
    """One fresh owned round over the durable lifecycle.

    The real owned handle persists CLAIMED then RUNNING; the artifact is
    published after the RUNNING transition and attached through
    attach_running_locator.  The owner releases, and the journal and the
    artifact store are both reopened from durable state; the fresh owner
    derives the exact locator and state from the reopened ledger.  When a
    qualifier is given, the composed fixture gates the repair epoch: the
    typed recheck runs over the member loaded from the reopened store
    before the epoch is approved, and a failing qualifier refuses the
    repair with nothing committed (the journal retains RUNNING).  The
    approved repair verifies/reconciles the retained locator against the
    reopened store through ``repair_running_output`` and loads the member.
    """
    root = tmp_path / root_name
    root.mkdir(mode=0o700)
    store_dir = tmp_path / (root_name + "-store")
    store = make_store(tmp_path, name=root_name + "-store")
    with jobs.AnnotationJournal(root).own(plan_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, member)])
        _, rev = first.append(state(job, "CLAIMED", owner, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner, "attempt1", timestamp=t0), None, rev)
        envelope, rev = first.read()
        running = envelope["events"][-1]["state"]
        # The artifact is published after the RUNNING transition; the
        # attach records the durable locator on the unchanged RUNNING.
        container = publish(store, metadata, [member])
        out = locator(container, metadata)
        first.attach_running_locator(
            rev,
            raw_state(wire(running)),
            store=store,
            metadata_bytes=metadata,
            container_id=container,
        )
    store.close()
    # Release and reopen both the journal and the artifact store from
    # durable state.
    epoch = hashlib.sha256((root_name + "-epoch").encode("utf-8")).hexdigest()

    store = derived_store.Store(store_dir)
    with jobs.AnnotationJournal(root).own(plan_bytes) as second:
        assert second.owner_id != owner
        envelope, rev = second.read()
        assert envelope["events"][-1]["state"]["status"] == "RUNNING"
        # The fresh owner derives the exact locator and state from the
        # reopened ledger only, then verifies/reconciles the retained
        # locator against the reopened store.
        out = envelope["outputs"][0]["output"]
        running_raw = raw_state(wire(envelope["events"][-1]["state"]))

        def epoch_gate(plan, stage):
            # Fixture-level gate: the typed recheck over the member from
            # the real reopened store approves the repair epoch.
            if qualifier is not None:
                data = store.load(out["ref"][7:]).members[0].data
                if qualifier(data) is None:
                    raise ValueError
            return epoch

        repaired = second.repair_running_output(
            rev, running_raw, store=store, validate_current=epoch_gate
        )
        assert repaired.output == records.admit(records.OutputRef, out)
        assert repaired.old_owner_id == owner
        assert repaired.repair_owner_id == second.owner_id
        verified = second.verified_output(store)
        assert verified == records.admit(records.OutputRef, out)
        loaded = store.load(out["ref"][7:]).members[0].data
    store.close()
    return loaded, out


def test_nominal_codec_round_trip_and_rejections():
    fx = fixture()
    accepted = fx["accepted"]
    assert type(accepted) is cv.AcceptedContext
    assert type(accepted.model) is ModelIdentity
    assert type(accepted.enriched_scope) is p.Scope
    data = ca.encode_accepted(accepted)
    decoded = ca.decode_accepted(data)
    assert ca.encode_accepted(decoded) == data
    assert decoded == accepted
    # The payload is exactly the canonical sorted-key compact UTF-8 JSON.
    assert data == canonical_bytes(json.loads(data))

    # Encode side: the nominal record only; a structural stand-in with the
    # same fields is refused, as are partial nominal records, dicts and
    # malformed nested records.
    stand_in = SimpleNamespace(**{name: getattr(accepted, name) for name in _FIELDS})
    partial = object.__new__(cv.AcceptedContext)
    for name, value in (
        ("generation_fingerprint", accepted.generation_fingerprint),
        ("original_view_fingerprint", accepted.original_view_fingerprint),
        ("request_id", accepted.request_id),
        ("model", accepted.model),
        ("target_chunk_id", accepted.target_chunk_id),
    ):
        object.__setattr__(partial, name, value)
    # context, support_block_ids and enriched_scope are missing.
    for bad in (
        stand_in,
        partial,
        {name: getattr(accepted, name) for name in _FIELDS},
        object(),
        b"",
    ):
        with pytest.raises(ValueError):
            ca.encode_accepted(bad)
    # Nominal-typed nested records whose dumped fields are out of bound are
    # refused by the codec's bounds proof.
    model_too_long = ModelIdentity.model_construct(name="x" * 300)
    with pytest.raises(ValueError):
        ca.encode_accepted(variant(accepted, model=model_too_long))
    scope_too_long = p.Scope.model_construct(
        schema_version=1,
        document_id="d" * 300,
        revision_id="r" * 71,
        corpus="c",
        version=None,
        processing_approved=True,
        redistribution_rights="prohibited",
        labels=(),
    )
    with pytest.raises(ValueError):
        ca.encode_accepted(variant(accepted, enriched_scope=scope_too_long))
    with pytest.raises(ValueError):
        ca.encode_accepted(variant(accepted, context="x" * 8001))
    with pytest.raises(ValueError):
        ca.encode_accepted(variant(accepted, support_block_ids=("b1", "b1")))
    with pytest.raises(ValueError):
        ca.encode_accepted(
            variant(accepted, support_block_ids=tuple("b%d" % i for i in range(257)))
        )
    with pytest.raises(ValueError):
        ca.encode_accepted(variant(accepted, generation_fingerprint="sha256:" + "z" * 64))

    # The durable envelope is separate from the validator's response cap:
    # a legitimate admitted shape far beyond MAX_OUTPUT_BYTES still encodes.
    big_labels = tuple("label-%03d-" % i + "x" * 246 for i in range(64))
    big = variant(
        accepted,
        context="证" * 8000,
        enriched_scope=accepted.enriched_scope.model_copy(update={"labels": big_labels}),
    )
    big_data = ca.encode_accepted(big)
    assert cv.MAX_OUTPUT_BYTES < len(big_data) <= ca.ACCEPTED_BYTES
    assert ca.decode_accepted(big_data) == big

    # Decode side: the refusal surface.
    obj = json.loads(data)
    refused = []

    def add(obj2):
        refused.append(canonical_bytes(obj2))

    _DEL = object()
    cases = [
        (("context",), "x" * 8001),
        (("context",), ""),
        (("context",), "   "),
        (("context",), 123),
        (("support_block_ids",), []),
        (("support_block_ids",), ["b%d" % i for i in range(257)]),
        (("support_block_ids",), ["b1", "b1"]),
        (("support_block_ids",), ["b" * 257]),
        (("support_block_ids",), [123]),
        (("generation_fingerprint",), "sha256:" + "z" * 64),
        (("original_view_fingerprint",), "sha256:" + "0" * 63),
        (("target_chunk_id",), "b1"),
        (("request_id",), "x" * 257),
        (("model", "name"), ""),
        (("model", "adapter"), 123),
        (("model", "declared_capabilities"), ["text", "json_mode"]),
        (("model", "declared_capabilities"), ["text", "text"]),
        (("model", "declared_capabilities"), ["bogus"]),
        (("model", "declared_capabilities"), _DEL),
        (("model", "extra"), True),
        (("enriched_scope", "labels"), _DEL),
        (("enriched_scope", "labels"), ["x" * 257]),
        (("enriched_scope", "labels"), ["l%d" % i for i in range(65)]),
        (("enriched_scope", "version"), "v" * 257),
        (("enriched_scope", "schema_version"), "1"),
        (("enriched_scope", "processing_approved"), False),
        (("enriched_scope", "redistribution_rights"), "bogus"),
        (("format",), "context-accepted-output-v2"),
        (("extra",), True),
        (("context",), _DEL),
    ]
    for path, value in cases:
        o = copy.deepcopy(obj)
        node = o
        for key in path[:-1]:
            node = node[key]
        if value is _DEL:
            del node[path[-1]]
        else:
            node[path[-1]] = value
        refused.append(canonical_bytes(o))
    for bad in refused:
        with pytest.raises(ValueError):
            ca.decode_accepted(bad)

    # Structural byte damage and the envelope bound.
    unordered = json.dumps(
        {key: obj[key] for key in sorted(obj, reverse=True)},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    damaged = [
        unordered,
        data.replace(b'"context":"', b'"context":"x","context":"', 1),
        b"",
        b"\xff" + data,
        data[:-1],
        data + b" ",
        b'"a string"',
        b'{"format": NaN}',
        b"x" * (ca.ACCEPTED_BYTES + 1),
        "not bytes",
    ]
    for bad in damaged:
        with pytest.raises(ValueError):
            ca.decode_accepted(bad)


def test_only_accepted_exposes_member_and_raw_path():
    fx = fixture()
    expected = fx["expected"]
    review = validation_call(fx, result=result_for(expected, payload(CTX1, ["b1"], True)))
    assert review.accepted is None
    foreign = validation_call(fx, result=result_for(expected, payload(CTX1, ["b9"])))
    assert foreign.accepted is None
    failed = validation_call(
        fx, result=result_for(expected, payload(CTX1, ["b1"]), outcome=CompletionOutcome.FAILED)
    )
    assert failed.accepted is None
    incomplete = validation_call(
        fx,
        result=result_for(expected, payload(CTX1, ["b1"]), outcome=CompletionOutcome.INCOMPLETE),
    )
    assert incomplete.accepted is None
    assert validation_call(fx).status == "accepted"
    # Source recheck: admission never rewrites the original material.
    assert fx["registry"].bind_chunk(fx["target"]).revision_id == fx["rev"].revision_id
    assert fx["target"].text == BLOCK1
    assert fx["b1"].text_sha256 == digest(fx["b1"].text)
    assert validation_call(fx).accepted == fx["accepted"]


def test_joined_generation_parity():
    fx = fixture()
    built = fx["built"]
    plan_obj = job_plan(fx)
    # The plan-level generation over the stored tagged instruction digest
    # is the builder's actual per-target generation fingerprint.
    assert plan_obj.generation_fingerprint == built.generation_fingerprint
    assert jobs.make_spec(plan_obj.plan_bytes).job_id == plan_obj.job_id
    # The old-base formula kept the storage tag in the V1 payload, so it
    # cannot equal the builder generation (distinct generations are not
    # claimed equal).
    model = fx["expected"].model
    tagged = fingerprint(
        {
            "version": 1,
            "kind": "contextualization-generation",
            "parent": fx["parent_fp"],
            "target_chunk_id": fx["target"].chunk_id,
            "target_text_sha256": digest(fx["target"].text),
            "model": model.name,
            "adapter": model.adapter,
            "model_revision": model.revision,
            "template_id": cg.ANNOTATION_TEMPLATE_ID_V1,
            "instruction_sha256": "sha256:"
            + hashlib.sha256(cg.ANNOTATION_INSTRUCTION_V1.encode("utf-8")).hexdigest(),
            "temperature": float(fx["expected"].temperature),
            "top_p": float(fx["expected"].top_p) if fx["expected"].top_p is not None else None,
            "max_output_tokens": fx["expected"].max_output_tokens,
        }
    )
    assert tagged != built.generation_fingerprint
    # The admitted spec binds the exact generation as an input artifact.
    spec = jobs.make_spec(plan_obj.plan_bytes)
    assert any(item.fingerprint == built.generation_fingerprint for item in spec.inputs)


def test_durable_reuse_round(tmp_path):
    fx = fixture()
    member = ca.encode_accepted(fx["accepted"])

    def qualify(data):
        return recheck(fx, data)

    loaded, _ = journal_round(tmp_path, "reuse", job_plan(fx).plan_bytes, member, qualifier=qualify)
    assert loaded == member
    # Source recheck after the real store load: the exact builder/validator
    # over the trusted continued original records.
    decoded = recheck(fx, loaded)
    assert decoded is not None
    assert decoded == fx["accepted"]
    # The entire decoded record, including original_view_fingerprint,
    # compares to the trusted values.
    assert decoded.generation_fingerprint == fx["gen_fp"]
    assert decoded.original_view_fingerprint == fx["parent_fp"]
    assert decoded.request_id == fx["expected"].request_id
    assert decoded.model == fx["expected"].model
    assert decoded.target_chunk_id == fx["target"].chunk_id
    assert decoded.support_block_ids == fx["accepted"].support_block_ids
    assert decoded.enriched_scope == fx["accepted"].enriched_scope
    # The original records stay trusted: the source recheck.
    assert fx["registry"].bind_chunk(fx["target"]).revision_id == fx["rev"].revision_id
    assert fx["target"].text == BLOCK1
    assert fx["b1"].text_sha256 == digest(fx["b1"].text)


def test_reused_artifact_refusals(tmp_path):
    fx = fixture()
    real = fx["accepted"]
    plan_bytes = job_plan(fx).plan_bytes
    # Verified outer members that fail the source recheck: foreign support,
    # wrong embedded target, different scope, changed original view.
    other_view = "sha256:" + hashlib.sha256(b"other-view").hexdigest()
    assert other_view != real.original_view_fingerprint
    variants = (
        variant(real, support_block_ids=("b-other",)),
        variant(real, target_chunk_id=fx["target2"].chunk_id),
        variant(real, enriched_scope=real.enriched_scope.model_copy(update={"corpus": "other"})),
        variant(real, original_view_fingerprint=other_view),
    )

    def qualify(data):
        return recheck(fx, data)

    for name, member_value in zip(
        ("foreign-support", "wrong-target", "different-scope", "other-view"), variants
    ):
        member = ca.encode_accepted(member_value)
        assert ca.decode_accepted(member) != real
        assert recheck(fx, member) is None
        # The fixture-level gate refuses the repair epoch for the invalid
        # inner member: nothing is committed, the journal retains RUNNING.
        with pytest.raises(ValueError):
            journal_round(tmp_path, name, plan_bytes, member, qualifier=qualify)
        with jobs.AnnotationJournal(tmp_path / name).own(plan_bytes) as third:
            envelope, _ = third.read()
        retained = envelope["events"][-1]["state"]
        assert retained["status"] == "RUNNING"
        assert all(event["state"]["status"] != "COMPLETE" for event in envelope["events"])
        # The durable locator remains attached to the retained RUNNING.
        assert "ref" in envelope["outputs"][0]["output"]
    # A locator to a member that was never published is refused durably.
    root = tmp_path / "missing"
    root.mkdir(mode=0o700)
    store = make_store(tmp_path, name="missing-store")
    with pytest.raises(jobs.JobError):
        with jobs.AnnotationJournal(root).own(plan_bytes) as handle:
            envelope, rev = handle.read()
            job = handle.spec.job_id
            owner = handle.owner_id
            t0 = envelope["events"][0]["state"]["updated_ms"]
            generation_fp = jobs.plan_generation_fingerprints(handle.plan)[0]
            metadata = output_metadata(
                job,
                [result(handle.plan["targets"][0]["chunk_id"], generation_fp, b"never-published")],
            )
            _, rev = handle.append(
                state(job, "CLAIMED", owner, "attempt1", timestamp=t0), None, rev
            )
            _, rev = handle.append(
                state(job, "RUNNING", owner, "attempt1", timestamp=t0), None, rev
            )
            envelope, rev = handle.read()
            running = envelope["events"][-1]["state"]
            handle.attach_running_locator(
                rev,
                raw_state(wire(running)),
                store=store,
                metadata_bytes=metadata,
                container_id="f" * 64,
            )
    store.close()
    # A different outer identity derives a different job, never this one.
    other = job_plan(fx, target=fx["target2"])
    base = job_plan(fx)
    assert other.job_id != base.job_id
    assert other.generation_fingerprint != base.generation_fingerprint


def test_capability_order_stable_across_hash_seeds():
    fx = fixture()
    package_root = os.path.dirname(os.path.dirname(slaif_raggedized_helper.__file__))
    script = (
        "import hashlib\n"
        "from slaif_raggedized_helper import context_artifacts as ca\n"
        "from slaif_raggedized_helper import context_validation as cv\n"
        "from slaif_raggedized_helper import provenance_records as p\n"
        "from slaif_raggedized_helper.schema import Capability, ModelIdentity\n"
        "model = ModelIdentity(name='qwen-fixture', declared_capabilities=frozenset"
        "({Capability.TEXT, Capability.JSON_MODE}))\n"
        "scope = p.Scope(schema_version=1, document_id='doc', revision_id='r' * 71,"
        " corpus='c', version='v1', labels=('private',), processing_approved=True,"
        " redistribution_rights='prohibited')\n"
        "accepted = cv.AcceptedContext(generation_fingerprint='sha256:' + 'a' * 64,"
        " original_view_fingerprint='sha256:' + 'b' * 64, request_id='ctx-' + '0' * 32,"
        " model=model, target_chunk_id='sha256:' + 'c' * 64, context='Cache 512 MiB.',"
        " support_block_ids=('b1',), enriched_scope=scope)\n"
        "print(hashlib.sha256(ca.encode_accepted(accepted)).hexdigest())\n"
    )
    digests = []
    for seed in ("0", "1", "2"):
        env = dict(os.environ, PYTHONPATH=package_root, PYTHONHASHSEED=seed)
        proc = subprocess.run(
            [sys.executable, "-B", "-c", script],
            env=env,
            capture_output=True,
            check=True,
            timeout=60,
        )
        digests.append(proc.stdout.decode("ascii").strip())
    assert len(set(digests)) == 1
    # The encoded capabilities are the ordered unique lexicographic form.
    data = ca.encode_accepted(fx["accepted"])
    assert b'"declared_capabilities":["json_mode","text"]' in data
