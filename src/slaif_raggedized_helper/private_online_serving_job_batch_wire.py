"""Prepare candidate bytes for the private serving job batch reader."""

from hashlib import sha256
import json

from . import private_online_serving_job_batch_file as batch_file
from . import private_online_serving_job_inputs as job_inputs
from .schema import Capability, ModelIdentity

__all__ = ["ServingJobBatchWireRefused", "prepare_serving_job_batch_wire"]


class ServingJobBatchWireRefused(ValueError):
    """Fixed private failure for an ordinary preparation refusal."""

    def __init__(self) -> None:
        super().__init__("private serving job batch wire refused")


def _model_record(model: ModelIdentity) -> dict[str, object]:
    capabilities = model.declared_capabilities
    if (type(capabilities) is not frozenset or len(capabilities) > len(Capability)
            or any(type(capability) is not Capability for capability in capabilities)):
        raise ValueError
    name, adapter, revision = model.name, model.adapter, model.revision
    if (type(name) is not str or (adapter is not None and type(adapter) is not str)
            or (revision is not None and type(revision) is not str)):
        raise ValueError

    # Revalidate the fields before encoding, even for an unchecked ModelIdentity.
    ModelIdentity(name=name, adapter=adapter, revision=revision,
                  declared_capabilities=capabilities)
    return {
        "name": name,
        "adapter": adapter,
        "revision": revision,
        "declared_capabilities": sorted(capability.value for capability in capabilities),
    }


def prepare_serving_job_batch_wire(
    references: tuple[job_inputs.ApprovedServingJobInput, ...],
) -> tuple[bytes, str]:
    """Return compact JSON and its bare lowercase SHA-256 for operator review.

    The operator keeps custody of the exact bytes and digest, protects the
    batch file and journal namespace, and independently approves the selected
    path and exact pin before supplying them to startup. The digest identifies
    the bytes. Preparation grants no approval and performs no file I/O.
    """
    try:
        job_inputs._admit_references(references)
        has_native_pin = any(reference.native_page_sha256 is not None for reference in references)
        rows = []
        for reference in references:
            max_scalar = max(reference.output_reserve, *reference.journal_identity)
            if max_scalar > batch_file._MAX_UNSIGNED:
                raise ValueError
            row = {
                "declaration_path": reference.declaration_path,
                "job_id": reference.job_id,
                "chunk_id": reference.chunk_id,
                "bundle_id": reference.bundle_id,
                "plan_sha256": reference.plan_sha256,
                "model": _model_record(reference.model),
                "output_reserve": reference.output_reserve,
                "journal_root": reference.journal_root,
                "journal_identity": reference.journal_identity,
            }
            if has_native_pin:
                row["native_page_sha256"] = reference.native_page_sha256
            rows.append(row)

        raw = json.dumps(
            {"schema": 2 if has_native_pin else 1, "jobs": rows},
            ensure_ascii=True, separators=(",", ":"), sort_keys=True,
        ).encode("ascii")
        if batch_file._decode(raw) != references:
            raise ValueError
        return raw, sha256(raw).hexdigest()
    except Exception:
        pass
    finally:
        references = reference = row = rows = raw = None
    raise ServingJobBatchWireRefused() from None
