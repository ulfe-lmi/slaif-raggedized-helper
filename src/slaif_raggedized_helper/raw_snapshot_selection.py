"""Private source-bound DATA selection; no serving or retention authority.

The public raw entry reads and selects the raw family through the raw
directory reader and the raw pointer kind.  The fixed private enriched
entries (``read_selected_enriched_data`` and
``compare_and_select_enriched_data``) use the distinct enriched pointer
kind and give the actual enriched directory reader only the explicit
trusted in-process owner declarations under the current policy and
scoped reader gate; a freshly verified enriched directory is a
prerequisite to any enriched selection, and its exact admitted final
validation policy and passed identity are required before any pointer
mutation.  Both families share the one private path: the lock
ownership, the exact previous-pointer comparison under lock, the
current-root checks, the staging, the atomic replacement, the flushes
and the cleanup, and neither the manifest bytes nor a request may
choose the loader, the pointer kind or any variant.  The raw writer
re-verifies the previously selected directory before replacing it; the
enriched writer compares the actual previous canonical pointer bytes
and freshly validates only the exact candidate with its own current
owners, because the exact owner coverage can differ between real
generations and a stale previous annotation policy must not block
replacing that selection.  The enriched read entry verifies whichever
pointer it returns.  The fixed private startup observation
(``observe_selected_enriched_startup``) adds one bounded fixed-end
identity check to the same selected owner: the trusted process
inputs are the exact finite float original observation end, the
expected enriched snapshot identity and generation, the opened
source and derived stores, the existing explicit enriched loader
context and the exact caller-owned open resident encoder; the
original absolute end is installed as the operation's own end
before the actual current pointer is compared against the
expectation under the existing selection lock and before the
enriched loader begins, the validated final enriched core supplies
the four query identity fields to the existing bounded startup
encoder check under that same absolute end, and the observation
rechecks the exact pointer and namespace after confirmation,
confirms the snapshot identity and generation and releases the
bounded result, with the single existing outer ownership cleanup
closing the operation exactly once and the original absolute end
checked once more after the fully constructed bounded result is
admitted, with the borrowed stores and encoder left caller-owned.
The explicit startup source view also projects the verified membership
into ordered revision IDs and source-scope digests. The startup results
confer no request authorization, retained-data decision or pin authority.  DHA NONE.
"""

import fcntl
import json
import math
import os
import re
import secrets
import threading
import time
from dataclasses import dataclass

from . import query_embedding
from . import raw_snapshot_directory as reader, raw_snapshot_publication as publication
from . import raw_snapshot_membership as membership


class SelectionError(ValueError):
    """Selection refusal. After a replace attempt the selection may have changed."""

    def __init__(self, selection_may_have_changed=False):
        super().__init__("snapshot selection refused")
        self.selection_may_have_changed = selection_may_have_changed


class CleanupPendingError(RuntimeError):
    """A descriptor close has an unknown outcome and cannot be retried."""


@dataclass(frozen=True, slots=True)
class Pointer:
    pointer_bytes: bytes
    generation: int
    snapshot_id: str
    core_sha256: str


@dataclass(frozen=True, slots=True)
class Selection:
    pointer: Pointer
    data: object


@dataclass(frozen=True, slots=True)
class StartupSelectionIdentity:
    """Bounded selected startup identity; no data, pin or authority."""
    snapshot_id: str
    generation: int


@dataclass(frozen=True, slots=True)
class StartupSelectionSourceView:
    """Selected startup identity and ordered (revision ID, source-scope SHA-256) pairs."""

    snapshot_id: str
    generation: int
    revisions: tuple[tuple[str, str], ...]


_KIND = "raw-snapshot-selection-data-v1"
_ENRICHED_KIND = "enriched-snapshot-selection-data-v1"
_MAX_GENERATION = 2**63 - 1
_pending = []


def _parse(pointer_bytes, kind):
    """Parse the closed canonical pointer representation of a fixed kind."""
    try:
        reader._check(type(pointer_bytes) is bytes and len(pointer_bytes) <= 512)
        obj = json.loads(pointer_bytes.decode("ascii"))
        reader._check(
            type(obj) is dict
            and set(obj) == {"schema", "kind", "generation", "snapshot_id", "core_sha256"}
        )
        reader._check(type(obj["schema"]) is int and obj["schema"] == 1)
        reader._check(obj["kind"] == kind and type(obj["kind"]) is str)
        generation = obj["generation"]
        reader._check(type(generation) is int and 1 <= generation <= _MAX_GENERATION)
        snapshot = obj["snapshot_id"]
        reader._check(type(snapshot) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", snapshot))
        reader._check(type(obj["core_sha256"]) is str and obj["core_sha256"] == snapshot[7:])
        reader._check(
            json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode(
                "ascii"
            )
            == pointer_bytes
        )
        return Pointer(pointer_bytes, generation, snapshot, obj["core_sha256"])
    except (ValueError, TypeError, UnicodeError, RecursionError):
        raise SelectionError() from None


def parse_pointer(pointer_bytes):
    """Parse the closed canonical pointer representation."""
    return _parse(pointer_bytes, _KIND)


def parse_enriched_pointer(pointer_bytes):
    """Parse the closed canonical enriched pointer representation."""
    return _parse(pointer_bytes, _ENRICHED_KIND)


def _encode_pointer(kind, generation, snapshot):
    return json.dumps(
        {
            "schema": 1,
            "kind": kind,
            "generation": generation,
            "snapshot_id": snapshot,
            "core_sha256": snapshot[7:],
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")


def _encode(generation, snapshot):
    return _encode_pointer(_KIND, generation, snapshot)


def _encode_enriched(generation, snapshot):
    return _encode_pointer(_ENRICHED_KIND, generation, snapshot)


def _identity(fd):
    st = os.fstat(fd)
    return st.st_dev, st.st_ino


class _Operation:
    def __init__(self, path, deadline_ms, kind=_KIND, directory=None, end=None):
        reader._check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
        publication._path_check(path)
        self.path = path
        if end is None:
            self.end = time.monotonic() + deadline_ms / 1000
        else:
            # The exact trusted original absolute end is installed by
            # the owner before any namespace work.
            reader._check(
                type(end) is float and math.isfinite(end) and time.monotonic() < end
            )
            self.end = end
        self.owner = reader._Owner()
        self.pid = os.getpid()
        self.guard = threading.Lock()
        self.guard.acquire()
        self.root = None
        self.parent = None
        self.temp = None
        self.temp_fd = None
        self.attempted = False
        self.kind = kind
        self.directory = directory

    def deadline(self):
        reader._check(time.monotonic() < self.end)

    def namespace(self):
        self.deadline()
        reader._private(os.fstat(self.root), 0o700, True)
        fresh = reader._root(self.owner, self.path)
        try:
            reader._check(_identity(fresh) == _identity(self.root))
        finally:
            self.owner.close(fresh)
        if self.parent is None:
            try:
                os.stat("snapshots", dir_fd=self.root, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise ValueError("namespace appeared")
        else:
            reader._private(os.fstat(self.parent), 0o700, True)
            st = os.stat("snapshots", dir_fd=self.root, follow_symlinks=False)
            reader._check((st.st_dev, st.st_ino) == _identity(self.parent))

    def open(self, exclusive):
        self.root = reader._root(self.owner, self.path)
        try:
            self.parent = self.owner.open("snapshots", reader._DIR, parent=self.root)
        except FileNotFoundError:
            self.namespace()
            try:
                os.stat("snapshots", dir_fd=self.root, follow_symlinks=False)
            except FileNotFoundError:
                return False
            raise ValueError from None
        reader._private(os.fstat(self.parent), 0o700, True)
        while True:
            self.deadline()
            try:
                fcntl.flock(
                    self.parent, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB
                )
                break
            except BlockingIOError:
                time.sleep(min(0.01, max(0, self.end - time.monotonic())))
        self.namespace()
        return True

    def pointer(self):
        self.deadline()
        try:
            data, _ = reader._read(
                self.owner, self.root, "current.json", 512, deadline=self.deadline
            )
        except FileNotFoundError:
            try:
                os.stat("current.json", dir_fd=self.root, follow_symlinks=False)
            except FileNotFoundError:
                return None
            raise ValueError from None
        return _parse(data, self.kind)

    def load(self, originals, derived, pointer):
        self.deadline()
        if self.directory is None:
            data = reader.load_directory(originals, derived, self.path, pointer.snapshot_id)
        else:
            data = self.directory(originals, derived, self.path, pointer.snapshot_id)
        self.deadline()
        reader._check(data.snapshot_id == pointer.snapshot_id)
        self.namespace()
        return Selection(pointer, data)

    def cleanup(self):
        if os.getpid() != self.pid:
            if self not in _pending:
                _pending.append(self)
            return ValueError("creator process required")
        error = None
        try:
            if self.temp is not None:
                try:
                    st = os.stat(self.temp, dir_fd=self.root, follow_symlinks=False)
                except FileNotFoundError:
                    reader._check(self.attempted)
                else:
                    reader._check(
                        self.temp_fd is not None
                        and (st.st_dev, st.st_ino) == _identity(self.temp_fd)
                    )
                    os.unlink(self.temp, dir_fd=self.root)
                self.temp = None
        except BaseException as exc:
            error = exc
        if error is None:
            error = self.owner.cleanup()
        if error is not None or self.owner.unknown:
            if self not in _pending:
                _pending.append(self)
        return error

    def retry_cleanup(self):
        reader._check(os.getpid() == self.pid and self in _pending)
        guard = self.guard
        reader._check(guard.acquire(blocking=False))
        try:
            error = self.cleanup()
            if error is not None:
                if not isinstance(error, Exception):
                    raise error
                return error
            if self.owner.unknown:
                return CleanupPendingError("descriptor close outcome unknown")
            _pending.remove(self)
            return None
        finally:
            guard.release()


def _run(path, deadline_ms, action, kind=_KIND, directory=None, end=None, retain=None):
    op = None
    error = None
    result = None
    try:
        op = _Operation(path, deadline_ms, kind=kind, directory=directory, end=end)
        if retain is not None:
            retain(op)
        result = action(op)
    except BaseException as exc:
        error = exc
    if op is not None:
        guard = op.guard
        try:
            cleanup = op.cleanup()
        finally:
            guard.release()
        if cleanup is not None:
            if error is None:
                error = cleanup
            elif isinstance(error, Exception) and not isinstance(cleanup, Exception):
                error = cleanup
    if error is None and op is not None:
        try:
            op.deadline()
        except BaseException as exc:
            error = exc
    if error is not None:
        if isinstance(error, Exception):
            if end is None:
                raise SelectionError(op is not None and op.attempted) from error
            raise SelectionError(op is not None and op.attempted)
        raise error
    return result


def _read(op, originals, derived):
    exists = op.open(False)
    pointer = op.pointer()
    if not exists:
        reader._check(pointer is None)
    result = None if pointer is None else op.load(originals, derived, pointer)
    op.namespace()
    reader._check(op.pointer() == pointer)
    return result


def _stage_pointer(op, current, new, authorize=None):
    """Stage the exact new pointer bytes and atomically replace the
    current pointer, returning the actual pointer after replacement."""
    op.namespace()
    name = ".selection-" + secrets.token_hex(24)
    fd = os.open(
        name,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
        0o600,
        dir_fd=op.root,
    )
    op.owner.fds.add(fd)
    op.temp, op.temp_fd = name, fd
    reader._private(os.fstat(fd), 0o600, False)
    remaining = memoryview(new.pointer_bytes)
    while remaining:
        op.deadline()
        count = os.write(fd, remaining)
        reader._check(count > 0)
        remaining = remaining[count:]
    os.fchmod(fd, 0o400)
    os.fsync(fd)
    reader._private(os.fstat(fd), 0o400, False)
    reader._check(os.fstat(fd).st_size == len(new.pointer_bytes))
    reader._linked(op.root, name, fd)
    if authorize is not None:
        staged = reader._signature(os.fstat(fd))
        authorize()
        reader._check(reader._signature(os.fstat(fd)) == staged)
        reader._linked(op.root, name, fd)
    op.namespace()
    reader._check(op.pointer() == current)
    if authorize is not None:
        op.deadline()
    op.attempted = True
    os.replace(name, "current.json", src_dir_fd=op.root, dst_dir_fd=op.root)
    op.temp = None
    os.fsync(op.root)
    op.namespace()
    actual = op.pointer()
    reader._check(actual == new)
    return actual


def _select(
    op,
    originals,
    derived,
    candidate_snapshot_id,
    expected_pointer_bytes,
    *,
    parse,
    encode,
    check_expected,
    verify_current,
    authorize=None,
):
    reader._check(
        type(candidate_snapshot_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", candidate_snapshot_id)
    )
    if expected_pointer_bytes is not None:
        parse(expected_pointer_bytes)
    reader._check(op.open(True))
    current = op.pointer()
    if verify_current and current is not None:
        op.load(originals, derived, current)
    check_expected(current)
    generation = 1 if current is None else current.generation + 1
    reader._check(generation <= _MAX_GENERATION)
    new = parse(encode(generation, candidate_snapshot_id))
    op.load(originals, derived, new)
    if authorize is None:
        actual = _stage_pointer(op, current, new)
    else:
        actual = _stage_pointer(op, current, new, authorize)
    result = op.load(originals, derived, actual)
    if authorize is not None:
        authorize()
    op.namespace()
    reader._check(op.pointer() == new)
    return result


def _final_enriched_core(core_bytes):
    # The exact admitted final validation policy and passed identity:
    # only the canonical final enriched core - the explicitly versioned
    # enriched verification-policy fingerprint in passed state - may be
    # selected or read back, never the staged unproven core.
    obj = json.loads(core_bytes)
    reader._check(
        obj["validation"]
        == {
            "state": "passed",
            "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
        }
    )


def _enriched_directory(
    owners, grants, restrictions, template_id, policy, runtime, policy_observation,
    *, new_owner=None,
):
    # The fixed enriched reader receives only the explicit trusted
    # in-process owner declarations under the current policy and
    # scoped reader gate, and requires the exact admitted final
    # validation policy and passed identity of the loaded core.
    def directory(origins, derived_store, root, snapshot_id):
        load = reader.load_enriched_directory
        args = (origins, derived_store, root, snapshot_id)
        if new_owner is not None:
            load = reader._load_enriched_owned
            args = (new_owner(), *args)
        data = load(
            *args,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
        )
        _final_enriched_core(data.core_bytes)
        return data

    return directory


def read_selected_data(originals, derived, store_root, *, deadline_ms=30000):
    """Read current immutable DATA under the publication namespace lock."""
    return _run(store_root, deadline_ms, lambda op: _read(op, originals, derived))


def compare_and_select_data(
    originals,
    derived,
    store_root,
    candidate_snapshot_id,
    expected_pointer_bytes,
    *,
    deadline_ms=30000,
):
    """Compare exact current bytes and select a freshly source-validated candidate."""

    def check_expected(current):
        reader._check(
            (None if current is None else current.pointer_bytes) == expected_pointer_bytes
        )

    def select(op):
        return _select(
            op,
            originals,
            derived,
            candidate_snapshot_id,
            expected_pointer_bytes,
            parse=parse_pointer,
            encode=_encode,
            check_expected=check_expected,
            verify_current=True,
        )

    return _run(store_root, deadline_ms, select)


def read_selected_enriched_data(
    originals,
    derived,
    store_root,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    deadline_ms=30000,
):
    """Read current immutable enriched DATA under the publication namespace lock."""
    return _run(
        store_root,
        deadline_ms,
        lambda op: _read(op, originals, derived),
        kind=_ENRICHED_KIND,
        directory=_enriched_directory(
            owners, grants, restrictions, template_id, policy, runtime, policy_observation
        ),
    )


def compare_and_select_enriched_data(
    originals,
    derived,
    store_root,
    candidate_snapshot_id,
    expected_pointer_bytes,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    deadline_ms=30000,
):
    """Compare exact current enriched bytes and select a freshly verified
    final enriched candidate.

    The actual previous canonical pointer bytes are compared under
    lock; the previous selection is not re-verified with the
    candidate's owners - only the exact candidate is freshly validated
    with its own current owners before staging and readback.
    """

    def check_expected(current):
        reader._check(
            (None if current is None else current.pointer_bytes) == expected_pointer_bytes
        )

    def select(op):
        return _select(
            op,
            originals,
            derived,
            candidate_snapshot_id,
            expected_pointer_bytes,
            parse=parse_enriched_pointer,
            encode=_encode_enriched,
            check_expected=check_expected,
            verify_current=False,
        )

    return _run(
        store_root,
        deadline_ms,
        select,
        kind=_ENRICHED_KIND,
        directory=_enriched_directory(
            owners, grants, restrictions, template_id, policy, runtime, policy_observation
        ),
    )


def observe_selected_enriched_startup(
    op_end,
    expected_snapshot_id,
    expected_generation,
    originals,
    derived,
    store_root,
    encoder,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
):
    """Fixed private startup observation of the selected enriched identity.

    The trusted process inputs are the exact finite float original
    observation end, the expected enriched snapshot identity and
    generation, the opened source and derived stores, the existing
    explicit enriched loader context and the exact caller-owned open
    resident encoder.  The original absolute end is installed as the
    operation's own end before the actual current pointer is compared
    against the expectation under the existing selection lock, so a
    mismatch reaches no full load and no encoder check and every
    operation boundary works under that same absolute end.  The
    validated final enriched core supplies the four query identity
    fields to the existing bounded startup encoder check under the
    same absolute end.  The observation rechecks the exact pointer
    and namespace after confirmation, confirms the snapshot identity
    and generation, and returns the bounded result; the single
    existing outer ownership cleanup closes the operation exactly
    once with its failure and interruption semantics, and the
    original absolute end is checked once more after the fully
    constructed bounded result is admitted before it is released.
    No query encoding, model dispatch, request admission, publication
    mutation or encoder close occurs; the borrowed stores and encoder
    remain caller-owned and only the bounded selection identity is
    returned.  No current request authorization, pin or retention
    authority is granted.  DHA NONE.
    """
    return _observe_selected_enriched_startup(
        op_end, expected_snapshot_id, expected_generation, originals, derived, store_root, encoder,
        owners=owners, grants=grants, restrictions=restrictions, template_id=template_id,
        policy=policy, runtime=runtime, policy_observation=policy_observation, source_view=False,
    )


def observe_selected_enriched_startup_source_view(
    op_end,
    expected_snapshot_id,
    expected_generation,
    originals,
    derived,
    store_root,
    encoder,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
) -> StartupSelectionSourceView:
    """Project the verified selected membership under the original startup end.

    The same selection owner loads and confirms the snapshot once. The result
    carries the complete ordered roster of revision identities and their verified
    source-scope digests, with the matched snapshot ID and generation. The
    selection is confirmed before owning cleanup and the final clock check
    against the same end. The borrowed stores and encoder stay with the caller.
    """
    return _observe_selected_enriched_startup(
        op_end, expected_snapshot_id, expected_generation, originals, derived, store_root, encoder,
        owners=owners, grants=grants, restrictions=restrictions, template_id=template_id,
        policy=policy, runtime=runtime, policy_observation=policy_observation, source_view=True,
    )


def _startup_source_revisions(selected_membership):
    reader._check(type(selected_membership) is membership.EnrichedMembership)
    entries = selected_membership.entries
    # Use the verified membership's existing bound and preserve its order.
    reader._check(type(entries) is tuple and len(entries) <= 128)
    revisions = []
    previous_revision = ""
    for entry in entries:
        reader._check(type(entry) is membership.Entry)
        membership._hex(entry.revision_id, "sha256:")
        membership._hex(entry.source_scope_sha256)
        reader._check(previous_revision < entry.revision_id)
        revisions.append((entry.revision_id, entry.source_scope_sha256))
        previous_revision = entry.revision_id
    return tuple(revisions)


def _startup_expectation(op_end, snapshot_id, generation):
    return (
        type(op_end) is float
        and math.isfinite(op_end)
        and time.monotonic() < op_end
        and type(snapshot_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", snapshot_id) is not None
        and type(generation) is int
        and 1 <= generation <= _MAX_GENERATION
    )


def _startup_deadline_ms(op_end):
    try:
        deadline_ms = int((op_end - time.monotonic()) * 1000)
    except OverflowError:
        deadline_ms = 0
    if not 1 <= deadline_ms <= 120000:
        raise SelectionError() from None
    return deadline_ms


def _confirm_selected_enriched_startup_pointer(op_end, expected_snapshot_id, expected_generation,
                                              store_root):
    """Confirm the exact current enriched pointer without loading snapshot data."""
    try:
        if not _startup_expectation(op_end, expected_snapshot_id, expected_generation):
            raise SelectionError() from None
        deadline_ms = _startup_deadline_ms(op_end)

        def confirm(op):
            reader._check(op.open(False))
            current = op.pointer()
            op.namespace()
            reader._check(
                current is not None
                and current.snapshot_id == expected_snapshot_id
                and current.generation == expected_generation
            )

        _run(store_root, deadline_ms, confirm, kind=_ENRICHED_KIND, end=op_end)
    finally:
        op_end = None
        expected_snapshot_id = None
        expected_generation = None
        store_root = None


def _observe_selected_enriched_startup(
    op_end,
    expected_snapshot_id,
    expected_generation,
    originals,
    derived,
    store_root,
    encoder,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime,
    policy_observation,
    source_view,
):
    if not _startup_expectation(op_end, expected_snapshot_id, expected_generation) or (
        type(encoder) is not query_embedding.ResidentQueryEncoder
    ):
        raise SelectionError() from None
    deadline_ms = _startup_deadline_ms(op_end)

    def observe(op):
        op.deadline()
        exists = op.open(False)
        current = op.pointer()
        if not exists:
            reader._check(current is None)
        reader._check(
            current is not None
            and current.snapshot_id == expected_snapshot_id
            and current.generation == expected_generation
        )
        selected = op.load(originals, derived, current)
        declared = json.loads(selected.data.core_bytes)["embedding"]
        encoder._check_startup_identity(
            op_end,
            (
                declared["space_id"],
                declared["definition_fingerprint"],
                declared["query_policy_fingerprint"],
                declared["query_execution_fingerprint"],
            ),
        )
        revisions = _startup_source_revisions(selected.data.membership) if source_view else None
        op.namespace()
        reader._check(op.pointer() == current)
        reader._check(
            current.snapshot_id == expected_snapshot_id
            and current.generation == expected_generation
        )
        if revisions is not None:
            return StartupSelectionSourceView(expected_snapshot_id, expected_generation, revisions)
        return StartupSelectionIdentity(expected_snapshot_id, expected_generation)

    return _run(
        store_root,
        deadline_ms,
        observe,
        kind=_ENRICHED_KIND,
        directory=_enriched_directory(
            owners, grants, restrictions, template_id, policy, runtime, policy_observation
        ),
        end=op_end,
    )
