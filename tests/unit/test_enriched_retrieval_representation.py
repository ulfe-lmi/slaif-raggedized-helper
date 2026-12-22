import dataclasses
import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from test_native_tokenizers import make_native

from slaif_raggedized_helper import provenance_records, source_admission
from slaif_raggedized_helper import retrieval_representation as rr


def controlled_definition():
    return rr.native_tokenizers.Definition(Path('/unused'), 'a' * 64, '0.21.4',
                                           'bge_representation', 'revision', 'raw')


def controlled_runtime():
    return rr.native_tokenizers.Runtime(Path('/unused'), Path('/unused'))


def make_source(title='Titre'):
    return source_admission.Source(logical_id='a', relative_path='a',
                                   display_uri='urn:owned', corpus='one',
                                   access_labels=(), processing_approved=True,
                                   redistribution_rights='allowed',
                                   media_type='text/markdown', size=1,
                                   sha256='0' * 64, title=title)


def make_scope(revision_id='revision'):
    return provenance_records.Scope(schema_version=1, document_id='a',
                                    revision_id=revision_id, corpus='one',
                                    version=None, labels=('private',),
                                    processing_approved=True,
                                    redistribution_rights='allowed')


def make_components(**changes):
    base = dict(revision_id='revision', extraction_id='extraction', chunk_id='chunk',
                title='Titre', heading_path=('# Head\n',),
                description='context description', chunk_text='hello',
                source=make_source(), scope=make_scope(),
                annotation_digest='b' * 64)
    base.update(changes)
    return rr.EnrichedComponents(**base)


def install_fake_session(monkeypatch, definition, count_value=3):
    closed = []
    class FakeSession:
        def __init__(self, *args): pass
        def __enter__(self): return self
        def __exit__(self, *args): closed.append(True)
        def count(self, role, text):
            digest = hashlib.sha256(json.dumps([text, None], ensure_ascii=True,
                                    separators=(',', ':')).encode()).hexdigest()
            return rr.native_tokenizers.Count(count_value, definition.sha256,
                                              definition.backend_version, role,
                                              definition.model_revision,
                                              definition.preprocessing, digest, 'single')
    monkeypatch.setattr(rr, 'Session', FakeSession)
    return closed


def expected_identity(value, policy):
    identity = dict(revision_id='revision', extraction_id='extraction', chunk_id='chunk',
                    source=make_source().model_dump(mode='json'),
                    scope=make_scope().model_dump(mode='json'),
                    variant='enriched', provenance=rr.ENRICHMENT_PROVENANCE,
                    annotation_digest='b' * 64,
                    policy=asdict(policy), rendered_sha256=value.rendered_sha256)
    return hashlib.sha256(json.dumps(identity, sort_keys=True, ensure_ascii=True,
                                     separators=(',', ':')).encode()).hexdigest()


def test_rendering_order_receipt_parity(monkeypatch):
    definition = controlled_definition()
    install_fake_session(monkeypatch, definition)
    components = make_components(title='Titre Ž', heading_path=('# Head\n',),
                                 description='café context', chunk_text='hello 世界 😀')
    value = rr._build_enriched(components, definition, controlled_runtime())
    expected = 'Titre Ž\n\n# Head\n\n\ncafé context\n\nhello 世界 😀'
    assert value.text == expected
    assert value.rendered_sha256 == hashlib.sha256(expected.encode()).hexdigest()
    assert value.count.input_sha256 == hashlib.sha256(
        json.dumps([expected, None], ensure_ascii=True, separators=(',', ':')).encode()
    ).hexdigest()
    assert value.representation_id == expected_identity(value, rr.EnrichedPolicy())
    assert value.variant == 'enriched'
    assert value.provenance == rr.ENRICHMENT_PROVENANCE
    assert value.annotation_digest == 'b' * 64
    assert value.revision_id == 'revision' and value.extraction_id == 'extraction'
    assert value.chunk_id == 'chunk'
    assert value.scope is components.scope and value.source is components.source
    assert value.policy == rr.EnrichedPolicy()
    assert isinstance(value, rr.EnrichedRepresentation)
    again = rr._build_enriched(components, definition, controlled_runtime())
    assert again == value


def test_annotation_digest_binding(monkeypatch):
    """Two accepted annotations with identical rendered text and scope are
    distinguished by the exact accepted-member digest."""
    definition = controlled_definition()
    install_fake_session(monkeypatch, definition)
    base = make_components(annotation_digest='b' * 64)
    first = rr._build_enriched(base, definition, controlled_runtime())
    assert first.annotation_digest == 'b' * 64
    second = rr._build_enriched(replace(base, annotation_digest='d' * 64), definition,
                               controlled_runtime())
    assert second.text == first.text
    assert second.rendered_sha256 == first.rendered_sha256
    assert second.source is base.source
    assert second.scope is base.scope
    assert second.annotation_digest == 'd' * 64
    assert second.representation_id != first.representation_id


def test_distinctive_identity_binding(monkeypatch):
    definition = controlled_definition()
    install_fake_session(monkeypatch, definition)
    base = make_components(title=None, heading_path=(), description='same description',
                           chunk_text='same text')
    reference = rr._build_enriched(base, definition, controlled_runtime())
    assert reference.text == 'same description\n\nsame text'
    other_scope = provenance_records.Scope(schema_version=1, document_id='b',
                                           revision_id='revision', corpus='one',
                                           version=None, labels=('other',),
                                           processing_approved=True,
                                           redistribution_rights='allowed')
    other_source = make_source(title='other')
    candidates = (
        replace(base, scope=other_scope),
        replace(base, revision_id='other-revision', scope=make_scope('other-revision')),
        replace(base, extraction_id='other-extraction'),
        replace(base, chunk_id='other-chunk'),
        replace(base, description='other description'),
        replace(base, chunk_text='other text'),
        replace(base, source=other_source),
        replace(base, annotation_digest='c' * 64),
    )
    for candidate in candidates:
        changed = rr._build_enriched(candidate, definition, controlled_runtime())
        assert changed.representation_id != reference.representation_id
    install_fake_session(monkeypatch, definition, count_value=1)
    lowered = rr._build_enriched(base, definition, controlled_runtime(),
                                rr.EnrichedPolicy(max_tokens=1))
    assert lowered.representation_id != reference.representation_id
    raw_identity = dict(revision_id='revision', extraction_id='extraction',
                        chunk_id='chunk', source={'title': 'Titre'},
                        scope={'labels': ['private']}, variant='raw',
                        policy=asdict(rr.Policy()),
                        rendered_sha256=reference.rendered_sha256)
    raw_id = hashlib.sha256(json.dumps(raw_identity, sort_keys=True, ensure_ascii=True,
                                       separators=(',', ':')).encode()).hexdigest()
    assert raw_id != reference.representation_id


def test_raw_build_identity_unchanged(monkeypatch):
    from types import SimpleNamespace as NS
    definition = controlled_definition()
    runtime = controlled_runtime()
    chunk = NS(chunk_id='chunk', heading_path=('# Head\n',), text='hello',
               extraction_id='extraction', revision_id='revision')
    source = make_source()
    scope = make_scope()
    validated = NS(chunks=(chunk,), revision=NS(source=source, revision_id='revision'),
                   scope=scope)
    monkeypatch.setattr(rr.ingestion_bundle, 'validate', lambda *args: validated)
    install_fake_session(monkeypatch, definition)
    value = rr.build(None, b'', (), 'chunk', definition, runtime)
    expected = 'Titre\n\n# Head\n\n\nhello'
    assert value.text == expected
    assert value.rendered_sha256 == hashlib.sha256(expected.encode()).hexdigest()
    identity = dict(revision_id='revision', extraction_id='extraction', chunk_id='chunk',
                    source=source.model_dump(mode='json'),
                    scope=scope.model_dump(mode='json'), variant='raw',
                    policy=asdict(rr.Policy()), rendered_sha256=value.rendered_sha256)
    assert value.representation_id == hashlib.sha256(
        json.dumps(identity, sort_keys=True, ensure_ascii=True,
                  separators=(',', ':')).encode()).hexdigest()
    assert not hasattr(value, 'provenance')
    assert not hasattr(value, 'annotation_digest')


@pytest.mark.parametrize('policy', [
    rr.EnrichedPolicy(max_codepoints=100000.0), rr.EnrichedPolicy(max_request_bytes=200000.0),
    rr.EnrichedPolicy(max_codepoints=True), rr.EnrichedPolicy(max_request_bytes=True),
    rr.EnrichedPolicy(max_tokens=True), rr.EnrichedPolicy(max_tokens=1.0),
    rr.EnrichedPolicy(max_tokens=0), rr.EnrichedPolicy(max_tokens=1025),
    rr.EnrichedPolicy(version='raw-v1'), rr.EnrichedPolicy(version='other'),
    rr.EnrichedPolicy(separator='secret'), rr.EnrichedPolicy(max_codepoints=99999),
    rr.EnrichedPolicy(max_request_bytes=199999),
])
def test_invalid_policy_refuses_before_worker(monkeypatch, policy):
    definition = controlled_definition()
    reached = []
    def forbidden(*args):
        reached.append(True)
        raise AssertionError('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(), definition, controlled_runtime(), policy)
    assert not reached


@pytest.mark.parametrize('changes', [
    dict(role='bge_body'), dict(backend_version='other'), dict(sha256='x' * 64),
    dict(sha256=None), dict(model_revision=''), dict(model_revision='x' * 257),
    dict(preprocessing=''),
])
def test_invalid_definition_refuses_before_worker(monkeypatch, changes):
    definition = replace(controlled_definition(), **changes)
    reached = []
    def forbidden(*args):
        reached.append(True)
        raise AssertionError('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(), definition, controlled_runtime())
    assert not reached


@pytest.mark.parametrize('bad_runtime', [None, object(), 'python3.14'])
def test_invalid_runtime_refuses_before_worker(monkeypatch, bad_runtime):
    definition = controlled_definition()
    reached = []
    def forbidden(*args):
        reached.append(True)
        raise AssertionError('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(), definition, bad_runtime)
    assert not reached


@pytest.mark.parametrize('changes', [
    dict(description=''), dict(description=None), dict(description=3.5),
    dict(chunk_text=''), dict(chunk_text=None),
    dict(title=42), dict(heading_path=('# a\n', 7)), dict(heading_path=['# a\n']),
    dict(heading_path=tuple(f'#{i} heading\n' for i in range(65))),
    dict(revision_id=''), dict(revision_id='x' * 72),
    dict(extraction_id=''), dict(extraction_id='x' * 72),
    dict(chunk_id=''), dict(chunk_id='x' * 72),
    dict(description='   '),
    dict(source='not-a-source'), dict(scope='not-a-scope'),
    dict(scope=make_scope('other')),
    dict(annotation_digest='x' * 64), dict(annotation_digest=''),
    dict(annotation_digest='b' * 63), dict(annotation_digest='B' * 64),
])
def test_invalid_components_refuse_before_worker(monkeypatch, changes):
    definition = controlled_definition()
    reached = []
    def forbidden(*args):
        reached.append(True)
        raise AssertionError('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(**changes), definition, controlled_runtime())
    assert not reached


def test_components_type_refuses_before_worker(monkeypatch):
    definition = controlled_definition()
    reached = []
    def forbidden(*args):
        reached.append(True)
        raise AssertionError('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(None, definition, controlled_runtime())
    assert not reached


def test_early_size_bounds_refuse_before_worker_or_hash(monkeypatch):
    definition = controlled_definition()
    def forbidden(*args, **kwargs):
        reached.append(True)
        raise AssertionError('expensive operation reached')
    reached = []
    monkeypatch.setattr(rr, 'Session', forbidden)
    monkeypatch.setattr(rr.hashlib, 'sha256', forbidden)
    # Canonical escaped wire overflow: 20000 emoji escape past the exact cap.
    # The canonical escaped byte math is preflight, so only worker and hash
    # are proven not reached.
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(title=None, heading_path=(), description='c',
                                          chunk_text='😀' * 20000),
                          definition, controlled_runtime())
    assert not reached
    # Character overflow: one code point past the exact bound; the escaped
    # byte computation must not run either.
    monkeypatch.setattr(rr.json, 'dumps', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(title=None, heading_path=(), description='c',
                                          chunk_text='x' * 100001),
                          definition, controlled_runtime())
    assert not reached


def escaped_len(text):
    return len(json.dumps({'text': text, 'pair': None, 'nonce': '0' * 32,
                           'role': 'bge_representation', 'artifact': 0},
                          ensure_ascii=True, separators=(',', ':')).encode()) + 1


def test_exact_caps_admitted_and_one_over_refused(monkeypatch):
    definition = controlled_definition()
    prefix = 'c' + '\n\n'  # description + separator, exactly escaped
    target = 200000 - escaped_len(prefix)
    extra = next(a for a in range(12) if (target - a) % 12 == 0 and (target - a) // 12 > 0)
    emoji = (target - extra) // 12
    body = '😀' * emoji + 'x' * extra  # 12e + a == exact escaped byte cap
    assert escaped_len(prefix + body) == 200000
    assert escaped_len(prefix + body + 'x') == 200001
    install_fake_session(monkeypatch, definition)
    # Exact canonical escaped byte cap: admitted with a controlled receipt.
    value = rr._build_enriched(make_components(title=None, heading_path=(), description='c',
                                              chunk_text=body),
                              definition, controlled_runtime())
    assert value.text == prefix + body
    # One escaped byte over: refused without opening a worker.
    def forbidden(*args):
        pytest.fail('worker reached')
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(title=None, heading_path=(), description='c',
                                          chunk_text=body + 'x'),
                          definition, controlled_runtime())
    # Exact character cap: admitted; one code point over: refused.
    install_fake_session(monkeypatch, definition)
    char_exact = make_components(title=None, heading_path=(), description='c',
                                 chunk_text='x' * 99997)
    assert rr._build_enriched(char_exact, definition, controlled_runtime()).text
    monkeypatch.setattr(rr, 'Session', forbidden)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(title=None, heading_path=(), description='c',
                                          chunk_text='x' * 99998),
                          definition, controlled_runtime())


def test_overflow_refusal_preserves_inputs(monkeypatch):
    definition = controlled_definition()
    install_fake_session(monkeypatch, definition)
    components = make_components(title=None, heading_path=(), description='c',
                                 chunk_text='x' * 100001)
    snapshot = (components.revision_id, components.extraction_id, components.chunk_id,
                components.title, components.heading_path, components.description,
                components.chunk_text)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(components, definition, controlled_runtime())
    assert (components.revision_id, components.extraction_id, components.chunk_id,
            components.title, components.heading_path, components.description,
            components.chunk_text) == snapshot
    with pytest.raises(dataclasses.FrozenInstanceError):
        components.chunk_text = 'x'


def test_forged_receipts_and_close(monkeypatch):
    definition = controlled_definition()
    expected = 'Titre\n\n# Head\n\n\ncontext description\n\nhello'
    digest = hashlib.sha256(json.dumps([expected, None], ensure_ascii=True,
                                      separators=(',', ':')).encode()).hexdigest()
    count = rr.native_tokenizers.Count(3, definition.sha256, '0.21.4',
                                       'bge_representation', 'revision', 'raw', digest,
                                       'single')
    cases = [dict(input_sha256='0' * 64), dict(role='bge_body'),
             dict(artifact_sha256='0' * 64), dict(backend_version='bad'),
             dict(model_revision='bad'), dict(preprocessing='bad'), dict(mode='pair'),
             dict(serialization='bad'), dict(count=True), dict(count=1.5), dict(count=-1),
             dict(count=200_001)]
    closed = []
    class FakeSession:
        def __init__(self, *args): pass
        def __enter__(self): return self
        def __exit__(self, exc_type, exc, tb): closed.append(exc_type)
        def count(self, *args): return current[0]
    monkeypatch.setattr(rr, 'Session', FakeSession)
    args = (make_components(), definition, controlled_runtime())
    current = [count]
    positive = rr._build_enriched(*args)
    assert isinstance(positive, rr.EnrichedRepresentation)
    assert positive.rendered_sha256 == hashlib.sha256(expected.encode()).hexdigest()
    assert positive.count == count
    assert closed == [None]
    for change in cases:
        current = [replace(count, **change)]
        with pytest.raises(
                rr.RepresentationError,
                match='^enriched representation refused$') as caught:
            rr._build_enriched(*args)
        # Ordinary content-free refusal: never the typed overflow refusal.
        assert type(caught.value) is rr.RepresentationError
    assert len(closed) == 1 + len(cases)
    assert all(t is ValueError for t in closed[1:])
    # A fully verified receipt above the declared bounded token policy
    # is the private typed token-budget refusal, classified below the
    # Session validation try/except: only the valid count with the
    # completed close reaches it.
    current = [replace(count, count=1025)]
    with pytest.raises(
            rr._EnrichedTokenOverflowError,
            match='^enriched representation refused$') as caught:
        rr._build_enriched(*args)
    assert isinstance(caught.value, rr.RepresentationError)
    # The successful close recorded no active typed exception.
    assert closed[-1] is None
    evidence = caught.value.evidence
    assert (evidence.count, evidence.limit) == (1025, 1024)
    assert (evidence.revision_id, evidence.extraction_id,
            evidence.chunk_id) == ('revision', 'extraction', 'chunk')
    assert evidence.annotation_digest == 'b' * 64
    assert evidence.rendered_sha256 == hashlib.sha256(expected.encode()).hexdigest()
    assert evidence.input_sha256 == digest
    assert evidence.representation_id == expected_identity(evidence, rr.EnrichedPolicy())
    assert {f.name for f in dataclasses.fields(evidence)} == {
        'count', 'limit', 'revision_id', 'extraction_id', 'chunk_id',
        'rendered_sha256', 'input_sha256', 'annotation_digest',
        'representation_id'}
    assert len(closed) == 1 + len(cases) + 1
    class FailingSession(FakeSession):
        def count(self, *args): raise ValueError('secret')
    monkeypatch.setattr(rr, 'Session', FailingSession)
    with pytest.raises(
            rr.RepresentationError,
            match='^enriched representation refused$') as caught:
        rr._build_enriched(*args)
    assert type(caught.value) is rr.RepresentationError
    assert closed[-1] is ValueError
    assert len(closed) == 1 + len(cases) + 2
    # A closing failure under a verified over-budget receipt stays the
    # exact ordinary refusal; it cannot masquerade as the typed
    # overflow.
    class ClosingFailureSession(FakeSession):
        def __exit__(self, exc_type, exc, tb): raise ValueError('secret')
    current = [replace(count, count=1025)]
    monkeypatch.setattr(rr, 'Session', ClosingFailureSession)
    with pytest.raises(
            rr.RepresentationError,
            match='^enriched representation refused$') as caught:
        rr._build_enriched(*args)
    assert type(caught.value) is rr.RepresentationError
    assert len(closed) == 1 + len(cases) + 2


def test_token_budget_outcome_boundaries(monkeypatch):
    """Receipt at the exact limit admitted; above it the typed outcome."""
    definition = controlled_definition()
    expected = 'Titre\n\n# Head\n\n\ncontext description\n\nhello'
    digest = hashlib.sha256(json.dumps([expected, None], ensure_ascii=True,
                                      separators=(',', ':')).encode()).hexdigest()
    closed = []
    def make_count(n):
        return rr.native_tokenizers.Count(n, definition.sha256, '0.21.4',
                                          'bge_representation', 'revision', 'raw',
                                          digest, 'single')
    current = [make_count(1024)]
    class FakeSession:
        def __init__(self, *args): pass
        def __enter__(self): return self
        def __exit__(self, exc_type, exc, tb): closed.append(exc_type)
        def count(self, *args): return current[0]
    monkeypatch.setattr(rr, 'Session', FakeSession)
    components = make_components()
    args = (components, definition, controlled_runtime())
    # Exact limit: admitted as the ordinary counted success.
    at_limit = rr._build_enriched(*args)
    assert isinstance(at_limit, rr.EnrichedRepresentation)
    assert at_limit.count.count == 1024
    assert closed == [None]
    # One over: the private typed token-budget refusal with the
    # bounded evidence, classified below the Session validation
    # try/except after the completed close.
    current[0] = make_count(1025)
    with pytest.raises(rr._EnrichedTokenOverflowError,
                       match='^enriched representation refused$') as caught:
        rr._build_enriched(*args)
    evidence = caught.value.evidence
    assert (evidence.count, evidence.limit) == (1025, 1024)
    assert evidence.revision_id == components.revision_id
    assert evidence.extraction_id == components.extraction_id
    assert evidence.chunk_id == components.chunk_id
    assert evidence.annotation_digest == 'b' * 64
    assert evidence.rendered_sha256 == at_limit.rendered_sha256
    assert evidence.input_sha256 == at_limit.count.input_sha256 == digest
    assert evidence.representation_id == at_limit.representation_id
    assert len(closed) == 2
    # The successful close recorded no active typed exception.
    assert closed[1] is None
    # The same apparent count with a mismatched input digest or
    # preprocessing stays the ordinary refusal.
    for change in (dict(input_sha256='0' * 64), dict(preprocessing='bad')):
        current[0] = replace(make_count(1025), **change)
        with pytest.raises(rr.RepresentationError,
                           match='^enriched representation refused$') as caught:
            rr._build_enriched(*args)
        assert type(caught.value) is rr.RepresentationError
    assert len(closed) == 4
    assert closed[2:] == [ValueError, ValueError]


def test_session_failure_is_content_free(monkeypatch):
    definition = controlled_definition()
    class Exploding:
        def __init__(self, *args): raise ValueError('secret')
    monkeypatch.setattr(rr, 'Session', Exploding)
    with pytest.raises(rr.RepresentationError, match='^enriched representation refused$'):
        rr._build_enriched(make_components(), definition, controlled_runtime())


def test_enriched_native_cached_fixture(tmp_path):
    import slaif_raggedized_helper.native_tokenizers as nt
    paths, runtime, definition = make_native(tmp_path)
    d = definition(paths[0], 'bge_representation')
    components = rr.EnrichedComponents('revision', 'extraction', 'chunk', 'Titre Ž',
                                       ('# Head\n',), 'café context', 'hello café 世界',
                                       make_source(title='Titre Ž'), make_scope(),
                                       'e' * 64)
    value = rr._build_enriched(components, d, runtime)
    assert value.annotation_digest == 'e' * 64
    assert value.text == 'Titre Ž\n\n# Head\n\n\ncafé context\n\nhello café 世界'
    direct = nt.count(d, runtime, value.text)
    assert value.count == direct
    assert value.count.count > 0
    assert value.count.input_sha256 == hashlib.sha256(
        json.dumps([value.text, None], ensure_ascii=True, separators=(',', ':')).encode()
    ).hexdigest()
    again = rr._build_enriched(components, d, runtime)
    assert again == value
    # A verified receipt above the declared bounded token limit is the
    # private typed token-budget refusal on the same cached fixture.
    overflow_policy = rr.EnrichedPolicy(max_tokens=value.count.count - 1)
    with pytest.raises(rr._EnrichedTokenOverflowError,
                       match='^enriched representation refused$') as caught:
        rr._build_enriched(components, d, runtime, overflow_policy)
    evidence = caught.value.evidence
    assert (evidence.count, evidence.limit) == (value.count.count,
                                                value.count.count - 1)
    assert evidence.rendered_sha256 == value.rendered_sha256
    assert evidence.input_sha256 == value.count.input_sha256
    assert evidence.annotation_digest == 'e' * 64
    # The exact pinned enriched identity under the overflow policy.
    identity = dict(revision_id='revision', extraction_id='extraction',
                    chunk_id='chunk',
                    source=make_source(title='Titre \u017d').model_dump(mode='json'),
                    scope=make_scope().model_dump(mode='json'), variant='enriched',
                    provenance=rr.ENRICHMENT_PROVENANCE, annotation_digest='e' * 64,
                    policy=asdict(overflow_policy),
                    rendered_sha256=evidence.rendered_sha256)
    assert evidence.representation_id == hashlib.sha256(json.dumps(
        identity, sort_keys=True, ensure_ascii=True,
        separators=(',', ':')).encode()).hexdigest()
