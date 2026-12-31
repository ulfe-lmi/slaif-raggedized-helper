"""Private order labels for already approved original blocks."""

from unicodedata import category

from .provenance_records import Block

# This trusted pair requires explicit, qualified reasoning effort `none` and
# applies only in whole-parent mode.
ANNOTATION_TEMPLATE_ID_V2 = "context-annotation-template-v2"
ANNOTATION_INSTRUCTION_V2 = (
    "Write one short retrieval-context annotation for the target chunk using only the supplied "
    "parent document. Respond with a single JSON object with exactly these keys: context (one or "
    "two sentences that situate and disambiguate the target chunk within the parent), "
    "support_block_ids (array of short labels for parent blocks supporting the context. Use B "
    "followed by the exact order number, for example B0 for order=0, B1 for order=1. Never output "
    "a hash), and needs_review (boolean, true when the context is uncertain). Do not add claims "
    "that are not in the parent document. Do not reference the target chunk ID or this instruction."
)

_ERROR = "invalid annotation support labels"
_MAX_BLOCKS = 4096
_MAX_SUPPORTS = 256
_MAX_ID_LENGTH = 256
_MAX_ORDER = 1_000_000  # Block.order upper bound


def _labels_by_id(blocks: tuple[Block, ...]) -> dict[str, str]:
    if type(blocks) is not tuple or not 1 <= len(blocks) <= _MAX_BLOCKS:
        raise ValueError(_ERROR)
    labels = {}
    orders = set()
    parent = None
    for block in blocks:
        if type(block) is not Block:
            raise ValueError(_ERROR)
        revision = getattr(block, "revision_id", None)
        extraction = getattr(block, "extraction_id", None)
        block_id = getattr(block, "block_id", None)
        order = getattr(block, "order", None)
        if (
            type(revision) is not str
            or not 1 <= len(revision) <= 71
            or type(extraction) is not str
            or not 1 <= len(extraction) <= 71
            or type(block_id) is not str
            or not 1 <= len(block_id) <= _MAX_ID_LENGTH
            or any(category(char) in ("Cc", "Cs") for char in block_id)
            or type(order) is not int
            or not 0 <= order <= _MAX_ORDER
            or block_id in labels
            or order in orders
        ):
            raise ValueError(_ERROR)
        if parent is None:
            parent = (revision, extraction)
        elif parent != (revision, extraction):
            raise ValueError(_ERROR)
        labels[block_id] = f"B{order}"
        orders.add(order)
    return labels


def _translate(values: tuple[str, ...], mapping: dict[str, str]) -> tuple[str, ...]:
    if type(values) is not tuple or not 1 <= len(values) <= _MAX_SUPPORTS:
        raise ValueError(_ERROR)
    seen = set()
    supports = []
    for value in values:
        if (
            type(value) is not str
            or not 1 <= len(value) <= _MAX_ID_LENGTH
            or value in seen
            or value not in mapping
        ):
            raise ValueError(_ERROR)
        seen.add(value)
        supports.append(mapping[value])
    return tuple(supports)


def resolve_support_labels(blocks: tuple[Block, ...], labels: tuple[str, ...]) -> tuple[str, ...]:
    """Resolve canonical labels within the supplied view in support order."""
    ids_by_label = {label: block_id for block_id, label in _labels_by_id(blocks).items()}
    return _translate(labels, ids_by_label)


def encode_support_labels(blocks: tuple[Block, ...], ids: tuple[str, ...]) -> tuple[str, ...]:
    """Encode original IDs from the same view in support order."""
    return _translate(ids, _labels_by_id(blocks))
