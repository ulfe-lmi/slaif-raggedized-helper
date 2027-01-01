"""Private attachment to an operator-owned reranker for configured startup."""

from . import native_tokenizers as native
from . import raw_snapshot_query as query
from . import rerank_local_transport as transport
from . import rerank_pair_admission as pairs
from . import rerank_profile_readiness as readiness
from .private_online_serving_entry import PrivateServingStartupRerank
from .private_policy_capture import _root_path_ok
from .schema import ModelLock, ModelManifest, QualificationRecord

__all__ = ["ServingRerankAttachmentError", "prepare_serving_rerank_attachment"]


class ServingRerankAttachmentError(ValueError):
    """Fixed refusal at the private attachment boundary."""

    def __init__(self) -> None:
        super().__init__("private serving rerank attachment refused")


def prepare_serving_rerank_attachment(
    private_root: str,
    *,
    end: float,
    client_exchange_cap: float,
    manifest: ModelManifest,
    worker: readiness.WorkerObservation | None,
    serving_scope: readiness.TrustedServingScope,
    gate_evidence: dict[str, QualificationRecord],
    definition: native.Definition,
    runtime: native.Runtime,
    limit: int,
    require_listener_continuity: bool = False,
) -> PrivateServingStartupRerank:
    """Prepare the existing startup form under the caller's original end.

    The operator supplies an already approved private worker root and independent
    scope and qualification inputs. The configured entry owns their qualification
    and the warm observation. The operator owns the worker's lifetime.
    When requested, the retained client binds during its first warmed observation
    and refuses a replacement listener for the lifetime of that attachment.
    """
    try:
        query._check_retained_rerank_end(end)
        if (not _root_path_ok(private_root)
                or type(client_exchange_cap) not in (int, float)
                or not 0 < client_exchange_cap <= 120
                or type(require_listener_continuity) is not bool
                or type(manifest) is not ModelManifest
                or type(serving_scope) is not readiness.TrustedServingScope
                or type(gate_evidence) is not dict
                or type(runtime) is not native.Runtime):
            raise ValueError
        readiness._validate_scope(serving_scope)
        readiness._validate_observation(worker)
        # Pair definition and limit admission is independent of request data.
        pairs._validate(definition, limit, ())
        lock = manifest.lock
        if (type(lock) is not ModelLock
                or lock.role != readiness.RERANKER_ROLE
                or type(lock.artifact_sha256) is not str
                or lock.artifact_sha256 != serving_scope.artifact_sha256):
            raise ValueError
        tokenizer_fingerprint = "sha256:" + pairs.definition_fingerprint(definition)
        if tokenizer_fingerprint != serving_scope.tokenizer_definition_fingerprint:
            raise ValueError

        query._check_retained_rerank_end(end)
        client = transport.RerankLocalClient(
            private_root,
            expected_model_fingerprint="sha256:" + lock.artifact_sha256,
            expected_tokenizer_fingerprint=tokenizer_fingerprint,
            deadline_seconds=client_exchange_cap,
            require_listener_continuity=require_listener_continuity,
        )
        attachment = PrivateServingStartupRerank(
            client=client, manifest=manifest, worker=worker, gate_evidence=gate_evidence,
            serving_scope=serving_scope, definition=definition, runtime=runtime, limit=limit,
        )
        query._check_retained_rerank_end(end)
        return attachment
    except (AttributeError, OSError, TypeError, ValueError):
        pass
    finally:
        private_root = manifest = worker = serving_scope = gate_evidence = None
        definition = runtime = lock = client = attachment = None
    raise ServingRerankAttachmentError()
