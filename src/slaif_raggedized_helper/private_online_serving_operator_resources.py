"""Prepare caller-held resources from two approved serving input files."""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .private_online_serving_entry import (
        PrivateServingStartupSelection,
        PrivateServingStartupSourceViews,
    )
    from .private_online_serving_operator_input import PreparedOperatorInput
    from .private_online_serving_slots import ServingOperationSlots
    from .private_policy_capture import PolicyCaptureReader


class ServingOperatorResourcesRefused(ValueError):
    """The fixed private result for an ordinary preparation refusal."""

    def __init__(self):
        super().__init__("private serving operator resources refused")


@dataclass(frozen=True, slots=True, repr=False)
class PreparedServingOperatorResources:
    """One admitted application config and its unopened startup owners."""

    prepared: PreparedOperatorInput
    reader: PolicyCaptureReader
    slots: ServingOperationSlots
    startup_selection: PrivateServingStartupSelection
    startup_resources: PrivateServingStartupSourceViews

    def __repr__(self) -> str:
        return "PreparedServingOperatorResources(<redacted>)"


def prepare_serving_operator_resources(
    declaration_path: str,
    config_path: str,
    *,
    startup_end: float,
) -> PreparedServingOperatorResources:
    """Assemble the existing startup inputs under the caller's original end."""
    raw = None
    try:
        from .private_evaluate_input_file import read_serving_declaration
        from .private_online_serving_operator_input import prepare

        raw = read_serving_declaration(declaration_path, startup_end)
        prepared = prepare(raw, config_path, startup_end=startup_end)
        raw = None

        from .private_online_serving_encoder import ServingResidentEncoder
        from .private_online_serving_entry import (
            PrivateServingStartupResources,
            PrivateServingStartupSelection,
            PrivateServingStartupSourceViews,
        )
        from .private_online_serving_slots import ServingOperationSlots
        from .private_online_serving_stores import ExistingStorePair
        from .private_policy_capture import PolicyCaptureReader

        declaration = prepared.declaration
        reader = PolicyCaptureReader(declaration.policy_root)
        slots = ServingOperationSlots(declaration.total_slots, declaration.per_principal_slots)
        selection = PrivateServingStartupSelection(
            rerank_profile=declaration.rerank_profile,
            query_profile=declaration.query_profile,
            code_scope=declaration.code_scope,
            model_scope=declaration.model_scope,
            runtime_scope=declaration.runtime_scope,
            startup_end=startup_end,
        )
        owners = PrivateServingStartupResources(
            resident=ServingResidentEncoder(declaration.encoder_declaration, startup_end),
            pair=ExistingStorePair(startup_end),
        )
        source_views = PrivateServingStartupSourceViews(
            resources=owners,
            aggregate_read_cap=declaration.aggregate_read_cap,
            address_capacity=declaration.address_capacity,
        )
        result = PreparedServingOperatorResources(prepared, reader, slots, selection, source_views)
        if time.monotonic() < startup_end:
            return result
    except Exception:
        pass
    finally:
        raw = prepared = declaration = None
        reader = slots = selection = owners = source_views = result = None
        declaration_path = config_path = None
    raise ServingOperatorResourcesRefused() from None
