"""Private, read-only review of an ordered set of whole-parent document plans."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from os.path import commonpath

from . import private_online_serving_owner_inventory as inventory
from .context_command import _root_identity
from .context_command_input import _digest
from .context_generation import Sampling
from .private_online_serving_annotation_authority import read_approved_serving_annotation_authority
from .private_online_serving_document_job import _remaining, prepare_serving_document_job
from .private_policy_capture import _root_path_ok
from .schema import ModelIdentity

__all__ = ("DocumentJobReview", "DocumentJobReviewRefused", "prepare_document_job_review")


class DocumentJobReviewRefused(ValueError):
    """Fixed refusal for an ordinary review failure."""

    def __init__(self) -> None:
        super().__init__("private document job review refused")


@dataclass(frozen=True, repr=False, slots=True)
class DocumentJobReview:
    """One exact prepare plan and its selected journal pins for review."""

    chunk_id: str
    job_id: str
    plan_bytes: bytes
    plan_sha256: str
    journal_root: str
    journal_device: int
    journal_inode: int
    native_page_sha256: str | None


def _require(condition: bool) -> None:
    if not condition:
        raise DocumentJobReviewRefused()


def _bare_digest(value) -> bool:
    return type(value) is str and inventory._PLAN_DIGEST.fullmatch(value) is not None


def _journal_pins(targets):
    _require(type(targets) is tuple and 0 < len(targets) <= inventory._MAX_ROWS)
    chunks = set()
    journals = {}
    for row in targets:
        _require(type(row) is tuple and len(row) == 4)
        chunk, root, device, inode = row
        _require(_digest(chunk) and chunk not in chunks and _root_path_ok(root)
                 and type(device) is int and device >= 0 and type(inode) is int and inode > 0)
        _require(journals.setdefault(root, (device, inode)) == (device, inode))
        chunks.add(chunk)
    return journals


def _observe_roots(roots, end):
    observed = []
    for path in roots:
        _remaining(end)
        observed.append(_root_identity(path))
    return tuple(observed)


def _check_budget(rows, plan_bytes, block_chars):
    _require(rows <= inventory._MAX_ROWS and plan_bytes <= inventory._MAX_PLAN_BYTES
             and block_chars <= inventory._MAX_BLOCK_CHARS)


def prepare_document_job_review(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    targets: tuple[tuple[str, str, int, int], ...],
    *,
    authority_path: str,
    authority_sha256: str,
    model: ModelIdentity,
    sampling: Sampling,
    output_reserve: int,
    end: float,
    native_page_sha256: str | None = None,
) -> tuple[DocumentJobReview, ...]:
    """Build the complete review under the caller's original monotonic end.

    The caller protects the named paths and independently supplies journal
    identities. Checks observe current state at bounded points. The resulting
    plans are review data for a separately approved operation.
    """
    rows = []
    try:
        _remaining(end)
        _require(_root_path_ok(original_root) and _root_path_ok(derived_root)
                 and _root_path_ok(authority_path) and _bare_digest(authority_sha256)
                 and _bare_digest(bundle_id)
                 and (native_page_sha256 is None or _bare_digest(native_page_sha256))
                 and type(model) is ModelIdentity and model.adapter == "gateway-responses"
                 and type(sampling) is Sampling
                 and type(output_reserve) is int and output_reserve > 0)
        journals = _journal_pins(targets)
        roots = (original_root, derived_root, *journals)
        observed = _observe_roots(roots, end)
        _require(len({identity for _, identity in observed}) == len(roots))
        _require(all(commonpath((left, right)) not in (left, right)
                     for left, right in combinations((path for path, _ in observed), 2)))
        inventory._check_journal_roots(journals, end)
        approved = read_approved_serving_annotation_authority(
            authority_path, authority_sha256, end,
        )
        _require(approved is not None)
        recheck = approved.bind(end)

        plan_bytes = block_chars = 0
        for chunk, journal, device, inode in targets:
            _remaining(end)
            _require(recheck() == approved.policy)
            prepared = prepare_serving_document_job(
                original_root, derived_root, bundle_id, chunk,
                grants=approved.grants, restrictions=approved.restrictions,
                model=model, sampling=sampling, output_reserve=output_reserve,
                policy=approved.policy, runtime=approved.runtime, template_id=approved.template_id,
                end=end, native_page_sha256=native_page_sha256,
            )
            plan = prepared.plan
            raw = plan.plan_bytes
            plan_bytes += len(raw)
            block_chars += inventory._bundle_text_chars(
                prepared.inputs, chunk, approved.grants, approved.restrictions,
            )
            _check_budget(len(rows) + 1, plan_bytes, block_chars)
            rows.append(DocumentJobReview(
                chunk, plan.job_id, raw, sha256(raw).hexdigest(),
                journal, device, inode, native_page_sha256,
            ))
            prepared = plan = raw = None

        _require(_observe_roots(roots, end) == observed)
        inventory._check_journal_roots(journals, end)
        _require(recheck() == approved.policy)
        _check_budget(len(rows), plan_bytes, block_chars)
        _remaining(end)
        return tuple(rows)
    except Exception:
        pass
    finally:
        rows.clear()
        approved = recheck = prepared = plan = raw = None
    raise DocumentJobReviewRefused() from None
