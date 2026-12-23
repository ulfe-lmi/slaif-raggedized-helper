"""Private snapshot lifetime coordination, without authorization or deletion."""

import fcntl
import math
import os
import re
import threading
import time
from dataclasses import dataclass

from . import derived_store, raw_snapshot_directory as directory
from . import raw_snapshot_publication as publication, raw_snapshot_selection as selection
from .source_admission import OriginalStore


class PinError(ValueError):
    """Content-free refusal of a lifetime operation."""


@dataclass(frozen=True, slots=True)
class PinData:
    pointer: selection.Pointer
    data: object


@dataclass(frozen=True, slots=True)
class SourceOnlyPinData:
    """Nominal held value of the source-only historical capture.

    A type distinct from the selected ``PinData``: the retained
    selection evidence is the nominal ``None`` pointer, and the
    one original absolute monotonic end of the admitted fresh
    source authorization is carried beside the verified retained
    data, so the private historical held revalidation preserves
    the original end and the exact source authority without any
    selected evidence, full load or ordinary selected check.
    """

    pointer: None
    data: object
    snapshot_id: str
    end: float


def _admit(originals, derived, root, deadline_ms, snapshot_id=None, end=None):
    directory._check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    publication._path_check(root)
    directory._check(len(root[1:].split("/")) <= 64)
    directory._check(
        (deadline_ms is None and end is not None)
        or (deadline_ms is not None and end is None)
    )
    if deadline_ms is None:
        directory._check(type(end) is float)
    else:
        directory._check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    if snapshot_id is not None:
        directory._check(
            type(snapshot_id) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", snapshot_id)
        )


def _target_lock(op, fd, exclusive):
    while True:
        op.deadline()
        try:
            fcntl.flock(fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            time.sleep(min(0.01, max(0, op.end - time.monotonic())))


def _source_span_admission_end(admission):
    # The admitted source-span route requires the exact factory-
    # owned pre-acquisition source-span admission before any
    # namespace resource: the factory-only admission type with
    # the exact fresh source-only authorization, created in this
    # process and not latched invalid, under the authorization's
    # one original absolute monotonic end with at most 30
    # seconds remaining, and a registered context consistent
    # with that authority.  The admission supplies the one
    # original monotonic end; no separate end is taken.
    from . import citation_registry
    from . import private_citation_source as citation_source
    from . import private_online_source_read as span_read
    from . import private_source_read as source_read

    directory._check(type(admission) is span_read.SourceSpanAdmission)
    authorization = admission.authorization
    directory._check(
        type(authorization) is source_read.SourceReadAuthorization)
    directory._check(
        authorization.operations == source_read._SOURCE_READ_OPERATIONS)
    directory._check(os.getpid() == authorization._owner_pid)
    directory._check(authorization._invalid is False)
    end = authorization._end
    directory._check(type(end) is float and math.isfinite(end))
    directory._check(0 < end - time.monotonic() <= 30.0)
    # The registered context is consistent with the exact
    # authority: the exact typed selector's canonical scope
    # bytes are the authorization's own bound scope bytes, the
    # held snapshot is the admission's immutable target, the
    # retained catalog is a complete canonical identity, the
    # record's precise document and revision are the
    # selector's own, and the registration's verified span
    # identifiers are present.
    selector = admission.selector
    directory._check(
        type(selector) is citation_registry.CitationSpanSelector)
    directory._check(
        citation_source._scope_bytes(selector.scope)
        == authorization.scope_bytes)
    directory._check(selector.snapshot_id == admission.snapshot_id)
    directory._check(
        type(admission.catalog_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", admission.catalog_id)
        is not None
    )
    directory._check(
        authorization.document_id == selector.document_id
        and authorization.revision_id == selector.revision_id
    )
    directory._check(
        type(admission.chunk_id) is str
        and admission.chunk_id != ""
        and type(admission.representation_id) is str
        and admission.representation_id != ""
    )
    return end


class _Capture:
    def __init__(self):
        self.pid = os.getpid()
        self.guard = threading.Lock()
        self.state = "NEW"
        self.op = None
        self.target = None
        self.value = None
        self.originals = None
        self.derived = None

    def _enter(self):
        if os.getpid() != self.pid or not self.guard.acquire(blocking=False):
            raise PinError("snapshot lifetime refused")

    def _cleanup(self):
        if self.op is None:
            self.state = "CLOSED"
            return None
        self.state = "CLEANUP_PENDING"
        error = self.op.cleanup()
        self.state = "CLEANUP_PENDING" if error is not None or self.op.owner.unknown else "CLOSED"
        return error

    def _failure(self, error):
        self.state = "CLEANUP_PENDING"
        try:
            cleanup = self._cleanup()
        except BaseException as exc:
            cleanup = exc
        if (
            cleanup is not None
            and isinstance(error, Exception)
            and not isinstance(cleanup, Exception)
        ):
            error = cleanup
        if isinstance(error, Exception):
            raise PinError("snapshot lifetime refused") from None
        raise error

    def _start(self, originals, derived, root, deadline_ms, snapshot_id=None):
        directory._check(self.state == "NEW")
        self.state = "ACQUIRING"
        started = time.monotonic()
        _admit(originals, derived, root, deadline_ms, snapshot_id)
        self.originals, self.derived = originals, derived
        self.op = selection._Operation(root, deadline_ms)
        self.op.end = started + deadline_ms / 1000
        # The operation's construction guard is not the capture's method guard.
        self.op.guard.release()

    def _start_expected_operation(
        self,
        originals,
        derived,
        root,
        started,
        end,
        enriched_directory=None,
    ):
        # Bounded by the existing 120-second acquisition ceiling, and
        # an already elapsed end is refused before any namespace
        # resource.
        remaining = end - started
        directory._check(0 < remaining <= 120.0)
        self.originals, self.derived = originals, derived
        if enriched_directory is None:
            self.op = selection._Operation(root, math.ceil(remaining * 1000))
        else:
            # The fixed private enriched route: the distinct enriched
            # pointer kind and the actual enriched directory reader
            # given only the explicit trusted in-process owner
            # declarations, which require the exact admitted final
            # validation policy and passed identity.
            self.op = selection._Operation(
                root,
                math.ceil(remaining * 1000),
                kind=selection._ENRICHED_KIND,
                directory=enriched_directory,
            )
        # The working operation is fixed to the original absolute end,
        # not a re-derived relative one, before any namespace work.
        self.op.end = end
        # The operation's construction guard is not the capture's method guard.
        self.op.guard.release()

    def _association(self):
        op = self.op
        op.namespace()
        directory._private(os.fstat(self.target), 0o500, True)
        directory._linked(op.parent, self.value.data.snapshot_id[7:], self.target)
        op.deadline()

    def _load(self, snapshot_id):
        op = self.op
        op.deadline()
        if op.directory is None:
            data = directory.load_directory(self.originals, self.derived, op.path, snapshot_id)
        else:
            # The fixed private enriched route: the same gated full
            # load through the actual enriched directory reader and
            # its exact final-core verification, bound to the
            # explicit trusted in-process owner declarations.
            data = op.directory(self.originals, self.derived, op.path, snapshot_id)
        op.deadline()
        return data

    def close(self):
        self._enter()
        try:
            if self.state == "CLOSED":
                return
            error = self._cleanup()
            if error is not None:
                if not isinstance(error, Exception):
                    raise error
                raise PinError("snapshot lifetime refused") from None
            if self.state != "CLOSED":
                raise selection.CleanupPendingError("descriptor close outcome unknown")
        finally:
            self.guard.release()

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        try:
            self.close()
        except BaseException as exc:
            if value is None or isinstance(value, Exception) and not isinstance(exc, Exception):
                raise
        return False


class PinOwner(_Capture):
    """Caller-owned pin of source-validated selected data."""

    def __init_subclass__(cls, **kwargs):
        raise TypeError("PinOwner cannot be subclassed")

    def _held_revalidation(self):
        """Fixed non-reacquiring held validation body, shared by the legacy
        ``check`` and the guarded private case-bound revalidation.

        Called only while the caller already holds the owner's guard and
        has set the operation end to the caller's exact cooperative end;
        it never reacquires the guard, performs no other custody handling
        and restores nothing (the guarded caller saves and restores the
        actual prior ``op.end`` on all exits).  It performs the
        independent full reload, then the original post-load association
        and the exact held equality, and yields the same validated held
        PinData internally.  The nested directory finishes its work under
        its own bounded clock; this route guards its commencement and
        refuses late output at the caller's final cutoff.
        """
        data = self._load(self.value.data.snapshot_id)
        self._association()
        directory._check(data == self.value.data)
        return self.value

    def _selected_acquisition(self, op, originals, derived, expected=None,
                              admission=None):
        """One actual selected acquisition body shared by the legacy
        relative route, the fixed expected route and the guarded
        expected route: after the original
        guard and creator/type checks already ran in the start, the
        real shared snapshots-parent selection lock, the pointer
        admission, the real initial full load, the exact target lock,
        the association, the second full equality, the final repeated
        pointer equality and the existing lock handoff.  The expected
        route passes its exact requested snapshot ID and generation,
        compared immediately after the actual pointer read under that
        same selection lock and before any load or target open, so an
        absent or changed selection is refused content-free there and
        a previously read pointer or a caller-facing post-load
        comparison cannot serve as this guard.  The guarded route
        additionally passes the exact nominal current-policy
        admission: observed through the bounded genuine recheck after
        the genuine shared selection lock and the exact
        selected-pointer comparison and immediately before the first
        full load, observed again at the second existing full-load
        boundary before the second full load, and observed once more
        at the final handoff, in every case under the preserved
        original end and exact owner, with the final cooperative cut
        at that end refusing a late result before the open state
        becomes usable.  The nested directory
        loaders finish their own work under their existing independent
        cooperative bound; late output is refused at the operation's
        fixed end by the deadline checks around each protected step,
        not by claiming an in-flight OS/native call is interrupted.
        """
        if admission is not None:
            from . import private_policy_pin_eligibility as pin_eligibility
        directory._check(op.open(False))
        pointer = op.pointer()
        directory._check(pointer is not None)
        if expected is not None:
            expected_id, expected_generation = expected
            directory._check(
                pointer.snapshot_id == expected_id
                and pointer.generation == expected_generation
            )
        if admission is not None:
            # The first genuine guarded observation: after the
            # genuine shared selection lock and the exact
            # selected-pointer comparison, and immediately before the
            # protected start of the first full load; the observation
            # holds no snapshot lock of its own.
            pin_eligibility._genuine_recheck(admission, op.end)
        data = op.load(originals, derived, pointer).data
        self.target = op.owner.open(
            pointer.snapshot_id[7:], directory._DIR, parent=op.parent
        )
        directory._private(os.fstat(self.target), 0o500, True)
        _target_lock(op, self.target, False)
        self.value = PinData(pointer, data)
        self._association()
        if admission is not None:
            # The second existing full-load boundary: the same current
            # admission is observed again under the preserved original
            # end and exact owner immediately before the second full
            # load.
            pin_eligibility._genuine_recheck(admission, op.end)
        directory._check(self._load(pointer.snapshot_id) == data)
        self._association()
        directory._check(op.pointer() == pointer)
        independent = op.owner.open("snapshots", directory._DIR, parent=op.root)
        directory._check(selection._identity(independent) == selection._identity(op.parent))
        locked = op.parent
        op.parent = independent
        op.owner.close(locked)
        self._association()
        if admission is not None:
            # The final handoff: the same current admission is
            # observed once more after the actual lock handoff, and
            # the final cooperative cut at the preserved original end
            # refuses a late result immediately before the open state
            # becomes usable.
            pin_eligibility._genuine_recheck(admission, op.end)
            op.deadline()
        self.state = "ACTIVE"
        return self.value


    def acquire_selected_data(self, originals, derived, store_root, *, deadline_ms=30000):
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start(originals, derived, store_root, deadline_ms)
                return self._selected_acquisition(self.op, originals, derived)
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _start_expected(
        self,
        originals,
        derived,
        root,
        snapshot_id,
        end,
        generation,
        enriched_directory=None,
    ):
        # The selected expected route requires the mandatory exact
        # canonical snapshot ID and the mandatory exact selected
        # generation: both are refused here, before any namespace
        # resource, and _admit's existing canonical regex performs
        # the exact snapshot type and shape check.
        directory._check(self.state == "NEW")
        self.state = "ACQUIRING"
        started = time.monotonic()
        directory._check(snapshot_id is not None)
        directory._check(
            type(generation) is int
            and 1 <= generation <= selection._MAX_GENERATION
        )
        _admit(originals, derived, root, None, snapshot_id, end)
        self._start_expected_operation(
            originals, derived, root, started, end, enriched_directory
        )

    def _acquire_expected_selected_data(
        self,
        originals,
        derived,
        store_root,
        expected_snapshot_id,
        expected_generation,
        *,
        end,
    ):
        """Fixed private expected-ID-and-generation acquisition for the
        named evaluation over already opened, approved stores.  Takes
        the current exact store types and root and one already
        established absolute monotonic end bounded by the existing
        120-second acquisition ceiling, refuses malformed or elapsed
        declarations before opening namespace resources, and fixes the
        working operation to that original end before namespace work.
        Reuses the one actual acquisition body, where the requested ID
        and generation are compared immediately after the actual
        pointer read under the same selection lock and before any
        load or target open; on success the exact owned PinData and
        operation are retained with the unchanged original absolute
        end, one original timeout is preserved at each actual
        protected start/check, late output is refused at the caller's
        cutoff, and the existing independent finite cleanup, truthful
        pending ownership and non-Exception interruption propagation
        apply.  No authorization, alternate loader, callback, clock or
        new public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start_expected(
                    originals, derived, store_root, expected_snapshot_id,
                    end, expected_generation)
                op = self.op
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the expected
                # route checks the fixed original end immediately
                # before it.
                op.deadline()
                return self._selected_acquisition(
                    op, originals, derived,
                    (expected_snapshot_id, expected_generation))
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _start_guarded(self, admission, originals, derived, root, snapshot_id,
                       generation, end):
        # The guarded route requires the exact nominal
        # current-policy admission before any namespace resource: the
        # factory-only request admission type with the exact
        # search/source-read operations, created in this process and
        # not latched invalid, the supplied fixed end equal to the
        # exact original admission end, and the bound original finite
        # end with at most 30 seconds remaining.  The same expected
        # grammar and the operation construction are then the existing
        # fixed expected contract, which fixes the working operation
        # to that same original absolute end.
        from . import private_policy_request as policy_request
        directory._check(
            type(admission) is policy_request.PolicyRequestAdmission)
        directory._check(
            admission.operations == policy_request._REQUIRED_OPERATIONS)
        directory._check(os.getpid() == admission._owner_pid)
        directory._check(admission._invalid is False)
        directory._check(end == admission._end)
        directory._check(type(end) is float and math.isfinite(end))
        directory._check(0 < end - time.monotonic() <= 30.0)
        self._start_expected(originals, derived, root, snapshot_id,
                             end, generation)

    def _acquire_guarded_expected_selected_data(
        self,
        admission,
        originals,
        derived,
        store_root,
        expected_snapshot_id,
        expected_generation,
        *,
        end,
    ):
        """Guarded private expected-ID-and-generation acquisition for
        the named evaluator's one exact nominal current-policy
        admission over already opened, approved stores.  Takes the
        exact admitted admission, the current exact store types and
        root, and the same original absolute monotonic end as the
        admission's own fixed end, with at most 30 seconds remaining;
        the admission's exact type, search/source-read operations,
        creator and owner state, the supplied end equal to that exact
        original admission end and the same expected grammar are
        required before any namespace resource, and the existing
        fixed expected start fixes the working operation to that same
        original end.  Reuses the one actual acquisition body: the
        genuine shared selection lock and the exact selected-pointer
        comparison precede the first full load, the bounded genuine
        recheck of the same admission runs after that locked pointer
        comparison and immediately before the protected start of the
        first full load while it holds no snapshot lock of its own
        (the policy selection writer uses its own policy-root lock and
        the process-local guards are nonblocking), the same current
        admission is observed again at the second existing full-load
        boundary before the second full load, and once more at the
        final handoff, in every case under the preserved original end
        and exact owner, with the final cooperative cut at that end
        refusing a late result before the open state becomes usable.
        On success the exact owned PinData and operation are retained
        with the unchanged original absolute end, and the existing
        independent finite cleanup, truthful pending ownership and
        non-Exception interruption propagation apply.  No
        authorization, alternate loader, callback, clock or new
        public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start_guarded(
                    admission, originals, derived, store_root,
                    expected_snapshot_id, expected_generation, end)
                op = self.op
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the guarded
                # route checks the fixed original end immediately
                # before it; the first genuine observation then runs
                # in the shared acquisition body after the locked
                # pointer comparison and immediately before the first
                # full load.
                op.deadline()
                return self._selected_acquisition(
                    op, originals, derived,
                    (expected_snapshot_id, expected_generation), admission)
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _acquire_expected_enriched_selected_data(
        self,
        originals,
        derived,
        store_root,
        expected_snapshot_id,
        expected_generation,
        *,
        end,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime=None,
        policy_observation=None,
    ):
        """Fixed private expected-ID-and-generation acquisition of the
        enriched family for the named evaluation over already opened,
        approved stores.  Takes the current exact store types and
        root, one already established absolute monotonic end bounded
        by the existing 120-second acquisition ceiling, the exact
        expected enriched pointer identity and generation, and the
        trusted current owner declarations, grants, restrictions,
        runtime and policy observation carried through the fixed
        enriched directory route.  The exact root, expected-pointer
        and deadline shape checks run before any namespace resource,
        the working operation is fixed to that original end before
        namespace work, and the owner evidence is admitted by the
        fixed full load after the locked expectation.  Reuses the
        fixed enriched selection operation - the
        distinct enriched pointer kind and the actual enriched
        directory reader requiring the exact admitted final
        validation policy and passed identity - and the one actual
        acquisition body shared with the closed raw owner, where the
        exact enriched pointer, final snapshot identity and
        generation are compared immediately after the actual pointer
        read under the same selection lock and before any load or
        target open, the retained target handoff, the independent
        complete-data equality and the final pointer observation
        share that same actual selection lock, and the retained
        revalidation reopens the same final enriched snapshot through
        the same gated route while preserving the exact captured
        data.  On success the exact owned PinData and operation are
        retained with the unchanged original absolute end, one
        original timeout is preserved at each actual protected
        start/check, late output is refused at the caller's cutoff,
        and the existing independent finite cleanup, truthful
        pending ownership and non-Exception interruption
        propagation apply.  No authorization, alternate loader,
        callback, clock or new public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start_expected(
                    originals,
                    derived,
                    store_root,
                    expected_snapshot_id,
                    end,
                    expected_generation,
                    selection._enriched_directory(
                        owners,
                        grants,
                        restrictions,
                        template_id,
                        policy,
                        runtime,
                        policy_observation,
                    ),
                )
                op = self.op
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the enriched
                # route checks the fixed original end immediately
                # before it.
                op.deadline()
                return self._selected_acquisition(
                    op, originals, derived, (expected_snapshot_id, expected_generation)
                )
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _start_admitted_source_span(
        self,
        admission,
        originals,
        derived,
        root,
        generation,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
        policy_observation,
    ):
        # The admitted source-span route requires the exact factory-
        # owned pre-acquisition source-span admission before any
        # namespace resource: the factory-only admission type with
        # the exact fresh source-only authorization, created in this
        # process and not latched invalid, under the authorization's
        # one original absolute monotonic end with at most 30
        # seconds remaining, and a registered context consistent
        # with that authority.  The admitted registered snapshot ID
        # is the expected immutable target; the trusted owner
        # supplies the exact selected generation and the existing
        # bounded admitted resource configuration, which the fixed
        # enriched directory route carries as its explicit trusted
        # in-process declarations.  The source admission supplies
        # the one original monotonic end; no separate end is taken.
        end = _source_span_admission_end(admission)
        self._start_expected(
            originals,
            derived,
            root,
            admission.snapshot_id,
            end,
            generation,
            selection._enriched_directory(
                owners,
                grants,
                restrictions,
                template_id,
                policy,
                runtime,
                policy_observation,
            ),
        )

    def _acquire_admitted_source_span(
        self,
        admission,
        originals,
        derived,
        store_root,
        *,
        generation,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime=None,
        policy_observation=None,
    ):
        """Bounded private owned enriched pin start from the exact
        factory-owned pre-acquisition source-span admission, over
        already opened, approved stores.

        Takes the factory-owned admission, the current exact store
        types and root, the exact selected generation and the
        existing bounded admitted resource configuration of the
        enriched route; the admitted registered snapshot ID is the
        expected immutable target and the exact fresh source-only
        authorization supplies the one original monotonic end.  The
        admission's exact type, source-only operations, creator and
        owner state, the authorization's original end with at most
        30 seconds remaining, the exact typed selector whose
        canonical scope bytes are the authorization's own bound
        scope bytes, and the registered context consistency are
        required before any namespace resource, and the fixed
        expected enriched start then fixes the working operation to
        that same original end.  Reuses the one actual
        acquisition body: the genuine shared selection lock and the
        exact selected-pointer comparison precede the first full
        load, the bounded genuine recheck of the same source
        authorization runs after that locked pointer comparison and
        immediately before the protected start of the first full
        load, the same authorization is observed again at the second
        existing full-load boundary and once more at the final
        handoff, in every case under the preserved original end and
        exact owner, with the final cooperative cut at that end
        refusing a late result before the open state becomes usable,
        so a different current pointer or generation releases no
        usable pin.  On success the exact owned PinData and
        operation are retained with the unchanged original absolute
        end and the factory-owned source authority is preserved for
        the next owner to consume: the pin start performs no source
        excerpt release, no consume and no latch.  The existing
        independent finite cleanup, truthful pending ownership and
        non-Exception interruption propagation apply.  No
        authorization, alternate loader, callback, clock or new
        public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start_admitted_source_span(
                    admission,
                    originals,
                    derived,
                    store_root,
                    generation,
                    owners,
                    grants,
                    restrictions,
                    template_id,
                    policy,
                    runtime,
                    policy_observation,
                )
                op = self.op
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the
                # admitted source-span route checks the fixed
                # original end immediately before it; the first
                # genuine observation then runs in the shared
                # acquisition body after the locked pointer
                # comparison and immediately before the first full
                # load.
                op.deadline()
                return self._selected_acquisition(
                    op, originals, derived,
                    (admission.snapshot_id, generation), admission.authorization)
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _start_admitted_online_route(
        self,
        route_admission,
        originals,
        derived,
        root,
        snapshot_id,
        generation,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
        policy_observation,
    ):
        # The admitted online-route start requires the exact
        # factory-produced online search or answer route admission
        # before any namespace resource: the factory-only route
        # envelope with its exact typed request shape bound to the
        # admitted route, its exact bounded policy operation
        # admission holding the exact legacy request admission
        # record, created in this process and not latched invalid,
        # whose exact trusted route operation pair - the owner
        # binding for the admitted route, including sources:read -
        # is covered by the matched principal's admitted operations
        # in the verified selected policy, to which the record's
        # detached granted operations are bound, under the
        # admission's one original absolute monotonic end - equal to
        # the retained record's own end - with at most 30 seconds
        # remaining.  The admission supplies the one original
        # monotonic end; no separate end is taken.  The same
        # expected grammar and the operation construction are then
        # the existing fixed expected enriched contract, which fixes
        # the working operation to that same original absolute end
        # and carries the trusted owner's exact selected snapshot
        # identity and generation and the existing bounded admitted
        # resource configuration as its explicit trusted in-process
        # declarations.
        from . import private_online_operation_admission as operation_admission
        from . import private_online_request as online_request
        from . import private_online_request_body as request_body
        from . import private_online_route_admission as route_admission_module
        from . import private_policy_pin_eligibility as pin_eligibility
        from . import private_policy_request as policy_request

        directory._check(
            type(route_admission) is route_admission_module.OnlineRouteAdmission)
        directory._check(
            type(route_admission.route) is request_body.OnlineRoute)
        # The exact typed request shape is bound to the admitted
        # route: the search route carries the exact search request
        # and the answer route the exact answer request, each
        # declaring the envelope's own route.
        request = route_admission.request
        if route_admission.route is request_body.OnlineRoute.SEARCH:
            directory._check(
                type(request) is online_request.OnlineSearchRequest)
        else:
            directory._check(
                type(request) is online_request.OnlineAnswerRequest)
        directory._check(request.route == route_admission.route)
        operation = route_admission.operation
        directory._check(
            type(operation) is operation_admission.OnlineOperationAdmission)
        record = operation.admission
        directory._check(
            type(record) is policy_request.PolicyRequestAdmission)
        # The exact trusted route operation pair, including
        # sources:read: the owner binding is the fixed binding for
        # the admitted route, covered by the matched principal's
        # admitted operations in the verified selected policy.
        directory._check(
            operation.required_operations
            == route_admission_module.ROUTE_OPERATIONS[route_admission.route])
        directory._check(os.getpid() == record._owner_pid)
        directory._check(record._invalid is False)
        # The detached granted operations are bound to the matched
        # principal of the verified selected policy: the reviewed
        # isolated snapshot re-admits the admission's retained policy
        # and verifies its exact semantic identity, and the matched
        # principal's admitted operations are the anchor the record's
        # detached tuple must equal, covering the fixed route pair.
        try:
            policy_snapshot = pin_eligibility._isolated_policy_snapshot(record)
        except Exception:
            policy_snapshot = None
        directory._check(policy_snapshot is not None)
        matched = next(
            (principal for principal in policy_snapshot.principals
             if principal.principal_id == record.principal_id),
            None,
        )
        directory._check(matched is not None)
        directory._check(record.operations == matched.operations)
        directory._check(
            set(operation.required_operations) <= set(matched.operations))
        # The exact envelope end is the retained record's own end:
        # one original absolute monotonic end with at most 30
        # seconds remaining.
        end = route_admission.end
        directory._check(type(end) is float and math.isfinite(end))
        directory._check(end == record._end)
        directory._check(0 < end - time.monotonic() <= 30.0)
        self._start_expected(
            originals,
            derived,
            root,
            snapshot_id,
            end,
            generation,
            selection._enriched_directory(
                owners,
                grants,
                restrictions,
                template_id,
                policy,
                runtime,
                policy_observation,
            ),
        )

    def _acquire_admitted_online_route(
        self,
        route_admission,
        originals,
        derived,
        store_root,
        *,
        expected_snapshot_id,
        expected_generation,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime=None,
        policy_observation=None,
    ):
        """Bounded private owned enriched pin start, before normal
        query work, from the exact factory-produced online search or
        answer route admission, over already opened, approved
        stores.

        Takes the factory-produced route admission, the current
        exact store types and root, the exact selected snapshot
        identity and generation and the existing bounded admitted
        resource configuration of the enriched route, all supplied
        by the operator-owned profile; the admission supplies the
        one original monotonic end, and the request supplies none of
        the stores, loader context, snapshot identity, generation or
        end.  The admission's exact route envelope with its exact
        typed request shape bound to the admitted route, its policy
        operation admission and legacy request admission record
        types, the exact trusted route operation pair - the owner
        binding for the admitted route, including sources:read,
        covered by the matched principal's admitted operations in
        the verified selected policy, to which the record's detached
        granted operations are bound - the creator and owner state,
        and the admission's original end equal to the retained
        record's own end with at most 30 seconds remaining are
        required before any namespace resource, and the fixed
        expected enriched start then fixes the working operation to
        that same original end.  Reuses the
        one actual acquisition body: the genuine shared selection
        lock and the exact selected-pointer comparison precede the
        first full load, the first bounded genuine reobservation of
        the same exact legacy record runs after that locked pointer
        comparison and immediately before the protected start of the
        first full load while it holds no snapshot lock of its own
        (the policy selection writer uses its own policy-root lock
        and the process-local guards are nonblocking), the same
        record is observed again at the second existing full-load
        boundary and once more at the final handoff, in every case
        under the preserved original end and exact owner, with the
        final cooperative cut at that end refusing a late result
        before the open state becomes usable, so a different current
        pointer or generation or an observed changed current
        selection releases no usable pin.  On success the exact
        owned PinData and operation are retained with the unchanged
        original absolute end and the factory-produced route
        authority is preserved for the next owner to consume: the
        online owner starts no query, model, scoring, reranker or
        source release, and the pin start performs no consume and no
        latch.  The online owner keeps the exact enriched PinData
        and its owned lifetime, with the original cooperative
        cutoff and the existing independent finite cleanup,
        truthful pending ownership and non-Exception interruption
        propagation.  No authorization, alternate loader,
        callback, clock or new public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                self._start_admitted_online_route(
                    route_admission,
                    originals,
                    derived,
                    store_root,
                    expected_snapshot_id,
                    expected_generation,
                    owners,
                    grants,
                    restrictions,
                    template_id,
                    policy,
                    runtime,
                    policy_observation,
                )
                op = self.op
                record = route_admission.operation.admission
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the
                # admitted online-route start checks the fixed
                # original end immediately before it; the first
                # genuine reobservation then runs in the shared
                # acquisition body after the locked pointer
                # comparison and immediately before the first full
                # load.
                op.deadline()
                return self._selected_acquisition(
                    op, originals, derived,
                    (expected_snapshot_id, expected_generation), record)
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def check(self, *, deadline_ms=30000):
        self._enter()
        try:
            try:
                directory._check(self.state == "ACTIVE")
                directory._check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
                self.op.end = time.monotonic() + deadline_ms / 1000
                self._association()
                return self._held_revalidation()
            except Exception:
                raise PinError("snapshot lifetime refused") from None
        finally:
            self.guard.release()


class SourceOnlyPinOwner(_Capture):
    """Caller-owned source-only pin of a retained historical target.

    A nominal owner distinct from the selected ``PinOwner``: the
    one private source-only acquisition of the exact admitted
    immutable target, and the nominal ``SourceOnlyPinData`` held
    value, so the selected query and catalog owners refuse this
    capture on their existing exact owner check before any
    namespace, validation or original work, while its private
    historical held revalidation preserves the one original end
    and the exact source authority without any selected
    evidence, full load or ordinary selected check.
    """

    def __init_subclass__(cls, **kwargs):
        raise TypeError("SourceOnlyPinOwner cannot be subclassed")

    def __init__(self):
        super().__init__()
        # The exact factory-owned pre-acquisition source-span
        # admission whose fresh source authority the private
        # historical held revalidation reobserves through the
        # bounded genuine recheck under the preserved original
        # end.
        self.source_admission = None

    def _historical_acquisition(self, op, originals, derived, snapshot_id,
                                admission):
        """One actual source-only historical acquisition body,
        shared by no other route: after the original
        guard and creator/type checks already ran in the
        start, the real shared snapshots-parent selection lock,
        the actual target descriptor and its shared lifetime
        lock bound before the protected full reads under the
        established namespace-before-target lock order, the
        first genuine source-authority observation immediately
        before the first full validation, the real initial
        full load of the exact admitted immutable target, the
        association without any selection evidence, the second
        genuine source-authority observation, the second exact
        full equality, the final genuine source-authority
        observation and the existing lock handoff.  The admitted
        registered
        snapshot ID is the only selectable target for this
        private source acquisition: the current selection pointer
        is never read, compared or retained, so neither the
        current selected pointer nor a generated generation can
        attest to an older retained target, and no selection
        evidence is manufactured: the capture keeps the nominal
        source-only held value with the nominal None pointer,
        the verified retained data and the one original
        absolute monotonic end.  The exact nominal fresh source
        authorization is observed through the bounded genuine
        recheck under the remaining original end immediately
        before the first full validation, observed again at the
        second existing full-load boundary before the second
        full load, and observed once more at the final handoff,
        in every case under the preserved original end and exact
        owner, with the final cooperative cut at that end
        refusing a late result before the open state becomes
        usable.  The nested directory loaders finish their own
        work under their existing independent cooperative bound;
        late output is refused at the operation's fixed end by
        the deadline checks around each protected step, not by
        claiming an in-flight OS/native call is interrupted.
        """
        from . import private_policy_pin_eligibility as pin_eligibility
        directory._check(op.open(False))
        # The actual target descriptor and its shared lifetime
        # lock are bound before the protected full reads, under
        # the established namespace-before-target lock order: the
        # genuine shared snapshots-parent selection lock is held,
        # and the exact admitted immutable target is the only
        # selectable target for this private source acquisition.
        self.target = op.owner.open(
            snapshot_id[7:], directory._DIR, parent=op.parent
        )
        directory._private(os.fstat(self.target), 0o500, True)
        _target_lock(op, self.target, False)
        # The first genuine observation: under the remaining
        # original end and immediately before the protected start
        # of the first full validation; the observation holds no
        # snapshot lock of its own, and the selection pointer is
        # never read.
        pin_eligibility._genuine_recheck(admission, op.end)
        data = self._load(snapshot_id)
        # No selection evidence: the nominal source-only held
        # value carries the nominal None pointer, the verified
        # retained data and the one original absolute monotonic
        # end, so the actually opened target, the verified
        # retained data and their actual immutable identity are
        # the only captured binding.
        self.value = SourceOnlyPinData(None, data, snapshot_id, op.end)
        self._association()
        # The second existing full-load boundary: the same fresh
        # source authorization is observed again under the
        # preserved original end and exact owner immediately before
        # the second full load.
        pin_eligibility._genuine_recheck(admission, op.end)
        directory._check(self._load(snapshot_id) == data)
        self._association()
        independent = op.owner.open("snapshots", directory._DIR, parent=op.root)
        directory._check(
            selection._identity(independent) == selection._identity(op.parent)
        )
        locked = op.parent
        op.parent = independent
        op.owner.close(locked)
        self._association()
        # The final handoff: the same fresh source authorization is
        # observed once more after the actual lock handoff, and the
        # final cooperative cut at the preserved original end
        # refuses a late result immediately before the open state
        # becomes usable.
        pin_eligibility._genuine_recheck(admission, op.end)
        op.deadline()
        self.state = "ACTIVE"
        return self.value

    def _start_admitted_historical_source(
        self,
        admission,
        originals,
        derived,
        root,
        owners,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
        policy_observation,
    ):
        # The admitted historical source-only route requires the
        # exact factory-owned pre-acquisition source-span
        # admission before any namespace resource: the factory-only
        # admission type with the exact fresh source-only
        # authorization, created in this process and not latched
        # invalid, under the authorization's one original absolute
        # monotonic end with at most 30 seconds remaining, and a
        # registered context consistent with that authority.
        # The admitted registered snapshot ID is the only immutable
        # target; no selected generation is taken, compared or
        # retained, and a separately selected target and its
        # generation are unrelated to the committed binding.  The
        # trusted owner supplies the existing bounded admitted
        # resource configuration, which the fixed enriched
        # directory route carries as its explicit trusted
        # in-process declarations.  The source admission supplies
        # the one original monotonic end; no separate end is taken.
        end = _source_span_admission_end(admission)
        directory._check(self.state == "NEW")
        self.state = "ACQUIRING"
        started = time.monotonic()
        # The admitted registered snapshot ID is the only immutable
        # target, and _admit's existing canonical regex performs
        # the exact type and shape check before any namespace
        # resource.
        _admit(originals, derived, root, None, admission.snapshot_id, end)
        self._start_expected_operation(
            originals,
            derived,
            root,
            started,
            end,
            selection._enriched_directory(
                owners,
                grants,
                restrictions,
                template_id,
                policy,
                runtime,
                policy_observation,
            ),
        )

    def _acquire_admitted_historical_source(
        self,
        admission,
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
    ):
        """Bounded private owned source-only historical enriched
        pin start from the exact factory-owned pre-acquisition
        source-span admission, over already opened, approved
        stores.

        Takes the factory-owned admission, the current exact store
        types and root and the existing bounded admitted resource
        configuration of the enriched route; the admitted
        registered snapshot ID is the only immutable target, no
        selected generation is taken, compared or retained, and
        the exact fresh source-only authorization supplies the one
        original monotonic end.  The admission's exact type,
        source-only operations, creator and owner state, the
        authorization's original end with at most 30 seconds
        remaining, the exact typed selector whose canonical scope
        bytes are the authorization's own bound scope bytes, and
        the registered context consistency are required before any
        namespace resource, and the fixed expected enriched start
        then fixes the working operation to that same original end.
        Reuses the owned guard, the exact source admission under
        the original deadline, the trusted directory declarations,
        the bounded finalized enriched directory reader, the
        the descriptor association, the shared target lock, the
        cleanup and the repeated exact full validation: the
        actual target descriptor and its shared lifetime lock
        are bound before the protected full reads under the
        established namespace-before-target lock order, the
        bounded genuine recheck of the same source authorization
        runs under the remaining original end immediately before
        the first full validation, the same authorization is
        observed again at the second existing full-load boundary
        and once more at the final handoff, in every case under
        the preserved original end and exact owner, with the
        final cooperative cut at that end refusing a late result
        before the open state becomes usable, so a
        separately selected target and its generation release no
        usable pin of the admitted retained target.  The capture
        provides the actually opened target, the verified retained
        data and their actual immutable identity without
        manufacturing selection evidence: the current selection
        pointer is never read, compared or retained, so neither
        the current selected pointer nor a generated generation
        can attest to an older retained target, and the nominal
        source-only held value is refused by the selected query
        and catalog owners before any protected work while its
        private historical held revalidation preserves the one
        original end and refuses the expired or detached state
        before any loader without the ordinary selected check.
        The source-only capture grants no query, search or answer
        capability, and
        the factory-owned source authority is preserved for the
        next owner to consume: the pin start performs no source
        excerpt release, no consume and no latch.  The existing
        independent finite cleanup, truthful pending ownership and
        non-Exception interruption propagation apply.  No
        authorization, alternate loader, callback, clock or new
        public API is added.
        """
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                # The exact factory-owned source-span admission is
                # retained for the private historical held
                # revalidation's bounded genuine recheck of the
                # same fresh source authority under the preserved
                # original end.
                self.source_admission = admission
                self._start_admitted_historical_source(
                    admission,
                    originals,
                    derived,
                    store_root,
                    owners,
                    grants,
                    restrictions,
                    template_id,
                    policy,
                    runtime,
                    policy_observation,
                )
                op = self.op
                # The existing open may open namespace descriptors
                # before its own first deadline check, so the
                # historical source-only route checks the fixed
                # original end immediately before it; the first
                # genuine observation then runs in the shared
                # acquisition body immediately before the first
                # full load.
                op.deadline()
                return self._historical_acquisition(
                    op,
                    originals,
                    derived,
                    admission.snapshot_id,
                    admission.authorization,
                )
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def _historical_held_revalidation(self):
        """Fixed non-reacquiring held revalidation body of the
        source-only historical capture, shared by no other route.

        Called only while the caller already holds the owner's
        guard; it preserves the one original absolute monotonic
        end of the admitted fresh source authorization carried on
        the nominal held value and the working operation, which
        is never re-derived or reset here, refuses the expired or
        detached state before any loader, performs no full load
        and never invokes the ordinary selected check: the held
        target descriptor must still be the private 0500 target
        directory and the target must still be linked under the
        held namespace parent with its exact immutable identity.
        A scope comparison alone is not a current authorization
        observation, so the exact fresh source authority is
        reobserved through the bounded genuine recheck under the
        remaining original end before the usable held value is
        returned.
        """
        held = self.value
        directory._check(type(held) is SourceOnlyPinData)
        # The one original absolute monotonic end: carried on the
        # nominal held value and unchanged on the working
        # operation, never re-derived here.
        directory._check(held.end == self.op.end)
        directory._check(time.monotonic() < held.end)
        # The expired or detached state is refused before any
        # loader: the held target descriptor and its exact
        # immutable identity under the held namespace parent.
        self._association()
        # The current authorization observation: the exact fresh
        # source authority is reobserved through the bounded
        # genuine recheck under the remaining original end before
        # the usable held value is returned.
        from . import private_policy_pin_eligibility as pin_eligibility
        pin_eligibility._genuine_recheck(
            self.source_admission.authorization, self.op.end
        )
        return held

    def check(self, *, deadline_ms=30000):
        self._enter()
        try:
            try:
                directory._check(self.state == "ACTIVE")
                directory._check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
                # The source-only historical capture keeps the
                # private historical seam: the one original
                # absolute monotonic end is preserved, no full
                # load runs and the ordinary selected check is
                # never invoked.
                return self._historical_held_revalidation()
            except Exception:
                raise PinError("snapshot lifetime refused") from None
        finally:
            self.guard.release()


class RetirementOwner(_Capture):
    """Live exclusive guard for an unselected snapshot; performs no removal."""

    def __init_subclass__(cls, **kwargs):
        raise TypeError("RetirementOwner cannot be subclassed")

    def acquire_unselected_data(
        self, originals, derived, store_root, snapshot_id, *, deadline_ms=30000
    ):
        self._enter()
        try:
            if self.state != "NEW":
                raise PinError("snapshot lifetime refused")
            try:
                directory._check(
                    type(snapshot_id) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", snapshot_id)
                )
                self._start(originals, derived, store_root, deadline_ms, snapshot_id)
                op = self.op
                directory._check(op.open(True))
                pointer = op.pointer()
                directory._check(pointer is None or pointer.snapshot_id != snapshot_id)
                if pointer is not None:
                    op.load(originals, derived, pointer)
                data = self._load(snapshot_id)
                self.target = op.owner.open(snapshot_id[7:], directory._DIR, parent=op.parent)
                directory._private(os.fstat(self.target), 0o500, True)
                _target_lock(op, self.target, True)
                self.value = PinData(pointer, data)
                self._association()
                directory._check(self._load(snapshot_id) == data)
                self._association()
                directory._check(op.pointer() == pointer)
                self.state = "ACTIVE"
                return self.value
            except BaseException as exc:
                self._failure(exc)
        finally:
            self.guard.release()

    def check(self, *, deadline_ms=30000):
        self._enter()
        try:
            try:
                directory._check(self.state == "ACTIVE")
                directory._check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
                self.op.end = time.monotonic() + deadline_ms / 1000
                self._association()
                directory._check(self.op.pointer() == self.value.pointer)
                data = self._load(self.value.data.snapshot_id)
                self._association()
                directory._check(
                    self.op.pointer() == self.value.pointer and data == self.value.data
                )
                return self.value
            except Exception:
                raise PinError("snapshot lifetime refused") from None
        finally:
            self.guard.release()
