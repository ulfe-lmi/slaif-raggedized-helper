"""Owned witnesses for the section construction of the installed
contextualize operator command (010).

The real normal CLI (``python -m slaif_raggedized_helper.cli
contextualize --resume --construction section_plus_references
--declaration FILE --job ID --deadline-seconds N``) runs in fresh
subprocesses over the Root pure component fixture setup: a genuine
approved synthetic original with its exactly verified bundle, the
shipped template v3 section plan, the explicit private schema 2
declaration and the actual recording gateway on owned 127.0.0.1
loopback.  The default parent overflow (87,308 source bytes) carries
the actual admitted section (12,392 bytes) and one explicit original
reference.  One actual dispatch through the real CLI publishes the
accepted support, and a fresh process verifies the same resulting
locator at zero adapter allowance.  Outside-view support takes the
retained raw-only path.  An ambiguous response keeps
UNKNOWN_COMPLETION with the actual usage absence staying null, and a
later inspect makes no new transport even with allowance to call.
Cross-version declarations or plans refuse before journal or
transport.  The omitted selection and the explicit ``whole_parent``
stay on the existing v2 route with its stable flags and fixed
content-free machine receipt.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  Actual model executions stay unavailable.  Whole 010
PARTIAL and the representative baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper.config import GeneratorConfig, RaggedizedConfig
from slaif_raggedized_helper.context_artifacts import decode_accepted
from slaif_raggedized_helper.context_bundle_inputs import verified_bundle_inputs
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    ParentRequestBuilder,
    Sampling,
)
from slaif_raggedized_helper.context_job_plan import build_section_job_plan
from slaif_raggedized_helper.context_model_route import prepare_annotation_route
import test_contextualization_bundle_inputs as bundle_inputs
from test_contextualize_cli import (
    _DEADLINE_SECONDS,
    _build_owned,
    _closed_loopback_port,
    _finish_home,
    _read_journal,
    _run_cli,
    _write_declaration,
    _write_private,
)
from test_contextualization_owned_reuse import (
    _annotation_json as v2_annotation_json,
    _completed_scenario as v2_completed_scenario,
    _grounded_context as v2_grounded_context,
    _message_item as v2_message_item,
    _widest_source_fragment,
)
from test_contextualization_section_request import DOC_REQ, block_by_prefix
from test_contextualization_section_resume import (
    POLICY,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _message_item,
)
from test_parent_request_seam_composition import make_generator
from test_contextualization_bundle_inputs import namespace


def _split_fixture_paragraph(line: str) -> str:
    words = line.split()
    if len(words) <= 400:
        return line
    return "\n\n".join(
        " ".join(words[index:index + 400]).rstrip(".") + "."
        for index in range(0, len(words), 400)
    )


def _section_source() -> str:
    """The default parent overflow of the admitted synthetic guide."""
    return "\n".join(
        _split_fixture_paragraph(line) for line in DOC_REQ.split("\n")
    )


def _section_contextualize(declaration: str, job_id: str) -> subprocess.CompletedProcess:
    """One real normal CLI invocation on the explicit section entry."""
    return _run_cli(
        "contextualize",
        "--resume",
        "--construction", "section_plus_references",
        "--declaration", declaration,
        "--job", job_id,
        "--deadline-seconds", str(_DEADLINE_SECONDS),
    )


def _build_section_home(base: Path) -> dict:
    """The default parent-overflow owned original and its verified
    bundle: one actual admitted section, the explicit reference and
    the actual admitted blocks read while the bundle input is held."""
    home = base / "owned-section"
    home.mkdir(mode=0o700)
    source = _section_source()
    with patch.object(bundle_inputs, "RAW", source):
        original_root, bundle_root, bundle_id, revision, extraction, created = (
            bundle_inputs.fixture(home)
        )
    target, = [chunk for chunk in created.chunks
               if "warmup pre-step" in chunk.text]
    end = time.monotonic() + 25.0
    with verified_bundle_inputs(
        original_root,
        bundle_root,
        bundle_id,
        target.chunk_id,
        grants=bundle_inputs.GRANTS_OK,
        restrictions=None,
        end=end,
    ) as admitted:
        note = block_by_prefix(admitted.blocks, "See the [warmup pre-step]")
        warm = block_by_prefix(admitted.blocks, '<a id="warmup">')
        hidden = block_by_prefix(admitted.blocks, "fill0000")
    input_dir = home / "input"
    input_dir.mkdir(mode=0o700)
    output = home / "context-output"
    output.mkdir(mode=0o700)
    journal = home / "journal"
    journal.mkdir(mode=0o700)
    return {
        "home": home,
        "input_dir": input_dir,
        "original_root": original_root,
        "bundle_root": bundle_root,
        "bundle_id": bundle_id,
        "revision": revision,
        "extraction": extraction,
        "target": target,
        "note": note,
        "warm": warm,
        "hidden": hidden,
        "output": str(output),
        "journal": str(journal),
        "source_bytes": len(source.encode("utf-8")),
    }


def _finish_section_home(home: dict, base_url: str) -> dict:
    """The explicit private config, the admitted v3 section plan and
    the schema 2 declaration base fields over the owned home."""
    input_dir = home["input_dir"]
    _, route = make_generator(base_url)
    config = RaggedizedConfig(
        schema_version=1,
        generator=GeneratorConfig(
            route=route,
            context_expected_tokens=8192,
            output_reserve_tokens=256,
            deadline_seconds=30.0,
            max_retries=0,
        ),
    )
    config_path = _write_private(
        input_dir, "config.json", config.model_dump_json().encode()
    )
    end = time.monotonic() + 25.0
    selected = prepare_annotation_route("gateway", config, end=end,
                                        max_dispatches=2)
    with verified_bundle_inputs(
        home["original_root"],
        home["bundle_root"],
        home["bundle_id"],
        home["target"].chunk_id,
        grants=bundle_inputs.GRANTS_OK,
        restrictions=None,
        end=end,
    ) as admitted:
        builder = ParentRequestBuilder(
            admitted.registry,
            grants=admitted.grants,
            restrictions=admitted.restrictions,
            model=selected.identity,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            instruction=ANNOTATION_INSTRUCTION_V1,
            sampling=Sampling(temperature=0.1),
            deadline_seconds=20.0,
        )
        built = builder.build_adapted_request(
            admitted.revision,
            home["revision"].revision_id,
            home["extraction"].dependency.extraction_id,
            admitted.blocks,
            admitted.target,
        )
        plan = build_section_job_plan(
            built,
            admitted.target,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            policy=POLICY,
        )
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    home["job_id"] = plan.job_id
    home["plan_path"] = plan_path
    home["section_fingerprint"] = built.section.fingerprint
    home["section_bytes"] = built.section.serialization_bytes
    home["decl_common"] = {
        "schema": 2,
        "construction": "section_plus_references",
        "mode": "gateway",
        "config": config_path,
        "paths": {
            "original": home["original_root"],
            "bundle": home["bundle_root"],
            "output": home["output"],
            "journal": home["journal"],
            "plan": plan_path,
        },
        "bundle": home["bundle_id"],
        "section_view_fingerprint": built.section.fingerprint,
        "target": home["target"].chunk_id,
        "policy": POLICY,
        "runtime": None,
        "grants": {
            "schema_version": 1,
            "corpora": ["fixture"],
            "versions": ["v1"],
            "labels": ["typed"],
        },
        "restrictions": None,
        "transport_allowance": 2,
    }
    return home


@pytest.fixture(scope="module")
def dead_section_home(tmp_path_factory) -> dict:
    """One owned section home over a closed loopback route (the
    zero-transport refusal witnesses)."""
    base = tmp_path_factory.mktemp("contextualize-section-cli-dead")
    home = _build_section_home(base)
    return _finish_section_home(
        home, f"http://127.0.0.1:{_closed_loopback_port()}"
    )


def test_section_cli_dispatch_publish_and_fresh_process_reuse(tmp_path, server):
    home = _build_section_home(tmp_path)
    srv = server(_completed_scenario([
        _message_item(
            "m_section_cli_canonical",
            _annotation_json(_grounded_context(home["note"]),
                             [home["note"].block_id, home["warm"].block_id]),
        )
    ]))
    _finish_section_home(home, srv.url)
    # The default parent overflow and the actual admitted section.
    assert home["source_bytes"] == 87308
    assert home["section_bytes"] == 12392
    declaration = _write_declaration(
        home["input_dir"], "attempt-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    output_root = home["output"]
    store_before = namespace(output_root)
    result = _section_contextualize(declaration, home["job_id"])
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "complete"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "COMPLETE"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["container_id"] is not None
    assert receipt["container_id"].startswith("sha256:")
    assert receipt["adapter_invocations"] == 1
    assert receipt["actual_model_executions"] == "unavailable"
    assert receipt["usage"] == {
        "input_tokens": 111,
        "output_tokens": 6,
        "prefill_tokens": None,
        "cache_hit_tokens": None,
    }
    assert receipt["outer_end_expired"] is False
    assert receipt["cleanup"] == "clean"
    assert receipt["boundary"] == {
        "attempted_template_work": 0,
        "attempted_model_calls": 1,
        "pre_dispatch_failures": 0,
        "known_responses": 1,
        "ambiguous_dispatches": 0,
        "remaining_dispatches": 1,
    }
    # One actual owned loopback call through the real normal CLI.
    assert srv.paths == ["/v1/responses"]
    # The exact owned artifact publication: the terminal COMPLETE is
    # bound to the retained verified locator, and the accepted support
    # carries the explicit original reference and the admitted section
    # view fingerprint.
    envelope = _read_journal(
        home["journal"], Path(home["plan_path"]).read_bytes()
    )
    assert [event["state"]["status"] for event in envelope["events"]] == [
        "PENDING", "CLAIMED", "RUNNING", "COMPLETE",
    ]
    assert envelope["outputs"][0]["output"]["availability"] == "verified"
    assert envelope["outputs"][0]["output"]["ref"] == receipt["container_id"]
    assert namespace(output_root) != store_before
    with derived_store.Store(output_root) as owned:
        accepted = decode_accepted(
            owned.load(receipt["container_id"][7:]).members[0].data
        )
    assert accepted.support_block_ids == (
        home["note"].block_id, home["warm"].block_id
    )
    assert accepted.original_view_fingerprint == home["section_fingerprint"]
    # A fresh process verifies the same resulting locator at zero
    # adapter allowance: the recording gateway stays live and observes
    # nothing new.
    reuse_declaration = _write_declaration(
        home["input_dir"], "attempt-2.json", home["decl_common"],
        {"adapter_allowance": 0},
    )
    reuse = _section_contextualize(reuse_declaration, home["job_id"])
    assert reuse.returncode == 0
    again = json.loads(reuse.stdout)
    assert again["outcome"] == "complete"
    assert again["resume_path"] == "reuse"
    assert again["durable_status"] == "COMPLETE"
    assert again["job_id"] == home["job_id"]
    assert again["container_id"] == receipt["container_id"]
    assert again["adapter_invocations"] == 0
    assert again["usage"] is None
    assert again["cleanup"] == "clean"
    assert again["boundary"] == {
        "attempted_template_work": 0,
        "attempted_model_calls": 0,
        "pre_dispatch_failures": 0,
        "known_responses": 0,
        "ambiguous_dispatches": 0,
        "remaining_dispatches": 2,
    }
    assert srv.paths == ["/v1/responses"]


def test_section_cli_outside_view_support_retained_raw_only(tmp_path, server):
    home = _build_section_home(tmp_path)
    srv = server(_completed_scenario([
        _message_item(
            "m_section_cli_hidden",
            _annotation_json(_grounded_context(home["note"]),
                             [home["note"].block_id, home["hidden"].block_id]),
        )
    ]))
    _finish_section_home(home, srv.url)
    declaration = _write_declaration(
        home["input_dir"], "hidden-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _section_contextualize(declaration, home["job_id"])
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "retained"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "REJECTED"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["container_id"] is None
    assert receipt["adapter_invocations"] == 1
    assert receipt["usage"] == {
        "input_tokens": 111,
        "output_tokens": 6,
        "prefill_tokens": None,
        "cache_hit_tokens": None,
    }
    assert receipt["cleanup"] == "clean"
    assert receipt["boundary"] == {
        "attempted_template_work": 0,
        "attempted_model_calls": 1,
        "pre_dispatch_failures": 0,
        "known_responses": 1,
        "ambiguous_dispatches": 0,
        "remaining_dispatches": 1,
    }
    assert srv.count("/v1/responses") == 1
    # The same-parent block outside the admitted view takes the
    # retained raw-only path: the later inspect makes no new transport
    # even with allowance to call.
    inspect_declaration = _write_declaration(
        home["input_dir"], "hidden-2.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    inspect = _section_contextualize(inspect_declaration, home["job_id"])
    assert inspect.returncode == 0
    again = json.loads(inspect.stdout)
    assert again["outcome"] == "retained"
    assert again["resume_path"] == "inspect"
    assert again["durable_status"] == "REJECTED"
    assert again["container_id"] is None
    assert again["adapter_invocations"] == 0
    assert again["usage"] is None
    assert srv.count("/v1/responses") == 1


def test_section_cli_ambiguous_response_unknown_completion_no_new_transport(
        tmp_path, server):
    home = _build_section_home(tmp_path)

    def scenario(handler, _record) -> None:
        # One ambiguous dispatch: the connection is accepted and
        # closed before any response header.
        handler._accept_then_close()

    srv = server(scenario)
    _finish_section_home(home, srv.url)
    declaration = _write_declaration(
        home["input_dir"], "ambiguous-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _section_contextualize(declaration, home["job_id"])
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "retained"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "UNKNOWN_COMPLETION"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["container_id"] is None
    assert receipt["adapter_invocations"] == 1
    # The actual usage absence stays null, never invented as zero.
    assert receipt["usage"] is None
    assert receipt["cleanup"] == "clean"
    assert receipt["boundary"] == {
        "attempted_template_work": 0,
        "attempted_model_calls": 1,
        "pre_dispatch_failures": 0,
        "known_responses": 0,
        "ambiguous_dispatches": 1,
        "remaining_dispatches": 1,
    }
    assert srv.count("/v1/responses") == 1
    # The later inspect can make no new transport even with allowance
    # to call: the recording gateway stays at exactly one request.
    inspect_declaration = _write_declaration(
        home["input_dir"], "ambiguous-2.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    inspect = _section_contextualize(inspect_declaration, home["job_id"])
    assert inspect.returncode == 0
    again = json.loads(inspect.stdout)
    assert again["outcome"] == "retained"
    assert again["resume_path"] == "inspect"
    assert again["durable_status"] == "UNKNOWN_COMPLETION"
    assert again["container_id"] is None
    assert again["adapter_invocations"] == 0
    assert again["usage"] is None
    assert srv.count("/v1/responses") == 1


def test_section_cli_cross_version_refused_before_journal_or_transport(
        dead_section_home):
    # (a) The schema 2 section declaration under the omitted default
    # selection: the v2 loader refuses it before journal or transport.
    default_selection = _write_declaration(
        dead_section_home["input_dir"], "default-selection.json",
        dead_section_home["decl_common"], {"adapter_allowance": 1},
    )
    result = _run_cli(
        "contextualize",
        "--resume",
        "--declaration", default_selection,
        "--job", dead_section_home["job_id"],
        "--deadline-seconds", str(_DEADLINE_SECONDS),
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert "contextualize refused: declaration" in result.stderr
    assert not (Path(dead_section_home["journal"]) / jobs.JOURNAL_DIR).exists()
    # (b) The schema 1 declaration under the existing section
    # selection: the section loader refuses the cross-version
    # declaration before journal or transport.
    schema_one = dict(
        dead_section_home["decl_common"],
        schema=1,
        parent_view_fingerprint="sha256:" + "1" * 64,
    )
    del schema_one["construction"]
    del schema_one["section_view_fingerprint"]
    schema_one_declaration = _write_declaration(
        dead_section_home["input_dir"], "schema-one.json", schema_one,
        {"adapter_allowance": 1},
    )
    result = _section_contextualize(
        schema_one_declaration, dead_section_home["job_id"]
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert "contextualize refused: declaration" in result.stderr
    assert not (Path(dead_section_home["journal"]) / jobs.JOURNAL_DIR).exists()


def test_section_cli_omitted_and_explicit_whole_parent_stay_v2(
        tmp_path, server):
    home = _build_owned(tmp_path)
    support = _widest_source_fragment(home["chunk"])
    srv = server(v2_completed_scenario([
        v2_message_item(
            "m_section_cli_v2",
            v2_annotation_json(v2_grounded_context(support),
                               [support.block_id]),
        )
    ]))
    _finish_home(home, f"{srv.url}/v1")
    # The omitted selection keeps the existing v2 route: one real
    # dispatch publishes the durable locator.
    declaration = _write_declaration(
        home["input_dir"], "v2-omitted.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _run_cli(
        "contextualize",
        "--resume",
        "--declaration", declaration,
        "--job", home["job_id"],
        "--deadline-seconds", str(_DEADLINE_SECONDS),
    )
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "complete"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "COMPLETE"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["container_id"] is not None
    assert receipt["adapter_invocations"] == 1
    assert receipt["actual_model_executions"] == "unavailable"
    assert receipt["usage"] == {
        "input_tokens": 111,
        "output_tokens": 6,
        "prefill_tokens": None,
        "cache_hit_tokens": None,
    }
    assert receipt["boundary"]["attempted_model_calls"] == 1
    assert srv.paths == ["/v1/responses"]
    # The explicit whole_parent selection stays on the same v2 route:
    # the fresh process reuses the durable locator with zero new calls.
    reuse = _run_cli(
        "contextualize",
        "--resume",
        "--construction", "whole_parent",
        "--declaration", declaration,
        "--job", home["job_id"],
        "--deadline-seconds", str(_DEADLINE_SECONDS),
    )
    assert reuse.returncode == 0
    again = json.loads(reuse.stdout)
    assert again["outcome"] == "complete"
    assert again["resume_path"] == "reuse"
    assert again["durable_status"] == "COMPLETE"
    assert again["job_id"] == home["job_id"]
    assert again["container_id"] == receipt["container_id"]
    assert again["adapter_invocations"] == 0
    assert again["usage"] is None
    assert again["cleanup"] == "clean"
    assert again["boundary"] == {
        "attempted_template_work": 0,
        "attempted_model_calls": 0,
        "pre_dispatch_failures": 0,
        "known_responses": 0,
        "ambiguous_dispatches": 0,
        "remaining_dispatches": 2,
    }
    assert srv.paths == ["/v1/responses"]
    # The explicit selection is documented on the normal entry, and the
    # stable v2 default flags keep their contract.
    help_result = _run_cli("contextualize", "--help")
    assert help_result.returncode == 0
    for token in ("--construction", "--resume", "--declaration",
                  "--job", "--deadline-seconds"):
        assert token in help_result.stdout
    top = _run_cli("--help")
    assert top.returncode == 0
    assert "contextualize" in top.stdout
