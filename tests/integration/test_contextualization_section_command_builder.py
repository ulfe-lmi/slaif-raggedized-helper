"""Explicit pure v3 section command reconstruction witnesses (010).

One composition over the nearest owned witnesses: the qualified genuine
default-cap section bundle (the DOC_REQ original split into paragraphs of
at most 400 words, admitted into a real OriginalStore with its exactly
verified native bundle, and the one stored chunk containing the explicit
warmup reference as the admitted target) and the exact v3
section-plus-references plan owners.  The explicit section invocation
consumes the verified bundle records, the selected route's nominal
identity, the exact v3 plan bytes, the declared current policy and
runtime, the selected route's actual output reserve and the same caller
monotonic end, and proves the reconstruction through the shared pure
worker admission.

Acceptance coverage (order PAR-010-SECTION-COMMAND-BUILDER-A):

- the checked default caps (65,536 parent and 32,768 section UTF-8
  bytes) with the exact default reconstruction or refusal as the test
  oracle: the 87,308-byte owned source actually overflows the default
  parent cap, the 12,392-byte section fits the default section cap and
  the exact v3 plan is admitted;
- the exact v3 reconstruction: the returned builder is the real typed
  builder over the verified trusted objects, its reconstruction matches
  every plan byte and the actual job identity, the existing owner
  re-checks the returned builder through the shared pure admission, and
  the whole operation performs no config, file, store, journal or
  transport activity;
- the plan confers no source, route, template or scope authority: the
  foreign same-name adapter or revision, the wrong instruction digest,
  the tampered section view, revision, extraction, target and current
  declaration bytes are the fixed plan refusal, and the nominal output
  over the route's actual reserve is the fixed output refusal;
- the already expired caller end and the end passed during the pure
  admission are refused before and after the admission with no owner
  acquired, and the actual first non-ordinary interruption is preserved
  with its identity;
- the v2/v3 cross-refusals: the genuine v3 plan stays outside the
  established whole-parent entry (v2-only) and the genuine v2 plan
  stays outside the explicit section entry.

All synthetic and offline: no route or output checkout, no network, no
product services, real keys, GPU or model downloads.  Only the fixture
native counting Session is deterministic.  Whole 010 PARTIAL,
representative baseline NOT_RUN.  DHA NONE.
"""

import json
import time
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import context_bundle_inputs as cbi
from slaif_raggedized_helper import context_command_builder as ccb
from slaif_raggedized_helper import context_generation as gen
from slaif_raggedized_helper import context_job_plan as cjp
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    DEFAULT_MAX_PARENT_BYTES,
    DEFAULT_MAX_SECTION_BYTES,
    MAX_DEADLINE_SECONDS,
    ParentRequestBuilder,
    SectionAnnotationRequest,
)
from slaif_raggedized_helper.schema import Capability, ModelIdentity

import test_contextualization_bundle_inputs as bundle
from test_contextualization_bundle_inputs import GRANTS_OK
from test_contextualization_command_builder import (
    RESERVE,
    RUNTIME,
    _admitted as v2_admitted,
    _capabilities,
    _end,
    _no_io,
    _wire,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, POLICY_OTHER
from test_parent_request_seam_composition import MODEL_NAME, SAMPLING, TEMPLATE_ID, make_builder
from test_contextualization_section_request import DOC_REQ

SOURCE_BYTES = 87_308
SECTION_BYTES = 12_392


def _section_source() -> str:
    """The qualified real fixture: DOC_REQ in bounded paragraphs."""

    def split_fixture_paragraph(line):
        words = line.split()
        if len(words) <= 400:
            return line
        return "\n\n".join(
            " ".join(words[index : index + 400]).rstrip(".") + "."
            for index in range(0, len(words), 400)
        )

    return "\n".join(split_fixture_paragraph(line) for line in DOC_REQ.split("\n"))


def _section_admitted(tmp_path):
    """The qualified genuine default-cap section bundle and exact v3 plans.

    The genuine default parent-cap overflow (the 87,308-byte owned
    source over the 65,536-byte default cap) is asserted inside the
    fixture as the exact default refusal; the admitted section view and
    the sibling plans carry the wrong instruction digest and the bound
    declared runtime.
    """
    source = _section_source()
    assert len(source.encode("utf-8")) == SOURCE_BYTES
    root = tmp_path / "owned-bounded-paragraphs"
    root.mkdir(mode=0o700)
    with patch.object(bundle, "RAW", source):
        orig, der, bundle_id, revision, _extracted, produced = bundle.fixture(root)
    candidates = [chunk for chunk in produced.chunks if "warmup pre-step" in chunk.text]
    assert len(candidates) == 1
    target = candidates[0]
    with cbi.verified_bundle_inputs(
        orig, der, bundle_id, target.chunk_id, grants=GRANTS_OK, restrictions=None, end=_end()
    ) as inputs:
        builder = make_builder(inputs.registry, grants=GRANTS_OK, model=MODEL_ROUTE)
        extraction_id = inputs.dependency.extraction_id
        # The genuine default parent-cap overflow is the exact default
        # refusal: the complete parent serialization cannot be admitted.
        try:
            builder.build_request(revision.revision_id, extraction_id, inputs.blocks, target)
        except gen.ContextualizationError as error:
            assert str(error) == "parent budget exceeded"
        else:
            raise AssertionError("expected the genuine default parent overflow")
        built = builder.build_adapted_request(
            inputs.revision, revision.revision_id, extraction_id, inputs.blocks, target
        )
        assert type(built) is SectionAnnotationRequest
        assert built.section.serialization_bytes == SECTION_BYTES
        plan = cjp.build_section_job_plan(
            built, inputs.target, template_id=TEMPLATE_ID, policy=POLICY
        )
        plan_runtime = cjp.build_section_job_plan(
            built, inputs.target, template_id=TEMPLATE_ID, policy=POLICY, runtime=RUNTIME
        )
        other = ParentRequestBuilder(
            inputs.registry,
            grants=GRANTS_OK,
            restrictions=None,
            model=MODEL_ROUTE,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            instruction="Write a different, untrusted annotation instruction.",
            sampling=SAMPLING,
            deadline_seconds=30.0,
        )
        built_other = other.build_adapted_request(
            inputs.revision, revision.revision_id, extraction_id, inputs.blocks, target
        )
        plan_other = cjp.build_section_job_plan(
            built_other, inputs.target, template_id=TEMPLATE_ID, policy=POLICY
        )
    return inputs, built, plan, plan_runtime, plan_other, orig, der


def _rebuild_section(bundle, plan_bytes, **overrides):
    kwargs = dict(
        model=MODEL_ROUTE,
        policy=POLICY,
        runtime=None,
        output_reserve=RESERVE,
        end=_end(),
    )
    kwargs.update(overrides)
    return ccb.rebuild_section_command(bundle, plan_bytes, **kwargs)


def _mutated(plan_bytes, **changes):
    data = json.loads(plan_bytes)
    data.update(changes)
    return _wire(data)


def test_default_caps_genuine_overflow_and_exact_fit(tmp_path):
    bundle, built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    # The checked default caps with the exact default reconstruction or
    # refusal as the test oracle: the 87,308-byte owned source actually
    # overflows the default parent cap and the 12,392-byte section fits
    # the default section cap.
    assert DEFAULT_MAX_PARENT_BYTES == 65_536
    assert DEFAULT_MAX_SECTION_BYTES == 32_768
    assert len(_section_source().encode("utf-8")) == SOURCE_BYTES > DEFAULT_MAX_PARENT_BYTES
    assert built.section.serialization_bytes == SECTION_BYTES <= DEFAULT_MAX_SECTION_BYTES
    # The exact v3 plan is admitted with its actual job identity.
    assert jobs.make_section_spec(plan.plan_bytes).job_id == plan.job_id


def test_rebuild_exact_v3_section_command(tmp_path, monkeypatch):
    bundle, built, plan, _plan_runtime, _plan_other, orig, der = _section_admitted(tmp_path)
    check = _no_io(monkeypatch, orig, der)
    before = time.monotonic()
    end = _end()
    rebuilt = _rebuild_section(bundle, plan.plan_bytes, end=end)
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
    # The exact reconstruction: the same genuine structural section
    # view, every plan byte and the actual job identity.
    again = rebuilt.build_adapted_request(
        bundle.revision,
        bundle.revision.revision_id,
        bundle.dependency.extraction_id,
        bundle.blocks,
        bundle.target,
    )
    assert type(again) is SectionAnnotationRequest
    assert again.section == built.section
    assert again.section.serialization_bytes == SECTION_BYTES
    assert again.generation_fingerprint == built.generation_fingerprint
    # The rebuilt request is identical to the canonical one except for
    # the deadline, which is by design the finite positive remaining
    # duration bounded by the current request schema.
    assert (
        again.request.model_copy(update={"deadline_seconds": built.request.deadline_seconds})
        == built.request
    )
    checked = cjp.build_section_job_plan(
        again, bundle.target, template_id=TEMPLATE_ID, policy=POLICY
    )
    assert checked.plan_bytes == plan.plan_bytes
    assert checked.job_id == jobs.make_section_spec(plan.plan_bytes).job_id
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
    assert reused.section == built.section
    assert reused.generation_fingerprint == built.generation_fingerprint
    assert (
        reused.request.model_copy(update={"deadline_seconds": built.request.deadline_seconds})
        == built.request
    )
    check()


def test_section_foreign_same_name_adapter_and_revision_refused(tmp_path):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    # The same name with a foreign adapter.
    foreign_adapter = ModelIdentity(
        name=MODEL_NAME, adapter="native-completion", declared_capabilities=_capabilities()
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, model=foreign_adapter)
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
        _rebuild_section(bundle, plan.plan_bytes, model=foreign_revision)
    assert exc.value.code == "plan"
    # The reverse: the plan requires the revision the route identity
    # does not carry.
    builder = make_builder(bundle.registry, grants=GRANTS_OK, model=foreign_revision)
    built_r = builder.build_adapted_request(
        bundle.revision,
        bundle.revision.revision_id,
        bundle.dependency.extraction_id,
        bundle.blocks,
        bundle.target,
    )
    plan_r = cjp.build_section_job_plan(
        built_r, bundle.target, template_id=TEMPLATE_ID, policy=POLICY
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan_r.plan_bytes)
    assert exc.value.code == "plan"
    # And a foreign name over the same verified records.
    foreign_name = ModelIdentity(
        name="other-" + MODEL_NAME,
        adapter="gateway-responses",
        declared_capabilities=_capabilities(),
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, model=foreign_name)
    assert exc.value.code == "plan"


def test_section_wrong_instruction_target_and_declarations_refused(tmp_path, monkeypatch):
    bundle, _built, plan, plan_runtime, plan_other, orig, der = _section_admitted(tmp_path)
    check = _no_io(monkeypatch, orig, der)
    # A different instruction digest in the nominally admitted plan bytes.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan_other.plan_bytes)
    assert exc.value.code == "plan"
    # The data-only section view, revision and extraction identities
    # confer no source authority: the trusted construction comes from
    # the verified bundle.
    for plan_bytes in (
        _mutated(plan.plan_bytes, section_view_fingerprint="sha256:" + "1" * 64),
        _mutated(plan.plan_bytes, revision_id="sha256:" + "2" * 64),
        _mutated(plan.plan_bytes, extraction_id="sha256:" + "3" * 64),
    ):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan_bytes)
        assert exc.value.code == "plan"
    # A plan for another target of the same verified parent: the target
    # is taken from the verified bundle, never the plan.
    tampered = _mutated(
        plan.plan_bytes,
        targets=[dict(json.loads(plan.plan_bytes)["targets"][0], chunk_id="sha256:" + "4" * 64)],
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, tampered)
    assert exc.value.code == "plan"
    # The changed current policy and the declared runtime the plan does
    # not carry keep the fixed plan refusal while the bound declared
    # runtime is admitted.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, policy=POLICY_OTHER)
    assert exc.value.code == "plan"
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, runtime=RUNTIME)
    assert exc.value.code == "plan"
    rebuilt = _rebuild_section(bundle, plan_runtime.plan_bytes, runtime=RUNTIME)
    assert type(rebuilt) is ParentRequestBuilder
    check()


def test_section_invalid_output_limits_refused(tmp_path):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    nominal = json.loads(plan.plan_bytes)["max_output_tokens"]
    # The nominal output over the route's actual reserve.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, output_reserve=nominal - 1)
    assert exc.value.code == "output"
    # The malformed reserve declarations at the boundary.
    for bad in (0, -1, True, "256", None, 2.5):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan.plan_bytes, output_reserve=bad)
        assert exc.value.code == "identity"


def test_section_expired_end_refused_before_and_after_admission(tmp_path, monkeypatch):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    # The caller end already passed before the operation.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, end=time.monotonic() - 1.0)
    assert exc.value.code == "expired"
    now = time.monotonic()
    end = now + 5.0
    # Expiry at the remaining-duration capture, before the builder is
    # constructed: the fixed expired code, never a request refusal.
    ticks = iter((now, now + 60.0))
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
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
        _rebuild_section(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
    assert exc.value.code == "expired"
    assert calls == []
    # Expiry during the pure admission: the existing postcheck refuses
    # after exactly one admission run.
    ticks = iter((now, now, now, now + 60.0))
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, end=end, clock=lambda: next(ticks, now + 60.0))
    assert exc.value.code == "expired"
    assert calls == [1]


def test_section_foreign_plan_shapes_refused(tmp_path):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    cases = [
        # The established v2 whole-parent wire stays outside this entry.
        _mutated(plan.plan_bytes, format=jobs.PLAN_FORMAT),
        # The first prepare use only.
        _mutated(plan.plan_bytes, purpose="evaluate"),
        # Exactly one target.
        _mutated(plan.plan_bytes, targets=json.loads(plan.plan_bytes)["targets"] * 2),
        # The existing trusted template and instruction digest.
        _mutated(plan.plan_bytes, template_id="other-template"),
        _mutated(plan.plan_bytes, instruction_sha256="sha256:" + "1" * 64),
    ]
    for plan_bytes in cases:
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan_bytes)
        assert exc.value.code == "plan"
    # Unparseable, non-dict or oversized plan bytes.
    for plan_bytes in (
        b"not json",
        b"{}",
        b'"plan"',
        plan.plan_bytes + b"0" * (jobs.PLAN_BYTES + 1),
    ):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan_bytes)
        assert exc.value.code == "plan"


def test_v2_v3_cross_refusals(tmp_path):
    bundle_section, _built_s, plan_s, *_rest_s = _section_admitted(tmp_path)
    bundle_v2, _built_v, plan_v2, *_rest_v = v2_admitted(tmp_path)
    # The genuine v3 section plan stays outside the established
    # whole-parent entry.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        ccb.rebuild_command(
            bundle_v2,
            plan_s.plan_bytes,
            model=MODEL_ROUTE,
            policy=POLICY,
            runtime=None,
            output_reserve=RESERVE,
            end=_end(),
        )
    assert exc.value.code == "plan"
    # The genuine v2 whole-parent plan stays outside the explicit
    # section entry.
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle_section, plan_v2.plan_bytes)
    assert exc.value.code == "plan"


def test_section_boundary_type_refusals(tmp_path):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)
    # The exact trusted boundary types.
    for bad_bundle in (None, "bundle", bundle.registry):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bad_bundle, plan.plan_bytes)
        assert exc.value.code == "identity"
    for bad_plan in ("plan", None, [1, 2]):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, bad_plan)
        assert exc.value.code == "identity"
    for bad_model in (None, "synthetic-qwen", {"name": MODEL_NAME}):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan.plan_bytes, model=bad_model)
        assert exc.value.code == "identity"
    for bad_policy in ("policy", "sha256:" + "0" * 63, None):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan.plan_bytes, policy=bad_policy)
        assert exc.value.code == "identity"
    for bad_runtime in ("runtime", 42):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan.plan_bytes, runtime=bad_runtime)
        assert exc.value.code == "identity"
    for bad_end in (25, "25.0", None, float("nan"), float("inf")):
        with pytest.raises(ccb.CommandBuilderError) as exc:
            _rebuild_section(bundle, plan.plan_bytes, end=bad_end)
        assert exc.value.code == "identity"
    # The selected route's nominal identity without the annotation
    # capability cannot build the trusted request.
    no_json = ModelIdentity(
        name=MODEL_NAME,
        adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT}),
    )
    with pytest.raises(ccb.CommandBuilderError) as exc:
        _rebuild_section(bundle, plan.plan_bytes, model=no_json)
    assert exc.value.code == "request"


def test_section_first_non_ordinary_interruption_preserved(tmp_path, monkeypatch):
    bundle, _built, plan, _plan_runtime, _plan_other, _orig, _der = _section_admitted(tmp_path)

    class ProbeInterruption(RuntimeError):
        pass

    def interrupt(*_args, **_kwargs):
        raise ProbeInterruption("first-non-ordinary-interruption")

    monkeypatch.setattr(cw, "_admit", interrupt)
    with pytest.raises(ProbeInterruption) as exc:
        _rebuild_section(bundle, plan.plan_bytes)
    assert str(exc.value) == "first-non-ordinary-interruption"
