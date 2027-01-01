"""Reviewed synthetic page observations retain literal provenance through chunking."""

from contextlib import closing
from hashlib import sha256
from time import monotonic

import pytest

from slaif_raggedized_helper import chunking
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.provenance_records import Block, Dependency, Registry, catalog
from slaif_raggedized_helper.schema import fingerprint
from test_private_page_observation_journey import (
    _BUILD,
    _LINES,
    _RESERVE,
    _exercise,
    _verify_original,
    page,  # noqa: F401 - shared pytest fixture
)
from test_private_page_observation_reuse import _scope_fingerprint
from test_structural_chunking_composition import counters


def test_reviewed_visual_fragments_bind_to_exact_page_lines(page, monkeypatch):  # noqa: F811
    from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks

    revision = page.record.revision
    scope, = catalog((revision,))
    witness = _exercise(page, monkeypatch, case="success")
    observation = witness.run()
    work = PageWork(
        binding=page.record.binding,
        model=witness.model,
        backend_fingerprint=witness.backend,
        projector_fingerprint=observation.projector_fingerprint,
        producer_fingerprint=fingerprint({
            "build": "synthetic-build", "checkpoint": "synthetic-checkpoint",
            "quantization": "synthetic-quantization", "template": _BUILD,
            "preprocessing": "synthetic-png", "output_limit": _RESERVE,
            "decoding": "synthetic-policy",
        }),
        scope_fingerprint=_scope_fingerprint(scope),
    )
    with closing(Store(page.root)) as store:
        manifest = publish_observation(store, work, observation)

    purpose = "offline visual chunk review"
    review = (manifest, page_work_key(work), purpose)
    approved_reviews = {review}
    checks = []

    def authorize(candidate, cutoff):
        assert cutoff == end
        _verify_original(page, cutoff)
        assert candidate == work and candidate.scope_fingerprint == _scope_fingerprint(scope)
        assert scope.processing_approved and scope.redistribution_rights == "allowed"
        allowed = (manifest, page_work_key(candidate), purpose) in approved_reviews
        checks.append(allowed)
        return allowed

    end = monotonic() + 10.0
    dependency, blocks = read_reviewed_page_blocks(
        page.root, manifest, work, revision=revision, authorize=authorize, end=end,
    )
    assert checks and all(checks)
    assert type(dependency) is Dependency and dependency.revision_id == revision.revision_id
    assert type(blocks) is tuple and len(blocks) == len(_LINES)
    assert len({block.block_id for block in blocks}) == len(_LINES)

    page_ref = f"page:{work.binding.page_number}"
    for order, (block, line) in enumerate(zip(blocks, _LINES, strict=True)):
        assert type(block) is Block
        assert block.order == order and block.anchor == f"{page_ref}:line:{order + 1}"
        assert block.page_ref == page_ref and block.geometry is block.crop_ref is None
        assert block.kind == "visual" and block.origin == "visual_transcription"
        assert block.extraction_id == dependency.extraction_id
        assert block.uncertainty == "reviewed visual transcription with unreadable material"
        assert block.text == line and block.text_sha256 == sha256(line.encode("utf-8")).hexdigest()

    registry = Registry((revision,), (dependency,), blocks)
    result = chunking.build(registry, blocks, counters(), "synthetic page review")
    blocks_by_id = {block.block_id: block for block in blocks}
    copied = []
    for chunk in result.chunks:
        assert registry.bind_chunk(chunk) == scope
        for fragment in chunk.fragments:
            if fragment.kind == "source":
                block = blocks_by_id[fragment.block_id]
                assert fragment.start == 0 and fragment.end == len(block.text)
                assert fragment.copied_text == block.text
                copied.append((block.page_ref, block.anchor, fragment.copied_text))
    assert copied == [
        (page_ref, f"{page_ref}:line:{order}", line)
        for order, line in enumerate(_LINES, start=1)
    ]
    assert copied[1][2] == copied[2][2] and copied[1][1] != copied[2][1]
    assert "[unreadable]" in copied[-1][2]

    registry_init = Registry.__init__

    def withdraw_after_validation(self, *args, **kwargs):
        registry_init(self, *args, **kwargs)
        approved_reviews.remove(review)

    checks.clear()
    end = monotonic() + 10.0
    with monkeypatch.context() as patch:
        patch.setattr(Registry, "__init__", withdraw_after_validation)
        with pytest.raises(ValueError) as caught:
            read_reviewed_page_blocks(
                page.root, manifest, work, revision=revision, authorize=authorize, end=end,
            )
    assert checks[0] is True and checks[-1] is False and review not in approved_reviews
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert len(witness.posts) == len(witness.observations) == 1
