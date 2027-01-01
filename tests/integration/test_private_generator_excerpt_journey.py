"""One real, isolated count of grouped excerpts from approved synthetic originals.

The Gateway reference callback observes only its own synthetic input and
does not qualify a deployed tokenizer, template, quota, or route.
"""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_count_reference import (
    CountReferenceOutcome,
    EvidenceCountExample,
    GatewayCountExample,
    verify_count_reference,
)
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.private_online_serving_plan_counts import EvidenceCountRole
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_native_tokenizers import make_native
from test_private_online_serving_plan_counts import _PIN, _inputs, _synthetic_declaration

_EXCERPTS = (("hello café", '世界 "hello"'), ("e\u0301 🙂\r\n",))
_RENDERED = r'''[["hello café","世界 \"hello\""],["é 🙂\r\n"]]'''
# Whitespace splits the literal into 14 tokens: four vocabulary hits
# (hello twice, café, 世界) and ten unknowns (seven punctuation runs and
# the three word forms e with its combining mark, r and n). The single
# sequence template adds one [CLS] and one [SEP], for 16 total.
_EXPECTED = 16
_WIRE = b'{"input":"synthetic gateway fixture"}'
_WIRE_COUNT = 73


@pytest.fixture
def native_excerpts(tmp_path):
    paths, runtime, definition = make_native(tmp_path)
    root = tmp_path / "approved"
    root.mkdir()
    with closing(OriginalStore(tmp_path / "originals")) as originals:
        groups = []
        for i, group in enumerate(_EXCERPTS):
            excerpts = []
            for j, text in enumerate(group):
                name = f"excerpt-{i}-{j}"
                data = text.encode("utf-8")
                (root / name).write_bytes(data)
                revision = originals.admit(root, Source(
                    logical_id=name, relative_path=name, display_uri=f"urn:synthetic:{name}",
                    corpus="manuals", access_labels=("staff",), processing_approved=True,
                    redistribution_rights="allowed", media_type="text/plain",
                    size=len(data), sha256=sha256(data).hexdigest(),
                ))
                excerpts.append(originals.read_original(revision.revision_id).decode("utf-8"))
            groups.append(tuple(excerpts))
    return definition(paths[0]), runtime, tuple(groups)


def test_native_reference_setup(native_excerpts):
    definition, runtime, sequence = native_excerpts
    artifact = json.loads(definition.artifact.read_bytes())
    assert artifact["truncation"]["max_length"] == 5
    assert artifact["padding"]["strategy"] == {"Fixed": 20}
    assert sequence == _EXCERPTS
    assert tuple(tuple(group) for group in json.loads(_RENDERED)) == sequence
    assert native.count(definition, runtime, _RENDERED).count == _EXPECTED
    separate = sum(
        native.count(definition, runtime, rendered).count
        for rendered in (r'["hello café","世界 \"hello\""]', r'["é 🙂\r\n"]')
    )
    assert separate != _EXPECTED
    single = native.count(definition, runtime, "hello café 世界")
    pair = native.count(
        replace(definition, role="reranker_pair"), runtime, "hello café 世界", "hello",
    )
    assert (single.role, single.mode, single.count) == ("bge_body", "single", 5)
    assert (pair.role, pair.mode, pair.count) == ("reranker_pair", "pair", 7)


def test_grouped_original_count_and_reference_agreement(native_excerpts, monkeypatch, capsys):
    from slaif_raggedized_helper.private_generator_evidence import generator_evidence_role

    definition, runtime, sequence = native_excerpts
    generator = replace(definition, role="generator_evidence")
    evidence = generator_evidence_role(generator, runtime)
    assert type(evidence) is EvidenceCountRole
    assert type(evidence.counter) is EvidenceSequenceCounterWithEnd
    assert evidence.tokenizer_artifact_sha256 == definition.sha256
    assert evidence.preprocessing_identity == "identity"
    assert evidence.grouped_excerpt_policy == "json-groups-utf8-special-v1"
    with pytest.raises(ValueError):
        generator_evidence_role(definition, runtime)

    real_run = native._run
    captured = []

    def observe_worker(argv, cap, deadline):
        request_path = Path(argv[argv.index("/request.json") - 1])
        request = json.loads(request_path.read_bytes())
        captured.append((request["text"], request["pair"], deadline))
        return real_run(argv, cap, deadline)

    monkeypatch.setattr(native, "_run", observe_worker)
    end = monotonic() + 4.9
    assert evidence.counter(sequence, end) == _EXPECTED
    (rendered, pair, cutoff), = captured
    assert rendered.encode("utf-8") == _RENDERED.encode("utf-8")
    assert pair is None and cutoff <= end

    wire_calls = []

    def observed_wire(payload, cutoff):
        wire_calls.append((payload, cutoff))
        return _WIRE_COUNT

    declaration = replace(_synthetic_declaration(), count_bytes=GatewayTextCounterWithEnd(
        observed_wire,
    ))
    inputs = _inputs(_PIN, declaration)
    approval = replace(
        inputs["approval"], tokenizer_artifact_sha256=definition.sha256,
        grouped_excerpt_policy=evidence.grouped_excerpt_policy, preprocessing_identity="identity",
    )
    gateway = replace(
        inputs["gateway"], tokenizer_artifact_sha256=definition.sha256,
        preprocessing_identity="identity",
    )
    options = dict(
        approval=approval, evidence=evidence, gateway=gateway,
        gateway_examples=(GatewayCountExample(payload=_WIRE, expected_count=_WIRE_COUNT),),
    )
    end = monotonic() + 15.0
    assert verify_count_reference(
        **options, end=end,
        evidence_examples=(EvidenceCountExample(sequence=sequence, expected_count=_EXPECTED),),
    ) is CountReferenceOutcome.AGREEMENT
    assert wire_calls == [(_WIRE, end)]
    assert [entry[:2] for entry in captured] == [(_RENDERED, None), (_RENDERED, None)]

    wire_calls.clear()
    assert verify_count_reference(
        **options, end=monotonic() + 15.0,
        evidence_examples=(EvidenceCountExample(sequence=sequence, expected_count=_EXPECTED + 1),),
    ) is CountReferenceOutcome.REFUSED
    assert wire_calls == []
    assert [entry[:2] for entry in captured] == [(_RENDERED, None)] * 3

    definition.artifact.write_bytes(definition.artifact.read_bytes() + b"\n")
    with pytest.raises(ValueError) as caught:
        evidence.counter(sequence, monotonic() + 15.0)
    assert str(definition.artifact) not in str(caught.value)
    assert _RENDERED not in str(caught.value)
    assert len(captured) == 3 and capsys.readouterr() == ("", "")
