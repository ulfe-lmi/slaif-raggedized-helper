"""The checked plan's startup binding carries both current-file references."""

import time

from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority

from test_private_online_serving_plan_supply import (  # noqa: F401
    _STAGES,
    _prepare,
    _track,
    app_data,
    approved_supply,
    checked_supply,
    declaration,
    dual,
    lease_world,
)


def test_checked_plan_references_stop_at_the_operation_boundary(
    approved_supply, monkeypatch,  # noqa: F811
):
    startup_end = approved_supply.arguments["startup_end"]
    admitted = {}
    reads = []
    read = checked_file._read_checked

    def track_read(path, end, cap, refusal):
        reads.append((path, end))
        return read(path, end, cap, refusal)

    def record_admission(label, result):
        assert label not in admitted
        admitted[label] = result

    monkeypatch.setattr(checked_file, "_read_checked", track_read)
    with monkeypatch.context() as tracking:
        _track(tracking, _STAGES[:2], [], after=record_admission)
        prepared = _prepare(approved_supply).prepared
    annotation = admitted["annotation"]
    plan = admitted["plan"]
    binding = prepared.policy_observation

    assert type(binding) is authority._BoundAnnotationPolicyObservation
    assert binding._approved is annotation and binding._end is startup_end
    gateway, rerank = binding._current_references
    assert gateway is plan.gateway_current
    assert rerank is plan.rerank_current
    assert repr(binding) == "_BoundAnnotationPolicyObservation(<redacted>)"

    plan_paths = [
        str(approved_supply.path), plan.annotation.path, plan.rerank.path,
        plan.batch.path, gateway.path, rerank.path,
    ]
    plan_reads = [(path, end) for path, end in reads if path in plan_paths]
    assert [path for path, _ in plan_reads] == plan_paths
    assert all(end is startup_end for _, end in plan_reads)
    reads.clear()

    operation_end = time.monotonic() + 10.0
    operation = authority._bind_operation_policy_observation(binding, operation_end)
    ordinary = annotation.bind(startup_end)
    assert type(operation) is type(ordinary) is type(binding)
    assert operation is not binding
    assert operation._approved is ordinary._approved is annotation
    assert operation._end is operation_end and ordinary._end is startup_end
    assert operation._current_references is ordinary._current_references is None
    assert binding._current_references[0] is gateway
    assert binding._current_references[1] is rerank
    assert reads == []

    assert binding() == operation() == ordinary() == prepared.policy == annotation.policy
    assert [path for path, _ in reads] == [plan.annotation.path] * 3
    assert reads[0][1] is reads[2][1] is startup_end
    assert reads[1][1] is operation_end
    assert approved_supply.counted == []
