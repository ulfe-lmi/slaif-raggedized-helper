"""Owned witnesses for the installed contextualize operator command (010).

The real normal CLI (``python -m slaif_raggedized_helper.cli
contextualize --resume --declaration FILE --job ID --deadline-seconds
N``) runs in fresh subprocesses over the Root pure component fixture
setup: a genuine approved synthetic original with its exactly verified
bundle, the shipped template v2 plan, the explicit private declaration
and the actual recording gateway on owned 127.0.0.1 loopback.  One
actual dispatch through the real CLI publishes the exact owned
artifact, and a fresh process verifies the same durable locator with
zero new calls.  The fixed content-free machine receipt and the closed
refusal vocabulary are witnessed with help/offline behavior, wrong
expected job, mismatched current scope or plan, output root rejection,
unavailable usage and a bounded retained refusal with honest observed
or unavailable transport and no implicit retry.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  Actual model executions stay unavailable.  Whole 010
PARTIAL and the representative baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
import types
from pathlib import Path

import pytest

from slaif_raggedized_helper import cli  # noqa: F401  # guarded import stays offline
from slaif_raggedized_helper import context_command
from slaif_raggedized_helper import context_resume as cr
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper.config import (
    GeneratorConfig,
    RaggedizedConfig,
    RouteCapabilities,
    RouteConfig,
)
from slaif_raggedized_helper.context_bundle_inputs import verified_bundle_inputs
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    ParentRequestBuilder,
    Sampling,
)
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.context_model_route import prepare_annotation_route
from test_contextualization_bundle_inputs import (
    GRANTS_OK,
    fixture as bundle_fixture,
    namespace,
)
from test_contextualization_owned_dispatch import _refusal_item
from test_contextualization_owned_reuse import (
    POLICY,
    POLICY_OTHER,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _message_item,
    _widest_source_fragment,
)
from test_parent_request_seam_composition import (
    GRANTS_NARROW,
    MODEL_NAME,
)

_DEADLINE_SECONDS = 20.0


def _closed_loopback_port() -> int:
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


def _run_cli(*args: str):
    """One real normal CLI invocation in a fresh process."""
    return subprocess.run(
        [sys.executable, "-B", "-m", "slaif_raggedized_helper.cli", *args],
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )


def _contextualize(declaration: str, job_id: str) -> subprocess.CompletedProcess:
    return _run_cli(
        "contextualize",
        "--resume",
        "--declaration", declaration,
        "--job", job_id,
        "--deadline-seconds", str(_DEADLINE_SECONDS),
    )


def _write_private(directory: Path, name: str, raw: bytes) -> str:
    dest = directory / name
    dest.write_bytes(raw)
    dest.chmod(0o600)
    return str(dest)


def _write_declaration(input_dir: Path, name: str, common: dict,
                       overrides: dict | None) -> str:
    doc = dict(common)
    doc.update(overrides or {})
    return _write_private(input_dir, name, json.dumps(doc).encode("utf-8"))


def _read_journal(root: str, plan_bytes: bytes) -> dict:
    handle = jobs.AnnotationJournal(root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


def _build_owned(base: Path) -> dict:
    """The Root pure component fixture's owned original and bundle."""
    home = base / "owned"
    home.mkdir(mode=0o700)
    original_root, bundle_root, bundle_id, revision, extraction, product = (
        bundle_fixture(home)
    )
    chunk = product.chunks[1]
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
        "chunk": chunk,
        "output": str(output),
        "journal": str(journal),
    }


def _finish_home(home: dict, base_url: str) -> dict:
    """The explicit private config, the admitted v2 plan and the
    declaration base fields over the owned home."""
    input_dir = home["input_dir"]
    route = RouteConfig(
        base_url=base_url,
        model=MODEL_NAME,
        timeout_seconds=5.0,
        capabilities=RouteCapabilities(json_mode=True),
    )
    config = RaggedizedConfig(
        schema_version=1,
        generator=GeneratorConfig(
            route=route,
            context_expected_tokens=2048,
            output_reserve_tokens=256,
            deadline_seconds=30.0,
            max_retries=0,
        ),
    )
    config_path = _write_private(
        input_dir, "config.json", config.model_dump_json().encode()
    )
    end = time.monotonic() + 25.0
    candidate = prepare_annotation_route("gateway", config, end=end,
                                         max_dispatches=2)
    with verified_bundle_inputs(
        home["original_root"],
        home["bundle_root"],
        home["bundle_id"],
        home["chunk"].chunk_id,
        grants=GRANTS_OK,
        restrictions=None,
        end=end,
    ) as admitted:
        generator = ParentRequestBuilder(
            admitted.registry,
            grants=admitted.grants,
            restrictions=admitted.restrictions,
            model=candidate.identity,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            instruction=ANNOTATION_INSTRUCTION_V1,
            sampling=Sampling(temperature=0.1),
            deadline_seconds=15.0,
        )
        built = generator.build_request(
            home["revision"].revision_id,
            home["extraction"].dependency.extraction_id,
            admitted.blocks,
            admitted.target,
        )
        plan = build_job_plan(
            built,
            admitted.target,
            template_id=ANNOTATION_TEMPLATE_ID_V1,
            policy=POLICY,
        )
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    parent_view = json.loads(plan.plan_bytes)["parent_view_fingerprint"]
    home["job_id"] = plan.job_id
    home["plan_path"] = plan_path
    home["decl_common"] = {
        "schema": 1,
        "mode": "gateway",
        "config": config_path,
        "paths": {
            "original": home["original_root"],
            "bundle": home["bundle_root"],
            "output": home["output"],
            "journal": home["journal"],
            "plan": plan_path,
        },
        "target": home["chunk"].chunk_id,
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
        "parent_view_fingerprint": parent_view,
        "bundle": home["bundle_id"],
    }
    return home


@pytest.fixture(scope="module")
def dead_home(tmp_path_factory) -> dict:
    """One owned home over a closed loopback route (zero-transport
    refusal witnesses)."""
    base = tmp_path_factory.mktemp("contextualize-cli-dead")
    home = _build_owned(base)
    return _finish_home(
        home, f"http://127.0.0.1:{_closed_loopback_port()}/v1"
    )


def test_contextualize_dispatch_publish_and_fresh_process_reuse(tmp_path, server):
    home = _build_owned(tmp_path)
    support = _widest_source_fragment(home["chunk"])
    srv = server(_completed_scenario([
        _message_item(
            "m_cli_canonical",
            _annotation_json(_grounded_context(support), [support.block_id]),
        )
    ]))
    _finish_home(home, f"{srv.url}/v1")
    declaration = _write_declaration(
        home["input_dir"], "attempt-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    output_root = home["output"]
    store_before = namespace(output_root)
    result = _contextualize(declaration, home["job_id"])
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
    # bound to the retained verified locator, and the store layout
    # gained the published member.
    envelope = _read_journal(
        home["journal"], Path(home["plan_path"]).read_bytes()
    )
    assert [event["state"]["status"] for event in envelope["events"]] == [
        "PENDING", "CLAIMED", "RUNNING", "COMPLETE",
    ]
    assert envelope["outputs"][0]["output"]["availability"] == "verified"
    assert envelope["outputs"][0]["output"]["ref"] == receipt["container_id"]
    assert namespace(output_root) != store_before
    # A fresh process verifies the same durable locator with zero new
    # calls: the recording gateway stays live and observes nothing.
    reuse = _contextualize(declaration, home["job_id"])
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


def test_contextualize_help_offline_and_argument_refusals():
    help_result = _run_cli("contextualize", "--help")
    assert help_result.returncode == 0
    for token in ("--resume", "--declaration", "--job", "--deadline-seconds"):
        assert token in help_result.stdout
    top = _run_cli("--help")
    assert top.returncode == 0
    assert "contextualize" in top.stdout
    # Argument refusals stay at the parser boundary: exit 2, no work.
    missing_resume = _run_cli(
        "contextualize",
        "--declaration", "/nonexistent/declaration.json",
        "--job", "sha256:" + "0" * 64,
        "--deadline-seconds", "20",
    )
    assert missing_resume.returncode == 2
    bad_job = _run_cli(
        "contextualize",
        "--resume",
        "--declaration", "/nonexistent/declaration.json",
        "--job", "not-a-digest",
        "--deadline-seconds", "20",
    )
    assert bad_job.returncode == 2
    for bad_deadline in ("31", "0", "inf", "nan", "abc"):
        result = _run_cli(
            "contextualize",
            "--resume",
            "--declaration", "/nonexistent/declaration.json",
            "--job", "sha256:" + "0" * 64,
            "--deadline-seconds", bad_deadline,
        )
        assert result.returncode == 2


def test_contextualize_wrong_expected_job_refused_without_transport(dead_home):
    declaration = _write_declaration(
        dead_home["input_dir"], "wrong-job.json", dead_home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _contextualize(declaration, "sha256:" + "0" * 64)
    assert result.returncode == 1
    assert result.stdout == ""
    assert "contextualize refused: declaration" in result.stderr
    assert not (Path(dead_home["journal"]) / jobs.JOURNAL_DIR).exists()


def test_contextualize_mismatched_current_controls_refused(dead_home):
    # A supplied current scope the verified bundle does not allow:
    # zero transport, fixed bundle refusal.
    narrow = {
        "schema_version": GRANTS_NARROW.schema_version,
        "corpora": list(GRANTS_NARROW.corpora),
        "versions": list(GRANTS_NARROW.versions),
        "labels": list(GRANTS_NARROW.labels),
    }
    declaration = _write_declaration(
        dead_home["input_dir"], "narrow-grants.json", dead_home["decl_common"],
        {"adapter_allowance": 1, "grants": narrow},
    )
    result = _contextualize(declaration, dead_home["job_id"])
    assert result.returncode == 1
    assert "contextualize refused: bundle" in result.stderr
    assert not (Path(dead_home["journal"]) / jobs.JOURNAL_DIR).exists()
    # A declared current policy or parent view that does not match the
    # bound plan: fixed declaration refusal before any owner opens.
    for name, key, value in (
        ("other-policy.json", "policy", POLICY_OTHER),
        ("other-view.json", "parent_view_fingerprint", "sha256:" + "1" * 64),
    ):
        mismatched = _write_declaration(
            dead_home["input_dir"], name, dead_home["decl_common"],
            {"adapter_allowance": 1, key: value},
        )
        result = _contextualize(mismatched, dead_home["job_id"])
        assert result.returncode == 1
        assert "contextualize refused: declaration" in result.stderr


def test_contextualize_output_root_rejection(dead_home):
    original_namespace = namespace(dead_home["original_root"])
    for name, output in (
        ("output-original.json", dead_home["original_root"]),
        ("output-bundle.json", dead_home["bundle_root"] + "/derived/v1"),
    ):
        paths = dict(dead_home["decl_common"]["paths"], output=output)
        declaration = _write_declaration(
            dead_home["input_dir"], name, dead_home["decl_common"],
            {"adapter_allowance": 1, "paths": paths},
        )
        result = _contextualize(declaration, dead_home["job_id"])
        assert result.returncode == 1
        assert "contextualize refused: output" in result.stderr
        assert not (Path(dead_home["journal"]) / jobs.JOURNAL_DIR).exists()
    # The source owners stay untouched by the refusal.
    assert namespace(dead_home["original_root"]) == original_namespace


def test_contextualize_retained_refusal_no_replay(tmp_path, server):
    home = _build_owned(tmp_path)
    srv = server(_completed_scenario([_refusal_item("m_cli_refusal")],
                                     usage=(100, 2)))
    _finish_home(home, f"{srv.url}/v1")
    declaration = _write_declaration(
        home["input_dir"], "refusal-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _contextualize(declaration, home["job_id"])
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "retained"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "REJECTED"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["adapter_invocations"] == 1
    assert receipt["usage"] == {
        "input_tokens": 100,
        "output_tokens": 2,
        "prefill_tokens": None,
        "cache_hit_tokens": None,
    }
    assert receipt["container_id"] is None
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
    # The terminal rejected job stays retained: no replay, no new call.
    retained = _contextualize(declaration, home["job_id"])
    assert retained.returncode == 0
    again = json.loads(retained.stdout)
    assert again["outcome"] == "retained"
    assert again["resume_path"] == "inspect"
    assert again["durable_status"] == "REJECTED"
    assert again["adapter_invocations"] == 0
    assert again["usage"] is None
    assert again["container_id"] is None
    assert again["boundary"]["remaining_dispatches"] == 2
    assert srv.count("/v1/responses") == 1


def test_contextualize_unavailable_usage_stays_null(tmp_path, server):
    home = _build_owned(tmp_path)
    support = _widest_source_fragment(home["chunk"])

    def scenario(handler, _record) -> None:
        # A completed accepted result with no usage block: the counters
        # are genuinely unavailable, never invented as zero.
        handler._send_json(
            200,
            {
                "id": "resp_cli_no_usage",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": MODEL_NAME,
                "output": [_message_item(
                    "m_cli_no_usage",
                    _annotation_json(_grounded_context(support),
                                     [support.block_id]),
                )],
            },
        )

    srv = server(scenario)
    _finish_home(home, f"{srv.url}/v1")
    declaration = _write_declaration(
        home["input_dir"], "no-usage-1.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    result = _contextualize(declaration, home["job_id"])
    assert result.returncode == 0
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == "complete"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "COMPLETE"
    assert receipt["adapter_invocations"] == 1
    assert receipt["usage"] is None
    assert receipt["boundary"]["attempted_model_calls"] == 1
    assert srv.count("/v1/responses") == 1


def _patch_fresh_close(monkeypatch, fault):
    """Fail the command's own fresh output store close after the
    real release; the existing-only read stores keep the real
    close."""
    original = derived_store.Store.close

    def close(self):
        original(self)
        if not self._existing:
            raise fault

    monkeypatch.setattr(derived_store.Store, "close", close)


def _completed_home(tmp_path, server, message_id, name):
    """One live loopback owned home with a completed accepted
    scenario and its one-dispatch declaration."""
    home = _build_owned(tmp_path)
    support = _widest_source_fragment(home["chunk"])
    srv = server(_completed_scenario([
        _message_item(
            message_id,
            _annotation_json(_grounded_context(support), [support.block_id]),
        )
    ]))
    _finish_home(home, f"{srv.url}/v1")
    declaration = _write_declaration(
        home["input_dir"], name, home["decl_common"],
        {"adapter_allowance": 1},
    )
    return home, declaration


def test_contextualize_ordinary_output_close_issue_exit(tmp_path, server,
                                                        capsys, monkeypatch):
    home, declaration = _completed_home(tmp_path, server, "m_cli_close",
                                        "close-1.json")
    _patch_fresh_close(monkeypatch, OSError("close fault"))
    exit_code = context_command.run_command(
        declaration, home["job_id"], _DEADLINE_SECONDS
    )
    assert exit_code == 1
    out, err = capsys.readouterr()
    # The last verified state and the available route/usage facts stay
    # retained in the fixed machine receipt through the ordinary close
    # fault, with the genuine incomplete cleanup visible.
    receipt = json.loads(out)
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
    assert receipt["outer_end_expired"] is False
    assert receipt["cleanup"] == "pending"
    assert receipt["boundary"]["attempted_model_calls"] == 1
    assert "contextualize refused: store" in err
    assert "cleanup=pending" in err
    # The verified terminal state is preserved through the refusal.
    envelope = _read_journal(
        home["journal"], Path(home["plan_path"]).read_bytes()
    )
    assert envelope["events"][-1]["state"]["status"] == "COMPLETE"


def test_contextualize_new_close_interruption_inside_prior_handler(tmp_path,
                                                                   server,
                                                                   monkeypatch):
    home, declaration = _completed_home(tmp_path, server, "m_cli_marker",
                                        "marker-1.json")
    marker = BaseException("close interruption")
    _patch_fresh_close(monkeypatch, marker)
    try:
        raise KeyboardInterrupt()
    except KeyboardInterrupt:
        # The caller's own handled interruption is in flight while the
        # command's new close interruption occurs: the new
        # interruption keeps its own identity, and nothing is
        # swallowed or fabricated clean.
        with pytest.raises(BaseException) as excinfo:
            context_command.run_command(
                declaration, home["job_id"], _DEADLINE_SECONDS
            )
    assert excinfo.value is marker


class _Control(BaseException):
    """A non-ordinary release fault sentinel."""


def test_contextualize_body_interruption_identity_preserved(tmp_path,
                                                            monkeypatch):
    body_ki = KeyboardInterrupt()

    def generate(self, request):
        raise body_ki

    monkeypatch.setattr(cr._ObservedGenerator, "generate", generate)
    # (a) A clean release keeps the body interruption's identity over
    # the later ordinary path.
    home = _build_owned(tmp_path)
    _finish_home(home, f"http://127.0.0.1:{_closed_loopback_port()}/v1")
    declaration = _write_declaration(
        home["input_dir"], "body-ki.json", home["decl_common"],
        {"adapter_allowance": 1},
    )
    with pytest.raises(KeyboardInterrupt) as excinfo:
        context_command.run_command(
            declaration, home["job_id"], _DEADLINE_SECONDS
        )
    assert excinfo.value is body_ki
    # The interrupted dispatch stays retained at the last committed
    # durable state; no replay is promised.
    envelope = _read_journal(
        home["journal"], Path(home["plan_path"]).read_bytes()
    )
    assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    # (b) A later non-ordinary release fault still keeps the first
    # non-ordinary body interruption's identity.
    base2 = tmp_path / "second"
    base2.mkdir(mode=0o700)
    second = _build_owned(base2)
    _finish_home(second, f"http://127.0.0.1:{_closed_loopback_port()}/v1")
    declaration2 = _write_declaration(
        second["input_dir"], "body-ki.json", second["decl_common"],
        {"adapter_allowance": 1},
    )
    _patch_fresh_close(monkeypatch, _Control())
    with pytest.raises(KeyboardInterrupt) as excinfo2:
        context_command.run_command(
            declaration2, second["job_id"], _DEADLINE_SECONDS
        )
    assert excinfo2.value is body_ki


def test_contextualize_root_identity_admission(dead_home, tmp_path):
    original_namespace = namespace(dead_home["original_root"])
    # An alias of the read root's existing identity (a distinct lexical
    # path) is refused as the writable output before writable creation
    # or transport, independent of path string identity.
    alias = tmp_path / "original-alias"
    alias.symlink_to(dead_home["original_root"])
    for name, output in (
        ("alias-output.json", str(alias)),
        ("absent-output.json", str(dead_home["home"] / "absent-output")),
    ):
        paths = dict(dead_home["decl_common"]["paths"], output=output)
        declaration = _write_declaration(
            dead_home["input_dir"], name, dead_home["decl_common"],
            {"adapter_allowance": 1, "paths": paths},
        )
        result = _contextualize(declaration, dead_home["job_id"])
        assert result.returncode == 1
        assert "contextualize refused: output" in result.stderr
        assert not (Path(dead_home["journal"]) / jobs.JOURNAL_DIR).exists()
    # The source owners stay untouched by the refusals.
    assert namespace(dead_home["original_root"]) == original_namespace


def test_contextualize_final_read_deadline_retains_last_facts(tmp_path,
                                                              server, capsys,
                                                              monkeypatch):
    home, declaration = _completed_home(tmp_path, server, "m_cli_final",
                                        "final-1.json")
    calls = []

    def late_now():
        calls.append(time.monotonic())
        if len(calls) < 6:
            return time.monotonic()
        return time.monotonic() + 1000.0

    monkeypatch.setattr(cr, "_now", late_now)
    exit_code = context_command.run_command(
        declaration, home["job_id"], _DEADLINE_SECONDS
    )
    # The dispatch path observes the single caller end exactly six
    # times: the entry, the attempt entry, the attempt start, the
    # actual-success publish gate, the post-operation check and the
    # final read's own expiry flag; the final read is the last one.
    assert len(calls) == 6
    assert exit_code == 1
    out, err = capsys.readouterr()
    # The last verified state and available route/usage facts stay
    # retained under the bounded deadline issue.
    receipt = json.loads(out)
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
    assert receipt["outer_end_expired"] is True
    assert receipt["cleanup"] == "clean"
    assert "contextualize refused: deadline" in err
    # The verified terminal state is preserved on disk.
    envelope = _read_journal(
        home["journal"], Path(home["plan_path"]).read_bytes()
    )
    assert envelope["events"][-1]["state"]["status"] == "COMPLETE"


def test_contextualize_normal_release_crossing_end_issue_exit(tmp_path,
                                                              server, capsys,
                                                              monkeypatch):
    home, declaration = _completed_home(tmp_path, server, "m_cli_cross",
                                        "cross-1.json")

    class _Clock:
        def __init__(self):
            self.calls = 0

        def monotonic(self):
            self.calls += 1
            now = time.monotonic()
            return now if self.calls < 4 else now + 1000.0

    clock = _Clock()
    monkeypatch.setattr(
        context_command, "time", types.SimpleNamespace(monotonic=clock.monotonic)
    )
    exit_code = context_command.run_command(
        declaration, home["job_id"], _DEADLINE_SECONDS
    )
    # The command's own end checks: entry, after declaration capture,
    # after root admission, and the final success check.
    assert clock.calls == 4
    assert exit_code == 1
    out, err = capsys.readouterr()
    receipt = json.loads(out)
    assert receipt["outcome"] == "complete"
    assert receipt["resume_path"] == "dispatch"
    assert receipt["durable_status"] == "COMPLETE"
    assert receipt["container_id"] is not None
    assert receipt["adapter_invocations"] == 1
    assert receipt["outer_end_expired"] is False
    assert receipt["cleanup"] == "clean"
    assert "contextualize refused: deadline" in err


def test_contextualize_refused_read_owner_release_marks_cleanup_pending(
        tmp_path, capsys, monkeypatch):
    """A real refused read-owner release is incomplete cleanup: the
    intact receipt keeps the last verified state and the fixed bundle
    issue is returned with the genuine pending state."""
    home = _build_owned(tmp_path)
    _finish_home(home, f"http://127.0.0.1:{_closed_loopback_port()}/v1")
    declaration = _write_declaration(
        home["input_dir"], "read-owner-1.json", home["decl_common"],
        {"adapter_allowance": 0},
    )
    original_close = derived_store.Store.close

    def close(self):
        original_close(self)
        if self._existing:
            raise derived_store.StoreError("close fault")

    monkeypatch.setattr(derived_store.Store, "close", close)
    exit_code = context_command.run_command(
        declaration, home["job_id"], _DEADLINE_SECONDS
    )
    assert exit_code == 1
    out, err = capsys.readouterr()
    receipt = json.loads(out)
    assert receipt["outcome"] == "retained"
    assert receipt["resume_path"] == "inspect"
    assert receipt["durable_status"] == "PENDING"
    assert receipt["job_id"] == home["job_id"]
    assert receipt["container_id"] is None
    assert receipt["adapter_invocations"] == 0
    assert receipt["actual_model_executions"] == "unavailable"
    assert receipt["usage"] is None
    assert receipt["cleanup"] == "pending"
    assert "contextualize refused: bundle" in err
    assert "cleanup=pending" in err
