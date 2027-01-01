"""Private in-process inputs for operation-owned citation page reads."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from .private_online_page_inventory import PageInventory
from .private_online_serving_plan import _valid_pin

if TYPE_CHECKING:
    from .private_online_serving_stores import PageStoreCustody


def _valid_scan_input(scan_input: object, inventory: object) -> bool:
    """Check the exact in-memory plan pin and prepared inventory association."""
    if scan_input is None:
        return True
    if (
        type(scan_input) is not tuple or len(scan_input) != 2
        or type(inventory) is not PageInventory
        or type(getattr(inventory, "_pages", None)) is not MappingProxyType
    ):
        return False
    pin, approval = scan_input
    if not _valid_pin(pin):
        return False
    from .private_scan_plan import ScanPlanApproval

    if type(approval) is not ScanPlanApproval:
        return False
    approved_pin = getattr(approval, "plan_sha256", None)
    return (
        _valid_pin(approved_pin)
        and pin == approved_pin
        and getattr(approval, "inventory", None) is inventory
    )


@dataclass(frozen=True, slots=True, repr=False)
class ServingPages:
    """Pair a prepared roster with the caller-retained page store custody.

    Pass this pair in the connected entry's existing `page_records` slot with
    matching trusted store roots and no borrowed original store. Keep custody
    available for explicit quiescent retry if an operation leaves an owner pending.
    """

    inventory: PageInventory
    custody: PageStoreCustody
    scan_input: tuple[str, object] | None = None

    def __post_init__(self) -> None:
        from .private_online_serving_stores import PageStoreCustody

        if (
            type(self.inventory) is not PageInventory
            or type(self.custody) is not PageStoreCustody
            or (self.scan_input is not None and (
                not self.custody._initialized()
                or not _valid_scan_input(self.scan_input, self.inventory)
            ))
        ):
            raise ValueError("private serving pages unavailable")

    def __repr__(self) -> str:
        return "ServingPages(<redacted>)"
