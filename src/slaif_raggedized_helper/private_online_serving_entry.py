"""Private configured serving entry (objective 014,
PAR-014-PRIVATE-SERVING-CONFIGURED-ENTRY-A).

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
content-free configuration refusal.  The existing loader and
process contracts retain their current responsibilities: the
loader keeps the strict JSON admission, the exact typed
configuration shapes and its fixed typed load error, and the
process keeps the field-for-field re-admission, the one
listener lifetime, the serial bounded turns and its own
bounded account.  The entry keeps no raw file byte, path,
load error text, request text, supplied byte, policy
material, identity detail, owner diagnostic or transport
state: a refused entry leaves only its one fixed
content-free cause, and a forwarded entry leaves only the
process's existing bounded account.  The configured wait
duration and the operation duration remain independent: the
entry forwards the two exact values separately and touches
neither timing at this boundary.  All synthetic and offline;
the focused integration witnesses are the only execution.
Baseline NOT_RUN.  DHA NONE.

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
   own.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import config as cfg
from . import private_online_serving_process as proc

__all__ = (
    "ENTRY_OUTCOME_KINDS",
    "ENTRY_REFUSAL_REASONS",
    "KIND_REFUSED",
    "REASON_CONFIG",
    "PrivateServingEntryOutcome",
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
) -> proc.PrivateServingProcessOutcome | PrivateServingEntryOutcome:
    """Load the approved configuration and serve through the process.

    ``config_path`` is the one operator-approved configuration
    file loaded exactly once through the normal loader,
    ``stop_requested`` the trusted zero-argument stop state,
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
    content-free cause.
    """
    try:
        config = cfg.load_config(config_path)
    except (cfg.ConfigLoadError, UnicodeDecodeError):
        # The normal loader's fixed typed load error and the
        # malformed byte decoding fault, both admitted at the
        # entry boundary only: the missing or unreadable file,
        # the malformed JSON, the failed strict validation or
        # the malformed file bytes keeps the one fixed
        # content-free configuration refusal with no raw file
        # byte, path or load error text retained.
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
    return proc.serve_private_serving_process(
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
        store_root=store_root, encoder=encoder,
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
        runtime=runtime, selection=selection,
        snapshot=snapshot, status_policy=status_policy,
        gateway=gateway, profile=profile, fallback=fallback)
