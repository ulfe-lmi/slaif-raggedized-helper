"""Approved synthetic files and typed startup supply before serving work."""

from dataclasses import replace
from inspect import signature
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_online_serving_gateway as gateway
from slaif_raggedized_helper import private_online_serving_gateway_budget as budget_builder
from slaif_raggedized_helper import private_online_serving_gateway_current_file as current_file
from slaif_raggedized_helper import private_online_serving_launch as launch
from slaif_raggedized_helper import private_online_serving_operator_supply as supply
from slaif_raggedized_helper import private_online_serving_rerank_attachment as attachment
from slaif_raggedized_helper import private_online_serving_rerank_current_file as rerank_current
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import rerank_local_transport as transport
from slaif_raggedized_helper import rerank_profile_readiness as readiness
from slaif_raggedized_helper.schema import CompletionOutcome

import test_gateway_rendered_budget_witness as wire
from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
import test_private_online_serving_gateway as gateway_fixture
import test_private_online_serving_gateway_current_file as current_fixture
import test_private_online_serving_job_batch_file as batch_fixture
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
import test_private_online_serving_operator_resources as operator_fixture
import test_private_online_serving_rerank_current_file as rerank_current_fixture
from test_private_online_serving_startup_store_lease import dual, lease_world  # noqa: F401
import test_private_online_startup_snapshot_policy as policy_fixture
from test_rerank_normal_composition import _profile_inputs
from test_rerank_pair_request import expected_fingerprint


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded preparation reached a later owner")


@pytest.fixture
def checked_supply(lease_world, declaration, app_data, tmp_path, monkeypatch):  # noqa: F811
    world = lease_world
    data = world["d"]
    definition = data["defs"][2]
    tokenizer = "sha256:" + expected_fingerprint(definition)
    profiles, manifest, worker, scope, gates = _profile_inputs(tokenizer)
    worker = replace(worker, epoch=policy_fixture.GENERATION)
    worker_root = tmp_path / "approved-reranker"
    worker_root.mkdir(mode=0o700)
    rerank = supply.RerankAttachmentInputs(
        str(worker_root), 15.0, manifest, worker, scope, gates,
        definition, data["runtime"], 500,
    )
    policy_root = policy_fixture._make_root(
        tmp_path / "policy-root", policy_fixture.GENERATION, policy_fixture._PAYLOAD,
    )
    app_data["profiles"] = [profile.model_dump(mode="json") for profile in profiles.profiles]
    app_data["serving_store_roots"] = dict(
        originals=world["original_root"], derived=world["derived_root"],
        snapshots=str(world["root"]),
    )
    declaration.update(
        policy_root=str(policy_root), encoder_declaration=str(world["enc_path"]),
        expected_snapshot_id=world["final_id"], expected_generation=1,
        query_profile=readiness.DEFAULT_QUERY_PROFILE, rerank_profile=worker.profile,
    )
    declarations = operator_fixture._write_files(tmp_path / "approved", declaration, app_data)
    references = tuple(batch_fixture._reference(data, tmp_path, name)[0] for name in ("c", "a"))
    raw_batch = batch_fixture._wire(batch_fixture._document(references))
    batch = batch_fixture._leaf(tmp_path, raw_batch)
    digest = batch_fixture._expected(raw_batch)

    # These are independently supplied synthetic inputs for the checked app.
    selected, route = status.configured_online_selection(
        cfg.RaggedizedConfig.model_validate(app_data),
        status.SnapshotObservation(world["final_id"], policy_fixture.GENERATION, True),
        declaration["rerank_profile"], declaration["query_profile"],
        code_scope=declaration["code_scope"], model_scope=declaration["model_scope"],
        runtime_scope=declaration["runtime_scope"],
    )
    rendered = budget_builder.GatewayTextCountDeclaration(
        route.route_identity, selected.runtime_scope, "synthetic-tokenizer",
        "synthetic-template", 512, 16_384, _unexpected,
    )

    def count_sequence(sequence):
        pytest.fail("preparation counted ordered answer evidence")

    inputs = dict(
        grants=batch_fixture.GRANTS_OK, restrictions=batch_fixture.RESTRICTIONS,
        template_id=batch_fixture.TEMPLATE_ID, policy=batch_fixture.POLICY,
        policy_observation=lambda: batch_fixture.POLICY,
        gateway_count=rendered, gateway_current=gateway_fixture._synthetic_current(selected, route),
        rerank=rerank, count=2, budget=10_000, count_sequence=count_sequence,
        output_reserve=16, deadline_seconds=20.0,
    )
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", _unexpected)
    monkeypatch.setattr(transport.RerankLocalClient, "_readiness_fixed_end", _unexpected)
    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
    return SimpleNamespace(
        paths=(*declarations, batch), digest=digest, raw_batch=raw_batch, references=references,
        inputs=inputs, selected=selected, route=route, snapshot_id=world["final_id"],
        worker_root=worker_root, tokenizer=tokenizer,
    )


@pytest.mark.parametrize("availability", ("supplied", "unavailable", "reference-free"))
def test_checked_supply_prepares_exact_retained_owners(checked_supply, monkeypatch, availability):
    fixture = checked_supply
    inputs = fixture.inputs.copy()
    if availability == "unavailable":
        inputs["gateway_current"] = None
        inputs["rerank"] = replace(inputs["rerank"], worker=None, gate_evidence={})
    elif availability == "reference-free":
        inputs["use_configured_gateway_input"] = True
    end = time.monotonic() + 28.0
    calls = []
    observed = {}
    read_declaration = operator_fixture.checked_file.read_serving_declaration
    load_app = cfg.load_config
    read_batch = launch.batch_file.read_approved_serving_job_batch
    prepare = launch.prepare_private_serving_launch
    prepare_inventory = launch.job_inputs.prepare_serving_job_inventory
    prepare_budget = budget_builder.prepare_serving_gateway_budget
    attach = attachment.prepare_serving_rerank_attachment
    check_root = transport._validate_private_root

    def declaration_read(path, cutoff):
        calls.append("declaration")
        assert path is fixture.paths[0] and cutoff is end
        return read_declaration(path, cutoff)

    def application(path):
        calls.append("application")
        assert path is fixture.paths[1]
        observed["app"] = load_app(path)
        return observed["app"]

    def batch(path, digest, cutoff):
        calls.append("batch")
        assert path is fixture.paths[2] and digest is fixture.digest and cutoff is end
        observed["references"] = read_batch(path, digest, cutoff)
        assert observed["references"] == fixture.references
        return observed["references"]

    def inventory(prepared, refs, **authority):
        calls.append("inventory")
        assert prepared.config is observed["app"] and prepared.startup_end is end
        assert refs is observed["references"]
        for name in ("grants", "restrictions", "template_id", "policy"):
            assert authority[name] is inputs[name]
        observed["inventory"] = prepare_inventory(prepared, refs, **authority)
        return observed["inventory"]

    def launch_inputs(*paths, startup_end, **authority):
        calls.append("launch")
        assert paths == (*fixture.paths, fixture.digest) and startup_end is end
        assert authority["policy_observation"] is inputs["policy_observation"]
        observed["prepared"] = prepare(*paths, startup_end=startup_end, **authority)
        return observed["prepared"]

    def rendered(config, scope, approved, *, end: float):
        calls.append("budget")
        assert config is observed["app"].generator
        assert scope is observed["prepared"].resources.startup_selection.runtime_scope
        assert approved is inputs["gateway_count"]
        assert approved.count_bytes is _unexpected
        assert end is observed["prepared"].inventory.end
        observed["budget"] = prepare_budget(config, scope, approved, end=end)
        return observed["budget"]

    def rerank(root, **kwargs):
        calls.append("attachment")
        supplied = inputs["rerank"]
        assert root is supplied.private_root and kwargs["end"] is end
        for name in ("client_exchange_cap", "manifest", "worker", "serving_scope",
                     "gate_evidence", "definition", "runtime", "limit"):
            assert kwargs[name] is getattr(supplied, name)
        observed["rerank"] = attach(root, **kwargs)
        return observed["rerank"]

    def root(path):
        calls.append("root")
        return check_root(path)

    monkeypatch.setattr(operator_fixture.checked_file, "read_serving_declaration", declaration_read)
    monkeypatch.setattr(cfg, "load_config", application)
    monkeypatch.setattr(launch.batch_file, "read_approved_serving_job_batch", batch)
    monkeypatch.setattr(launch.job_inputs, "prepare_serving_job_inventory", inventory)
    monkeypatch.setattr(launch, "prepare_private_serving_launch", launch_inputs)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", rendered)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", rerank)
    monkeypatch.setattr(transport, "_validate_private_root", root)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **inputs,
    )

    assert calls == ["launch", "declaration", "application", "batch", "inventory",
                     "budget", "attachment", "root"]
    assert type(result) is supply.PreparedServingOperatorSupply
    prepared = result.prepared
    assert prepared is observed["prepared"] and prepared.inventory is observed["inventory"]
    assert prepared.inventory.snapshot_id == fixture.snapshot_id
    assert prepared.inventory.generation == 1
    assert tuple(owner.chunk_id for owner in prepared.inventory.owners) == tuple(
        reference.chunk_id for reference in fixture.references
    )
    bundle = prepared.resources
    app = bundle.prepared
    assert app.config is observed["app"] and app.roots is app.config.serving_store_roots
    assert app.startup_end is prepared.inventory.end is bundle.startup_selection.startup_end is end
    resident = bundle.startup_resources.resources.resident
    pair = bundle.startup_resources.resources.pair
    assert resident.end is pair.end is end
    assert resident.encoder is pair.original is pair.derived is None
    assert not resident._claimed and not pair._claimed
    assert Path(fixture.paths[2]).read_bytes() == fixture.raw_batch

    assert entry._admit_startup_gateway(result.startup_gateway)
    assert result.startup_gateway.budget is observed["budget"]
    assert result.startup_gateway.current is inputs["gateway_current"]
    assert result.startup_gateway.api_key is None
    assert entry._admit_startup_rerank(result.startup_rerank)
    assert result.startup_rerank is observed["rerank"]
    supplied = inputs["rerank"]
    assert result.startup_rerank.worker is supplied.worker
    assert result.startup_rerank.gate_evidence is supplied.gate_evidence
    assert result.startup_rerank.serving_scope is supplied.serving_scope
    client = result.startup_rerank.client
    assert client._socket_path == fixture.worker_root / transport.RERANK_SOCKET_NAME
    assert client._expected_model == "sha256:" + supplied.manifest.lock.artifact_sha256
    assert client._expected_tokenizer == fixture.tokenizer
    gateway_observation = gateway._current_observation(
        result.startup_gateway.current, fixture.selected, fixture.route,
    )
    rerank_assessment = readiness.assess_readiness(
        supplied.manifest, supplied.worker, bundle.startup_selection.rerank_profile,
        fixture.selected.policy_epoch, supplied.gate_evidence, supplied.serving_scope,
    )
    if availability == "unavailable":
        assert gateway_observation is None
        assert rerank_assessment.status == readiness.READINESS_UNREADY
        assert rerank_assessment.running is rerank_assessment.warmed is None
    else:
        assert gateway_observation is inputs["gateway_current"].observation
        assert rerank_assessment.status == readiness.READINESS_READY

    launch_arguments = launch._entry_arguments(prepared)
    assert launch_arguments["owners"] is prepared.inventory.owners
    assert launch_arguments["support_plan"] is prepared.inventory
    assert launch_arguments["reader"] is bundle.reader and launch_arguments["slots"] is bundle.slots
    assert launch_arguments["store_root"] is app.roots.snapshots
    for name in ("count", "budget", "count_sequence", "output_reserve", "deadline_seconds"):
        assert getattr(result, name) is inputs[name]
    for name, kind in (
        ("search_store_custody", stores.SearchStoreCustody),
        ("answer_store_custody", stores.AnswerStoreCustody),
        ("span_store_custody", stores.RetainedSpanStoreCustody),
    ):
        holder = getattr(result, name)
        assert entry._admit_store_custody(holder, kind, app.roots, app.store_root)
        assert holder.pair is None and not holder._reservation.locked()
    assert len({result.search_store_custody, result.answer_store_custody,
                result.span_store_custody}) == 3
    signature(launch.run_private_serving_launch).bind(
        prepared, **{
            name: getattr(result, name)
            for name in (
                "startup_gateway", "startup_rerank", "search_store_custody",
                "answer_store_custody", "span_store_custody",
                "count", "budget", "count_sequence", "output_reserve", "deadline_seconds",
            )
        },
    )


@pytest.mark.parametrize(
    "case", ("batch-digest", "gateway-route", "gateway-scope", "rerank-identity", "missing-root"),
)
def test_unusable_supply_keeps_the_fixed_refusal(checked_supply, monkeypatch, case):
    fixture = checked_supply
    inputs = fixture.inputs.copy()
    digest = fixture.digest
    phases = []
    real_budget = budget_builder.prepare_serving_gateway_budget
    real_attach = attachment.prepare_serving_rerank_attachment
    real_root = transport._validate_private_root

    def budget(*args, **kwargs):
        phases.append("budget")
        return real_budget(*args, **kwargs)

    def attach(*args, **kwargs):
        phases.append("attachment")
        return real_attach(*args, **kwargs)

    def root(path):
        assert case == "missing-root"
        assert path == inputs["rerank"].private_root
        phases.append("root")
        return real_root(path)

    if case == "batch-digest":
        digest = "0" * 64
    elif case == "gateway-route":
        inputs["gateway_count"] = replace(inputs["gateway_count"], route_identity="other-route")
    elif case == "gateway-scope":
        inputs["gateway_count"] = replace(inputs["gateway_count"], runtime_scope="other-scope")
    elif case == "rerank-identity":
        definition = replace(inputs["rerank"].definition, sha256="0" * 64)
        inputs["rerank"] = replace(inputs["rerank"], definition=definition)
    else:
        missing = str(fixture.worker_root / "absent")
        inputs["rerank"] = replace(inputs["rerank"], private_root=missing)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", budget)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", attach)
    monkeypatch.setattr(transport, "_validate_private_root", root)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, digest, startup_end=time.monotonic() + 28.0, **inputs,
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)
    assert phases == {
        "batch-digest": [], "gateway-route": ["budget"], "gateway-scope": ["budget"],
        "rerank-identity": ["budget", "attachment"],
        "missing-root": ["budget", "attachment", "root"],
    }[case]


def test_elapsed_final_supply_withholds_the_prepared_owners(checked_supply, monkeypatch):
    fixture = checked_supply
    end = time.monotonic() + 28.0
    events = []
    real_check = supply._check_end
    real_attach = attachment.prepare_serving_rerank_attachment

    def attach(root, **kwargs):
        assert kwargs["end"] is end
        result = real_attach(root, **kwargs)
        events.append("attached")
        return result

    def check(cutoff):
        assert cutoff is end
        events.append("check")
        if events == ["check"]:
            return real_check(cutoff)
        assert events == ["check", "attached", "check"]
        with monkeypatch.context() as clock:
            clock.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
            return real_check(cutoff)

    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", attach)
    monkeypatch.setattr(supply, "_check_end", check)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **fixture.inputs,
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)
    assert events == ["check", "attached", "check"]


@pytest.mark.parametrize(
    "case", (
        "elapsed", "malformed-policy", "malformed-counter", "malformed-current",
        "malformed-form", "competing-inputs", "current-path-only", "current-digest-only",
        "competing-current-evidence",
    ),
)
def test_malformed_supply_refuses_before_file_preparation(monkeypatch, case):
    end = time.monotonic() + 28.0
    inputs = dict(
        grants=batch_fixture.GRANTS_OK, restrictions=batch_fixture.RESTRICTIONS,
        template_id=batch_fixture.TEMPLATE_ID, policy=batch_fixture.POLICY,
        policy_observation=lambda: batch_fixture.POLICY,
        gateway_count=budget_builder.GatewayTextCountDeclaration(
            "route", "runtime", "tokenizer", "template", 512, 4096, _unexpected,
        ),
        rerank=object.__new__(supply.RerankAttachmentInputs),
        count=2, budget=10_000, count_sequence=_unexpected,
        output_reserve=16, deadline_seconds=20.0,
    )
    if case == "elapsed":
        end = time.monotonic()
    elif case == "malformed-policy":
        inputs["policy_observation"] = None
    elif case == "malformed-counter":
        inputs["count_sequence"] = 1
    elif case == "malformed-current":
        inputs["gateway_current"] = gateway.ServingGatewayEvidence(object(), "runtime")
    elif case == "malformed-form":
        inputs["use_configured_gateway_input"] = 1
    elif case == "competing-inputs":
        inputs["use_configured_gateway_input"] = True
        inputs["gateway_api_key"] = "synthetic-direct-input"
    else:
        if case != "current-digest-only":
            inputs["gateway_current_path"] = "/example/approved-current"
        if case != "current-path-only":
            inputs["expected_gateway_current_sha256"] = "0" * 64
        if case == "competing-current-evidence":
            config = wire.make_config(gateway_fixture.SYNTHETIC_ROUTE)
            selected, route = gateway_fixture._association(config)
            inputs["gateway_current"] = gateway_fixture._synthetic_current(selected, route)

    monkeypatch.setattr(launch, "prepare_private_serving_launch", _unexpected)
    monkeypatch.setattr(current_file, "read_approved_serving_gateway_current", _unexpected)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    result = supply.prepare_serving_operator_supply(
        "/example/declaration", "/example/app", "/example/batch", "0" * 64,
        startup_end=end, **inputs,
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


def _configured_reference(fixture, selected_path, generator=None):
    path = Path(fixture.paths[1])
    payload = json.loads(path.read_bytes())
    if generator is not None:
        payload["generator"] = generator.model_dump(mode="json")
    payload["generator"]["api_key_ref"] = "selected"
    payload["secrets"] = {
        "selected": {"kind": "file", "name": str(selected_path)},
        "unused": {"kind": "file", "name": str(selected_path.with_name("unused"))},
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


@pytest.mark.parametrize(
    "case", ("configured", "direct", "unavailable", "file-ready", "file-unavailable"),
)
def test_selected_transport_input_reaches_exact_guarded_post(
    checked_supply, monkeypatch, tmp_path, server, case,
):
    fixture = checked_supply
    peer = wire.loopback_scenario(server)
    selected_file = tmp_path / "synthetic-input"
    synthetic_value = (
        "synthetic-direct-input" if case == "direct" else "synthetic-configured-input"
    )
    if case != "direct":
        selected_file.write_text(synthetic_value + "\n", encoding="utf-8")
        selected_file.chmod(0o600)
    payload = _configured_reference(
        fixture, selected_file, wire.make_config(peer.url, max_retries=0),
    )
    declared_app = cfg.RaggedizedConfig.model_validate(payload)
    selected, route = status.configured_online_selection(
        declared_app,
        status.SnapshotObservation(fixture.snapshot_id, fixture.selected.policy_epoch, True),
        fixture.selected.rerank_profile.name, fixture.selected.query_profile.name,
        code_scope=fixture.selected.code_scope, model_scope=fixture.selected.model_scope,
        runtime_scope=fixture.selected.runtime_scope,
    )
    current = (
        None if case == "unavailable" else gateway_fixture._synthetic_current(selected, route)
    )
    measurements = []

    def count_bytes(payload):
        measurements.append(payload)
        return wire.count_units(payload)

    rendered = replace(fixture.inputs["gateway_count"], route_identity=route.route_identity,
                       count_bytes=count_bytes)
    inputs = fixture.inputs | {"gateway_count": rendered, "gateway_current": current}
    file_requested = case in ("file-ready", "file-unavailable")
    if file_requested:
        row = current_fixture._row(current)
        row["ready"] = case == "file-ready"
        raw = current_fixture._wire(row)
        path = str(tmp_path / "synthetic-current.json")
        digest = current_fixture._write(Path(path), raw)
        inputs.update(
            gateway_current=None, gateway_current_path=path,
            expected_gateway_current_sha256=digest,
        )
    if case == "direct":
        inputs["gateway_api_key"] = synthetic_value
    else:
        inputs["use_configured_gateway_input"] = True
    end = time.monotonic() + 28.0
    phases = []
    apps = []
    resolutions = []
    admitted = []
    load = cfg.load_config
    read_current = current_file.read_approved_serving_gateway_current
    resolve = supply.resolve_secret_reference
    prepare = launch.prepare_private_serving_launch
    prepare_budget = budget_builder.prepare_serving_gateway_budget
    attach = attachment.prepare_serving_rerank_attachment

    def load_application(path):
        app = load(path)
        apps.append(app)
        return app

    def prepare_launch(*args, startup_end, **kwargs):
        assert startup_end is end
        result = prepare(*args, startup_end=startup_end, **kwargs)
        assert type(result) is launch.PreparedPrivateServingLaunch
        assert result.inventory.end is end
        phases.append("prepared")
        return result

    def read_approved(observation_path, expected_sha256, cutoff):
        assert file_requested and phases == ["prepared"]
        assert observation_path is path and expected_sha256 is digest and cutoff is end
        with monkeypatch.context() as track:
            observed = _observe_serving_read(track)
            evidence = read_current(observation_path, expected_sha256, cutoff)
        _assert_serving_release(observed, end, leaf_opens=1)
        assert observed.ends and observed.reads == [(len(raw), len(raw)), (1, 0)]
        admitted.append(evidence)
        phases.append("current read")
        return evidence

    def resolve_selected(reference):
        assert case != "direct"
        assert phases == (["prepared", "current read"] if file_requested else ["prepared"])
        app, = apps
        exact_reference = reference is app.secrets[app.generator.api_key_ref]
        assert exact_reference
        result = resolve(reference)
        resolutions.append(result)
        phases.append("resolved")
        return result

    def budget(config, scope, approved, **kwargs):
        assert config is apps[0].generator and kwargs["end"] is end
        assert scope == selected.runtime_scope and approved is rendered
        phases.append("budget")
        return prepare_budget(config, scope, approved, **kwargs)

    def attach_rerank(root, **kwargs):
        assert kwargs["end"] is end
        assert kwargs["gate_evidence"] is inputs["rerank"].gate_evidence
        phases.append("attachment")
        return attach(root, **kwargs)

    monkeypatch.setattr(cfg, "load_config", load_application)
    monkeypatch.setattr(launch, "prepare_private_serving_launch", prepare_launch)
    monkeypatch.setattr(current_file, "read_approved_serving_gateway_current", read_approved)
    monkeypatch.setattr(supply, "resolve_secret_reference", resolve_selected)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", budget)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", attach_rerank)

    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **inputs,
    )
    assert type(result) is supply.PreparedServingOperatorSupply
    assert len(apps) == 1 and apps[0] is result.prepared.resources.prepared.config
    assert result.prepared.inventory.end is end
    assert result.count_sequence is inputs["count_sequence"]
    if file_requested:
        current, = admitted
        assert type(current) is gateway.ServingGatewayEvidence
        assert current_fixture._row(current) == row
        assert all(path not in repr(item) and digest not in repr(item) for item in (
            result, result.startup_gateway, current,
        ))
    else:
        assert not admitted
    assert result.startup_gateway.current is current
    if case == "direct":
        assert phases == ["prepared", "budget", "attachment"] and not resolutions
        same_input = result.startup_gateway.api_key is synthetic_value
    else:
        expected_phases = ["prepared"]
        if file_requested:
            expected_phases.append("current read")
        assert phases == [*expected_phases, "resolved", "budget", "attachment"]
        resolution, = resolutions
        assert resolution.status == "resolved"
        same_input = result.startup_gateway.api_key is resolution.value
    assert same_input
    safe_repr = all(synthetic_value not in repr(item) and str(selected_file) not in repr(item)
                    for item in (result, result.startup_gateway))
    assert safe_repr
    assert not peer.requests and not measurements

    config = apps[0].generator
    gateway_owner = gateway.prepare_serving_gateway(
        config, selected, route, end=end, budget=result.startup_gateway.budget,
        current=result.startup_gateway.current, api_key=result.startup_gateway.api_key,
    )
    request = wire.make_request(reserve=result.output_reserve)
    answer = wire.guarded_call(gateway_owner.generator, request)
    if case in ("unavailable", "file-unavailable"):
        assert not gateway_owner.observation.ready
        if file_requested:
            assert current.observation.ready is False
            assert gateway_owner.observation is not current.observation
        assert answer.outcome is CompletionOutcome.FAILED
        assert not peer.requests and not measurements
    else:
        assert gateway_owner.observation is current.observation
        assert answer.outcome is CompletionOutcome.TERMINAL and answer.attempts == 1
        received, = peer.requests
        assert received.path == wire.RESPONSES_PATH
        header_matches = received.headers.get("authorization") == f"Bearer {synthetic_value}"
        expected = wire.expected_payload(request, config)
        payload_matches = measurements == [received.body] == [expected]
        assert header_matches and payload_matches


@pytest.mark.parametrize(
    "case", (
        "missing", "malformed", "inconsistent-result", "direct-absent", "late-before", "late-after",
    ),
)
def test_unusable_configured_input_keeps_later_preparation_dormant(
    checked_supply, monkeypatch, tmp_path, case,
):
    fixture = checked_supply
    selected_file = tmp_path / "synthetic-input"
    if case in ("malformed", "inconsistent-result", "late-before", "late-after"):
        contents = "synthetic-non-ascii-ž" if case == "malformed" else "synthetic-configured-input"
        selected_file.write_text(contents, encoding="utf-8")
        selected_file.chmod(0o600)
    _configured_reference(fixture, selected_file)
    end = time.monotonic() + 28.0
    phases = []
    checks = []
    prepare = launch.prepare_private_serving_launch
    resolve = supply.resolve_secret_reference
    check_end = supply._check_end

    def prepare_launch(*args, **kwargs):
        result = prepare(*args, **kwargs)
        phases.append("prepared")
        return result

    def resolve_selected(reference):
        outcome = resolve(reference)
        phases.append(outcome.status)
        if case == "inconsistent-result":
            return replace(outcome, reason="bounded inconsistent resolution")
        return outcome

    def check(cutoff):
        assert cutoff is end
        checks.append(tuple(phases))
        if (case == "late-before" and phases == ["prepared"]) or (
            case == "late-after" and phases == ["prepared", "resolved"]
        ):
            with monkeypatch.context() as clock:
                clock.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
                return check_end(cutoff)
        return check_end(cutoff)

    monkeypatch.setattr(launch, "prepare_private_serving_launch", prepare_launch)
    monkeypatch.setattr(supply, "resolve_secret_reference", resolve_selected)
    monkeypatch.setattr(supply, "_check_end", check)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", _unexpected)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", _unexpected)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **fixture.inputs,
        use_configured_gateway_input=case != "direct-absent",
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)
    assert phases == {
        "missing": ["prepared", "missing"], "malformed": ["prepared", "invalid"],
        "inconsistent-result": ["prepared", "resolved"],
        "direct-absent": ["prepared"], "late-before": ["prepared"],
        "late-after": ["prepared", "resolved"],
    }[case]
    if case == "direct-absent":
        assert checks == [()]
    elif case == "late-before":
        assert checks == [(), ("prepared",)]
    else:
        assert checks == [(), ("prepared",), tuple(phases)]


@pytest.mark.parametrize(
    "case", ("changed-identity", "missing", "malformed", "late-before", "late-after",
             "checked-preparation-refused"),
)
def test_unusable_current_file_keeps_later_preparation_dormant(
    checked_supply, monkeypatch, tmp_path, caplog, capsys, case,
):
    fixture = checked_supply
    _configured_reference(fixture, tmp_path / "synthetic-input")
    marker = "synthetic-current-file-value"
    leaf = tmp_path / "synthetic-current.json"
    path = str(leaf)
    row = current_fixture._row(fixture.inputs["gateway_current"])
    row["runtime_scope"] = marker
    raw = current_fixture._wire(row)
    if case == "malformed":
        raw += b"\n" + marker.encode()
    if case == "missing":
        digest = "0" * 64
    else:
        digest = current_fixture._write(leaf, raw, mode=0o600)
    if case == "changed-identity":
        replacement = leaf.with_suffix(".replacement")
        row["ready"] = False
        replaced_digest = current_fixture._write(replacement, current_fixture._wire(row))
        assert replaced_digest != digest
        replacement.replace(leaf)

    end = time.monotonic() + 28.0
    phases = []
    prepare = launch.prepare_private_serving_launch
    read_current = current_file.read_approved_serving_gateway_current
    check_end = supply._check_end

    def prepare_launch(*args, startup_end, **kwargs):
        assert startup_end is end
        result = prepare(*args, startup_end=startup_end, **kwargs)
        if case == "checked-preparation-refused":
            assert type(result) is entry.PrivateServingEntryOutcome
            phases.append("checked preparation refused")
        else:
            assert type(result) is launch.PreparedPrivateServingLaunch
            assert result.inventory.end is end
            phases.append("prepared")
        return result

    def read_approved(observation_path, expected_sha256, cutoff):
        assert phases == ["prepared"]
        assert observation_path is path and expected_sha256 is digest and cutoff is end
        evidence = read_current(observation_path, expected_sha256, cutoff)
        if case == "late-after":
            assert type(evidence) is gateway.ServingGatewayEvidence
        else:
            assert evidence is None
        phases.append("current read")
        return evidence

    def check(cutoff):
        assert cutoff is end
        if (case == "late-before" and phases == ["prepared"]) or (
            case == "late-after" and phases == ["prepared", "current read"]
        ):
            phases.append("expired")
            with monkeypatch.context() as clock:
                clock.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
                return check_end(cutoff)
        return check_end(cutoff)

    monkeypatch.setattr(launch, "prepare_private_serving_launch", prepare_launch)
    monkeypatch.setattr(current_file, "read_approved_serving_gateway_current", read_approved)
    monkeypatch.setattr(supply, "_check_end", check)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", _unexpected)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", _unexpected)
    inputs = fixture.inputs | {"gateway_current": None, "use_configured_gateway_input": True}
    batch_digest = "0" * 64 if case == "checked-preparation-refused" else fixture.digest
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, batch_digest, startup_end=end, **inputs,
        gateway_current_path=path, expected_gateway_current_sha256=digest,
    )

    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)
    assert repr(result) == "PrivateServingEntryOutcome(<redacted>)"
    captured = capsys.readouterr()
    diagnostics = captured.out + captured.err + caplog.text
    for private in (path, digest, marker):
        assert private not in diagnostics
    assert phases == {
        "changed-identity": ["prepared", "current read"],
        "missing": ["prepared", "current read"],
        "malformed": ["prepared", "current read"],
        "late-before": ["prepared", "expired"],
        "late-after": ["prepared", "current read", "expired"],
        "checked-preparation-refused": ["checked preparation refused"],
    }[case]


@pytest.mark.parametrize("case", ("rerank-file", "null-worker", "both-files"))
def test_approved_rerank_file_feeds_the_exact_attachment(
    checked_supply, monkeypatch, tmp_path, case,
):
    fixture = checked_supply
    direct = fixture.inputs["rerank"]
    worker = None if case == "null-worker" else direct.worker
    raw = rerank_current_fixture._bytes(
        rerank_current_fixture._wire(worker, direct.gate_evidence),
    )
    leaf = tmp_path / "synthetic-rerank-current.json"
    path = str(leaf)
    digest = rerank_current_fixture._write(leaf, raw)
    selected_file = tmp_path / "synthetic-input"
    selected_file.write_text("synthetic-configured-input\n", encoding="utf-8")
    selected_file.chmod(0o600)
    _configured_reference(fixture, selected_file)
    inputs = fixture.inputs | {
        "rerank": replace(direct, worker=None, gate_evidence={}),
        "rerank_current_path": path,
        "expected_rerank_current_sha256": digest,
        "use_configured_gateway_input": True,
    }
    if case == "both-files":
        gateway_leaf = tmp_path / "synthetic-gateway-current.json"
        gateway_path = str(gateway_leaf)
        gateway_row = current_fixture._row(fixture.inputs["gateway_current"])
        gateway_digest = current_fixture._write(gateway_leaf, current_fixture._wire(gateway_row))
        inputs.update(gateway_current=None, gateway_current_path=gateway_path,
                      expected_gateway_current_sha256=gateway_digest)

    end = time.monotonic() + 28.0
    phases = []
    seen = {}
    prepare = launch.prepare_private_serving_launch
    read_rerank = rerank_current.read_approved_serving_rerank_current
    read_gateway = current_file.read_approved_serving_gateway_current
    resolve = supply.resolve_secret_reference
    attach = attachment.prepare_serving_rerank_attachment

    def prepare_launch(*args, startup_end, **kwargs):
        assert startup_end is end
        prepared = prepare(*args, startup_end=startup_end, **kwargs)
        assert type(prepared) is launch.PreparedPrivateServingLaunch
        assert prepared.inventory.end is end
        phases.append("prepared")
        return prepared

    def read_approved_gateway(observation_path, expected_sha256, cutoff):
        assert case == "both-files"
        assert observation_path is gateway_path and expected_sha256 is gateway_digest
        assert cutoff is end
        seen["gateway"] = read_gateway(observation_path, expected_sha256, cutoff)
        assert current_fixture._row(seen["gateway"]) == gateway_row
        phases.append("Gateway read")
        return seen["gateway"]

    def read_approved_rerank(observation_path, expected_sha256, cutoff):
        assert observation_path is path and expected_sha256 is digest and cutoff is end
        with monkeypatch.context() as track:
            observed = _observe_serving_read(track)
            current = read_rerank(observation_path, expected_sha256, cutoff)
        _assert_serving_release(observed, end, leaf_opens=1)
        assert observed.reads == [(len(raw), len(raw)), (1, 0)]
        assert type(current) is rerank_current.ServingRerankCurrentEvidence
        assert current.worker == worker and current.gate_evidence == direct.gate_evidence
        seen["rerank"] = current
        phases.append("reranker read")
        return current

    def resolve_selected(reference):
        assert reference.name == str(selected_file)
        seen["resolved"] = resolve(reference)
        phases.append("resolved")
        return seen["resolved"]

    def attach_rerank(root, **kwargs):
        assert root is direct.private_root and kwargs["end"] is end
        for name in ("client_exchange_cap", "manifest", "serving_scope",
                     "definition", "runtime", "limit"):
            assert kwargs[name] is getattr(direct, name)
        assert kwargs["worker"] is seen["rerank"].worker
        assert kwargs["gate_evidence"] is seen["rerank"].gate_evidence
        seen["attachment"] = attach(root, **kwargs)
        phases.append("attached")
        return seen["attachment"]

    monkeypatch.setattr(launch, "prepare_private_serving_launch", prepare_launch)
    monkeypatch.setattr(
        current_file, "read_approved_serving_gateway_current", read_approved_gateway,
    )
    monkeypatch.setattr(
        rerank_current, "read_approved_serving_rerank_current", read_approved_rerank,
    )
    monkeypatch.setattr(supply, "resolve_secret_reference", resolve_selected)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", attach_rerank)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **inputs,
    )

    gateway_phase = ["Gateway read"] if case == "both-files" else []
    assert phases == ["prepared", *gateway_phase, "reranker read", "resolved", "attached"]
    assert type(result) is supply.PreparedServingOperatorSupply
    assert result.startup_gateway.current is seen.get("gateway", inputs["gateway_current"])
    assert result.startup_gateway.api_key is seen["resolved"].value
    assert result.count_sequence is inputs["count_sequence"]
    rerank = result.startup_rerank
    assert rerank is seen["attachment"]
    assert rerank.worker is seen["rerank"].worker
    assert rerank.gate_evidence is seen["rerank"].gate_evidence
    selection = result.prepared.resources.startup_selection
    assessed = readiness.assess_readiness(
        rerank.manifest, rerank.worker, selection.rerank_profile, fixture.selected.policy_epoch,
        rerank.gate_evidence, rerank.serving_scope,
    )
    if case == "null-worker":
        assert assessed.status == readiness.READINESS_UNREADY
        assert assessed.reasons == ("worker not observed",)
    else:
        assert assessed.status == readiness.READINESS_READY and assessed.reasons == ()


@pytest.mark.parametrize("case", (
    "path-only", "digest-only", "worker-only", "gates-only", "worker-and-gates",
    "empty-dict-subclass", "empty-list", "null-gates", "false-worker",
))
def test_partial_or_ambiguous_rerank_file_refuses_before_launch(checked_supply, monkeypatch, case):
    class EmptyGateDict(dict):
        pass

    direct = checked_supply.inputs["rerank"]
    workers = {"worker-only": direct.worker, "worker-and-gates": direct.worker,
               "false-worker": False}
    gates = {"gates-only": direct.gate_evidence, "worker-and-gates": direct.gate_evidence,
             "empty-dict-subclass": EmptyGateDict(), "empty-list": [], "null-gates": None}
    inputs = checked_supply.inputs | {
        "rerank": replace(direct, worker=workers.get(case), gate_evidence=gates.get(case, {})),
        "rerank_current_path": None if case == "digest-only" else "/example/approved-current",
        "expected_rerank_current_sha256": None if case == "path-only" else "0" * 64,
    }
    monkeypatch.setattr(launch, "prepare_private_serving_launch", _unexpected)
    monkeypatch.setattr(rerank_current, "read_approved_serving_rerank_current", _unexpected)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", _unexpected)
    result = supply.prepare_serving_operator_supply(
        *checked_supply.paths, checked_supply.digest, startup_end=time.monotonic() + 28.0,
        **inputs,
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


@pytest.mark.parametrize("case", (
    "missing", "malformed", "digest-mismatch", "late-before", "late-after",
    "checked-preparation-refused", "interrupted",
))
def test_unusable_rerank_file_keeps_later_preparation_dormant(
    checked_supply, monkeypatch, tmp_path, caplog, capsys, case,
):
    fixture = checked_supply
    direct = fixture.inputs["rerank"]
    _configured_reference(fixture, tmp_path / "synthetic-input")
    marker = "synthetic-rerank-file-value"
    leaf = tmp_path / "synthetic-rerank-current.json"
    path = str(leaf)
    raw = rerank_current_fixture._bytes(
        rerank_current_fixture._wire(direct.worker, direct.gate_evidence),
    )
    if case == "malformed":
        raw += b"\n" + marker.encode()
    digest = rerank_current_fixture._write(leaf, raw) if case != "missing" else "0" * 64
    if case == "digest-mismatch":
        digest = "0" * 64

    end = time.monotonic() + 28.0
    phases = []
    interrupted = KeyboardInterrupt(marker)
    prepare = launch.prepare_private_serving_launch
    read_rerank = rerank_current.read_approved_serving_rerank_current
    check_end = supply._check_end

    def prepare_launch(*args, startup_end, **kwargs):
        assert startup_end is end
        prepared = prepare(*args, startup_end=startup_end, **kwargs)
        if case == "checked-preparation-refused":
            assert type(prepared) is entry.PrivateServingEntryOutcome
            phases.append("launch refused")
        else:
            assert type(prepared) is launch.PreparedPrivateServingLaunch
            assert prepared.inventory.end is end
            phases.append("prepared")
        return prepared

    def interrupt_decode(raw_bytes):
        assert raw_bytes == raw
        raise interrupted

    def read_approved(observation_path, expected_sha256, cutoff):
        assert phases == ["prepared"]
        assert observation_path is path and expected_sha256 is digest and cutoff is end
        phases.append("reranker read")
        result = read_rerank(observation_path, expected_sha256, cutoff)
        if case == "late-after":
            assert type(result) is rerank_current.ServingRerankCurrentEvidence
        else:
            assert result is None
        return result

    def check(cutoff):
        assert cutoff is end
        if (case == "late-before" and phases == ["prepared"]) or (
            case == "late-after" and phases == ["prepared", "reranker read"]
        ):
            phases.append("expired")
            with monkeypatch.context() as clock:
                clock.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
                return check_end(cutoff)
        return check_end(cutoff)

    monkeypatch.setattr(launch, "prepare_private_serving_launch", prepare_launch)
    monkeypatch.setattr(rerank_current, "read_approved_serving_rerank_current", read_approved)
    monkeypatch.setattr(supply, "_check_end", check)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(budget_builder, "prepare_serving_gateway_budget", _unexpected)
    monkeypatch.setattr(attachment, "prepare_serving_rerank_attachment", _unexpected)
    inputs = fixture.inputs | {
        "rerank": replace(direct, worker=None, gate_evidence={}),
        "rerank_current_path": path,
        "expected_rerank_current_sha256": digest,
        "use_configured_gateway_input": True,
    }
    batch_digest = "0" * 64 if case == "checked-preparation-refused" else fixture.digest
    if case == "interrupted":
        monkeypatch.setattr(rerank_current, "_decode", interrupt_decode)
        with pytest.raises(KeyboardInterrupt) as raised:
            supply.prepare_serving_operator_supply(
                *fixture.paths, batch_digest, startup_end=end, **inputs,
            )
        assert raised.value is interrupted
    else:
        result = supply.prepare_serving_operator_supply(
            *fixture.paths, batch_digest, startup_end=end, **inputs,
        )
        assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)
        assert repr(result) == "PrivateServingEntryOutcome(<redacted>)"

    captured = capsys.readouterr()
    diagnostics = captured.out + captured.err + caplog.text
    for private in (path, digest, marker):
        assert private not in diagnostics
    assert phases == {
        "missing": ["prepared", "reranker read"],
        "malformed": ["prepared", "reranker read"],
        "digest-mismatch": ["prepared", "reranker read"],
        "late-before": ["prepared", "expired"],
        "late-after": ["prepared", "reranker read", "expired"],
        "checked-preparation-refused": ["launch refused"],
        "interrupted": ["prepared", "reranker read"],
    }[case]
