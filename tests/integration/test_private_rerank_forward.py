"""Synthetic resident forward evidence with a recording in-memory framework."""

from concurrent.futures import CancelledError
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_forward as forward


_END = 20
_CUDA_ZERO = SimpleNamespace(type='cuda', index=0)
_CPU = SimpleNamespace(type='cpu', index=None)


class Tensor:
    def __init__(self, framework, values, shape, dtype, device):
        self.framework = framework
        self.values = values
        self.shape = shape
        self.dtype = dtype
        self.device = device

    def is_floating_point(self):
        return self.dtype in (self.framework.float16, self.framework.float32)

    def is_complex(self):
        return self.dtype == 'complex'

    def to(self, *, device, dtype):
        self.framework.record(('convert', device, dtype))
        assert self.device == _CUDA_ZERO and self.dtype == self.framework.float16
        assert device == 'cpu' and dtype == self.framework.float32
        if self.framework.converted is not None:
            return self.framework.converted
        return Tensor(self.framework, self.values, self.shape, dtype, _CPU)

    def tolist(self):
        self.framework.record(('tolist',))
        assert self.device == _CPU and self.dtype == self.framework.float32
        return self.values


class RecordingTorch:
    long = 'int64'
    float16 = 'float16'
    float32 = 'float32'

    def __init__(self):
        self.events = []
        self.now = 10
        self.expire_at = None
        self.failure = None
        self.fail_at = None
        self.converted = None
        self.inference = False
        self.autocast_disabled = False

    def record(self, event):
        self.events.append(event)
        if event[0] == self.expire_at:
            self.now = _END
        if event[0] == self.fail_at:
            raise self.failure

    @contextmanager
    def inference_mode(self):
        self.record(('inference-enter',))
        self.inference = True
        try:
            yield
        finally:
            self.inference = False
            self.record(('inference-exit',))

    @contextmanager
    def autocast(self, *, device_type, enabled):
        assert self.inference and device_type == 'cuda' and enabled is False
        self.record(('autocast-enter',))
        self.autocast_disabled = True
        try:
            yield
        finally:
            self.autocast_disabled = False
            self.record(('autocast-exit',))

    def tensor(self, rows, *, dtype, device):
        rows = tuple(tuple(row) for row in rows)
        self.record(('tensor', rows, dtype, device))
        assert dtype == self.long and device == 'cuda:0'
        assert all(len(row) == len(rows[0]) for row in rows)
        return Tensor(self, rows, (len(rows), len(rows[0])), dtype, _CUDA_ZERO)

    def is_tensor(self, value):
        return isinstance(value, Tensor) and value.framework is self


class RecordingClassifier:
    def __init__(self, torch):
        self.torch = torch
        self.training = False
        self.child = SimpleNamespace(training=False)
        self.num_labels = 1
        self.config = SimpleNamespace(model_type='xlm-roberta', num_labels=1, vocab_size=32,
                                      pad_token_id=1, max_position_embeddings=1282)
        self.weights = [Tensor(torch, None, (2,), torch.float16, _CUDA_ZERO)]
        self.constants = [Tensor(torch, None, (2,), torch.long, _CUDA_ZERO)]
        self.logits = None

    def modules(self):
        return iter((self, self.child))

    def parameters(self):
        self.torch.record(('parameters',))
        return iter(self.weights)

    def buffers(self):
        return iter(self.constants)

    def __call__(self, *, input_ids, attention_mask, return_dict):
        torch = self.torch
        assert torch.inference and torch.autocast_disabled and return_dict is True
        assert torch.is_tensor(input_ids) and torch.is_tensor(attention_mask)
        assert input_ids.dtype == attention_mask.dtype == torch.long
        assert input_ids.device == attention_mask.device == _CUDA_ZERO
        torch.record(('model', input_ids.values, attention_mask.values))
        if self.logits is not None:
            return SimpleNamespace(logits=self.logits)
        values = [[float(row[0]) - 8.5] for row in input_ids.values]
        return SimpleNamespace(logits=Tensor(torch, values, (len(values), 1), torch.float16,
                                             _CUDA_ZERO))


@pytest.fixture
def resident(monkeypatch):
    torch = RecordingTorch()
    model = RecordingClassifier(torch)
    monkeypatch.setattr(forward, 'time', SimpleNamespace(monotonic=lambda: torch.now))
    return model, torch


def _score(resident, rows=((9, 2),), *, end=_END, ceiling=4):
    return forward.forward_rerank_batch(*resident, rows, operation_end=end, batch_ceiling=ceiling)


def _events(resident):
    return [event[0] for event in resident[1].events]


def test_uneven_partial_batch_preserves_order_and_attends_native_pad(resident):
    _, torch = resident
    rows = ((12, 1, 0, 31), (2,), (7, 3))
    expected_ids = ((12, 1, 0, 31), (2, 1, 1, 1), (7, 3, 1, 1))
    expected_masks = ((1, 1, 1, 1), (1, 0, 0, 0), (1, 1, 0, 0))
    scores = _score(resident, rows)
    assert type(scores) is tuple and scores == (3.5, -6.5, -1.5)
    assert all(type(score) is float for score in scores)
    assert torch.events == [
        ('parameters',), ('inference-enter',), ('autocast-enter',),
        ('tensor', expected_ids, 'int64', 'cuda:0'),
        ('tensor', expected_masks, 'int64', 'cuda:0'),
        ('model', expected_ids, expected_masks), ('convert', 'cpu', 'float32'), ('tolist',),
        ('autocast-exit',), ('inference-exit',),
    ]


@pytest.mark.parametrize('ceiling', [1, 2, 4, 8])
def test_qualified_batch_ceiling_and_exact_token_limit(resident, ceiling):
    rows = tuple((index + 2,) + (31,) * 1279 for index in range(ceiling))
    assert _score(resident, rows, ceiling=ceiling) == tuple(index - 6.5 for index in range(ceiling))
    calls = [event for event in resident[1].events if event[0] == 'model']
    assert calls == [('model', rows, ((1,) * 1280,) * ceiling)]


@pytest.mark.parametrize(('rows', 'ceiling'), [
    ((), 4), ([(2,)], 4), (([2],), 4), (((),), 4), (((2,) * 1281,), 4),
    (((2,),) * 9, 8), (((2,), (3,)), 1), (((2,),), 3), (((2,),), True), (((2,),), 4.0),
    (((2,), (True,)), 4), (((2,), (-1,)), 4), (((2,), (32,)), 4), (((2,), (3.0,)), 4),
], ids=[
    'empty-batch', 'mutable-batch', 'mutable-row', 'empty-row', 'overlong-row',
    'over-eight', 'over-profile', 'unqualified-ceiling', 'bool-ceiling', 'float-ceiling',
    'bool-id', 'negative-id', 'vocab-end', 'float-id',
])
def test_input_refusal_precedes_tensor_creation_and_model_call(resident, rows, ceiling):
    with pytest.raises(forward.RerankForwardError, match='^reranker forward inputs refused$'):
        _score(resident, rows, ceiling=ceiling)
    assert 'tensor' not in _events(resident) and 'model' not in _events(resident)


def test_native_pad_uses_reserved_position_with_one_token_row(resident):
    model, torch = resident
    model.config.max_position_embeddings = 5
    rows = ((3, 1, 4, 5), (1,))
    assert _score(resident, rows) == (-5.5, -7.5)
    assert ('model', (rows[0], (1, 1, 1, 1)), ((1, 1, 1, 1), (1, 0, 0, 0))) in torch.events


@pytest.mark.parametrize('row', [(3, 2, 4, 5), (1, 1, 1, 1, 1, 1)],
                         ids=['position-overflow', 'width-overflow'])
def test_position_limits_refuse_before_tensor_creation(resident, row):
    resident[0].config.max_position_embeddings = 5
    with pytest.raises(forward.RerankForwardError, match='^reranker forward positions refused$'):
        _score(resident, (row,))
    assert 'tensor' not in _events(resident) and 'model' not in _events(resident)


@pytest.mark.parametrize(('target', 'field', 'value'), [
    ('model', 'training', True), ('child', 'training', True),
    ('config', 'model_type', 'roberta'), ('config', 'num_labels', True),
    ('config', 'num_labels', 2), ('model', 'num_labels', 2), ('config', 'vocab_size', 0),
    ('config', 'pad_token_id', -1), ('config', 'pad_token_id', 32),
    ('config', 'pad_token_id', True), ('config', 'max_position_embeddings', 2),
    ('model', 'weights', ()), ('weight', 'device', _CPU),
    ('weight', 'device', SimpleNamespace(type='cuda', index=1)), ('weight', 'dtype', 'float32'),
    ('buffer', 'device', _CPU), ('buffer', 'dtype', 'float32'),
], ids=[
    'training', 'child-training', 'other-model-type', 'bool-labels', 'two-config-labels',
    'two-model-labels', 'empty-vocab', 'negative-pad', 'pad-outside-vocab', 'bool-pad',
    'no-usable-positions', 'no-weights', 'cpu-weight', 'cuda-one-weight', 'fp32-weight',
    'cpu-buffer', 'fp32-buffer',
])
def test_model_contract_refusal_precedes_tensor_creation(resident, target, field, value):
    model, _ = resident
    targets = dict(model=model, child=model.child, config=model.config, weight=model.weights[0],
                   buffer=model.constants[0])
    setattr(targets[target], field, value)
    with pytest.raises(forward.RerankForwardError, match='^reranker forward model refused$'):
        _score(resident)
    assert 'tensor' not in _events(resident) and 'model' not in _events(resident)


@pytest.mark.parametrize(('shape', 'device', 'dtype'), [
    ((2,), _CUDA_ZERO, 'float16'), ((1, 1), _CUDA_ZERO, 'float16'),
    ((2, 2), _CUDA_ZERO, 'float16'), ((2, 1), _CPU, 'float16'),
    ((2, 1), SimpleNamespace(type='cuda', index=1), 'float16'), ((2, 1), _CUDA_ZERO, 'float32'),
], ids=['rank-one', 'short-batch', 'two-columns', 'cpu', 'cuda-one', 'fp32'])
def test_malformed_logits_refuse_before_cpu_copy(resident, shape, device, dtype):
    model, torch = resident
    model.logits = Tensor(torch, [[7.0], [8.0]], shape, dtype, device)
    with pytest.raises(forward.RerankForwardError, match='^reranker forward output refused$'):
        _score(resident, ((2,), (3,)))
    assert _events(resident).count('model') == 1 and 'convert' not in _events(resident)


def test_tensor_lookalike_is_refused(resident):
    resident[0].logits = SimpleNamespace(shape=(1, 1), device=_CUDA_ZERO, dtype='float16')
    with pytest.raises(forward.RerankForwardError, match='^reranker forward output refused$'):
        _score(resident)
    assert 'convert' not in _events(resident)


@pytest.mark.parametrize(('device', 'dtype', 'shape'), [
    (_CUDA_ZERO, 'float32', (1, 1)), (_CPU, 'float16', (1, 1)), (_CPU, 'float32', (1,)),
], ids=['cuda', 'fp16', 'wrong-shape'])
def test_malformed_cpu_conversion_refuses_before_score_materialization(
    resident, device, dtype, shape,
):
    _, torch = resident
    torch.converted = Tensor(torch, [[3.5]], shape, dtype, device)
    with pytest.raises(forward.RerankForwardError, match='^reranker forward output refused$'):
        _score(resident)
    assert 'convert' in _events(resident) and 'tolist' not in _events(resident)


@pytest.mark.parametrize('rows', [
    [[3.5], [float('nan')]], [[3.5], [float('inf')]], [[3.5], [-float('inf')]],
    [[3.5], [True]], [[3.5], [4]], [[3.5], ['4.0']], [[3.5], [4.0, 5.0]],
    [[3.5]], [3.5, 4.0],
], ids=['nan', 'inf', 'negative-inf', 'bool', 'int', 'text', 'extra-score', 'missing', 'flat'])
def test_malformed_scores_refuse_the_whole_batch(resident, rows):
    model, torch = resident
    model.logits = Tensor(torch, rows, (2, 1), 'float16', _CUDA_ZERO)
    with pytest.raises(forward.RerankForwardError, match='^reranker forward output refused$'):
        _score(resident, ((2,), (3,)))
    assert _events(resident).count('model') == _events(resident).count('tolist') == 1


@pytest.mark.parametrize('end', [None, True, '20', float('nan'), float('inf'), -float('inf'),
                                10**400, 9.0, 10.0],
                         ids=['none', 'bool', 'text', 'nan', 'inf', 'negative-inf', 'overflow',
                              'elapsed', 'equal'])
def test_invalid_or_elapsed_original_end_precedes_effects(resident, end):
    with pytest.raises(forward.RerankForwardDeadline, match='^reranker forward deadline exceeded$'):
        _score(resident, end=end)
    assert _events(resident) == []


@pytest.mark.parametrize(('event', 'model_calls', 'copies'), [
    ('parameters', 0, 0), ('autocast-enter', 0, 0), ('tensor', 0, 0),
    ('model', 1, 0), ('convert', 1, 1), ('tolist', 1, 1), ('inference-exit', 1, 1),
])
def test_original_end_is_checked_through_result_release(resident, event, model_calls, copies):
    resident[1].expire_at = event
    with pytest.raises(forward.RerankForwardDeadline, match='^reranker forward deadline exceeded$'):
        _score(resident)
    assert _events(resident).count('model') == model_calls
    assert _events(resident).count('convert') == copies
    assert not resident[1].inference and not resident[1].autocast_disabled


@pytest.mark.parametrize(('event', 'error_type'), [
    ('tensor', KeyboardInterrupt), ('model', KeyboardInterrupt), ('convert', InterruptedError),
    ('inference-exit', SystemExit),
    ('tensor', CancelledError), ('model', CancelledError), ('convert', CancelledError),
    ('inference-exit', CancelledError),
])
def test_interruption_preserves_identity_and_unwinds_context(resident, event, error_type):
    _, torch = resident
    torch.fail_at = event
    torch.failure = error_type('synthetic non-authoritative marker')
    with pytest.raises(error_type) as caught:
        _score(resident)
    assert caught.value is torch.failure
    assert not torch.inference and not torch.autocast_disabled
    assert _events(resident).count('model') == (0 if event == 'tensor' else 1)


def test_framework_failure_returns_only_the_bounded_error(resident):
    _, torch = resident
    torch.fail_at = 'model'
    torch.failure = RuntimeError('synthetic non-authoritative marker')
    with pytest.raises(forward.RerankForwardError, match='^reranker forward failed$') as caught:
        _score(resident)
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert 'convert' not in _events(resident)
    assert not torch.inference and not torch.autocast_disabled
