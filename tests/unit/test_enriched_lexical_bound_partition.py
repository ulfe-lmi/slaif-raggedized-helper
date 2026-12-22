"""Pure controls for the shared lexical core and the private enriched consumer.

Controlled structural evidence on synthesized owner-supplied declarations,
verified subset bytes and bound rows: no store, no native fixture, no network,
no encoder, no real corpus. The unchanged actual raw composition is verified
by the existing raw lexical and source-rows integration tests.
"""
import hashlib
import json
from dataclasses import asdict, replace

import pytest

from slaif_raggedized_helper import raw_snapshot_lexical as lex
from slaif_raggedized_helper import raw_snapshot_rows
from slaif_raggedized_helper import raw_snapshot_source_rows as sr
from slaif_raggedized_helper import technical_analyzer as ta
from slaif_raggedized_helper.embedding_vectors import POLICY_ID


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()


def synthetic_payload(kind):
    return dict(schema=1, kind=kind, partition_id='sha256:' + '1' * 64,
                row_map_sha256='2' * 64, space_id='3' * 64,
                definition_fingerprint='sha256:' + '4' * 64,
                representation_policy_fingerprint='5' * 64,
                chunk_policy_fingerprint='6' * 64,
                normalization_policy_id=POLICY_ID, analyzer_fingerprint='7' * 64,
                rows=[dict(ordinal=2, partition_row=0, chunk_id='sha256:' + '8' * 64,
                           representation_id='9' * 64, rendered_sha256='a' * 64,
                           terms=[dict(text='alpha', start=0, end=5,
                                       derivation='literal')])])


PARTITION = 'sha256:' + '1' * 64
HEADER = dict(space_id='3' * 64, definition_fingerprint='sha256:' + '4' * 64,
              representation_policy_fingerprint='5' * 64,
              chunk_policy_fingerprint='6' * 64, normalization_policy_id=POLICY_ID)
SUBSET = b'owner-verified-subset-bytes'
SUBSET_SHA256 = hashlib.sha256(SUBSET).hexdigest()
TEXTS = ('alpha beta gamma', 'delta epsilon zeta')


def declaration(ordinal, text):
    return raw_snapshot_rows.Row(
        ordinal=ordinal, partition_id=PARTITION, partition_row=ordinal,
        chunk_id='sha256:' + '8' * 63 + format(8 + ordinal, 'x'),
        revision_id='b' * 64, extraction_id='c' * 64,
        representation_id='9' * 63 + format(9 + ordinal, 'x'),
        rendered_sha256=hashlib.sha256(text.encode('utf-8', 'strict')).hexdigest(),
        source_scope_sha256='d' * 64, input_sha256='e' * 64, token_count=10,
        bundle_container_id='f' * 64, bundle_metadata_sha256='0' * 64,
        batch_container_id='1' * 64, batch_metadata_sha256='2' * 64, batch_row=0,
        execution_fingerprint='3' * 64)


def bound_row(decl, text):
    return sr.BoundRow(decl, b'chunk', b'source', b'scope', text)


def test_variant_versioned_private_boundary():
    """The public raw parser admits only the raw kind; the shared record admits both."""
    raw = wire(synthetic_payload(lex._RAW_KIND))
    assert lex.parse(raw).record_bytes == raw
    enriched = wire(synthetic_payload(lex._ENRICHED_KIND))
    with pytest.raises(lex.LexicalError):
        lex.parse(enriched)
    assert lex._record(enriched, lex._ENRICHED_KIND).record_bytes == enriched


def test_enriched_payload_pure_control():
    """Owner-admitted declarations and verified bound rows yield the enriched payload."""
    declarations = tuple(declaration(i, text) for i, text in enumerate(TEXTS))
    bound_rows = tuple(bound_row(decl, text) for decl, text in zip(declarations, TEXTS))
    data = lex._enriched_payload(dict(HEADER), declarations, SUBSET, SUBSET_SHA256,
                              bound_rows)
    result = lex._record(data, lex._ENRICHED_KIND)
    assert result.record_bytes == data
    assert result.sha256 == hashlib.sha256(data).hexdigest()
    assert result.partition_id == PARTITION
    # The exact owner-supplied subset digest is retained in the payload.
    assert result.row_map_sha256 == hashlib.sha256(SUBSET).hexdigest()
    # The current pinned analyzer fingerprint and exact analyzer input equality.
    assert result.analyzer_fingerprint == ta.analyzer_id(ta.Policy()).removeprefix('sha256:')
    for row, text in zip(result.rows, TEXTS):
        assert row.rendered_sha256 == hashlib.sha256(text.encode('utf-8', 'strict')).hexdigest()
        assert [asdict(term) for term in row.terms] == \
            [asdict(term) for term in ta.analyze(text).terms]
    # Shared encoding: apart from the variant kind the content is a raw-shape payload.
    enriched_obj = json.loads(data)
    assert enriched_obj['kind'] == lex._ENRICHED_KIND
    common = {key: value for key, value in enriched_obj.items() if key != 'kind'}
    raw_shaped = lex._canonical(dict(common, kind=lex._RAW_KIND))
    assert lex.parse(raw_shaped).record_bytes == raw_shaped
    with pytest.raises(lex.LexicalError):
        lex.parse(data)


def test_enriched_payload_fixed_refusals():
    """Detached, changed or mismatched owner supplies are refused without content details."""
    declarations = tuple(declaration(i, text) for i, text in enumerate(TEXTS))
    bound_rows = tuple(bound_row(decl, text) for decl, text in zip(declarations, TEXTS))

    def refuse(header, decls, subset, digest, rows):
        with pytest.raises(lex.LexicalError):
            lex._enriched_payload(header, decls, subset, digest, rows)

    changed = bound_row(declarations[0], 'alpha beta gamma changed')
    refuse(dict(HEADER), declarations, SUBSET, SUBSET_SHA256, (changed, bound_rows[1]))
    # A different nonempty subset is refused against the constant admitted digest.
    refuse(dict(HEADER), declarations, b'other-nonempty-subset', SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER), declarations, SUBSET, 'e' * 64, bound_rows)
    refuse(dict(HEADER), (declarations[1], declarations[0]), SUBSET, SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER), declarations, SUBSET, SUBSET_SHA256, (bound_rows[1], bound_rows[0]))
    refuse(dict(HEADER), declarations, SUBSET, SUBSET_SHA256, (declarations[0], bound_rows[1]))
    refuse(dict(HEADER), declarations, SUBSET, SUBSET_SHA256, bound_rows[:-1])
    refuse(dict(HEADER), declarations, SUBSET, SUBSET_SHA256, bound_rows + (bound_rows[-1],))
    refuse(dict(HEADER), (declarations[0],), SUBSET, SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER), list(declarations), SUBSET, SUBSET_SHA256, bound_rows)
    for key in ('space_id', 'definition_fingerprint', 'representation_policy_fingerprint',
                'chunk_policy_fingerprint'):
        bad = dict(HEADER)
        bad[key] = 'A' * 64
        refuse(bad, declarations, SUBSET, SUBSET_SHA256, bound_rows)
    bad = dict(HEADER)
    bad['normalization_policy_id'] = 'other'
    refuse(bad, declarations, SUBSET, SUBSET_SHA256, bound_rows)
    bad = dict(HEADER)
    del bad['space_id']
    refuse(bad, declarations, SUBSET, SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER, extra='f' * 64), declarations, SUBSET, SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER), declarations, b'', SUBSET_SHA256, bound_rows)
    refuse(dict(HEADER), declarations, 'not-bytes', SUBSET_SHA256, bound_rows)
    mixed = (declarations[0], replace(declarations[1], partition_id='sha256:' + 'e' * 64))
    refuse(dict(HEADER), mixed, SUBSET, SUBSET_SHA256, bound_rows)
