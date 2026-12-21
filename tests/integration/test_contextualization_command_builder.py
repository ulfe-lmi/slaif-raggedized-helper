"""Trusted whole-parent command reconstruction witnesses (010).

One composition over the nearest owned witnesses: the already verified
one-target structured-text bundle (the genuine approved synthetic
Markdown original with its exactly verified native bundle) and the exact
whole-parent plan/resume owners.  The command reconstruction consumes the
verified bundle records, the selected route's nominal identity, the
exact v2 plan bytes, the declared current policy and runtime, the
selected route's actual output reserve and the same caller monotonic
end, and proves the reconstruction through the shared pure worker
admission.

Acceptance coverage (order PAR-010-CONTEXTUALIZE-COMMAND-BUILDER-A):

- the exact reconstruction: the returned builder is the real typed
  builder over the verified trusted objects (the same registry, grants,
  restrictions and route identity, the shipped template and instruction,
  the plan's nominal supported sampling and the remaining duration
  bounded by the request schema), its reconstruction is byte-identical to
  the canonical concrete one-target plan (plan bytes and the actual
  JobSpec identity), the existing owner re-checks the returned builder
  through the shared pure admission, and the whole operation performs no
  config, file, store, journal or transport activity;
- the foreign same-name adapter, the foreign same-name required revision
  and the wrong instruction digest or target in the nominally admitted
  plan bytes are the fixed plan refusal, and a route identity without the
  annotation capability is the fixed request refusal;
- the changed current policy and the changed declared runtime keep the
  fixed plan refusal while the bound declared runtime is admitted, and
  the nominal output over the route's actual reserve is the fixed
  output refusal;
- the already expired caller end and the end passed during the pure
  admission are refused before and after the admission, and a refusal
  provisions no owner and produces no request for dispatch.

All synthetic and offline: no route or output checkout, no network, no
product services, real keys, GPU or model downloads.  The verified bundle
records are plain in-memory data after the owned load releases its
stores; no custody work happens in this witness.  Whole 010 PARTIAL,
representative baseline NOT_RUN.  DHA NONE.
"""

import json
import os
import time

import pytest

from slaif_raggedized_helper import context_bundle_inputs as cbi
from slaif_raggedized_helper import context_command_builder as ccb
from slaif_raggedized_helper import context_job_plan as cjp
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    MAX_DEADLINE_SECONDS,
    ParentRequestBuilder,
)
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint

from test_contextualization_bundle_inputs import (
    GRANTS_OK,
    fd_count,
    fixture,
    namespace,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, POLICY_OTHER
from test_parent_request_seam_composition import (
    MODEL_NAME,
    SAMPLING,
    TEMPLATE_ID,
    make_builder,
)

RESERVE = 256
RUNTIME = fingerprint({"kind": "context-annotation-runtime-v1", "definition": "owned-runtime"})


def _end(seconds: float = 30.0) -> float:
    return time.monotonic() + seconds


def _capabilities():
    return frozenset({Capability.TEXT, Capability.JSON_MODE})


def _wire(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _admitted(tmp_path):
    """The verified bundle plus the canonical concrete one-target plans.

    The canonical plan is built on the exact verified records with the
    selected route's nominal identity and the shipped template; the
    sibling plans carry the wrong target, the declared runtime and the
    foreign instruction digest.
    """
    orig, der, bundle_id, revision, _extracted, produced = fixture(tmp_path)
    target_a = produced.chunks[0]
    target_b = produced.chunks[1]
    with cbi.verified_bundle_inputs(
        orig, der, bundle_id, target_b.chunk_id, grants=GRANTS_OK, restrictions=None, end=_end()
    ) as bundle:
        builder = make_builder(bundle.registry, grants=GRANTS_OK, model=MODEL_ROUTE)
        extraction_id = bundle.dependency.extraction_id
        built = builder.build_request(revision.revision_id, extraction_id, bundle.blocks, target_b)
        plan = cjp.build_job_plan(built, target_b, template_id=TEMPLATE_ID, policy=POLICY)
        built_a = builder.build_request(
            revision.revision_id, extraction_id, bundle.blocks, target_a
        )
        plan_a = cjp.build_job_plan(built_a, target_a, template_id=TEMPLATE_ID, policy=POLICY)
        plan_runtime = cjp.build_job_plan(
            built, target_b, template_id=TEMPLATE_ID, policy=POLICY, runtime=RUNTIME
        )
        other = ParentRequestBuilder(
            bundle.registry,
            grants=GRANTS_OK,
            restrictions=None,
            model=MODEL_ROUTE,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            instruction="Write a different, untrusted annotation instruction.",
            sampling=SAMPLING,
            deadline_seconds=30.0,
        )
        built_other = other.build_request(
            revision.revision_id, extraction_id, bundle.blocks, target_b
        )
        plan_other = cjp.build_job_plan(
            built_other, target_b, template_id=TEMPLATE_ID, policy=POLICY
        )
    return (
        bundle,
        built,
        plan,
        plan_a,
        plan_runtime,
        plan_other,
        orig,
        der,
    )


def _rebuild(bundle, plan_bytes, **overrides):
    kwargs = dict(
        model=MODEL_ROUTE,
        policy=POLICY,
        runtime=None,
        output_reserve=RESERVE,
        end=_end(),
    )
    kwargs.update(overrides)
    return ccb.rebuild_command(bundle, plan_bytes, **kwargs)


def _no_io(monkeypatch, orig, der):
    """No config, file, store, journal or transport activity."""
    mkdirs, fsyncs = [], []
    real_mkdir, real_fsync = os.mkdir, os.fsync

    def count_mkdir(*args, **kwargs):
        mkdirs.append(1)
        return real_mkdir(*args, **kwargs)

    def count_fsync(fd):
        fsyncs.append(fd)
        return real_fsync(fd)

    monkeypatch.setattr(os, "mkdir", count_mkdir)
    monkeypatch.setattr(os, "fsync", count_fsync)
    baseline = fd_count()
    before = (namespace(orig), namespace(der))

    def check():
        assert mkdirs == [] and fsyncs == []
        assert fd_count() == baseline
        assert (namespace(orig), namespace(der)) == before

    return check


def test_rebuild_exact_whole_parent_command(tmp_path, monkeypatch):
    bundle, built, plan, _plan_a, _plan_runtime, _plan_other, orig, der = _admitted(tmp_path)
    check = _no_io(monkeypatch, orig, der)
    before = time.monotonic()
    end = _end()
    rebuilt = _rebuild(bundle, plan.plan_bytes, end=end)
    check()
    # The real typed builder over the verified trusted objects: the same
    # registry/grants/restrictions, the route's exact identity, the
    # shipped template and instruction and the plan's nominal
    # supported sampling.
    assert type(rebuilt) is ParentRequestBuilder
    assert rebuilt._registry is bundle.registry
    assert rebuilt._grants is bundle.grants
    assert rebuilt._restrictions is bundle.restrictions
    assert rebuilt._model is MODEL_ROUTE
    assert rebuilt._template_id == ANNOTATION_TEMPLATE_ID_V1
    assert rebuilt._instruction == ANNOTATION_INSTRUCTION_V1
    assert rebuilt._sampling == SAMPLING
    assert 0.0 < rebuilt._deadline_seconds <= min(end - before, MAX_DEADLINE_SECONDS) + 1e-9
    # The exact reconstruction: the byte-identical request, plan bytes
    # and the actual JobSpec identity.
    again = rebuilt.build_request(
        bundle.revision.revision_id,
        bundle.dependency.extraction_id,
        bundle.blocks,
        bundle.target,
    )
    # The rebuilt request is identical to the canonical one except for
    # the deadline, which is by design the finite positive remaining
    # duration bounded by the current request schema.
    assert again.parent == built.parent
    assert again.parent.serialization == built.parent.serialization
    assert again.parent.serialization_bytes == built.parent.serialization_bytes
    assert again.generation_fingerprint == built.generation_fingerprint
    assert (
        again.request.model_copy(update={"deadline_seconds": built.request.deadline_seconds})
        == built.request
    )
    checked = cjp.build_job_plan(again, bundle.target, template_id=TEMPLATE_ID, policy=POLICY)
    assert checked.plan_bytes == plan.plan_bytes
    assert checked.job_id == jobs.make_spec(plan.plan_bytes).job_id
    # The existing owner re-checks the returned builder through the
    # shared pure admission with no new owner or transport invocation.
    reused = cw._admit(
        plan.plan_bytes,
        rebuilt,
        bundle.revision,
        bundle.registry,
        bundle.blocks,
        bundle.target,
        bundle.grants,
        bundle.restrictions,
        TEMPLATE_ID,
        POLICY,
        None,
    )
    # The owner's recheck reconstructs the same identity; only the
    # remaining-duration deadline differs by design.
    assert reused.parent == built.parent
    assert reused.generation_fingerprint == built.generation_fingerprint
    assert (
        reused.request.model_copy(update={"deadline_seconds": built.request.deadline_seconds})
        == built.request
    )
    check()


def test_foreign_same_name_adapter_and_revision_refused(tmp_path):
    bundle, _built, plan, _plan_a, _plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)
    # The same name with a foreign adapter.
    foreign_adapter = ModelIdentity(
        name=MODEL_NAME, adapter="native-completion", declared_capabilities=_capabilities()
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, model=foreign_adapter)
    assert exc.value.code == "plan"
    # The same name with a foreign required revision (the plan carries
    # none).
    foreign_revision = ModelIdentity(
        name=MODEL_NAME,
        adapter="gateway-responses",
        revision="fixture",
        declared_capabilities=_capabilities(),
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, model=foreign_revision)
    assert exc.value.code == "plan"
    # The reverse: the plan requires the revision the route identity
    # does not carry.
    builder = make_builder(bundle.registry, grants=GRANTS_OK, model=foreign_revision)
    built_r = builder.build_request(
        bundle.revision.revision_id,
        bundle.dependency.extraction_id,
        bundle.blocks,
        bundle.target,
    )
    plan_r = cjp.build_job_plan(built_r, bundle.target, template_id=TEMPLATE_ID, policy=POLICY)
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan_r.plan_bytes)
    assert exc.value.code == "plan"
    # And a foreign name over the same verified records.
    foreign_name = ModelIdentity(
        name="other-" + MODEL_NAME,
        adapter="gateway-responses",
        declared_capabilities=_capabilities(),
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, model=foreign_name)
    assert exc.value.code == "plan"


def test_wrong_instruction_and_target_refused(tmp_path, monkeypatch):
    bundle, _built, _plan, plan_a, _plan_runtime, plan_other, orig, der = _admitted(tmp_path)
    check = _no_io(monkeypatch, orig, der)
    # A different instruction digest in the nominally admitted plan bytes.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan_other.plan_bytes)
    assert exc.value.code == "plan"
    # A plan for another admitted target of the same verified parent:
    # the target is taken from the verified bundle, never the plan.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan_a.plan_bytes)
    assert exc.value.code == "plan"
    check()


def test_changed_policy_and_runtime_refused(tmp_path):
    bundle, _built, plan, _plan_a, plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)
    # The changed current policy against the bound plan.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, policy=POLICY_OTHER)
    assert exc.value.code == "plan"
    # A declared runtime the plan does not carry.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, runtime=RUNTIME)
    assert exc.value.code == "plan"
    # The bound declared runtime is admitted.
    rebuilt = _rebuild(bundle, plan_runtime.plan_bytes, runtime=RUNTIME)
    assert type(rebuilt) is ParentRequestBuilder


def test_invalid_output_limits_refused(tmp_path):
    bundle, _built, plan, _plan_a, _plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)
    nominal = json.loads(plan.plan_bytes)["max_output_tokens"]
    # The nominal output over the route's actual reserve.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, output_reserve=nominal - 1)
    assert exc.value.code == "output"
    # The malformed reserve declarations at the boundary.
    for bad in (0, -1, True, "256", None, 2.5):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan.plan_bytes, output_reserve=bad)
        assert exc.value.code == "identity"


def test_expired_end_refused_before_and_after_admission(tmp_path, monkeypatch):
    bundle, _built, plan, _plan_a, _plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)
    # The caller end already passed before the operation.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, end=time.monotonic() - 1.0)
    assert exc.value.code == "expired"
    now = time.monotonic()
    end = now + 5.0
    # Expiry at the remaining-duration capture, before the builder is
    # constructed: the fixed expired code, never a request refusal.
    ticks = iter((now, now + 60.0))
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
    assert exc.value.code == "expired"
    # Expiry at the admission boundary: refused before the pure worker
    # admission runs at all.
    calls = []
    real_admit = cw._admit

    def counting_admit(*args, **kwargs):
        calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(cw, "_admit", counting_admit)
    ticks = iter((now, now, now + 60.0))
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
    assert exc.value.code == "expired"
    assert calls == []
    # Expiry during the pure admission: the existing postcheck refuses
    # after exactly one admission run.
    ticks = iter((now, now, now, now + 60.0))
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
    assert exc.value.code == "expired"
    assert calls == [1]


def test_foreign_plan_shapes_refused(tmp_path):
    bundle, _built, plan, _plan_a, _plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)

    def mutated(**changes):
        data = json.loads(plan.plan_bytes)
        data.update(changes)
        return _wire(data)

    cases = [
        # The v3 section wire stays outside this command.
        mutated(format=jobs.SECTION_PLAN_FORMAT),
        # The first prepare use only.
        mutated(purpose="evaluate"),
        # Exactly one target.
        mutated(targets=json.loads(plan.plan_bytes)["targets"] * 2),
        # The existing trusted template and instruction digest.
        mutated(template_id="other-template"),
        mutated(instruction_sha256="sha256:" + "1" * 64),
    ]
    for plan_bytes in cases:
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan_bytes)
        assert exc.value.code == "plan"
    # Unparseable, non-dict or oversized plan bytes.
    for plan_bytes in (
        b"not json",
        b"{}",
        b'"plan"',
        plan.plan_bytes + b"0" * (jobs.PLAN_BYTES + 1),
    ):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan_bytes)
        assert exc.value.code == "plan"


def test_boundary_type_refusals(tmp_path):
    bundle, _built, plan, _plan_a, _plan_runtime, _plan_other, _orig, _der = _admitted(tmp_path)
    # The exact trusted boundary types.
    for bad_bundle in (None, "bundle", bundle.registry):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bad_bundle, plan.plan_bytes)
        assert exc.value.code == "identity"
    for bad_plan in ("plan", None, [1, 2]):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, bad_plan)
        assert exc.value.code == "identity"
    for bad_model in (None, "synthetic-qwen", {"name": MODEL_NAME}):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan.plan_bytes, model=bad_model)
        assert exc.value.code == "identity"
    for bad_policy in ("policy", "sha256:" + "0" * 63, None):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan.plan_bytes, policy=bad_policy)
        assert exc.value.code == "identity"
    for bad_runtime in ("runtime", 42):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan.plan_bytes, runtime=bad_runtime)
        assert exc.value.code == "identity"
    for bad_end in (25, "25.0", None, float("nan"), float("inf")):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild(bundle, plan.plan_bytes, end=bad_end)
        assert exc.value.code == "identity"
    # The selected route's nominal identity without the annotation
    # capability cannot build the trusted request.
    no_json = ModelIdentity(
        name=MODEL_NAME,
        adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT}),
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild(bundle, plan.plan_bytes, model=no_json)
    assert exc.value.code == "request"
