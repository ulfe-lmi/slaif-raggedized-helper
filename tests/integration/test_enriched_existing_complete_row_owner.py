"""Existing-COMPLETE enriched stored-row owner witness
(PAR-011-COMPLETE-ENRICHED-ROW-OWNER-A).

ONE actual fixed private stored-row entry
(``enriched_snapshot_source_rows.load_verified_enriched_row``) over the
reviewed actual synthetic owner fixture and the qualified stored-row
world: the revalidated original-backed ingestion bundle, the live
accepted annotation owner reopened ONLY through the journal's fixed
existing-COMPLETE verification route (the shared owner admission and
lifecycle in its fixed existing-COMPLETE mode, the existing-only
``verify_complete`` journal handle and the COMPLETE-only count-free
read-side adapter) and the existing store admission of the exact stored
batch:

- one real positive construction on the owned synthetic accepted source
  with exact stored supplied vectors: the same stored-row binding,
  count-free rendering and exact positional vector checks as the
  established ordinary entry, byte-equal to the ordinary entry's bound
  row on the same verified journal, with the identical existing durable
  annotation files (the journal is neither initialized nor modified),
  zero tokenizer startup and no derived publication;
- the fixed existing-only route refuses an absent journal directory, an
  absent job record and an absent journal root without initializing the
  annotation journal;
- an existing verified RUNNING locator refuses before any repair,
  append, annotation transport or output publication, while the current
  authorized repair on the same fixture keeps its established behavior
  through the real existing owner lifecycle;
- the current authority refusals on the verified COMPLETE evidence: the
  stale current policy observation and the reader gate on a scope the
  supplied grants do not cover, with no tokenizer start, no new
  transport and unaltered durable accepted evidence.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, cached synthetic native fixture, no external network,
product services, real keys, GPU or model downloads.  The native count
in the synthetic setup establishes the expected stored rows; the
verified read-side entry under test covers no worker startup.  No raw
entry changes, no encoder dispatch, no row-map or snapshot admission,
no CLI wiring or representative claim.  Encoder and representative
results NOT_RUN.  DHA NONE.
"""
import hashlib
import json
import stat
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
    make_builder,
    make_generator,
)
import test_contextualization_owned_reuse as v2  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _entry,
    _forbidden_session,
    _rendered,
)
from test_enriched_snapshot_source_rows_composition import journey  # noqa: E402, F401
from test_enriched_snapshot_source_rows_composition import world  # noqa: E402, F401
from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import provenance_records as p  # noqa: E402

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _journal_files(root):
    """The durable annotation journal subtree: name, mode and bytes.

    None when the journal directory does not exist; a mapping (empty
    when the directory holds no files) otherwise.  The ownership lock
    directory is the existing temporary lease protocol and is not
    annotation journal data.
    """
    journal_dir = root / "annotation_job_journals"
    if not journal_dir.exists():
        return None
    return {
        str(path.relative_to(root)): (stat.S_IMODE(path.stat().st_mode), path.read_bytes())
        for path in sorted(journal_dir.rglob("*"))
        if path.is_file()
    }


def _entry_complete(w, row, *, grants=GRANTS_OK, restrictions=None,
                    template_id=TEMPLATE_ID, policy=v2.POLICY, runtime=None,
                    observation=None, builder=None, journal_root=None, plan=None,
                    store=None, space_id=SPACE_ID,
                    definition_fingerprint=DEFINITION_FINGERPRINT):
    h1 = w["handles"][0]
    return esr.load_verified_enriched_row(
        w["journey"]["store"], store if store is not None else w["derived"], row,
        journal_root=journal_root if journal_root is not None else h1[2],
        plan_bytes=(plan if plan is not None else h1[1]).plan_bytes,
        builder=builder if builder is not None else h1[0],
        grants=grants, restrictions=restrictions, template_id=template_id,
        policy=policy, space_id=space_id,
        definition_fingerprint=definition_fingerprint, runtime=runtime,
        policy_observation=observation,
    )


def test_existing_complete_row_positive(world, monkeypatch):  # noqa: F811
    """One real positive construction on the verified existing journal:
    exact original span, bound input and stored vector parity, identical
    existing durable annotation files, no tokenizer and no publication."""
    w = world
    j, t1 = w["journey"], w["targets"][0]
    h1, ctx1 = w["handles"][0], w["handles"][0][4]
    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    pre_files = _journal_files(h1[2])
    assert pre_files is not None
    reached = _forbidden_session(monkeypatch)
    published = []

    def forbidden_publish(*args, **kwargs):
        published.append(True)
        raise AssertionError("unexpected publication")

    monkeypatch.setattr(derived_store.Store, "publish", forbidden_publish)
    value = _entry_complete(w, w["row"])
    assert not reached and not published
    # The existing common bound-row view with the exact original span,
    # the bound input and the stored vector parity.
    assert value.bound_row.declaration == w["row"]
    assert value.bound_row.rendered_text == _rendered(
        j["rev_a"].source.title, t1.heading_path, ctx1, t1.text)
    assert value.bound_row.rendered_text == w["reps"][0].text
    assert value.bound_row.chunk_bytes == esr.raw_rows._canonical(
        t1.model_dump(mode="json"))
    assert json.loads(value.bound_row.chunk_bytes)["text"] == t1.text
    assert value.bound_row.source_bytes == esr.raw_rows._canonical(
        w["bundle"].revision.source.model_dump(mode="json"))
    assert value.bound_row.scope_bytes == esr.raw_rows._canonical(
        w["bundle"].scope.model_dump(mode="json"))
    input_hash = digest(json.dumps([value.bound_row.rendered_text, None],
                                   ensure_ascii=True, separators=(",", ":")).encode("ascii"))
    assert input_hash == w["row"].input_sha256
    assert value.vector_bytes == w["matrix"][0].tobytes(order="C")
    assert len(value.vector_bytes) == 1024 * 4
    assert value.batch_metadata == w["batch_metadata"]
    assert value.normalization_policy_id == embedding_vectors.POLICY_ID
    # The fixed verified entry returns the same bound row evidence as
    # the established ordinary entry on the same verified journal.
    ordinary = esr.load_owned_enriched_row(
        j["store"], w["derived"], w["row"],
        journal_root=h1[2], plan_bytes=h1[1].plan_bytes, builder=h1[0],
        grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
        policy=v2.POLICY, space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT)
    assert ordinary == value
    # Deterministic repetition on the verified evidence.
    again = _entry_complete(w, w["row"])
    assert again == value
    # No new transport; the durable accepted evidence and the existing
    # durable annotation files are identical.
    assert h1[5].count("/v1/responses") == 1
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre
    assert _journal_files(h1[2]) == pre_files


def test_missing_journal_refuses_without_initialization(world, tmp_path):  # noqa: F811
    """The fixed existing-only route refuses an absent journal
    directory, an absent job record and an absent journal root without
    initializing the annotation journal."""
    w = world
    # (a) The journal root exists, but the annotation journal directory
    #     does not: refusal without initialization.
    no_dir = v2._journal_root(tmp_path, "journal-cpl-nodir")
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], journal_root=no_dir)
    assert not (no_dir / "annotation_job_journals").exists()
    # (b) The annotation journal directory exists, but the job record
    #     does not: refusal without initializing a PENDING record.
    no_file = v2._journal_root(tmp_path, "journal-cpl-nofile")
    (no_file / "annotation_job_journals").mkdir(mode=0o700)
    assert _journal_files(no_file) == {}
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], journal_root=no_file)
    assert _journal_files(no_file) == {}
    # (c) The journal root itself is absent: refusal, nothing created.
    missing = tmp_path / "journal-cpl-missing"
    assert not missing.exists()
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], journal_root=missing)
    assert not missing.exists()


def test_running_locator_refuses_before_repair(world, tmp_path, server):  # noqa: F811
    """An existing verified RUNNING locator refuses on the new path
    before any repair, append, annotation transport or output
    publication, while the current authorized repair keeps its
    established behavior on the same fixture."""
    w = world
    j, t1 = w["journey"], w["targets"][0]
    support = v2._widest_source_fragment(t1)
    ctx1 = w["handles"][0][4]
    srv = server(v2._completed_scenario([v2._message_item(
        "m_cpl_run", v2._annotation_json(ctx1, [support.block_id]))]))
    generator, _ = make_generator(srv.url)
    builder = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    built, plan = v2._plan_for(builder, j["rev_a"], j["extraction_id"],
                               j["blocks"], t1)
    journal_run = v2._journal_root(tmp_path, "journal-cpl-run")
    with v2._dispatch(journal_run, plan.plan_bytes, builder, generator,
                      rev_a=j["rev_a"], registry=j["registry"],
                      blocks=j["blocks"], target=t1) as out:
        assert out.status == "RUNNING"
        with pytest.raises(ConnectionError):
            with out.publish(w["derived"]):
                raise ConnectionError("synthetic interruption before the terminal commit")
    # The existing verified RUNNING locator with its retained output.
    envelope = v2._read_journal(journal_run, plan.plan_bytes)
    assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    assert len(envelope["outputs"]) == 1
    member_data = w["derived"].load(
        envelope["outputs"][0]["output"]["ref"][7:]).members[0].data
    pre_files = _journal_files(journal_run)
    # The COMPLETE-only route refuses before any repair or publication.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], journal_root=journal_run,
                        plan=plan, builder=builder)
    assert srv.count("/v1/responses") == 1
    # No repair, no append, no initialization: the durable annotation
    # files are byte-identical and the retained RUNNING with its
    # verified locator is unchanged.
    assert _journal_files(journal_run) == pre_files
    assert v2._read_journal(journal_run, plan.plan_bytes) == envelope
    # The current authorized repair on the same fixture keeps its
    # established behavior through the real existing owner lifecycle,
    # and the bound row evidence then verifies on the repaired journal.
    value = _entry(w, w["row"], journal_root=journal_run, plan=plan,
                   builder=builder)
    assert value.vector_bytes == w["matrix"][0].tobytes(order="C")
    assert value.bound_row.declaration == w["row"]
    envelope2 = v2._read_journal(journal_run, plan.plan_bytes)
    assert envelope2["events"][-1]["state"]["status"] == "COMPLETE"
    assert w["derived"].load(
        envelope2["outputs"][0]["output"]["ref"][7:]).members[0].data == member_data


def test_current_authority_refusals(world, monkeypatch):  # noqa: F811
    """The stale current policy observation and the reader gate refuse
    on the verified COMPLETE evidence with no tokenizer start, no new
    transport and unaltered durable accepted evidence."""
    w = world
    j = w["journey"]
    h1 = w["handles"][0]
    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    reached = _forbidden_session(monkeypatch)
    # (a) The stale current policy observation: the verified COMPLETE
    #     evidence with a current-policy observation that no longer
    #     matches the bound plan refuses before any render evidence.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], observation=lambda: v2.POLICY_OTHER)
    # (b) The current reader gate: a restricted reader whose grants do
    #     not cover the record's restrictive effective scope.
    restricted = p.Grants(schema_version=1, corpora=("other",), versions=("1",),
                          labels=("internal",))
    restricted_builder = make_builder(j["registry"], grants=restricted,
                                      model=v2.MODEL_ROUTE)
    assert not p.reader_allows(h1[3].accepted.enriched_scope, restricted, None)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry_complete(w, w["row"], grants=restricted,
                        builder=restricted_builder)
    assert not reached
    assert h1[5].count("/v1/responses") == 1
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre


def test_verified_entry_spawns_no_worker_and_publishes_nothing(world, monkeypatch):  # noqa: F811
    """The verified read-side entry spawns no worker and publishes
    nothing."""
    w = world
    spawned = []
    published = []

    def forbidden_popen(*args, **kwargs):
        spawned.append(True)
        raise AssertionError("unexpected worker startup")

    def forbidden_publish(*args, **kwargs):
        published.append(True)
        raise AssertionError("unexpected publication")

    monkeypatch.setattr(subprocess, "Popen", forbidden_popen)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden_publish)
    value = _entry_complete(w, w["row"])
    assert value.bound_row.declaration == w["row"]
    assert not spawned and not published
