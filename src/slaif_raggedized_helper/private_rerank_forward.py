"""One private forward batch for a resident XLM-R sequence classifier."""

import math
import time
from concurrent.futures import CancelledError


class RerankForwardError(ValueError):
    """The resident forward step could not release a complete score batch."""


class RerankForwardDeadline(RerankForwardError):
    """The operation end was invalid or reached."""

    def __init__(self):
        super().__init__('reranker forward deadline exceeded')


def _check_end(operation_end):
    if time.monotonic() >= operation_end:
        raise RerankForwardDeadline


def _on_cuda_zero(tensor):
    return tensor.device.type == 'cuda' and tensor.device.index == 0


def _model_dimensions(model, torch):
    config = model.config
    vocab, pad, positions = config.vocab_size, config.pad_token_id, config.max_position_embeddings
    if (config.model_type != 'xlm-roberta' or type(config.num_labels) is not int
            or config.num_labels != 1 or type(model.num_labels) is not int or model.num_labels != 1
            or type(vocab) is not int or not 1 <= vocab <= 2**63
            or type(pad) is not int or not 0 <= pad < vocab
            or type(positions) is not int or positions <= pad + 1
            or any(module.training is not False for module in model.modules())):
        raise RerankForwardError('reranker forward model refused')

    has_parameters = False
    for parameter in model.parameters():
        if not _on_cuda_zero(parameter) or parameter.dtype != torch.float16:
            raise RerankForwardError('reranker forward model refused')
        has_parameters = True
    if not has_parameters:
        raise RerankForwardError('reranker forward model refused')
    for buffer in model.buffers():
        if (not _on_cuda_zero(buffer) or buffer.is_complex()
                or (buffer.is_floating_point() and buffer.dtype != torch.float16)):
            raise RerankForwardError('reranker forward model refused')
    return vocab, pad, positions


def _score_batch(model, torch, sequences, operation_end):
    vocab, pad, positions = _model_dimensions(model, torch)
    if any(type(token) is not int or not 0 <= token < vocab for row in sequences for token in row):
        raise RerankForwardError('reranker forward inputs refused')

    width = max(map(len, sequences))
    # XLM-R's token-type buffer is indexed by width. Its generated positions
    # use the pad index for pad IDs and count other IDs from pad + 1.
    if width > positions or any(pad + (len(row) - row.count(pad)) >= positions
                                for row in sequences):
        raise RerankForwardError('reranker forward positions refused')
    padded = [row + (pad,) * (width - len(row)) for row in sequences]
    masks = [(1,) * len(row) + (0,) * (width - len(row)) for row in sequences]

    shape = (len(sequences), 1)
    _check_end(operation_end)
    with torch.inference_mode(), torch.autocast(device_type='cuda', enabled=False):
        _check_end(operation_end)
        ids = torch.tensor(padded, dtype=torch.long, device='cuda:0')
        _check_end(operation_end)
        attention = torch.tensor(masks, dtype=torch.long, device='cuda:0')
        _check_end(operation_end)
        logits = model(input_ids=ids, attention_mask=attention, return_dict=True).logits
        _check_end(operation_end)
        if (not torch.is_tensor(logits) or tuple(logits.shape) != shape
                or not _on_cuda_zero(logits) or logits.dtype != torch.float16):
            raise RerankForwardError('reranker forward output refused')
        _check_end(operation_end)
        cpu = logits.to(device='cpu', dtype=torch.float32)
        _check_end(operation_end)
        if (not torch.is_tensor(cpu) or tuple(cpu.shape) != shape or cpu.device.type != 'cpu'
                or cpu.dtype != torch.float32):
            raise RerankForwardError('reranker forward output refused')
        rows = cpu.tolist()
        if (type(rows) is not list or len(rows) != len(sequences)
                or any(type(row) is not list or len(row) != 1 or type(row[0]) is not float
                       or not math.isfinite(row[0]) for row in rows)):
            raise RerankForwardError('reranker forward output refused')
        scores = tuple(row[0] for row in rows)
    return scores


def forward_rerank_batch(
    model, torch, sequences: tuple[tuple[int, ...], ...], *,
    operation_end: int | float, batch_ceiling: int,
) -> tuple[float, ...]:
    """Score complete admitted native ID rows in input order under one monotonic end.

    The resident caller binds the authorized pairs and tokenizer to the admitted
    model and framework, supplies the qualified batch ceiling and owns the
    designated device, scheduling and lifecycle. The caller keeps those bindings
    stable throughout the operation and accounts for outstanding device work
    after any post-dispatch refusal or interruption. The end gates dispatch and
    release. An in-progress kernel can outlive it.

    A native pad ID retains its XLM-R pad position and is attended within the
    original row, matching the standalone all-ones attention mask. Only added
    right padding is masked out. The result contains raw finite logits.
    """
    try:
        valid_end = type(operation_end) in (int, float) and math.isfinite(operation_end)
    except OverflowError:
        valid_end = False
    if not valid_end:
        raise RerankForwardDeadline
    _check_end(operation_end)

    if (type(batch_ceiling) is not int or batch_ceiling not in (1, 2, 4, 8)
            or type(sequences) is not tuple or not 1 <= len(sequences) <= batch_ceiling
            or any(type(row) is not tuple or not 1 <= len(row) <= 1280 for row in sequences)):
        raise RerankForwardError('reranker forward inputs refused')

    try:
        scores = _score_batch(model, torch, sequences, operation_end)
    except (RerankForwardError, CancelledError, InterruptedError):
        raise
    except Exception:
        pass
    else:
        _check_end(operation_end)
        return scores
    raise RerankForwardError('reranker forward failed')
