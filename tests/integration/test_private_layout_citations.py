"""Checked layout citations from synthetic retained page observations."""

from contextlib import closing
from dataclasses import replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_layout_choices import layout_choices
from slaif_raggedized_helper.private_page_layout import LAYOUT_PROMPT, parse_page_layout
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import (
    PageChoice, PageObservation, PageQuote,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_projection
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer
from slaif_raggedized_helper.private_scan_citation import (
    ScanLayoutAnswer,
    stage_layout_citations,
    stage_scan_citation,
)
from slaif_raggedized_helper.private_visual_lookup import VisualHit
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import UsageMetrics, fingerprint
import test_private_scan_answer_journey as journey

scan = journey.scan
_REQUEST = "synthetic-layout-citation"
_REFUSAL = "^private scan citation refused$"


@pytest.fixture
def prepare_layout(scan):  # noqa: F811
    original = scan.pages[0]
    work = replace(original.work, observation_format="layout-v1")
    binding = work.binding

    def prepare(**changes):
        wire = {
            "lines": [
                "Pretok (L/min)", "Postaja", "Cilj", "ORION", "42", "NIX", "42",
                "PUMP", "RAVEN", "LARCH", 'Omejitev "Ž": 53 L/min',
            ],
            "tables": [{"title": 1, "headers": [2, 3], "rows": [[4, 5], [6, 7]]}],
            "arrows": [[8, 9], [8, 10]],
            "unreadable": False,
        }
        layout = parse_page_layout(json.dumps(wire | changes))
        observation = PageObservation(
            binding, "synthetic-layout-observation", layout, work.backend_fingerprint,
            work.model, work.projector_fingerprint, fingerprint(LAYOUT_PROMPT), None,
        )
        with closing(Store(scan.root)) as store:
            manifest = publish_observation(store, work, observation)
        page = replace(original, manifest_id=manifest, work=work)
        end = monotonic() + 10.0
        dependency, blocks, reread = read_reviewed_page_projection(
            scan.root, manifest, work, revision=page.revision,
            authorize=lambda candidate, cutoff: candidate is work and cutoff == end, end=end,
        )
        assert reread == layout
        scope, = catalog((page.revision,))
        hit = VisualHit(
            page.revision.revision_id, binding.page_number, binding.image_ref.image_id,
            manifest, page_work_key(work), dependency.extraction_id, scope, blocks, 1.0,
        )
        observation = PageChoice(
            binding, _REQUEST, 1, work.backend_fingerprint, work.model,
            work.projector_fingerprint, fingerprint("synthetic-selection-prompt"),
            UsageMetrics(input_tokens=31, output_tokens=2),
        )
        return dict(page=page, request_id=_REQUEST, blocks=blocks, layout=reread,
                    byte_ceiling=65536), hit, observation

    return prepare


@pytest.fixture
def prepared(prepare_layout):
    options, hit, observation = prepare_layout()
    choice = layout_choices(options["layout"])[0]
    return dict(options, answer=ScanLayoutAnswer(hit, choice, observation))


def _refused(options, **changes):
    with pytest.raises(ValueError, match=_REFUSAL) as caught:
        stage_layout_citations(**(options | changes))
    assert type(caught.value) is ValueError
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize(("selected", "positions"), [
    (1, (1, 2, 4, 3, 5)),
    (2, (1, 2, 6, 3, 7)),
    (3, (8, 9, 10)),
    (4, (11,)),
])
def test_citations_keep_exact_order_and_literal_spans(prepared, selected, positions):
    answer = prepared["answer"]
    choice = layout_choices(prepared["layout"])[selected - 1]
    observation = replace(answer.observation, choice=selected)
    answer = replace(answer, choice=choice, observation=observation)
    options = prepared | {"answer": answer}
    records = stage_layout_citations(**options)
    assert type(records) is tuple and len(records) == len(positions)
    for position, raw in zip(positions, records, strict=True):
        block = prepared["blocks"][position - 1]
        assert type(raw) is bytes
        record = json.loads(raw)
        assert record["excerpt"] == block.text
        assert record["origin"] == "visual_transcription"
        assert record["source_span"] == {
            "block_id": block.block_id, "start": 0, "end": len(block.text),
            "anchor": f"page:1:line:{position}",
        }
        observation = answer.observation
        quote = PageQuote(
            observation.binding, _REQUEST, block.text, observation.backend_fingerprint,
            observation.model, observation.projector_fingerprint,
            observation.prompt_fingerprint, observation.usage,
        )
        legacy = ScanLineAnswer(answer.hit, block, quote)
        kwargs = dict(request_id=_REQUEST, blocks=prepared["blocks"], byte_ceiling=8192)
        if position in (5, 7):
            assert record["excerpt"] == "42"
            with pytest.raises(ValueError, match=_REFUSAL):
                stage_scan_citation(legacy, prepared["page"], **kwargs)
        else:
            assert raw == stage_scan_citation(legacy, prepared["page"], **kwargs)

    size = sum(map(len, records))
    assert records == stage_layout_citations(**(options | {"byte_ceiling": size}))
    _refused(options, byte_ceiling=size - 1)


def test_repeated_values_at_distinct_positions_keep_distinct_spans(prepared):
    first = stage_layout_citations(**prepared)[-1]
    answer = prepared["answer"]
    second = stage_layout_citations(**(prepared | {
        "answer": replace(answer, choice=layout_choices(prepared["layout"])[1],
                          observation=replace(answer.observation, choice=2)),
    }))[-1]
    left, right = json.loads(first), json.loads(second)
    assert left["excerpt"] == right["excerpt"] == "42"
    assert left["source_span"]["block_id"] != right["source_span"]["block_id"]
    assert [r["source_span"]["anchor"] for r in (left, right)] == ["page:1:line:5", "page:1:line:7"]


def test_changed_structure_or_literals_refuse(prepared, prepare_layout):
    layout = prepared["layout"]
    table, = layout.tables
    answer = prepared["answer"]
    _refused(prepared, layout=replace(layout, tables=(replace(table, title=11),)))
    _refused(prepared, layout=replace(layout, tables=(replace(table, rows=table.rows[::-1]),)))
    outgoing = replace(answer, choice=layout_choices(layout)[2],
                       observation=replace(answer.observation, choice=3))
    _refused(prepared, answer=outgoing, layout=replace(layout, arrows=((9, 8), (9, 10))))
    _refused(prepared, layout=replace(layout, lines=("Changed title", *layout.lines[1:])))
    unreadable, hit, observation = prepare_layout(unreadable=True)
    _refused(unreadable, answer=replace(answer, hit=hit, observation=observation))
    _refused(prepared, layout=replace(layout, unreadable=True))


@pytest.mark.parametrize(("field", "value"), [
    ("choice", None), ("choice", True), ("choice", 0), ("choice", 5), ("choice", 1.0),
    ("request_id", "another-synthetic-request"), ("backend_fingerprint", ""),
    ("projector_fingerprint", "synthetic-projector"), ("prompt_fingerprint", []),
    ("model", {}), ("usage", {"input_tokens": 1}),
    ("usage", UsageMetrics.model_construct(input_tokens=True, output_tokens=2)),
])
def test_malformed_observation_refuses(prepared, field, value):
    answer = prepared["answer"]
    _refused(prepared, answer=replace(answer, observation=replace(
        answer.observation, **{field: value},
    )))


def test_crossed_identity_and_malformed_projection_refuse(prepared, scan):  # noqa: F811
    answer = prepared["answer"]
    layout, blocks = prepared["layout"], prepared["blocks"]
    _refused(prepared, page=scan.pages[0])
    _refused(prepared, answer=replace(answer, hit=replace(answer.hit, manifest_id="0" * 64)))
    _refused(prepared, answer=replace(answer, hit=replace(answer.hit, extraction_id="bogus")))
    _refused(prepared, answer=replace(answer, observation=replace(
        answer.observation, binding=scan.pages[1].work.binding,
    )))
    _refused(prepared, answer=replace(answer, choice=replace(
        answer.choice, positions=(True, *answer.choice.positions[1:]),
    )))
    _refused(prepared, layout=replace(layout, arrows=((True, 9),)))
    _refused(prepared, blocks=blocks[::-1])
    unknown = blocks[0].model_copy(update={"uncertainty": "unknown"})
    _refused(prepared, blocks=(unknown, *blocks[1:]))
    _refused(prepared, byte_ceiling=True)
