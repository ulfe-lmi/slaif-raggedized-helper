"""Synthetic whole-parent template approval checks at private startup."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import context_bundle_inputs, jobs
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority
from slaif_raggedized_helper import private_online_serving_job_inputs as job_inputs
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper.context_order_labels import ANNOTATION_TEMPLATE_ID_V2

from test_annotation_command_template import build, v2_plan
from test_private_online_serving_annotation_authority import _approved_file, _document, _wire
from test_private_online_serving_job_inputs import app_data, approved_batch, declaration, dual
from test_private_online_serving_owner_inventory import TEMPLATE_ID, _annotation_calls

__all__ = ["app_data", "approved_batch", "declaration", "dual"]


@pytest.mark.parametrize(("approved_template", "row_versions", "inconsistency", "rebuild"), [
    pytest.param(TEMPLATE_ID, (1, 1), None, True, id="v1-matching"),
    pytest.param(ANNOTATION_TEMPLATE_ID_V2, (2, 2), None, True, id="v2-matching"),
    pytest.param(TEMPLATE_ID, (2, 2), None, False, id="v1-approval-v2-rows"),
    pytest.param(ANNOTATION_TEMPLATE_ID_V2, (1, 1), None, False, id="v2-approval-v1-rows"),
    pytest.param(TEMPLATE_ID, (1, 2), None, False, id="v1-mixed"),
    pytest.param(ANNOTATION_TEMPLATE_ID_V2, (2, 1), None, False, id="v2-mixed"),
    pytest.param(
        ANNOTATION_TEMPLATE_ID_V2, (2, 2), "instruction", False, id="v2-wrong-instruction",
    ),
    pytest.param(ANNOTATION_TEMPLATE_ID_V2, (2, 2), "model", False, id="v2-wrong-model"),
])
def test_approved_pair_precedes_journal_and_rebuild(
    tmp_path, approved_batch, dual, monkeypatch, approved_template, row_versions,
    inconsistency, rebuild,
):
    prepared, references = approved_batch
    path, pin = _approved_file(tmp_path, _wire(_document(template_id=approved_template)))
    approved = authority.read_approved_serving_annotation_authority(path, pin, prepared.startup_end)
    assert approved is not None and approved.template_id == approved_template
    updated = []
    calls_before = _annotation_calls({"d": dual})
    for index, (reference, version) in enumerate(zip(references, row_versions, strict=True)):
        declaration_data = json.loads(Path(reference.declaration_path).read_bytes())
        plan_path = Path(declaration_data["paths"]["plan"])
        raw = plan_path.read_bytes()
        if version == 2:
            with context_bundle_inputs.verified_bundle_inputs(
                prepared.roots.originals, prepared.roots.derived,
                reference.bundle_id, reference.chunk_id, grants=approved.grants,
                restrictions=approved.restrictions, end=prepared.startup_end,
            ) as bundle:
                raw = v2_plan(bundle, reference.model, approved.policy, approved.runtime).plan_bytes
        if index == 1 and inconsistency == "instruction":
            plan = jobs._plan(raw)
            plan["instruction_sha256"] = "sha256:" + "f" * 64
            raw = jobs._json(plan)
        if index == 1 and inconsistency == "model":
            reference = replace(reference, model=reference.model.model_copy(
                update={"name": "different-synthetic-model"},
            ))
        plan_path.write_bytes(raw)
        updated.append(replace(
            reference, plan_sha256=sha256(raw).hexdigest(), job_id=jobs.make_spec(raw).job_id,
        ))

    events = []
    bundles = []
    check_roots = inventory._check_journal_roots
    rebuild_command = inventory.command_builder.rebuild_command

    def track_roots(*args):
        events.append("journal")
        return check_roots(*args)

    def track_rebuild(bundle, *args, **kwargs):
        events.append("rebuild")
        bundles.append(bundle)
        assert kwargs["template_id"] == approved_template
        return rebuild_command(bundle, *args, **kwargs)

    monkeypatch.setattr(inventory, "_check_journal_roots", track_roots)
    monkeypatch.setattr(inventory.command_builder, "rebuild_command", track_rebuild)

    def prepare():
        return job_inputs.prepare_serving_job_inventory(
            prepared, tuple(updated), grants=approved.grants, restrictions=approved.restrictions,
            template_id=approved.template_id, policy=approved.policy, runtime=approved.runtime,
        )

    if rebuild:
        owners = prepare().owners
        assert len(owners) == len(references) == 2
        assert events == ["journal", "rebuild", "rebuild"]
        effort = "none" if approved_template == ANNOTATION_TEMPLATE_ID_V2 else None
        for owner, bundle, reference in zip(owners, bundles, updated, strict=True):
            assert owner.chunk_id == reference.chunk_id
            assert jobs.make_spec(owner.plan_bytes).job_id == reference.job_id
            assert build(bundle, owner.builder).request.reasoning_effort == effort
    else:
        with pytest.raises(job_inputs.ServingJobInputsRefused):
            prepare()
        assert events == (["journal", "rebuild", "rebuild"] if inconsistency == "model" else [])
    assert _annotation_calls({"d": dual}) == calls_before


@pytest.mark.parametrize("template_id", [None, [], "context-annotation-template-v3",
                                         ANNOTATION_TEMPLATE_ID_V2 + " "])
def test_authority_refuses_malformed_or_unknown_template(tmp_path, template_id):
    path, pin = _approved_file(tmp_path, _wire(_document(template_id=template_id)))
    assert authority.read_approved_serving_annotation_authority(path, pin, monotonic() + 10) is None


def test_v2_authority_refuses_stale_pin(tmp_path):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    Path(path).write_bytes(_wire(_document(template_id=ANNOTATION_TEMPLATE_ID_V2)))
    assert authority.read_approved_serving_annotation_authority(path, pin, monotonic() + 10) is None
