"""Private configured serving entry (objective 014,
PAR-014-PRIVATE-SERVING-CONFIGURED-ENTRY-A and
PAR-014-SERVING-CONFIGURED-STARTUP-ASSEMBLY-A).

One trusted application entry over the reviewed application
loader and the reviewed private bounded serving process
(ARCH 13.1, 16.4, 19.4-19.5 and 20.1-20.3 boundary, provenance
A/E/I): the operator-approved configuration path is loaded
exactly once through the normal loader, the entry requires
both nominal private serving blocks - the private listener
declaration and the serving process timing declaration - and
forwards their exact typed values, the trusted stop state and
the already acquired route resources into the reviewed
process, returning the process account or its own fixed
content-free configuration refusal.  The optional trusted
startup selection input carries the two explicit configured
profile names of the trusted operator composition, the
independently supplied current code, model and runtime
scopes and the one finite absolute monotonic startup end:
with it the entry runs the reviewed startup observation
under the exact startup end over the already present
trusted policy reader, the borrowed selected snapshot, the
source stores and the opened CPU encoder dependencies, and
derives the configured online selection from the same
already loaded configuration and the exact observation, so
the exact derived selection and exact snapshot observation
reach the process instead of separately supplied pair
values.  The existing loader and process contracts retain
their current responsibilities: the loader keeps the strict
JSON admission, the exact typed configuration shapes and
its fixed typed load error, and the process keeps the
field-for-field re-admission, the one listener lifetime,
the serial bounded turns and its own bounded account.  The
entry keeps no raw file byte, path, load error text,
request text, supplied byte, policy material, identity
detail, owner diagnostic or transport state: a refused
entry leaves only its one fixed content-free cause, and a
forwarded entry leaves only the process's existing bounded
account.  The configured wait duration and the operation
duration remain independent: the entry forwards the two
exact values separately and touches neither timing at this
boundary.  All synthetic and offline; the focused
integration witnesses are the only execution.  Baseline
NOT_RUN.  DHA NONE.

Safety structure:

1. the approved configuration path is loaded exactly once
   through the normal loader, and only the loader's fixed
   typed load error and the malformed byte decoding fault
   are admitted at the entry boundary: a missing or
   unreadable file, malformed JSON, a failed strict
   validation or malformed file bytes keeps one fixed
   content-free configuration refusal with zero process
   bootstrap, zero wait and zero close, and the entry
   retains no raw file byte, path or load error text in the
   account;
2. a non-Exception interruption of the load propagates by
   original identity across the entry boundary, because the
   entry admits only the loader's fixed typed error and
   nothing broader;
3. the exact top-level configuration model and both
   exact nominal private serving block models are
   re-admitted before any value is read: a foreign
   top-level object, an absent or foreign private listener
   block or an absent or foreign serving process block
   keeps the one fixed content-free configuration refusal
   before process bootstrap, with zero wait and zero close;
4. the exact typed private listener fields and the two exact
   independent timing values reach the reviewed process
   unchanged, which re-admits every field field for field
   before any socket work, so the configured wait duration
   and the operation duration stay separate on every ask;
5. the trusted stop state and every already acquired route
   resource reach the process unchanged on every ask, and
   the entry starts no listener, opens no wait and closes
   no socket at this boundary;
6. the process account is returned by identity on every
   forwarded outcome: the stopped class, or the refused
   process with its one fixed content-free cause, leaves
   only the process's existing bounded redacted account,
   and the entry adds no field, value or diagnostic of its
   own;
7. the optional trusted startup selection input is the
   exact immutable nominal form re-admitted before any
   value is read: the two explicit configured profile
   names, the independently supplied current code, model
   and runtime scopes as exact non-empty bounded strings
   and the one exact finite float startup end, so a
   malformed or partial nominal input and a foreign input
   keep the one fixed content-free configuration refusal
   before startup observation and process bootstrap; a
   separately supplied selection, snapshot or fallback
   observation conflicts with the derived pair and keeps
   the same fixed refusal before any startup observation
   or process bootstrap; the reviewed startup observation
   runs under the exact startup end referenced to the
   original startup end over the already present trusted
   policy reader, borrowed selected snapshot, source
   stores and opened CPU encoder dependencies, and its
   exact observation reaches the reviewed configured
   selection owner with the same already loaded
   configuration; the exact derived selection and exact
   snapshot observation reach the process, while the
   ordinary bounded startup observation refusal, the
   bounded configured selection refusal or expiry before
   the derived pair is forwarded leaves the process with
   the absent selection and snapshot, so health remains
   available and readiness stays unavailable; the
   independently supplied actual gateway and worker
   profile observations and the existing per-request
   policy reader reach the process unchanged on every
   ask, and the borrowed stores and encoder stay
   caller-owned.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from . import config as cfg
from . import native_tokenizers as native
from . import private_online_revision_binding as bindings
from . import private_online_serving_encoder as pse
from . import private_online_serving_gateway as psg
from . import private_online_serving_operator_input as operator_input
from . import private_online_serving_operator_resources as operator_resources
from . import private_online_serving_policy_observation as psop
from . import private_online_serving_process as proc
from . import private_online_serving_slots as serving_slots
from . import private_online_serving_startup_store_lease as startup_lease
from . import private_online_serving_status as pss
from . import private_online_serving_stores as stores
from . import private_online_source_address as osa
from . import raw_snapshot_query as rsq
from . import rerank_local_transport as rlt
from . import rerank_profile_readiness as rpr
from .private_online_page_inventory import PageInventory
from .private_online_serving_pages import ServingPages
from .private_policy_capture import PolicyCaptureReader, _root_path_ok
from .schema import ModelManifest, QualificationRecord

__all__ = (
    "ENTRY_OUTCOME_KINDS",
    "ENTRY_REFUSAL_REASONS",
    "KIND_REFUSED",
    "REASON_CONFIG",
    "PrivateServingEntryOutcome",
    "PrivateServingStartupSelection",
    "PrivateServingStartupGateway",
    "PrivateServingStartupRerank",
    "PrivateServingStartupResources",
    "serve_private_serving_entry",
)

# The bounded account vocabulary of the configured entry: the
# refused entry with one fixed content-free configuration
# cause, owed before process bootstrap on a load error or an
# absent nominal serving block.
KIND_REFUSED = "refused"
ENTRY_OUTCOME_KINDS = (KIND_REFUSED,)

# The entry's one fixed content-free configuration refusal:
# the normal loader's fixed typed load error, or an absent
# private listener block or serving process block, refused
# before process bootstrap with no field, value, path or
# load error text.
REASON_CONFIG = "serving configuration refused"
ENTRY_REFUSAL_REASONS = (REASON_CONFIG,)


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingEntryOutcome:
    """Bounded redacted account of the configured entry: the
    fixed refused class with one fixed content-free
    configuration cause.  No raw file byte, path, load error
    text, request text, supplied byte, policy material,
    identity detail, owner diagnostic or transport state is
    ever rendered or retained."""

    kind: str
    reason: str

    def __post_init__(self):
        if type(self.kind) is not str \
                or self.kind not in ENTRY_OUTCOME_KINDS:
            raise ValueError("serving entry outcome")
        if type(self.reason) is not str \
                or self.reason not in ENTRY_REFUSAL_REASONS:
            raise ValueError("serving entry outcome")

    def __repr__(self) -> str:
        return "PrivateServingEntryOutcome(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingStartupSelection:
    """The optional trusted startup selection input of the
    configured entry: the two explicit configured profile
    names of the trusted operator composition, the
    independently supplied current code, model and runtime
    scopes, and the one finite absolute monotonic startup
    end.  No route identity, policy material, publication
    state or owner diagnostic is declared here, and the
    outward representation is redacted."""

    rerank_profile: str
    query_profile: str
    code_scope: str
    model_scope: str
    runtime_scope: str
    startup_end: float

    def __repr__(self) -> str:
        return "PrivateServingStartupSelection(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingStartupGateway:
    """Trusted Gateway owner inputs for the selected startup route."""

    current: psg.ServingGatewayEvidence | None = None
    budget: psg.ServingGatewayBudget | None = None
    api_key: str | None = None

    def __repr__(self) -> str:
        return "PrivateServingStartupGateway(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingStartupRerank:
    """Trusted inputs for the once-only retained rerank preparation."""

    client: rlt.RerankLocalClient
    manifest: ModelManifest
    worker: rpr.WorkerObservation | None
    gate_evidence: dict[str, QualificationRecord]
    serving_scope: rpr.TrustedServingScope | None
    definition: native.Definition
    runtime: native.Runtime
    limit: int

    def __repr__(self) -> str:
        return "PrivateServingStartupRerank(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingStartupResources:
    """Caller-held owners for configured startup and resident serving."""

    resident: pse.ServingResidentEncoder
    pair: stores.ExistingStorePair

    def __repr__(self) -> str:
        return "PrivateServingStartupResources(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingStartupSourceViews:
    """The configured resource owners with a trusted source batch and registry budget."""

    resources: PrivateServingStartupResources
    aggregate_read_cap: int
    address_capacity: int

    def __repr__(self) -> str:
        return "PrivateServingStartupSourceViews(<redacted>)"


# The nominal input field bounds: the configured profile
# name bound and the existing canonical scope bounds of the
# status admission.
_NAME_MAX = 128
_CODE_SCOPE_MAX = 128
_MODEL_SCOPE_MAX = 256
_RUNTIME_SCOPE_MAX = 256
# The existing selected snapshot row ceiling also bounds one process registry.
_SOURCE_ADDRESS_CAPACITY_MAX = 4096
_MISSING = object()


def _admit_startup_selection(startup):
    # The exact immutable nominal form re-admitted before any
    # value is read: the exact class with every declared
    # slot present, the two configured profile names and the
    # three current scopes as exact non-empty bounded strings,
    # and the one exact finite float startup end.  A spent
    # startup end is the observation owner's bounded
    # refusal, not a malformed nominal input.
    if type(startup) is not PrivateServingStartupSelection:
        return False
    rerank = getattr(startup, "rerank_profile", _MISSING)
    query = getattr(startup, "query_profile", _MISSING)
    code = getattr(startup, "code_scope", _MISSING)
    model = getattr(startup, "model_scope", _MISSING)
    runtime = getattr(startup, "runtime_scope", _MISSING)
    end = getattr(startup, "startup_end", _MISSING)
    for name in (rerank, query):
        if type(name) is not str or not 1 <= len(name) <= _NAME_MAX:
            return False
    if type(code) is not str or not 1 <= len(code) <= _CODE_SCOPE_MAX:
        return False
    if type(model) is not str or not 1 <= len(model) <= _MODEL_SCOPE_MAX:
        return False
    if type(runtime) is not str \
            or not 1 <= len(runtime) <= _RUNTIME_SCOPE_MAX:
        return False
    if type(end) is not float or not math.isfinite(end):
        return False
    return True


def _admit_startup_gateway(startup):
    try:
        return (
            type(startup) is PrivateServingStartupGateway
            and type(getattr(startup, "current", _MISSING))
            in (type(None), psg.ServingGatewayEvidence)
            and type(getattr(startup, "budget", _MISSING))
            in (type(None), psg.ServingGatewayBudget)
            and type(getattr(startup, "api_key", _MISSING)) in (type(None), str)
        )
    finally:
        startup = None


def _admit_startup_rerank(startup):
    try:
        return (
            type(startup) is PrivateServingStartupRerank
            and type(getattr(startup, "client", _MISSING)) is rlt.RerankLocalClient
            and type(getattr(startup, "manifest", _MISSING)) is ModelManifest
            and type(getattr(startup, "worker", _MISSING)) in (type(None), rpr.WorkerObservation)
            and type(getattr(startup, "gate_evidence", _MISSING)) is dict
            and type(getattr(startup, "serving_scope", _MISSING))
            in (type(None), rpr.TrustedServingScope)
            and type(getattr(startup, "definition", _MISSING)) is native.Definition
            and type(getattr(startup, "runtime", _MISSING)) is native.Runtime
            and type(getattr(startup, "limit", _MISSING)) is int
            and startup.limit > 0
        )
    finally:
        startup = None


def _admit_startup_resources(startup, roots, store_root, end):
    try:
        if type(startup) is not PrivateServingStartupResources:
            return False
        resident = getattr(startup, "resident", _MISSING)
        pair = getattr(startup, "pair", _MISSING)
        if (
            type(resident) is not pse.ServingResidentEncoder
            or type(pair) is not stores.ExistingStorePair
            or getattr(resident, "end", _MISSING) is not end
            or getattr(pair, "end", _MISSING) is not end
            or getattr(resident, "_claimed", _MISSING) is not False
            or getattr(pair, "_claimed", _MISSING) is not False
            or getattr(resident, "encoder", _MISSING) is not None
            or getattr(pair, "original", _MISSING) is not None
            or getattr(pair, "derived", _MISSING) is not None
            or not _root_path_ok(getattr(resident, "encoder_declaration", _MISSING))
            or type(roots) is not cfg.ServingStoreRootsConfig
            or type(store_root) is not str
        ):
            return False
        for role in ("originals", "derived", "snapshots"):
            cfg.ServingStoreRootsConfig._check_path(getattr(roots, role, _MISSING))
        return roots.snapshots == store_root
    except ValueError:
        return False
    finally:
        startup = resident = pair = roots = None


def _admit_store_custody(custody, nominal_type, roots, store_root):
    """Admit one configured route's holder and publication-root roles."""
    try:
        if (
            type(custody) is not nominal_type
            or not nominal_type._initialized(custody)
            or type(roots) is not cfg.ServingStoreRootsConfig
            or type(store_root) is not str
        ):
            return False
        for role in ("originals", "derived", "snapshots"):
            cfg.ServingStoreRootsConfig._check_path(getattr(roots, role, _MISSING))
        return roots.snapshots == store_root
    except ValueError:
        return False
    finally:
        custody = roots = None


def _admit_prepared_config(
    bundle, startup_selection, startup_resources, reader, slots,
    expected_snapshot_id, expected_generation, stop_requested,
):
    """Recover the one admitted config and verify its prepared handoff."""
    prepared = declaration = config = None
    try:
        prepared = getattr(bundle, "prepared", None)
        if type(prepared) is not operator_input.PreparedOperatorInput:
            return None
        declaration = getattr(prepared, "declaration", None)
        config = getattr(prepared, "config", None)
        if (
            type(declaration) is not operator_input.OperatorInput
            or type(config) is not cfg.RaggedizedConfig
        ):
            return None
        for field, role, nominal in (
            ("listener", "serving_listener", cfg.PrivateListenerConfig),
            ("process", "serving_process", cfg.ServingProcessConfig),
            ("roots", "serving_store_roots", cfg.ServingStoreRootsConfig),
        ):
            block = getattr(prepared, field, None)
            if type(block) is not nominal or block is not getattr(config, role, None):
                return None
        listener = prepared.listener
        process = prepared.process
        if proc._admit_setup(
            getattr(listener, "host", None),
            getattr(listener, "port", None),
            getattr(listener, "backlog", None),
            getattr(process, "accept_wait_seconds", None),
            getattr(process, "operation_duration_seconds", None),
            stop_requested,
        ) is not None:
            return None
        if (
            type(reader) is not PolicyCaptureReader
            or reader is not getattr(bundle, "reader", None)
            or type(slots) is not serving_slots.ServingOperationSlots
            or slots is not getattr(bundle, "slots", None)
            or type(startup_resources) is not PrivateServingStartupSourceViews
            or startup_resources is not getattr(bundle, "startup_resources", None)
            or startup_selection is not getattr(bundle, "startup_selection", None)
            or not _admit_startup_selection(startup_selection)
            or startup_selection.startup_end is not getattr(prepared, "startup_end", None)
        ):
            return None
        for field in (
            "rerank_profile", "query_profile", "code_scope", "model_scope", "runtime_scope",
        ):
            declared = getattr(declaration, field, None)
            if type(declared) is not str or declared != getattr(startup_selection, field):
                return None
        for field, value, nominal in (
            ("expected_snapshot_id", expected_snapshot_id, str),
            ("expected_generation", expected_generation, int),
        ):
            declared = getattr(declaration, field, None)
            if type(value) is not nominal or type(declared) is not nominal or value != declared:
                return None
        return config
    finally:
        bundle = prepared = declaration = config = block = None
        listener = process = None
        startup_selection = startup_resources = reader = slots = None


def serve_private_serving_entry(
    config_path, *, stop_requested,
    head_bound_bytes, read_bound_bytes, body_ceiling_bytes,
    body_cap_bytes, send_chunk_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
    slots, originals, derived, store_root, encoder, composition,
    expected_snapshot_id, expected_generation, owners, grants,
    restrictions, template_id, policy, policy_observation,
    default_result_count, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds, support_plan,
    annotation_owner, address_owner, byte_ceiling,
    revision_bindings, reader,
    runtime=None, selection=None, snapshot=None, status_policy=None,
    gateway=None, profile=None, fallback=None,
    startup_selection=None, startup_gateway=None, startup_rerank=None, startup_resources=None,
    store_custody=None, answer_store_custody=None, span_store_custody=None, page_records=None,
) -> proc.PrivateServingProcessOutcome | PrivateServingEntryOutcome:
    """Use one admitted configuration and serve through the process.

    ``config_path`` is the operator-approved application path or the
    exact private prepared resource form carrying its loaded config.
    The pathname arm loads through the normal loader once. The prepared
    arm reuses its config and verifies the caller supplies the same
    startup owners, original end, selection and snapshot expectation.
    ``stop_requested`` is the trusted zero-argument stop state,
    and the trusted caller supplies every already acquired
    route resource the reviewed process requires.  The entry
    requires both nominal private serving blocks and forwards
    their exact typed values - the private listener fields and
    the two independent timing values - with the trusted stop
    state and the route resources into the reviewed process.
    A load error or an absent nominal serving block keeps the
    entry's one fixed content-free configuration refusal
    before process bootstrap, and every forwarded outcome
    returns the process account by identity: the stopped
    class, or the refused process with its one fixed
    content-free cause.  With the optional trusted
    ``startup_selection`` - the exact immutable nominal form
    of the two explicit configured profile names, the
    independently supplied current code, model and runtime
    scopes and the one finite absolute monotonic startup
    end - the entry runs the reviewed startup observation
    under the exact startup end and derives the configured
    online selection from the same already loaded
    configuration and the exact observation: the exact
    derived selection and exact snapshot observation reach
    the process, while a malformed or partial nominal
    input, a foreign input or a conflicting separately
    supplied selection, snapshot or fallback observation
    keeps the fixed configuration refusal before startup
    observation and process bootstrap, and the ordinary
    bounded startup observation refusal, the bounded
    configured selection refusal or expiry before the
    derived pair is forwarded leaves the process with the
    absent selection and snapshot, so health remains
    available and readiness stays unavailable.  The
    independently supplied actual gateway and worker
    profile observations and the existing per-request
    policy reader reach the process unchanged, and the
    borrowed stores and encoder stay caller-owned. The optional
    startup Gateway form requires a startup selection and empty
    generator and Gateway inputs. The reviewed owner prepares
    both from the declared configured route under the original
    startup end. A late preparation withholds both values and the
    startup selection and snapshot. An in-time preparation
    refusal keeps the fixed configuration result before bind.
    The optional startup rerank form requires a startup selection
    and empty composition and profile inputs. The retained runtime
    owner prepares the request-neutral composition under the same
    startup end. An in-time refusal leaves this pair absent. A late
    rerank preparation withholds the startup selection and snapshot
    and both opted-in pairs.
    The optional startup resource form requires an empty borrowed
    encoder slot. Its caller-held owners share the original startup
    end and use the exact configured roots. The temporary store
    lease releases before selection. The acquired encoder stays
    open through the process and is released after shutdown. The
    caller retains the owners for any supported pending close. The closed
    source-view form in the same slot adds the bounded revision-binding
    lease and one process address owner, with both supplied source slots
    empty.
    The independent caller-held search, answer and span custody holders
    require the exact configured store roots and their trusted snapshot
    root agreement. They reach only their respective operation owners.
    Each route keeps its borrowed stores when its holder is absent.
    An explicit serving-page scan input requires the owned startup
    source views, all route holders and the prepared Gateway and
    rerank pair. Its approved roster must match the startup revision
    bindings under the original end before the process can start.
    """
    acquired_resident = startup_encoder = startup_roots = None
    store_roots = None
    startup_source_views = source_binding_result = startup_address_owner = None
    scan_input = scan_profile = None
    outcome = None
    try:
        if type(config_path) is operator_resources.PreparedServingOperatorResources:
            config = _admit_prepared_config(
                config_path, startup_selection, startup_resources, reader, slots,
                expected_snapshot_id, expected_generation, stop_requested,
            )
        elif issubclass(type(config_path), (str, Path)):
            try:
                config = cfg.load_config(config_path)
            except (cfg.ConfigLoadError, UnicodeDecodeError):
                return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        else:
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if type(config) is not cfg.RaggedizedConfig:
            # The exact top-level model is re-admitted before any
            # value is read: a foreign top-level configuration
            # object keeps the one fixed content-free configuration
            # refusal before process bootstrap.
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        listener = config.serving_listener
        process = config.serving_process
        if (listener is None
                or type(listener) is not cfg.PrivateListenerConfig
                or process is None
                or type(process) is not cfg.ServingProcessConfig):
            # Both nominal private serving blocks are required where
            # present and re-admitted as the exact typed models
            # before any value is read: the absent or foreign
            # private listener block or the absent or foreign
            # serving process block keeps the one fixed content-free
            # configuration refusal before process bootstrap.
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        # The exact typed configuration values, the trusted stop
        # state and the already acquired route resources reach the
        # reviewed process unchanged: the process re-admits every
        # field before any socket work and keeps its own bounded
        # account.
        if startup_gateway is not None and (
            startup_selection is None or generator is not None or gateway is not None
            or not _admit_startup_gateway(startup_gateway)
        ):
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if startup_rerank is not None and (
            startup_selection is None or composition is not None or profile is not None
            or not _admit_startup_rerank(startup_rerank)
        ):
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if type(startup_resources) is PrivateServingStartupSourceViews:
            startup_source_views = startup_resources
            startup_resources = getattr(startup_source_views, "resources", _MISSING)
            address_capacity = getattr(startup_source_views, "address_capacity", _MISSING)
            if (
                type(startup_resources) is not PrivateServingStartupResources
                or address_owner is not None
                or revision_bindings is not None
                or type(address_capacity) is not int
                or not 1 <= address_capacity <= _SOURCE_ADDRESS_CAPACITY_MAX
                or not bindings._valid_aggregate_read_cap(
                    getattr(startup_source_views, "aggregate_read_cap", _MISSING),
                )
            ):
                return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if startup_resources is not None and (startup_selection is None or encoder is not None):
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if (
            store_custody is not None
            or answer_store_custody is not None
            or span_store_custody is not None
            or page_records is not None
        ):
            # Independent holders use the exact approved role block.
            # Their lower owners decide reservation and pending state under
            # the accepted operation's live bindings.
            store_roots = getattr(config, "serving_store_roots", None)
            if (
                store_custody is not None
                and not _admit_store_custody(
                    store_custody, stores.SearchStoreCustody, store_roots, store_root,
                )
            ) or (
                answer_store_custody is not None
                and not _admit_store_custody(
                    answer_store_custody, stores.AnswerStoreCustody, store_roots, store_root,
                )
            ) or (
                span_store_custody is not None
                and not _admit_store_custody(
                    span_store_custody, stores.RetainedSpanStoreCustody, store_roots, store_root,
                )
            ):
                return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if page_records is not None and (
            originals is not None
            or type(page_records) is not ServingPages
            or type(getattr(page_records, "inventory", None)) is not PageInventory
            or type(getattr(page_records.inventory, "_pages", None)) is not MappingProxyType
            or not _admit_store_custody(
                getattr(page_records, "custody", None),
                stores.PageStoreCustody, store_roots, store_root,
            )
        ):
            return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        scan_input = getattr(page_records, "scan_input", None)
        if scan_input is not None:
            from .private_online_serving_pages import _valid_scan_input

            if (
                not _valid_scan_input(scan_input, page_records.inventory)
                or startup_source_views is None
                or startup_gateway is None or startup_rerank is None
                or store_custody is None or answer_store_custody is None
                or span_store_custody is None or originals is not None or derived is not None
            ):
                return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        derived_selection = selection
        derived_snapshot = snapshot
        if startup_selection is not None:
            # The optional trusted startup selection input: the
            # exact immutable nominal form is re-admitted before
            # any value is read, so a malformed or partial
            # nominal input and a foreign input keep the one
            # fixed content-free configuration refusal before
            # startup observation and process bootstrap.
            if not _admit_startup_selection(startup_selection):
                return PrivateServingEntryOutcome(
                    KIND_REFUSED, REASON_CONFIG)
            # The startup input derives the selection and
            # snapshot pair itself: a separately supplied
            # selection, snapshot or fallback observation
            # conflicts with the derived pair and keeps the same
            # fixed refusal before any startup observation or
            # process bootstrap.
            if (selection is not None or snapshot is not None
                    or fallback is not None):
                return PrivateServingEntryOutcome(
                    KIND_REFUSED, REASON_CONFIG)
            if startup_resources is None:
                # The existing borrowed startup observation.
                snapshot_observation = psop.observe_startup_snapshot_policy(
                    reader, expected_snapshot_id, expected_generation,
                    originals, derived, store_root, encoder,
                    owners=owners, grants=grants, restrictions=restrictions,
                    template_id=template_id, policy=policy, runtime=runtime,
                    policy_observation=policy_observation, end=startup_selection.startup_end)
            else:
                startup_roots = getattr(config, "serving_store_roots", None)
                if not _admit_startup_resources(
                    startup_resources, startup_roots, store_root, startup_selection.startup_end
                ):
                    return PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
                snapshot_observation = None
                if time.monotonic() < startup_selection.startup_end:
                    try:
                        acquired_resident = startup_resources.resident.acquire()
                    except pse.ServingResidentEncoderError:
                        # The lower owner owns acquisition rollback and any pending close.
                        pass
                if acquired_resident is not None:
                    startup_encoder = acquired_resident.encoder
                    if time.monotonic() < startup_selection.startup_end:
                        try:
                            if startup_source_views is None:
                                snapshot_observation = startup_lease.lease_startup_observation(
                                    startup_resources.pair,
                                    startup_roots.originals, startup_roots.derived,
                                    reader, expected_snapshot_id, expected_generation,
                                    startup_roots.snapshots, startup_encoder,
                                    owners=owners, grants=grants, restrictions=restrictions,
                                    template_id=template_id, policy=policy, runtime=runtime,
                                    policy_observation=policy_observation)
                            else:
                                source_binding_result = (
                                    startup_lease._lease_startup_source_bindings(
                                        startup_resources.pair,
                                        startup_roots.originals, startup_roots.derived,
                                        reader, expected_snapshot_id, expected_generation,
                                        startup_roots.snapshots, startup_encoder,
                                        options=startup_lease._StartupSourceBindingOptions(
                                            startup_source_views.aggregate_read_cap),
                                        owners=owners, grants=grants, restrictions=restrictions,
                                        template_id=template_id, policy=policy, runtime=runtime,
                                        policy_observation=policy_observation)
                                )
                                if (
                                    type(source_binding_result) is psop._StartupSourceBindingResult
                                    and type(getattr(source_binding_result, "snapshot", None))
                                    is pss.SnapshotObservation
                                    and type(getattr(
                                        source_binding_result, "revision_bindings", None
                                    )) is dict
                                ):
                                    snapshot_observation = source_binding_result.snapshot
                                else:
                                    source_binding_result = None
                        except stores.StorePairError:
                            # The temporary owner retains any pending close for its caller.
                            pass
            derived_selection = None
            derived_snapshot = None
            if type(snapshot_observation) is pss.SnapshotObservation:
                # The reviewed configured selection over the same
                # already loaded configuration and the exact
                # observation; its fixed refusal keeps the
                # derived pair absent.
                try:
                    derived_selection, declared_route = (
                        pss.configured_online_selection(
                            config, snapshot_observation,
                            startup_selection.rerank_profile,
                            startup_selection.query_profile,
                            code_scope=startup_selection.code_scope,
                            model_scope=startup_selection.model_scope,
                            runtime_scope=startup_selection.runtime_scope))
                except pss.ServingStatusError:
                    snapshot_observation = None
                # The original startup end crossed after the
                # selection and before the derived pair is
                # forwarded, so the deterministic crossing keeps
                # the derived selection and snapshot observation
                # absent.
                if time.monotonic() >= startup_selection.startup_end:
                    derived_selection = None
                    snapshot_observation = None
                if startup_gateway is not None and derived_selection is not None:
                    try:
                        prepared_gateway = psg.prepare_serving_gateway(
                            config.generator, derived_selection, declared_route,
                            end=startup_selection.startup_end,
                            budget=startup_gateway.budget,
                            current=startup_gateway.current,
                            api_key=startup_gateway.api_key)
                    except psg.ServingGatewayPreparationError:
                        prepared_gateway = None
                    if time.monotonic() >= startup_selection.startup_end:
                        prepared_gateway = None
                        derived_selection = None
                        snapshot_observation = None
                    elif type(prepared_gateway) is not psg.PreparedServingGateway:
                        outcome = PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
                        derived_selection = snapshot_observation = None
                    else:
                        generator = prepared_gateway.generator
                        gateway = prepared_gateway.observation
                if startup_rerank is not None and derived_selection is not None:
                    try:
                        prepared_rerank = rsq._prepare_retained_rerank_runtime(
                            startup_rerank.client, config, startup_rerank.manifest,
                            startup_rerank.worker, end=startup_selection.startup_end,
                            expected_epoch=derived_selection.policy_epoch,
                            gate_evidence=startup_rerank.gate_evidence,
                            serving_scope=startup_rerank.serving_scope,
                            definition=startup_rerank.definition, runtime=startup_rerank.runtime,
                            limit=startup_rerank.limit,
                            rerank_profile=derived_selection.rerank_profile.name,
                            query_profile=derived_selection.query_profile.name)
                    except rsq.PinnedQueryError:
                        prepared_rerank = None
                    if type(prepared_rerank) is rsq.RetainedRerankRuntime:
                        composition = prepared_rerank
                        profile = pss.ProfileObservation(
                            prepared_rerank.profile, derived_selection.policy_epoch)
                    if time.monotonic() >= startup_selection.startup_end:
                        prepared_rerank = composition = profile = None
                        derived_selection = snapshot_observation = None
                        if startup_gateway is not None:
                            prepared_gateway = generator = gateway = None
                derived_snapshot = snapshot_observation
        if outcome is None:
            if source_binding_result is not None:
                if time.monotonic() < startup_selection.startup_end:
                    startup_address_owner = osa.SourceAddressOwner(address_capacity)
                if (
                    startup_address_owner is not None
                    and time.monotonic() < startup_selection.startup_end
                ):
                    revision_bindings = source_binding_result.revision_bindings
                    address_owner = startup_address_owner
                else:
                    derived_selection = derived_snapshot = None
            if scan_input is not None:
                from .private_scan_plan import bind_scan_profile
                from .private_scan_profile import ScanProfile, _roster_rows

                if (
                    type(derived_selection) is pss.ServingStatusSelection
                    and type(derived_snapshot) is pss.SnapshotObservation
                    and type(prepared_gateway) is psg.PreparedServingGateway
                    and type(prepared_rerank) is rsq.RetainedRerankRuntime
                    and type(startup_address_owner) is osa.SourceAddressOwner
                    and address_owner is startup_address_owner
                    and source_binding_result is not None
                    and derived_snapshot is source_binding_result.snapshot
                    and revision_bindings is source_binding_result.revision_bindings
                    and type(byte_ceiling) is int and byte_ceiling > 0
                    and type(body_cap_bytes) is int and body_cap_bytes > 0
                    and time.monotonic() < startup_selection.startup_end
                    and page_records.scan_input is scan_input
                    and _valid_scan_input(scan_input, page_records.inventory)
                ):
                    try:
                        scan_profile = bind_scan_profile(
                            scan_input[1], plan_sha256=scan_input[0],
                            prepared_gateway=prepared_gateway, selection=derived_selection,
                            page_records=page_records, store_roots=store_roots,
                            output_reserve=output_reserve, deadline_seconds=deadline_seconds,
                            end=startup_selection.startup_end,
                        )
                        _roster_rows(
                            scan_profile.pages, page_records.inventory, None,
                            revision_bindings, byte_ceiling, body_cap_bytes,
                        )
                    except (AttributeError, TypeError, ValueError):
                        scan_profile = None
                if (
                    type(scan_profile) is not ScanProfile
                    or time.monotonic() >= startup_selection.startup_end
                ):
                    outcome = PrivateServingEntryOutcome(KIND_REFUSED, REASON_CONFIG)
        if outcome is None:
            outcome = proc.serve_private_serving_process(
                listener.host, listener.port, listener.backlog,
                accept_wait_seconds=process.accept_wait_seconds,
                operation_duration_seconds=process.operation_duration_seconds,
                stop_requested=stop_requested,
                head_bound_bytes=head_bound_bytes,
                read_bound_bytes=read_bound_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                body_cap_bytes=body_cap_bytes,
                send_chunk_bytes=send_chunk_bytes,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
                slots=slots, originals=originals, derived=derived,
                store_root=startup_roots.snapshots if startup_roots is not None else store_root,
                encoder=encoder if startup_resources is None else startup_encoder,
                composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners, grants=grants, restrictions=restrictions,
                template_id=template_id, policy=policy,
                policy_observation=policy_observation,
                default_result_count=default_result_count,
                count=count, budget=budget,
                count_sequence=count_sequence,
                generator=generator, output_reserve=output_reserve,
                deadline_seconds=deadline_seconds,
                support_plan=support_plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner, byte_ceiling=byte_ceiling,
                revision_bindings=revision_bindings, reader=reader,
                runtime=runtime, selection=derived_selection,
                snapshot=derived_snapshot,
                status_policy=status_policy,
                gateway=gateway, profile=profile, fallback=fallback,
                store_custody=store_custody, store_roots=store_roots,
                answer_store_custody=answer_store_custody,
                span_store_custody=span_store_custody,
                **({"page_records": page_records} if page_records is not None else {}),
                **({"scan_profile": scan_profile} if scan_profile is not None else {}),
            )
    except BaseException as failure:
        if acquired_resident is not None:
            try:
                acquired_resident.release()
            except BaseException as cleanup:
                if isinstance(failure, Exception) and not isinstance(cleanup, Exception):
                    raise
        raise
    else:
        if acquired_resident is not None:
            try:
                acquired_resident.release()
            except pse.ServingResidentEncoderError:
                if (type(outcome) is proc.PrivateServingProcessOutcome
                        and outcome.kind == proc.KIND_STOPPED):
                    outcome = proc.PrivateServingProcessOutcome(
                        proc.KIND_REFUSED, proc.REASON_RUNTIME)
        return outcome
    finally:
        config_path = config = listener = process = None
        startup_resources = acquired_resident = startup_encoder = startup_roots = None
        startup_source_views = source_binding_result = startup_address_owner = None
        address_owner = revision_bindings = None
        startup_gateway = None
        startup_rerank = None
        declared_route = None
        prepared_gateway = None
        prepared_rerank = None
        generator = None
        gateway = None
        composition = None
        profile = None
        store_custody = answer_store_custody = span_store_custody = store_roots = None
        page_records = scan_input = scan_profile = None
