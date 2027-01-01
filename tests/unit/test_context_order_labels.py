"""Synthetic cases for the whole-parent annotation label definitions."""

import hashlib

import pytest

from slaif_raggedized_helper.context_order_labels import (
    ANNOTATION_INSTRUCTION_V2,
    ANNOTATION_TEMPLATE_ID_V2,
    encode_support_labels,
    resolve_support_labels,
)
from slaif_raggedized_helper.provenance_records import Block


class TupleSubclass(tuple):
    pass


class StringSubclass(str):
    pass


class BlockSubclass(Block):
    pass


def _block(order, block_id):
    text = "B0 B7 B89 B1000000 are literal source text in every block."
    return Block(
        schema_version=1,
        block_id=block_id,
        revision_id="synthetic-revision",
        extraction_id="synthetic-extraction",
        order=order,
        kind="text",
        anchor="synthetic-anchor",
        text=text,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        origin="native",
    )


def _assert_refused(convert, blocks, values):
    with pytest.raises(ValueError) as error:
        convert(blocks, values)
    assert type(error.value) is ValueError
    assert error.value.args == ("invalid annotation support labels",)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None


def test_v2_instruction_matches_the_ordered_diagnostic():
    assert ANNOTATION_TEMPLATE_ID_V2 == "context-annotation-template-v2"
    # SHA-256 of the UTF-8 instruction from order-annotation-proof.json.
    assert hashlib.sha256(ANNOTATION_INSTRUCTION_V2.encode("utf-8")).hexdigest() == (
        "a49dbe69bc7f55ae1c1c0c81194b53c7778711cf7f7c6f2ea272b316869cdbfb"
    )


def test_order_labels_round_trip_uses_block_metadata_in_support_order():
    blocks = (
        _block(89, "original-89"),
        _block(1_000_000, "original-end"),
        _block(7, "B89"),
        _block(0, "izvirnik-č"),
    )
    labels = ("B0", "B89", "B1000000", "B7")
    ids = ("izvirnik-č", "original-89", "original-end", "B89")
    assert resolve_support_labels(blocks, labels) == ids
    assert encode_support_labels(blocks, ids) == labels
    assert resolve_support_labels(blocks[::-1], ("B89", "B0")) == ("original-89", "izvirnik-č")


def test_exact_parent_support_and_id_bounds_round_trip():
    blocks = tuple(_block(order, f"id-{order}") for order in range(4095))
    longest_id = "ž" * 256
    blocks += (_block(1_000_000, longest_id),)
    labels = ("B1000000",) + tuple(f"B{order}" for order in range(254, -1, -1))
    ids = (longest_id,) + tuple(f"id-{order}" for order in range(254, -1, -1))
    assert resolve_support_labels(blocks, labels) == ids
    assert encode_support_labels(blocks, ids) == labels

    _assert_refused(resolve_support_labels, blocks + (_block(4096, "extra"),), ("B0",))
    _assert_refused(encode_support_labels, blocks + (_block(4096, "extra"),), ("id-0",))
    _assert_refused(resolve_support_labels, blocks, labels + ("B255",))
    _assert_refused(encode_support_labels, blocks, ids + ("id-255",))


@pytest.mark.parametrize(
    "label",
    (
        "", "B1", "B89", "B000", "B07", "B+7", "B-0", "B7.0", "B7e0", "B 7", "b7",
        "7", "Ｂ7", "B７", "B٧", "B7\n", "B7\x00", "B7\x85", "B\u200b7", "B\ud800",
        "B1000001", pytest.param("B" + "9" * 4096, id="oversized"),
        7, True, b"B7", StringSubclass("B7"), ["B7"],
    ),
)
def test_resolve_refuses_invalid_or_unexposed_labels(label):
    _assert_refused(resolve_support_labels, (_block(0, "zero"), _block(7, "seven")), (label,))


@pytest.mark.parametrize(
    "block_id",
    (
        "", "outside-id", "B0", "present\n", "present\x00", "present\x85", "present\ud800",
        pytest.param("x" * 257, id="oversized"),
        0, False, b"present", StringSubclass("present"), ["present"],
    ),
)
def test_encode_refuses_invalid_or_unexposed_ids(block_id):
    _assert_refused(encode_support_labels, (_block(0, "present"),), (block_id,))


def test_mixed_ambiguous_and_invalid_parent_views_are_refused_in_both_directions():
    first = _block(0, "present")
    second = _block(7, "second")
    for blocks in (
        (), [first], True, TupleSubclass((first,)), (first, False), (first, first.model_dump()),
        (first, BlockSubclass(**second.model_dump())), (first, Block.model_construct()),
        (first, first), (first, _block(7, "present")), (first, _block(0, "second")),
        (first, second.model_copy(update={"revision_id": "other-revision"})),
        (first, second.model_copy(update={"extraction_id": "other-extraction"})),
        (first, second.model_copy(update={"revision_id": 1})),
        (first, second.model_copy(update={"extraction_id": ""})),
        (first, second.model_copy(update={"order": True})),
        (first, second.model_copy(update={"order": -1})),
        (first, second.model_copy(update={"order": 1_000_001})),
        (first, second.model_copy(update={"block_id": "control\x1f"})),
        (first, second.model_copy(update={"block_id": "x" * 257})),
    ):
        _assert_refused(resolve_support_labels, blocks, ("B0",))
        _assert_refused(encode_support_labels, blocks, ("present",))


@pytest.mark.parametrize(
    ("convert", "value"), ((resolve_support_labels, "B0"), (encode_support_labels, "present"))
)
def test_non_tuple_empty_and_duplicate_support_sequences_are_refused(convert, value):
    blocks = (_block(0, "present"),)
    for values in ((), [value], value, True, TupleSubclass((value,)), (value, value)):
        _assert_refused(convert, blocks, values)
