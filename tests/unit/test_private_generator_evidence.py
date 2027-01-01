"""Bounded synthetic tests of the private excerpt count role."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import private_generator_evidence as evidence
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_plan_counts import EvidenceCountRole

_DEFINITION = native.Definition(
    Path("/synthetic/artifact.json"), "a" * 64, "0.21.4",
    "generator_evidence", "synthetic-revision", "identity",
)
_RUNTIME = native.Runtime(Path("/synthetic/runtime"), Path("/synthetic/packages"), "python3.12")


@pytest.fixture
def count(monkeypatch):
    action = Mock(return_value=SimpleNamespace(count=17))
    monkeypatch.setattr(native, "count", action)
    monkeypatch.setattr(evidence.time, "monotonic", lambda: 100.0)
    return action


@pytest.mark.parametrize(("sequence", "rendered"), [
    ((('Živjo', '"line\n"'), ('世界',)), '[["Živjo","\\"line\\n\\""],["世界"]]'),
    ((('世界',), ('Živjo', '"line\n"')), '[["世界"],["Živjo","\\"line\\n\\""]]'),
    ((('Živjo', '"line\n"', '世界'),), '[["Živjo","\\"line\\n\\"","世界"]]'),
])
def test_exact_ordered_render_and_one_call(count, sequence, rendered):
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    assert type(role) is EvidenceCountRole
    assert type(role.counter) is EvidenceSequenceCounterWithEnd
    assert role.tokenizer_artifact_sha256 == _DEFINITION.sha256
    assert role.preprocessing_identity == "identity"
    assert role.grouped_excerpt_policy == "json-groups-utf8-special-v1"
    count.assert_not_called()
    assert role.counter(sequence, 130.0) == 17
    count.assert_called_once_with(
        _DEFINITION, _RUNTIME, rendered, policy=native.Policy(), end=130.0,
    )


def test_declarations_are_snapshotted(count):
    definition = replace(_DEFINITION)
    runtime = replace(_RUNTIME)
    role = evidence.generator_evidence_role(definition, runtime)
    object.__setattr__(definition, "sha256", "f" * 64)
    object.__setattr__(runtime, "root", Path("/synthetic/other"))
    assert role.counter((("excerpt",),), 101.0) == 17
    count.assert_called_once_with(
        _DEFINITION, _RUNTIME, '[["excerpt"]]', policy=native.Policy(wall_seconds=1.0), end=101.0,
    )


@pytest.mark.parametrize(("definition", "runtime"), [
    (replace(_DEFINITION, role="bge_body"), _RUNTIME),
    (replace(_DEFINITION, preprocessing="other"), _RUNTIME),
    (replace(_DEFINITION, backend_version="0.22.0"), _RUNTIME),
    (replace(_DEFINITION, sha256="A" * 64), _RUNTIME),
    (replace(_DEFINITION, model_revision=""), _RUNTIME),
    (replace(_DEFINITION, artifact=Path("relative")), _RUNTIME),
    (_DEFINITION, replace(_RUNTIME, packages=Path("relative"))),
    (_DEFINITION, replace(_RUNTIME, python="python3.13")),
    (_DEFINITION, replace(_RUNTIME, root="/synthetic/runtime")),
])
def test_invalid_declarations_refuse_before_count(count, definition, runtime):
    with pytest.raises(ValueError, match="^generator evidence declaration refused$"):
        evidence.generator_evidence_role(definition, runtime)
    count.assert_not_called()


@pytest.mark.parametrize("sequence", [
    (), ((),), [["excerpt"]], (["excerpt"],), ("",), (("",),),
    ((b"excerpt",),), (("\ud800",),), (("a",) * 16, ("b",)), (("a",),) * 17,
    (("x" * 200_001,),), (("x" * 50_001,), ("y" * 50_000,)),
    (("\n" * 60_000,),), (("é" * 40_000,),), (("x" * 100_000,),),
])
def test_invalid_sequences_refuse_before_count(count, sequence):
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    with pytest.raises(ValueError, match="^generator evidence count refused$"):
        role.counter(sequence, 101.0)
    count.assert_not_called()


@pytest.mark.parametrize("end", [100, 100.0, 130.001, float("nan"), float("inf")])
def test_invalid_ends_refuse_before_count(count, end):
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    with pytest.raises(ValueError, match="^generator evidence count refused$"):
        role.counter((("excerpt",),), end)
    count.assert_not_called()


@pytest.mark.parametrize(("after_render", "after_count"), [(101.0, 101.0), (100.75, 101.0)])
def test_render_and_count_use_original_end(count, monkeypatch, after_render, after_count):
    times = iter((100.0, after_render, after_count))
    monkeypatch.setattr(evidence.time, "monotonic", lambda: next(times))
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    with pytest.raises(ValueError, match="^generator evidence count refused$"):
        role.counter((("excerpt",),), 101.0)
    if after_render >= 101.0:
        count.assert_not_called()
    else:
        count.assert_called_once_with(
            _DEFINITION, _RUNTIME, '[["excerpt"]]',
            policy=native.Policy(wall_seconds=0.25), end=101.0,
        )


def test_worker_errors_remain_private_and_interruption_propagates(count):
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    count.side_effect = native.TokenizerError("synthetic private detail")
    with pytest.raises(ValueError, match="^generator evidence count refused$"):
        role.counter((("excerpt",),), 101.0)
    interrupt = KeyboardInterrupt("synthetic interruption")
    count.side_effect = interrupt
    with pytest.raises(KeyboardInterrupt) as caught:
        role.counter((("excerpt",),), 101.0)
    assert caught.value is interrupt


def test_native_role_refuses_pair_and_artifact_mismatch(monkeypatch):
    read = Mock(return_value=b"synthetic mismatching artifact")
    monkeypatch.setattr(native, "_read_artifact", read)
    with pytest.raises(native.TokenizerError):
        native.count(_DEFINITION, _RUNTIME, "excerpt", "pair")
    read.assert_not_called()
    role = evidence.generator_evidence_role(_DEFINITION, _RUNTIME)
    with pytest.raises(ValueError, match="^generator evidence count refused$"):
        role.counter((("excerpt",),), evidence.time.monotonic() + 2.0)
    read.assert_called_once_with(_DEFINITION.artifact, native.Policy().max_artifact_bytes)

@pytest.mark.parametrize("late_preparation", [False, True])
def test_worker_uses_original_absolute_end(monkeypatch, late_preparation):
    artifact = b"synthetic artifact"
    definition = replace(_DEFINITION, sha256=hashlib.sha256(artifact).hexdigest())
    role = evidence.generator_evidence_role(definition, _RUNTIME)
    now = [100.0]
    monkeypatch.setattr(native.time, "monotonic", lambda: now[0])
    render = evidence._render
    count = native.count

    def render_with_delay(*args):
        result = render(*args)
        now[0] = 100.75
        return result

    def count_with_delay(*args, **kwargs):
        now[0] = 100.80
        return count(*args, **kwargs)

    def prepare_argv(runtime, artifact_path, request_path):
        assert artifact_path.read_bytes() == artifact
        request = json.loads(request_path.read_bytes())
        assert request["text"] == '[["excerpt"]]'
        assert request["pair"] is None
        now[0] = 101.0 if late_preparation else 100.90
        return [request["nonce"]]

    worker = Mock(side_effect=lambda argv, cap, deadline: json.dumps({
        "nonce": argv[0], "count": 17, "version": "0.21.4",
    }).encode("utf-8"))
    monkeypatch.setattr(evidence, "_render", render_with_delay)
    monkeypatch.setattr(native, "count", count_with_delay)
    monkeypatch.setattr(native, "_read_artifact", lambda path, limit: artifact)
    monkeypatch.setattr(native, "_argv", prepare_argv)
    monkeypatch.setattr(native, "_run", worker)

    if late_preparation:
        with pytest.raises(ValueError, match="^generator evidence count refused$"):
            role.counter((("excerpt",),), 101.0)
        worker.assert_not_called()
    else:
        assert role.counter((("excerpt",),), 101.0) == 17
        worker.assert_called_once()
        assert worker.call_args.args[1:] == (native.Policy().max_output, 101.0)
