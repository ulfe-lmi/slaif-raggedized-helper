"""Verify and stage a private FP16 XLM-R sequence classifier on CPU."""

import importlib
import importlib.metadata
import math
import os
import platform
import sys
import time
from concurrent.futures import CancelledError
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType

from . import embedding_job_ownership, gpu_device_lease, gpu_worker_protocol
from .gpu_device_lease import DeviceLease
from .private_rerank_artifacts import VerifiedRerankArtifacts, verify_rerank_artifacts
from .schema import ModelLock

_LOADING_FIELDS = {
    "missing_keys": set,
    "unexpected_keys": set,
    "mismatched_keys": set,
    "error_msgs": list,
}
_HEAD_SHAPES = {
    "dense.weight": (1024, 1024),
    "dense.bias": (1024,),
    "out_proj.weight": (1, 1024),
    "out_proj.bias": (1,),
}
_DIMENSIONS = {
    "num_labels": 1,
    "hidden_size": 1024,
    "intermediate_size": 4096,
    "num_hidden_layers": 24,
    "num_attention_heads": 16,
    "vocab_size": 250002,
    "pad_token_id": 1,
    "max_position_embeddings": 8194,
    "type_vocab_size": 1,
}
_INTERRUPTIONS = (CancelledError, InterruptedError)


class RerankClassifierRefused(ValueError):
    """CPU staging could not release a verified classifier."""


@dataclass(frozen=True, slots=True)
class LoadedRerankClassifier:
    """Private CPU binding with a representation that omits its contents."""

    artifacts: VerifiedRerankArtifacts = field(repr=False)
    model: object = field(repr=False)
    torch: ModuleType = field(repr=False)


def _framework(check_live):
    if platform.python_implementation() != "CPython" or sys.version_info[:2] != (3, 12):
        raise ValueError
    lock = gpu_worker_protocol._profile_path(Path(__file__).resolve().parent)
    packages = Path(importlib.metadata.distribution("torch").locate_file(""))
    gpu_worker_protocol.profile(lock, packages)
    check_live()
    torch = importlib.import_module("torch")
    check_live()
    transformers = importlib.import_module("transformers")
    check_live()
    if (torch.__version__ != gpu_worker_protocol.PINS["torch"]
            or transformers.__version__ != gpu_worker_protocol.PINS["transformers"]):
        raise ValueError
    classifier = transformers.XLMRobertaForSequenceClassification
    check_live()
    implementation = importlib.import_module("transformers.models.xlm_roberta.modeling_xlm_roberta")
    return torch, classifier, implementation.XLMRobertaClassificationHead


def _verify_lease(lease, expected_device_uuid):
    ambient = sys.exception()
    interruption = None
    try:
        lease.assert_owned()
    except gpu_device_lease.DeviceLeaseRefused as error:
        # The existing ownership checks wrap ordinary exceptions during descriptor checks.
        while error is not ambient and type(error) in (
            gpu_device_lease.DeviceLeaseRefused, embedding_job_ownership.OwnershipRefused
        ):
            error = error.__context__
        if error is ambient or not isinstance(error, _INTERRUPTIONS):
            raise
        interruption = error
    if interruption is not None:
        raise interruption
    record = gpu_device_lease._live.get(id(lease))
    if record is None or record[0] is not lease or record[3] != expected_device_uuid:
        raise ValueError


def _verify_model(model, info, torch, classifier, head_class, check_live):
    if type(model) is not classifier or type(info) is not dict:
        raise ValueError
    if (info.keys() != _LOADING_FIELDS.keys()
            or any(type(info[key]) is not kind or info[key]
                   for key, kind in _LOADING_FIELDS.items())):
        raise ValueError
    config = model.config
    if (config.model_type != "xlm-roberta"
            or type(model.num_labels) is not int or model.num_labels != 1):
        raise ValueError
    for name, expected in _DIMENSIONS.items():
        value = getattr(config, name)
        if type(value) is not int or value != expected:
            raise ValueError
    if any(module.training is not False for module in model.modules()):
        raise ValueError
    check_live()
    head = model.classifier
    if (type(head) is not head_class
            or type(head.dense) is not torch.nn.Linear
            or type(head.out_proj) is not torch.nn.Linear):
        raise ValueError

    remaining = set(_HEAD_SHAPES)
    for name, parameter in model.named_parameters():
        check_live()
        if parameter.device.type != "cpu" or parameter.dtype != torch.float16:
            raise ValueError
        if name.startswith("classifier."):
            key = name.removeprefix("classifier.")
            layer, attribute = key.split(".")
            if (key not in remaining or tuple(parameter.shape) != _HEAD_SHAPES[key]
                    or parameter is not getattr(getattr(head, layer), attribute)):
                raise ValueError
            remaining.remove(key)
        if torch.isfinite(parameter).all().item() is not True:
            raise ValueError
    if remaining or any(buffer.device.type != "cpu" for buffer in model.buffers()):
        raise ValueError
    check_live()


def _stage(directory, lock, config_sha256, lease, expected_device_uuid, end):
    if (type(end) not in (int, float) or not math.isfinite(end)
            or type(lease) is not DeviceLease
            or type(expected_device_uuid) is not str or len(expected_device_uuid) != 40):
        raise ValueError

    def check_live():
        if not time.monotonic() < end:
            raise ValueError
        _verify_lease(lease, expected_device_uuid)
        if not time.monotonic() < end:
            raise ValueError

    check_live()
    artifacts = verify_rerank_artifacts(directory, lock, config_sha256=config_sha256, end=end)
    check_live()
    torch, classifier, head_class = _framework(check_live)
    check_live()
    with torch.device("cpu"):
        check_live()
        model, info = classifier.from_pretrained(
            artifacts.directory,
            local_files_only=True,
            trust_remote_code=False,
            token=False,
            use_safetensors=True,
            weights_only=True,
            dtype=torch.float16,
            output_loading_info=True,
        )
        check_live()
        _verify_model(model, info, torch, classifier, head_class, check_live)
    result = LoadedRerankClassifier(artifacts, model, torch)
    check_live()
    return result


def load_rerank_classifier(
    directory: str | os.PathLike[str], lock: ModelLock, *, config_sha256: str,
    lease: DeviceLease, expected_device_uuid: str, end: int | float,
) -> LoadedRerankClassifier:
    """Stage the verified local classifier under the original monotonic end.

    The private caller keeps the approved absolute path and both files immutable
    throughout loading and owns the exact live lease for the assigned UUID.
    The caller supplies an isolated offline CPython 3.12 process with the trusted
    locked GPU package inventory in one package root, trusted imports and no
    concurrent changes to framework placement or runtime state. CPU staging
    ends with the validated model in eval mode and the verified artifact identity.
    The caller continues to own the lease and any later transfer.

    Checks around synchronous work are cooperative. Ordinary failures return a
    fixed refusal. Interruptions propagate to the caller.
    """
    try:
        return _stage(directory, lock, config_sha256, lease, expected_device_uuid, end)
    except _INTERRUPTIONS:
        raise
    except Exception:
        pass
    # Keep failed framework objects out of the outward refusal traceback and context.
    raise RerankClassifierRefused("reranker classifier staging refused") from None
