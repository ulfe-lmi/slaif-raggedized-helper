"""Pinned synthetic declarations through the private reranker attachment."""

from dataclasses import replace
from hashlib import sha256
import os
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_rerank_attachment as attachment
from slaif_raggedized_helper import private_online_serving_rerank_current_file as current
from slaif_raggedized_helper import private_online_serving_rerank_declaration as declaration
from slaif_raggedized_helper import raw_snapshot_query as query
from slaif_raggedized_helper import rerank_local_transport as transport
from slaif_raggedized_helper import tokenizer_session
from slaif_raggedized_helper.config import load_config
from slaif_raggedized_helper.private_online_serving_operator_supply import RerankAttachmentInputs

from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
import test_private_online_serving_entry as entry_test
from test_private_online_serving_rerank_attachment import approved_attachment  # noqa: F401
from test_private_online_serving_rerank_current_file import _bytes, _wire, _write
import test_rerank_local_transport as transport_test
import test_rerank_pair_request as pair_test
import test_rerank_profile_readiness as profile_test


def _wire_declaration(inputs):
    definition = inputs["definition"]
    return {
        "schema": 1,
        "private_root": inputs["private_root"],
        "client_exchange_cap": inputs["client_exchange_cap"],
        "manifest": inputs["manifest"].model_dump(mode="json"),
        "serving_scope": vars(inputs["serving_scope"]).copy(),
        "definition": {
            "artifact": str(definition.artifact), "sha256": definition.sha256,
            "model_revision": definition.model_revision, "preprocessing": definition.preprocessing,
        },
        "runtime": {
            "root": str(inputs["runtime"].root), "packages": str(inputs["runtime"].packages),
        },
        "limit": inputs["limit"],
    }


@pytest.fixture
def declared_file(tmp_path):
    parent = tmp_path / "approved"
    parent.mkdir(mode=0o700)
    artifact = parent / "synthetic-tokenizer.json"
    artifact.write_bytes(b'{"synthetic":"tokenizer bytes"}')
    definition = native.Definition(
        artifact, sha256(artifact.read_bytes()).hexdigest(),
        "0.21.4", "reranker_pair", "synthetic-revision", "identity",
    )
    inputs = dict(
        private_root=str(parent / "worker"),
        client_exchange_cap=1.25, limit=500, manifest=profile_test.qualified_manifest(),
        serving_scope=profile_test.serving_scope(
            definition="sha256:" + pair_test.expected_fingerprint(definition),
        ),
        definition=definition,
        runtime=native.Runtime(parent / "runtime", parent / "packages", "python3.12"),
    )
    return parent / "declaration.json", _wire_declaration(inputs), artifact


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded declaration test reached a later owner")


@pytest.fixture
def no_runtime(monkeypatch):
    monkeypatch.setattr(transport, "_validate_private_root", _unexpected)
    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
    monkeypatch.setattr(native, "_argv", _unexpected)
    monkeypatch.setattr(tokenizer_session, "Session", _unexpected)


def _attach(inputs, end):
    return attachment.prepare_serving_rerank_attachment(
        inputs.private_root, end=end, client_exchange_cap=inputs.client_exchange_cap,
        manifest=inputs.manifest, worker=inputs.worker, serving_scope=inputs.serving_scope,
        gate_evidence=inputs.gate_evidence, definition=inputs.definition, runtime=inputs.runtime,
        limit=inputs.limit,
    )


def test_unqualified_manifest_and_fractional_cap_remain_declarations(declared_file, no_runtime):
    path, row, _ = declared_file
    row["manifest"]["qualification"] = None
    pin = _write(path, _bytes(row))
    result = declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    )
    assert type(result) is RerankAttachmentInputs
    assert result.client_exchange_cap == 1.25 and result.manifest.qualification is None
    assert not result.runtime.root.exists() and not result.runtime.packages.exists()
    assert result.worker is None and result.gate_evidence == {}


def test_declared_inputs_and_current_file_reach_one_real_warm_check(
    approved_attachment, declared_file, monkeypatch, tmp_path,  # noqa: F811
):
    path, _, _ = declared_file
    inputs = approved_attachment
    row = _wire_declaration(inputs)
    row["client_exchange_cap"] = 120
    row["manifest"]["lock"]["runtime"] = {"name": "synthetic-runtime", "version": None}
    row["manifest"]["qualification"]["metrics"] = {"synthetic": 7.25}
    pin = _write(path, _bytes(row).ljust(64 * 1024, b" "), mode=0o400)
    facts_path = path.with_name("current.json")
    facts_pin = _write(facts_path, _bytes(_wire(inputs["worker"], inputs["gate_evidence"])))
    end = time.monotonic() + 10.0
    with monkeypatch.context() as loading:
        loading.setattr(transport, "_validate_private_root", _unexpected)
        loading.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
        loading.setattr(native, "_argv", _unexpected)
        values = declaration.read_approved_serving_rerank_declaration(str(path), pin, end)
        again = declaration.read_approved_serving_rerank_declaration(str(path), pin, end)

    assert type(values) is type(again) is RerankAttachmentInputs
    assert (values.private_root, values.client_exchange_cap, values.limit) == (
        inputs["private_root"], 120.0, inputs["limit"],
    )
    assert values.definition == inputs["definition"]
    assert values.runtime == inputs["runtime"] and values.runtime.python == "python3.12"
    assert values.serving_scope == inputs["serving_scope"]
    assert values.manifest.model_dump(mode="json") == row["manifest"]
    assert values.worker is None and values.gate_evidence == {}
    assert again.gate_evidence == {} and again.gate_evidence is not values.gate_evidence
    assert str(path) not in repr(values) and values.private_root not in repr(values)

    facts = current.read_approved_serving_rerank_current(str(facts_path), facts_pin, end)
    assert facts is not None
    assert facts.worker == inputs["worker"] and facts.gate_evidence == inputs["gate_evidence"]
    config_path = entry_test._write_fixture(
        tmp_path, "rerank-declaration-config.json", entry_test._startup_fixture_payload(),
    )
    config = load_config(str(config_path))
    exchanges = []
    real_exchange = transport.RerankLocalClient._socket_exchange

    def exchange(client, method, path, body, limit, cutoff):
        exchanges.append((client, method, path, body, cutoff))
        return real_exchange(client, method, path, body, limit, cutoff)

    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", exchange)
    monkeypatch.setattr(native, "_argv", _unexpected)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    model = "sha256:" + values.manifest.lock.artifact_sha256
    fingerprint = values.serving_scope.tokenizer_definition_fingerprint
    worker = transport.RerankLocalTransport(
        values.private_root, transport_test.UID, collaborator,
        model_fingerprint=model, tokenizer_fingerprint=fingerprint, clock=time.monotonic,
    )
    holder["transport"] = worker

    def prepare(startup):
        return query._prepare_retained_rerank_runtime(
            startup.client, config, startup.manifest, startup.worker,
            end=end, expected_epoch=entry_test.GENERATION,
            gate_evidence=startup.gate_evidence, serving_scope=startup.serving_scope,
            definition=startup.definition, runtime=startup.runtime, limit=startup.limit,
            rerank_profile=entry_test.RERANK_NAME, query_profile=entry_test.QUERY_NAME,
        )

    worker.open()
    try:
        assert worker.warm()
        with pytest.raises(query.PinnedQueryError, match="^pinned query refused$"):
            prepare(_attach(values, end))
        assert exchanges == []

        startup = _attach(
            replace(values, worker=facts.worker, gate_evidence=facts.gate_evidence), end,
        )
        assert startup.worker is facts.worker and startup.gate_evidence is facts.gate_evidence
        assert startup.definition is values.definition and startup.runtime is values.runtime
        assert startup.manifest is values.manifest and startup.serving_scope is values.serving_scope
        assert exchanges == []
        result = prepare(startup)
        assert type(result) is query.RetainedRerankRuntime
        assert result.worker.status == "warmed"
        assert result.worker.model_fingerprint == model
        assert result.worker.tokenizer_fingerprint == fingerprint
        assert result.profile.readiness.status == "ready"
        assert exchanges == [(startup.client, "GET", transport.READINESS_PATH, b"", end)]
        assert exchanges[0][-1] is end
        assert collaborator.warm_calls == 1 and collaborator.starts == []
    finally:
        worker.close()
    assert not worker.socket_path.exists()


@pytest.mark.parametrize("case", ["changed", "uppercase", "prefix", "missing", "bytes"])
def test_pin_refusal_precedes_decode(declared_file, monkeypatch, no_runtime, case):
    path, row, _ = declared_file
    raw = _bytes(row)
    pin = _write(path, raw)
    if case == "changed":
        _write(path, raw + b" ")
    else:
        pin = {"uppercase": pin.upper(), "prefix": "sha256:" + pin,
               "missing": None, "bytes": pin.encode()}[case]
    monkeypatch.setattr(declaration, "_decode", _unexpected)
    assert declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize(("member", "value"), [
    ("schema", True),
    ("schema", 1.0),
    ("schema", 2),
    ("worker", None),
    ("gate_evidence", {}),
    ("client_exchange_cap", True),
    ("client_exchange_cap", "1.25"),
    ("client_exchange_cap", 0),
    ("client_exchange_cap", 120.01),
    ("limit", True),
    ("limit", 1.0),
    ("limit", 200_001),
    ("private_root", "synthetic-relative"),
    ("private_root", "/"),
    ("definition.artifact", "/synthetic/../tokenizer.json"),
    ("definition.artifact", "/synthetic//tokenizer.json"),
    ("definition.sha256", "A" * 64),
    ("definition.model_revision", None),
    ("definition.preprocessing", "\ud800"),
    ("definition.preprocessing", "changed-preprocessing"),
    ("definition.backend_version", "0.21.4"),
    ("definition.role", "reranker_pair"),
    ("runtime.python", "python3.12"),
    ("runtime.root", "/synthetic/" + "a" * 256),
    ("runtime.packages", "/synthetic/\x00packages"),
    ("serving_scope.profile", False),
    ("serving_scope.code_identity", "\ud800"),
    ("serving_scope.artifact_sha256", "b" * 64),
    ("serving_scope.tokenizer_definition_fingerprint", "sha256:" + "b" * 64),
    ("manifest.schema_version", 1.0),
    ("manifest.lock.schema_version", True),
    ("manifest.lock.role", "embedding"),
    ("manifest.lock.artifact_sha256", None),
    ("manifest.lock.artifact_sha256", "b" * 64),
    ("manifest.lock.model_name", 17),
    ("manifest.lock.license_status", "pass"),
    ("manifest.lock.gguf", {}),
    ("manifest.lock.runtime", {"name": "synthetic", "version": 1}),
    ("manifest.lock.runtime", {"name": "synthetic"}),
    ("manifest.qualification.schema_version", True),
    ("manifest.qualification.recorded_at", "2026-12-22T00:00:00"),
    ("manifest.qualification.recorded_at", 1_767_052_800),
    ("manifest.qualification.metrics", {"synthetic": True}),
    ("manifest.qualification.metrics", {"synthetic": "1.0"}),
    ("manifest.qualification.extra", None),
])
def test_closed_metadata_refuses_before_artifact(
    declared_file, monkeypatch, no_runtime, member, value,
):
    path, row, _ = declared_file
    *parents, field = member.split(".")
    target = row
    for parent in parents:
        target = target[parent]
    target[field] = value
    pin = _write(path, _bytes(row))
    monkeypatch.setattr(native, "_read_artifact", _unexpected)
    assert declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize(("original", "replacement"), [
    (b'"schema":1', b'"schema":1,"schema":1'),
    (b'"schema":1', b'"schema":1,"sch\\u0065ma":1'),
    (b'"role":"reranker"', b'"role":"reranker","role":"reranker"'),
    (b'"client_exchange_cap":1.25', b'"client_exchange_cap":NaN'),
    (b'"client_exchange_cap":1.25', b'"client_exchange_cap":1e9999'),
    (b'"client_exchange_cap":1.25', b'"client_exchange_cap":1e-9999'),
    (b'"client_exchange_cap":1.25', b'"client_exchange_cap":120.000000000000000001'),
    (b'"client_exchange_cap":1.25', b'"client_exchange_cap":1.' + b'0' * 64),
    (b'"limit":500', b'"limit":12345678901234567'),
    (b',"limit":500', b''),
    (b'"runtime":{', b'"runtime":[[[[[[{'),
    (b'"private_root"', b'"\xff"'),
])
def test_ambiguous_or_malformed_wire_refuses(
    declared_file, monkeypatch, no_runtime, original, replacement,
):
    path, row, _ = declared_file
    raw = _bytes(row)
    assert original in raw and original != replacement
    pin = _write(path, raw.replace(original, replacement, 1))
    monkeypatch.setattr(native, "_read_artifact", _unexpected)
    assert declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("case", ["wrong-mode", "wrong-parent", "symlink", "excess", "bad-path"])
def test_checked_file_refuses_before_decoding(declared_file, monkeypatch, no_runtime, case):
    path, row, _ = declared_file
    raw = _bytes(row)
    if case == "excess":
        raw = raw.ljust(64 * 1024 + 1, b" ")
    pin = _write(path, raw, mode=0o644 if case == "wrong-mode" else 0o600)
    if case == "wrong-parent":
        path.parent.chmod(0o755)
    elif case == "symlink":
        link = path.with_name("declaration-link.json")
        link.symlink_to(path)
        path = link
    elif case == "bad-path":
        path = str(path.parent) + "/./" + path.name
    monkeypatch.setattr(declaration, "_decode", _unexpected)
    assert declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("case", ["changed", "excess", "symlink", "changed-during-read"])
def test_artifact_refusal(declared_file, monkeypatch, no_runtime, case):
    path, row, artifact = declared_file
    pin = _write(path, _bytes(row))
    changes = []
    if case == "changed":
        artifact.write_bytes(b'{"synthetic":"different bytes"}')
    elif case == "excess":
        with artifact.open("r+b") as output:
            output.truncate(32_000_001)
    elif case == "symlink":
        alternate = artifact.rename(artifact.with_suffix(".other"))
        artifact.symlink_to(alternate)
    else:
        inode = artifact.stat().st_ino
        real_read = os.read

        def read(fd, size):
            data = real_read(fd, size)
            if data and not changes and os.fstat(fd).st_ino == inode:
                artifact.write_bytes(b"x" * len(data))
                changes.append(len(data))
            return data

        monkeypatch.setattr(os, "read", read)
    assert declaration.read_approved_serving_rerank_declaration(
        str(path), pin, time.monotonic() + 10.0,
    ) is None
    if case == "changed-during-read":
        assert changes == [len(b'{"synthetic":"tokenizer bytes"}')]


@pytest.mark.parametrize("end", [0.0, float("inf"), float("nan"), True])
def test_invalid_end_stops_before_file_work(declared_file, monkeypatch, no_runtime, end):
    path, row, _ = declared_file
    pin = _write(path, _bytes(row))
    monkeypatch.setattr(checked_file, "_read", _unexpected)
    assert declaration.read_approved_serving_rerank_declaration(str(path), pin, end) is None


@pytest.mark.parametrize("fault", [None, KeyboardInterrupt("synthetic cleanup interruption")])
def test_checked_file_cleanup_precedes_expiry_or_interruption(
    declared_file, monkeypatch, no_runtime, fault,
):
    path, row, _ = declared_file
    raw = _bytes(row)
    pin = _write(path, raw)
    end = time.monotonic() + 10.0
    observed = _observe_serving_read(monkeypatch)
    monkeypatch.setattr(declaration, "_decode", _unexpected)

    def monotonic():
        if observed.leaves and len(observed.closes) == len(observed.opens):
            if fault is not None:
                raise fault
            return end
        return time.monotonic()

    monkeypatch.setattr(checked_file, "time", SimpleNamespace(monotonic=monotonic))
    if fault is None:
        assert declaration.read_approved_serving_rerank_declaration(str(path), pin, end) is None
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            declaration.read_approved_serving_rerank_declaration(str(path), pin, end)
        assert caught.value is fault
    _assert_serving_release(observed, end, leaf_opens=1)


@pytest.mark.parametrize("stage", ["before-artifact", "after-artifact", "after-hash"])
def test_same_end_withholds_late_result(declared_file, monkeypatch, no_runtime, stage):
    path, row, _ = declared_file
    pin = _write(path, _bytes(row))
    end = time.monotonic() + 10.0
    observations = []
    expires_at = {"before-artifact": 1, "after-artifact": 2, "after-hash": 3}[stage]

    def monotonic():
        observations.append(end)
        return end if len(observations) == expires_at else end - 1.0

    if stage == "before-artifact":
        monkeypatch.setattr(native, "_read_artifact", _unexpected)
    monkeypatch.setattr(declaration, "monotonic", monotonic)
    assert declaration.read_approved_serving_rerank_declaration(str(path), pin, end) is None
    assert len(observations) == expires_at


def test_native_read_interruption_propagates_by_identity(
    declared_file, monkeypatch, no_runtime,
):
    path, row, _ = declared_file
    pin = _write(path, _bytes(row))
    interruption = SystemExit("synthetic native reader interruption")

    def interrupted(*args):
        raise interruption

    monkeypatch.setattr(native, "_read_artifact", interrupted)
    with pytest.raises(SystemExit) as caught:
        declaration.read_approved_serving_rerank_declaration(
            str(path), pin, time.monotonic() + 10.0,
        )
    assert caught.value is interruption
