"""Private in-process inputs for operation-owned citation page reads."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .private_online_page_inventory import PageInventory

if TYPE_CHECKING:
    from .private_online_serving_stores import PageStoreCustody


@dataclass(frozen=True, slots=True, repr=False)
class ServingPages:
    """Pair a prepared roster with the caller-retained page store custody.

    Pass this pair in the connected entry's existing `page_records` slot with
    matching trusted store roots and no borrowed original store. Keep custody
    available for explicit quiescent retry if an operation leaves an owner pending.
    """

    inventory: PageInventory
    custody: PageStoreCustody

    def __post_init__(self) -> None:
        from .private_online_serving_stores import PageStoreCustody

        if type(self.inventory) is not PageInventory or type(self.custody) is not PageStoreCustody:
            raise ValueError("private serving pages unavailable")

    def __repr__(self) -> str:
        return "ServingPages(<redacted>)"
