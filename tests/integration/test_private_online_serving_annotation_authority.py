"""Approved annotation authority through real checked files and job inventory."""

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input as commands
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority
from slaif_raggedized_helper import private_online_serving_job_inputs as job_inputs
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import private_report_publication as publication
from slaif_raggedized_helper import provenance_records as provenance

from test_contextualization_command_input import _write_private
from test_contextualization_owned_reuse import POLICY
from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
from test_private_online_serving_job_inputs import RESTRICTIONS, approved_batch  # noqa: F401
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_owner_inventory import GRANTS_OK, TEMPLATE_ID
from test_private_online_serving_startup_store_lease import dual  # noqa: F401


OTHER_DIGEST = "sha256:" + "f" * 64


def _document(**fields):
    return {
        "schema": 1,
        "grants": GRANTS_OK.model_dump(mode="json"),
        "restrictions": RESTRICTIONS.model_dump(mode="json"),
        "template_id": TEMPLATE_ID,
        "policy": POLICY,
        "runtime": None,
    } | fields


def _wire(record):
    return json.dumps(record, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def _approved_file(tmp_path, raw):
    path = _write_private(tmp_path / "authority", "approval.json", raw)
    return path, sha256(raw).hexdigest()


def _refused(observe):
    with pytest.raises(authority.ServingAnnotationAuthorityRefused) as caught:
        observe()
    assert caught.value.args == ("private serving annotation authority refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert caught.value.__suppress_context__


@pytest.mark.parametrize("case", ["matching", "different-policy", "empty-versions"])
def test_checked_authority_reaches_real_job_inventory(
    tmp_path, approved_batch, monkeypatch, case,  # noqa: F811
):
    prepared, references = approved_batch
    document = _document()
    if case == "different-policy":
        document["policy"] = OTHER_DIGEST
    if case == "empty-versions":
        document["restrictions"]["versions"] = []
    path, pin = _approved_file(tmp_path, _wire(document))
    approved = authority.read_approved_serving_annotation_authority(path, pin, prepared.startup_end)
    assert type(approved) is authority.ApprovedServingAnnotationAuthority
    assert approved.bind(prepared.startup_end)() == document["policy"]
    assert pin not in repr(approved) and path not in repr(approved)
    assert approved.policy not in repr(approved) and repr(approved) == str(approved)
    with pytest.raises(FrozenInstanceError):
        approved.policy = OTHER_DIGEST

    reads = []
    read = checked_file.read

    def track_read(kind, path, end):
        assert end is prepared.startup_end
        reads.append(kind)
        return read(kind, path, end)

    def prepare():
        return job_inputs.prepare_serving_job_inventory(
            prepared, references,
            grants=approved.grants, restrictions=approved.restrictions,
            template_id=approved.template_id, policy=approved.policy, runtime=approved.runtime,
        )

    monkeypatch.setattr(checked_file, "read", track_read)
    if case == "matching":
        result = prepare()
        assert type(result) is inventory.ServingOwnerInventory
        assert result.end is prepared.startup_end
        assert (result.snapshot_id, result.generation) == (
            prepared.declaration.expected_snapshot_id, prepared.declaration.expected_generation,
        )
        assert tuple(row.chunk_id for row in result.owners) == tuple(
            reference.chunk_id for reference in references
        )
        assert reads == ["declaration", "plan"] * len(references)
    else:
        with pytest.raises(job_inputs.ServingJobInputsRefused):
            prepare()
        assert reads == ["declaration", "plan"]


@pytest.mark.parametrize("restrictions, expected", [
    pytest.param(None, None, id="absent"),
    pytest.param({"schema_version": 1}, (None, None), id="present"),
    pytest.param({"schema_version": 1, "corpora": None}, (None, None), id="null-axis"),
    pytest.param({"schema_version": 1, "corpora": [], "versions": []}, ((), ()), id="empty-axes"),
])
def test_restrictions_preserve_null_and_empty(tmp_path, restrictions, expected):
    document = _document(
        grants={"schema_version": 1, "corpora": [], "versions": [], "labels": []},
        restrictions=restrictions, runtime=OTHER_DIGEST,
    )
    path, pin = _approved_file(tmp_path, _wire(document))
    approved = authority.read_approved_serving_annotation_authority(
        path, pin, time.monotonic() + 10.0,
    )
    assert type(approved.grants) is provenance.Grants
    assert approved.grants.corpora == approved.grants.versions == approved.grants.labels == ()
    assert approved.runtime == OTHER_DIGEST
    if expected is None:
        assert approved.restrictions is None
    else:
        assert type(approved.restrictions) is provenance.Restrictions
        assert (approved.restrictions.corpora, approved.restrictions.versions) == expected


@pytest.mark.parametrize("size", [0, 65_536, 65_537])
def test_checked_file_size_bound(tmp_path, monkeypatch, size):
    raw = _wire(_document()).ljust(size) if size else b""
    path, pin = _approved_file(tmp_path, raw)
    end = time.monotonic() + 10.0
    observed = _observe_serving_read(monkeypatch)
    approved = authority.read_approved_serving_annotation_authority(path, pin, end)
    assert (approved is not None) == (size == 65_536)
    _assert_serving_release(observed, end, leaf_opens=int(size == 65_536))


@pytest.mark.parametrize("pin_change", ["wrong", "prefix", "uppercase", "short", "newline", "type"])
def test_independent_file_pin(tmp_path, pin_change):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    pins = {
        "wrong": "0" * 64, "prefix": "sha256:" + pin, "uppercase": pin.upper(),
        "short": pin[:-1], "newline": pin + "\n", "type": pin.encode(),
    }
    assert authority.read_approved_serving_annotation_authority(
        path, pins[pin_change], time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("raw", [
    pytest.param(_wire(_document(schema=2)), id="wrong-schema"),
    pytest.param(_wire(_document(schema=True)), id="boolean-schema"),
    pytest.param(_wire(_document(schema=1.0)), id="float-schema"),
    pytest.param(_wire(_document(unexpected=None)), id="unknown-member"),
    pytest.param(_wire({k: v for k, v in _document().items() if k != "restrictions"}),
                 id="missing-member"),
    pytest.param(_wire(_document(grants=None)), id="null-grants"),
    pytest.param(_wire(_document(grants={"schema_version": 1, "corpora": []})),
                 id="missing-grants-members"),
    pytest.param(_wire(_document(grants=GRANTS_OK.model_dump(mode="json") | {"corpora": "ctx"})),
                 id="non-array-scope"),
    pytest.param(_wire(_document(grants=GRANTS_OK.model_dump(mode="json") | {"versions": [1]})),
                 id="non-string-scope"),
    pytest.param(
        _wire(_document(grants=GRANTS_OK.model_dump(mode="json") | {"labels": ["a"] * 129})),
        id="scope-array-cap",
    ),
    pytest.param(_wire(_document(restrictions={})), id="missing-nested-schema"),
    pytest.param(_wire(_document(restrictions={"schema_version": True})),
                 id="boolean-nested-schema"),
    pytest.param(_wire(_document(restrictions={"schema_version": 1, "labels": []})),
                 id="unknown-nested-member"),
    pytest.param(_wire(_document(restrictions=[])), id="non-object-restrictions"),
    pytest.param(_wire(_document(template_id="other-template")), id="unsupported-template"),
    pytest.param(_wire(_document(policy=POLICY.removeprefix("sha256:"))), id="bare-plan-digest"),
    pytest.param(_wire(_document(runtime="sha256:" + "F" * 64)), id="bad-runtime-digest"),
    pytest.param(_wire(_document(runtime=float("nan"))), id="nonstandard-number"),
    pytest.param(_wire(_document())[:-1], id="truncated"),
    pytest.param(b"\xff", id="invalid-utf8"),
    pytest.param(b"[" * 65 + b"]" * 65, id="deep-structure"),
    pytest.param(b'{"sch\\u0065ma":1,' + _wire(_document())[1:], id="duplicate-decoded-top"),
    pytest.param(_wire(_document()).replace(b'"restrictions":{', b'"restrictions":{"corpora":[],'),
                 id="duplicate-nested"),
])
def test_closed_declaration_refuses_invalid_records(tmp_path, raw):
    path, pin = _approved_file(tmp_path, raw)
    assert authority.read_approved_serving_annotation_authority(
        path, pin, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("case", ["changed", "missing", "unreadable"])
def test_each_observation_rechecks_the_approved_file(tmp_path, case):
    raw = _wire(_document())
    path, pin = _approved_file(tmp_path, raw)
    end = time.monotonic() + 10.0
    approved = authority.read_approved_serving_annotation_authority(path, pin, end)
    observe = approved.bind(end)
    assert observe() == POLICY
    leaf = Path(path)
    if case == "changed":
        leaf.write_bytes(raw + b" ")
    elif case == "missing":
        leaf.unlink()
    else:
        leaf.chmod(0o644)
    _refused(observe)
    assert approved.policy == POLICY
    assert _approved_file(tmp_path, raw) == (path, pin)
    assert observe() == POLICY


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), 1, None])
def test_invalid_end_refuses_at_startup_and_observation(tmp_path, invalid):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    assert authority.read_approved_serving_annotation_authority(path, pin, invalid) is None
    approved = authority.read_approved_serving_annotation_authority(
        path, pin, time.monotonic() + 10.0,
    )
    _refused(approved.bind(invalid))


def test_independent_bindings_keep_the_original_request_end(tmp_path, monkeypatch):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    now = time.monotonic()
    startup_end, first_end, second_end = now + 1.0, now + 2.0, now + 10.0
    clock = SimpleNamespace(monotonic=lambda: now)
    monkeypatch.setattr(checked_file, "time", clock)
    monkeypatch.setattr(commands, "time", clock)
    monkeypatch.setattr(publication, "time", clock)
    seen = []
    read = checked_file._read_checked

    def track_read(path, cutoff, cap, refusal):
        seen.append(cutoff)
        return read(path, cutoff, cap, refusal)

    monkeypatch.setattr(checked_file, "_read_checked", track_read)
    approved = authority.read_approved_serving_annotation_authority(path, pin, startup_end)
    first, second = approved.bind(first_end), approved.bind(second_end)
    assert first() == second() == POLICY
    now = first_end
    _refused(first)
    assert second() == POLICY
    now = second_end
    _refused(second)
    assert len(seen) == 6
    assert all(actual is expected for actual, expected in zip(
        seen, (startup_end, first_end, second_end, first_end, second_end, second_end), strict=True,
    ))


def test_observation_deadline_crossing_during_cleanup(tmp_path, monkeypatch):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    end = time.monotonic() + 10.0
    approved = authority.read_approved_serving_annotation_authority(path, pin, end)
    observed = _observe_serving_read(monkeypatch)
    owner_factory = checked_file._Owner
    now = time.monotonic()

    def owner():
        record = owner_factory()
        cleanup = record.cleanup

        def cleanup_at_end():
            nonlocal now
            now = end
            return cleanup()

        record.cleanup = cleanup_at_end
        return record

    monkeypatch.setattr(checked_file, "_Owner", owner)
    monkeypatch.setattr(checked_file, "time", SimpleNamespace(monotonic=lambda: now))
    _refused(approved.bind(end))
    assert observed.reads
    _assert_serving_release(observed, end, leaf_opens=1)


def test_observation_deadline_crossing_after_scope_admission(tmp_path, monkeypatch):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    end = time.monotonic() + 10.0
    approved = authority.read_approved_serving_annotation_authority(path, pin, end)
    observed = _observe_serving_read(monkeypatch)
    admit = commands._admit_restrictions
    now = time.monotonic()

    def admit_at_end(value):
        nonlocal now
        result = admit(value)
        _assert_serving_release(observed, end, leaf_opens=1)
        now = end
        return result

    monkeypatch.setattr(commands, "_admit_restrictions", admit_at_end)
    monkeypatch.setattr(commands, "time", SimpleNamespace(monotonic=lambda: now))
    _refused(approved.bind(end))
    assert now is end


class _Interruption(BaseException):
    """Bounded synthetic interruption of one checked phase."""


@pytest.mark.parametrize("phase", ["startup", "observation"])
def test_checked_read_preserves_first_interruption(tmp_path, monkeypatch, phase):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    end = time.monotonic() + 10.0
    approved = authority.read_approved_serving_annotation_authority(path, pin, end)
    observed = _observe_serving_read(monkeypatch)
    owner_factory = checked_file._Owner
    first, later = _Interruption(), _Interruption()

    def read(_fd, _size, cutoff):
        assert cutoff is end
        raise first

    def owner():
        record = owner_factory()
        cleanup = record.cleanup

        def cleanup_with_interruption():
            assert cleanup() is None
            return later

        record.cleanup = cleanup_with_interruption
        return record

    monkeypatch.setattr(checked_file, "_Owner", owner)
    monkeypatch.setattr(checked_file, "_bounded_read", read)
    with pytest.raises(_Interruption) as caught:
        if phase == "startup":
            authority.read_approved_serving_annotation_authority(path, pin, end)
        else:
            approved.bind(end)()
    assert caught.value is first
    _assert_serving_release(observed, end, leaf_opens=1)
