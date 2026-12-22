"""Focused hermetic evidence for the bounded profile readiness adapter
(PAR-012-PROFILE-READINESS-A).

Loads the shipped example configuration and model lock bytes and uses
the existing ProfileConfig/ModelManifest shapes, ModelManifest.evaluate
and the qualification gate identifiers. The tests exercise bounded
synthetic state and declarations only - a controlled matching
readiness observation versus independently absent representative or
hardware evidence - never actual readiness. No connection or resource
is opened.
"""
import json
from types import SimpleNamespace
from datetime import datetime, timezone
from pathlib import Path

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import rerank_profile_readiness as rro
from slaif_raggedized_helper.qualification.gates import gate_projection
from slaif_raggedized_helper.schema import (
    LicenseStatus,
    ModelLock,
    ModelManifest,
    QualificationRecord,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_CONFIG = REPO_ROOT / 'config' / 'examples' / 'example-config.json'
EXAMPLE_RERANKER_LOCK = (REPO_ROOT / 'config' / 'examples' / 'model-locks'
                         / 'example-reranker-unqualified.json')
SYNTHETIC_ARTIFACT = 'a' * 64
OTHER_ARTIFACT = 'b' * 64
SYNTHETIC_REVISION = 'synthetic-revision-1'
SYNTHETIC_TOKENIZER = 'synthetic-tokenizer-revision-1'
SYNTHETIC_DEFINITION_FP = 'sha256:' + 'c' * 64
OTHER_DEFINITION_FP = 'sha256:' + 'd' * 64
# An equivalent online rerank profile name (GPU FP16) in the shipped
# example configuration.
OTHER_PROFILE = 'rerank-v100'
WORKER_EPOCH = 7


def load_example_config():
    return cfg.load_config(str(EXAMPLE_CONFIG))


def load_example_reranker_manifest():
    data = json.loads(EXAMPLE_RERANKER_LOCK.read_text(encoding='utf-8'))
    return ModelManifest.model_validate(data)


def qualified_manifest(mode='live', status='pass', model_scope=SYNTHETIC_REVISION):
    lock = ModelLock(role='reranker', model_name='synthetic-reranker',
                     revision=SYNTHETIC_REVISION, artifact_sha256=SYNTHETIC_ARTIFACT,
                     license_name='MIT', license_status=LicenseStatus.APPROVED,
                     tokenizer_revision=SYNTHETIC_TOKENIZER)
    record = QualificationRecord(
        test_name='synthetic-rerank-trial',
        recorded_at=datetime(2026, 12, 22, tzinfo=timezone.utc),
        code_scope='synthetic-code-scope', model_scope=model_scope,
        runtime_scope='synthetic-v100-fp16', mode=mode, status=status)
    return ModelManifest(lock=lock, qualification=record)


def worker(profile='rerank-gpu', revision=SYNTHETIC_REVISION,
           artifact=SYNTHETIC_ARTIFACT, tokenizer=SYNTHETIC_TOKENIZER,
           observed_definition=SYNTHETIC_DEFINITION_FP,
           epoch=WORKER_EPOCH, running=True, warmed=True):
    return rro.WorkerObservation(profile, revision, artifact, tokenizer,
                                 observed_definition, epoch, running, warmed)


def serving_scope(profile='rerank-gpu', code='synthetic-code-scope',
                  runtime='synthetic-v100-fp16', artifact=SYNTHETIC_ARTIFACT,
                  definition=SYNTHETIC_DEFINITION_FP):
    return rro.TrustedServingScope(profile, code, runtime, artifact, definition)


def scope_identity(profile='rerank-gpu', code='synthetic-code-scope',
                   runtime='synthetic-v100-fp16', artifact=SYNTHETIC_ARTIFACT,
                   definition=SYNTHETIC_DEFINITION_FP):
    return rro.scope_identity(profile, code, runtime, artifact, definition)


def gate_fact(gate_id, **overrides):
    facts = dict(test_name=gate_id,
                 recorded_at=datetime(2026, 12, 22, tzinfo=timezone.utc),
                 code_scope='synthetic-code-scope',
                 model_scope=SYNTHETIC_REVISION,
                 runtime_scope=scope_identity(),
                 mode='live', status='pass')
    facts.update(overrides)
    return QualificationRecord(**facts)


def gate_facts(**overrides):
    facts = {gate_id: gate_fact(gate_id) for gate_id in rro.REQUIRED_GATE_IDS}
    for gate_id, over in overrides.items():
        facts[gate_id] = gate_fact(gate_id, **over)
    return facts


def ready_report(config, manifest, **kwargs):
    kwargs.setdefault('serving_scope', serving_scope())
    report = rro.assess_profile_readiness(config, manifest, worker(),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=gate_facts(), **kwargs)
    assert report.selection.status == rro.SELECTION_SELECTED
    assert report.readiness is not None
    return report


def test_shipped_example_configured_identity_and_unqualified_readiness():
    config = load_example_config()
    manifest = load_example_reranker_manifest()
    report = rro.assess_profile_readiness(config, manifest, None)
    # Configured identity, reported separately from readiness: the shipped
    # example is GPU FP16 reranking with CPU FP32 resident queries.
    assert report.selection.status == rro.SELECTION_SELECTED
    assert report.selection.rerank == rro.ProfileIdentity(
        'rerank-gpu', 'online_rerank', 'gpu', 'fp16')
    assert report.selection.query == rro.ProfileIdentity(
        'query-embed-cpu', 'online_query_embedding', 'cpu', 'fp32')
    assert report.selection.reason is None
    # Actual readiness over the shipped example is unqualified.
    readiness = report.readiness
    assert readiness.status == rro.READINESS_UNREADY
    assert 'worker not observed' in readiness.reasons
    assert 'qualification unqualified' in readiness.reasons
    assert readiness.running is None and readiness.warmed is None
    assert readiness.qualification == 'unqualified'
    issues = readiness.qualification_issues
    assert any('license status is not approved' in issue for issue in issues)
    assert any('artifact hash is unknown' in issue for issue in issues)
    assert any('no qualification record' in issue for issue in issues)
    # The shipped example is illustrative: a matching worker declaration
    # does not promote it.
    example_lock = manifest.lock
    matching = worker(revision=example_lock.revision, artifact=None,
                      tokenizer=None)
    report = rro.assess_profile_readiness(config, manifest, matching,
                                          expected_epoch=0)
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'qualification unqualified' in report.readiness.reasons
    assert 'worker not observed' not in report.readiness.reasons


def test_missing_wrong_and_malformed_profile_selectors():
    config = load_example_config()
    manifest = load_example_reranker_manifest()
    report = rro.assess_profile_readiness(config, manifest, None,
                                          rerank_profile='no-such-profile')
    assert report.selection.status == rro.SELECTION_UNAVAILABLE
    assert report.selection.reason == 'profile missing'
    assert report.selection.rerank is None and report.selection.query is None
    assert report.readiness is None
    report = rro.assess_profile_readiness(config, manifest, None,
                                          rerank_profile='query-embed-cpu')
    assert report.selection.status == rro.SELECTION_INVALID
    assert report.selection.reason == 'purpose mismatch'
    assert report.readiness is None
    for bad in ('', 'x' * 129, None, 5):
        report = rro.assess_profile_readiness(config, manifest, None,
                                              rerank_profile=bad)
        assert report.selection.status == rro.SELECTION_INVALID
        assert report.selection.reason == 'selector malformed'
        assert report.readiness is None


def test_explicit_trusted_selectors_name_equivalent_profiles():
    config = load_example_config()
    equivalent = config.model_copy(update={
        'profiles': tuple(config.profiles) + (
            cfg.ProfileConfig(name='rerank-v100', purpose='online_rerank',
                              device='gpu', dtype='fp16'),
            cfg.ProfileConfig(name='query-cpu', purpose='online_query_embedding',
                              device='cpu', dtype='fp32'))})
    report = rro.assess_profile_readiness(
        equivalent, load_example_reranker_manifest(), None,
        rerank_profile='rerank-v100', query_profile='query-cpu')
    assert report.selection.status == rro.SELECTION_SELECTED
    assert report.selection.rerank.name == 'rerank-v100'
    assert report.selection.query.name == 'query-cpu'


def test_identity_and_epoch_mismatches_remain_unready():
    config = load_example_config()
    manifest = qualified_manifest()
    for bad, word in (
            (worker(revision='other-revision'), 'model identity mismatch'),
            (worker(artifact=None), 'artifact identity mismatch'),
            (worker(artifact='b' * 64), 'artifact identity mismatch'),
            (worker(tokenizer=None), 'tokenizer identity mismatch'),
            (worker(tokenizer='other-tokenizer'), 'tokenizer identity mismatch'),
            (worker(observed_definition=OTHER_DEFINITION_FP),
             'tokenizer definition mismatch'),
            (worker(observed_definition=None),
             'tokenizer definition mismatch'),
            (worker(epoch=8), 'observation epoch mismatch'),
            (worker(profile='query-embed-cpu'), 'worker profile mismatch'),
    ):
        report = rro.assess_profile_readiness(config, manifest, bad,
                                              expected_epoch=WORKER_EPOCH,
                                              gate_evidence=gate_facts(),
                                              serving_scope=serving_scope())
        assert report.readiness.status == rro.READINESS_UNREADY
        assert word in report.readiness.reasons
        if word != 'observation epoch mismatch':
            assert 'observation epoch mismatch' not in report.readiness.reasons
    # Equal tokenizer revision with another definition: the revision
    # match alone does not establish the exact native definition.
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(observed_definition=OTHER_DEFINITION_FP),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=gate_facts(),
                                          serving_scope=serving_scope())
    assert 'tokenizer definition mismatch' in report.readiness.reasons
    assert 'tokenizer identity mismatch' not in report.readiness.reasons


def test_configured_but_unready_worker_keeps_typed_distinctions():
    config = load_example_config()
    manifest = qualified_manifest()
    facts = gate_facts()
    scope = serving_scope()
    # A healthy listener is not a verified warmed status.
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(warmed=False),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=facts,
                                          serving_scope=scope)
    assert report.readiness.status == rro.READINESS_UNREADY
    assert report.readiness.reasons == ('worker not warmed',)
    assert report.readiness.running is True and report.readiness.warmed is False
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(running=False),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=facts,
                                          serving_scope=scope)
    assert report.readiness.status == rro.READINESS_UNREADY
    assert report.readiness.reasons == ('worker not running',)
    assert report.readiness.running is False and report.readiness.warmed is True
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(running=False, warmed=False),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=facts,
                                          serving_scope=scope)
    assert report.readiness.reasons == ('worker not running', 'worker not warmed')
    report = rro.assess_profile_readiness(config, manifest, None,
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=facts,
                                          serving_scope=scope)
    assert report.readiness.reasons == ('worker not observed',)
    assert report.readiness.running is None and report.readiness.warmed is None


def test_matching_observation_vs_absent_representative_and_hardware_evidence():
    config = load_example_config()
    # A controlled matching readiness observation: bounded synthetic state
    # and declarations only, with the reused manifest qualification checks.
    report = ready_report(config, qualified_manifest())
    assert report.readiness.status == rro.READINESS_READY
    assert report.readiness.reasons == ()
    assert report.readiness.qualification == 'qualified'
    assert report.readiness.qualification_issues == ()
    # A generic passing manifest record and matching revisions alone do
    # not emit READY: both explicit named gate facts are required.
    report = rro.assess_profile_readiness(config, qualified_manifest(),
                                          worker(),
                                          expected_epoch=WORKER_EPOCH,
                                          serving_scope=serving_scope())
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'RERANK-01 gate evidence missing' in report.readiness.reasons
    assert 'V100-MEM-01 gate evidence missing' in report.readiness.reasons
    # The same adapter over the shipped example stays unready: the
    # representative evidence is independently absent.
    example = load_example_reranker_manifest()
    example_worker = worker(revision=example.lock.revision, artifact=None,
                            tokenizer=None, observed_definition=None,
                            epoch=0)
    report = rro.assess_profile_readiness(config, example, example_worker,
                                          expected_epoch=0)
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'qualification unqualified' in report.readiness.reasons
    # A mock-mode or failed or unbound qualification remains unready.
    for manifest, word in (
            (qualified_manifest(mode='mock'), 'mock-mode only'),
            (qualified_manifest(status='fail'), 'qualification status is fail'),
            (qualified_manifest(model_scope='other-revision'),
             'does not match'),
            (ModelManifest(lock=qualified_manifest().lock),
             'no qualification record'),
    ):
        report = rro.assess_profile_readiness(config, manifest, worker(),
                                              expected_epoch=WORKER_EPOCH,
                                              serving_scope=serving_scope())
        assert report.readiness.status == rro.READINESS_UNREADY
        assert any(word in issue for issue in report.readiness.qualification_issues)
    # Hardware evidence remains independently absent under the existing
    # gate identifiers; no parallel qualification registry is created.
    projection = gate_projection()
    assert projection['live_target_authorization'] == 'NONE'
    assert projection['real_trials'] == 'NOT_RUN'
    assert projection['gates']['RERANK-01']['status'] == 'NOT_RUN'
    assert projection['gates']['V100-MEM-01']['status'] == 'NOT_RUN'


def test_gate_evidence_gates_ready_status():
    config = load_example_config()
    manifest = qualified_manifest()
    facts = gate_facts()
    # Isolated negative: one gate missing despite the other passing.
    report = rro.assess_profile_readiness(config, manifest, worker(),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence={'RERANK-01': facts['RERANK-01']},
                                          serving_scope=serving_scope())
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'V100-MEM-01 gate evidence missing' in report.readiness.reasons
    assert 'RERANK-01 gate evidence missing' not in report.readiness.reasons
    # A gate fact bound to the old selector string, or to another code
    # scope, model scope, mock, failed, pending or misnamed identity,
    # keeps the ready status unready.
    for gate_id, overrides, word in (
            ('RERANK-01', dict(runtime_scope='rerank-gpu'),
             'serving scope identity mismatch'),
            ('RERANK-01', dict(code_scope='other-code-scope'),
             'serving scope code mismatch'),
            ('RERANK-01', dict(model_scope='other-revision'),
             'gate evidence unbound'),
            ('V100-MEM-01', dict(mode='mock'), 'gate evidence mock'),
            ('V100-MEM-01', dict(status='fail'), 'gate evidence failed'),
            ('V100-MEM-01', dict(status='not_run'), 'gate evidence failed'),
            ('RERANK-01', dict(test_name='other-trial'),
             'gate evidence mismatch'),
    ):
        evidence = dict(facts)
        evidence[gate_id] = gate_fact(gate_id, **overrides)
        report = rro.assess_profile_readiness(config, manifest, worker(),
                                              expected_epoch=WORKER_EPOCH,
                                              gate_evidence=evidence,
                                              serving_scope=serving_scope())
        assert report.readiness.status == rro.READINESS_UNREADY
        if word.startswith('gate evidence'):
            assert f'{gate_id} {word}' in report.readiness.reasons
        else:
            assert word in report.readiness.reasons
    # The trusted scope side of the same bindings: selector and
    # revision fixed, changing the runtime, the code, the pinned bytes
    # or the expected definition refuses the ready status.
    for scope_kwargs, word in (
            (dict(runtime='other-runtime-identity'),
             'serving scope identity mismatch'),
            (dict(code='other-code-identity'), 'serving scope code mismatch'),
            (dict(artifact=OTHER_ARTIFACT), 'serving scope artifact mismatch'),
            (dict(profile='query-embed-cpu'), 'serving scope profile mismatch'),
            (dict(definition=OTHER_DEFINITION_FP),
             'tokenizer definition mismatch'),
    ):
        report = rro.assess_profile_readiness(config, manifest, worker(),
                                              expected_epoch=WORKER_EPOCH,
                                              gate_evidence=facts,
                                              serving_scope=serving_scope(**scope_kwargs))
        assert report.readiness.status == rro.READINESS_UNREADY
        assert word in report.readiness.reasons
    # Paired replacement controls: a coherent same-profile replacement
    # of the pinned artifact across the lock, the worker and the
    # trusted scope preserves the current identity checks when the
    # gate records carry the new serving-scope identity, and the
    # unchanged old gate records still refuse.
    replaced_manifest = manifest.model_copy(update={
        'lock': manifest.lock.model_copy(
            update={'artifact_sha256': OTHER_ARTIFACT})})
    old_facts = gate_facts()
    new_facts = {gate_id: gate_fact(gate_id,
                                    runtime_scope=scope_identity(
                                        artifact=OTHER_ARTIFACT))
                 for gate_id in rro.REQUIRED_GATE_IDS}
    report = rro.assess_profile_readiness(config, replaced_manifest,
                                          worker(artifact=OTHER_ARTIFACT),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=new_facts,
                                          serving_scope=serving_scope(
                                              artifact=OTHER_ARTIFACT))
    assert report.readiness.status == rro.READINESS_READY
    assert report.readiness.reasons == ()
    report = rro.assess_profile_readiness(config, replaced_manifest,
                                          worker(artifact=OTHER_ARTIFACT),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=old_facts,
                                          serving_scope=serving_scope(
                                              artifact=OTHER_ARTIFACT))
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'serving scope identity mismatch' in report.readiness.reasons
    # The same for a coherent replacement of the tokenizer definition
    # in the worker and the trusted scope.
    new_facts = {gate_id: gate_fact(gate_id,
                                    runtime_scope=scope_identity(
                                        definition=OTHER_DEFINITION_FP))
                 for gate_id in rro.REQUIRED_GATE_IDS}
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(observed_definition=OTHER_DEFINITION_FP),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=new_facts,
                                          serving_scope=serving_scope(
                                              definition=OTHER_DEFINITION_FP))
    assert report.readiness.status == rro.READINESS_READY
    assert report.readiness.reasons == ()
    report = rro.assess_profile_readiness(config, manifest,
                                          worker(observed_definition=OTHER_DEFINITION_FP),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=old_facts,
                                          serving_scope=serving_scope(
                                              definition=OTHER_DEFINITION_FP))
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'serving scope identity mismatch' in report.readiness.reasons
    # The canonical JSON-array encoding keeps field content
    # unambiguous: field values that embed the old raw delimiter still
    # yield distinct identities for distinct field tuples, and the
    # identity helper validates the scope fields before issuing.
    assert rro.scope_identity('rerank-gpu', 'a|b', 'c', SYNTHETIC_ARTIFACT,
                              SYNTHETIC_DEFINITION_FP) != rro.scope_identity(
                                  'rerank-gpu', 'a', 'b|c',
                                  SYNTHETIC_ARTIFACT, SYNTHETIC_DEFINITION_FP)
    for args in (
            ('', 'synthetic-code-scope', 'synthetic-v100-fp16',
             SYNTHETIC_ARTIFACT, SYNTHETIC_DEFINITION_FP),
            ('rerank-gpu', 'x' * 257, 'synthetic-v100-fp16',
             SYNTHETIC_ARTIFACT, SYNTHETIC_DEFINITION_FP),
            ('rerank-gpu', 'synthetic-code-scope', 5,
             SYNTHETIC_ARTIFACT, SYNTHETIC_DEFINITION_FP),
            ('rerank-gpu', 'synthetic-code-scope', 'synthetic-v100-fp16',
             'z' * 64, SYNTHETIC_DEFINITION_FP),
            ('rerank-gpu', 'synthetic-code-scope', 'synthetic-v100-fp16',
             SYNTHETIC_ARTIFACT, 'zzz'),
    ):
        with pytest.raises(rro.ReadinessError) as error:
            rro.scope_identity(*args)
        assert str(error.value) == 'serving scope malformed'
    # An absent scope leaves even passing gate facts unbound.
    report = rro.assess_profile_readiness(config, manifest, worker(),
                                          expected_epoch=WORKER_EPOCH,
                                          gate_evidence=facts)
    assert report.readiness.status == rro.READINESS_UNREADY
    assert 'serving scope missing' in report.readiness.reasons
    assert 'RERANK-01 gate evidence unbound' in report.readiness.reasons
    assert 'V100-MEM-01 gate evidence unbound' in report.readiness.reasons
    # A non-None scope must be the exact TrustedServingScope type with
    # bounded fields: the documented content-free refusal.
    for bad_scope in (
            'bad',
            serving_scope(profile=''),
            serving_scope(code='x' * 257),
            rro.TrustedServingScope('rerank-gpu', 'synthetic-code-scope',
                                    5, SYNTHETIC_ARTIFACT,
                                    SYNTHETIC_DEFINITION_FP),
            serving_scope(artifact='z' * 64),
            serving_scope(definition='zzz'),
            SimpleNamespace(profile='rerank-gpu',
                            code_identity='synthetic-code-scope',
                            runtime_identity='synthetic-v100-fp16',
                            artifact_sha256=SYNTHETIC_ARTIFACT,
                            tokenizer_definition_fingerprint=SYNTHETIC_DEFINITION_FP),
    ):
        with pytest.raises(rro.ReadinessError) as error:
            rro.assess_profile_readiness(config, manifest, worker(),
                                         expected_epoch=WORKER_EPOCH,
                                         gate_evidence=facts,
                                         serving_scope=bad_scope)
        assert str(error.value) == 'serving scope malformed'
    # An invalid dispatch epoch and a malformed gate evidence container
    # take the documented content-free refusal.
    for bad_epoch in (-1, True, '7'):
        with pytest.raises(rro.ReadinessError) as error:
            rro.assess_profile_readiness(config, manifest, worker(),
                                         expected_epoch=bad_epoch,
                                         gate_evidence=facts)
        assert str(error.value) == 'epoch malformed'
    with pytest.raises(rro.ReadinessError) as error:
        rro.assess_profile_readiness(config, manifest, worker(),
                                     expected_epoch=WORKER_EPOCH,
                                     gate_evidence=[facts])
    assert str(error.value) == 'gate evidence malformed'
    # The exact WorkerObservation type is required for non-None input.
    duck = SimpleNamespace(**{field: getattr(worker(), field)
                              for field in ('profile', 'model_revision',
                                            'model_artifact_sha256',
                                            'tokenizer_revision',
                                            'observed_tokenizer_definition_fingerprint',
                                            'epoch', 'running', 'warmed')})
    with pytest.raises(rro.ReadinessError) as error:
        rro.assess_profile_readiness(config, manifest, duck,
                                     expected_epoch=WORKER_EPOCH,
                                     gate_evidence=facts)
    assert str(error.value) == 'observation malformed'
    # The exact expected-epoch and observation checks cover the normal
    # public adapter even when the selection fails.
    with pytest.raises(rro.ReadinessError) as error:
        rro.assess_profile_readiness(config, manifest, duck,
                                     expected_epoch=WORKER_EPOCH,
                                     rerank_profile='no-such-profile')
    assert str(error.value) == 'observation malformed'
    with pytest.raises(rro.ReadinessError) as error:
        rro.assess_profile_readiness(config, manifest, worker(),
                                     expected_epoch=-1,
                                     rerank_profile='no-such-profile')
    assert str(error.value) == 'epoch malformed'


def test_malformed_manifest_and_observation_refusals_are_content_free():
    config = load_example_config()
    manifest = load_example_reranker_manifest()
    for bad in ('not-a-manifest', 5, None):
        with pytest.raises(rro.ReadinessError) as error:
            rro.assess_profile_readiness(config, bad, None)
        assert str(error.value) == 'manifest malformed'
    for bad in (
            worker(epoch=-1),
            worker(epoch=True),
            worker(running='yes'),
            worker(artifact='zzz'),
            worker(profile=''),
            worker(revision='x' * 257),
            worker(observed_definition='sha256:' + 'Z' * 64),
            worker(observed_definition='zzz'),
    ):
        with pytest.raises(rro.ReadinessError) as error:
            rro.assess_profile_readiness(config, manifest, bad,
                                         expected_epoch=WORKER_EPOCH)
        assert str(error.value) == 'observation malformed'
    report = rro.assess_profile_readiness('not-a-config', manifest, None)
    assert report.selection.status == rro.SELECTION_INVALID
    assert report.selection.reason == 'config malformed'
    assert report.readiness is None
