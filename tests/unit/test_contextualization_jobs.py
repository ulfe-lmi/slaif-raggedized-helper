import hashlib
import json
import os
import re
import threading

import pytest

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import job_records as records
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import Revision, Source


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def H(n):
    return "sha256:" + n * 64


def X(n):
    return n * 64


def plan(**over):
    base = {
        "format": "annotation-job-plan-v2",
        "purpose": "prepare",
        "parent_view_fingerprint": H("1"),
        "targets": [
            {
                "chunk_id": H("2"),
                "target_text_sha256": X("7"),
                "fragments": [
                    {"block_id": "block_one", "start": 0, "end": 9, "text_sha256": X("3")},
                    {"block_id": "block_one", "start": 9, "end": 18, "text_sha256": X("4")},
                ],
            }
        ],
        "model": "synthetic-model",
        "adapter": "responses",
        "model_revision": "revision-1",
        "template_id": "context-annotation-template-v1",
        "instruction_sha256": H("6"),
        "temperature": 0.5,
        "top_p": None,
        "max_output_tokens": 160,
        "policy": H("5"),
        "runtime": None,
    }
    base.update(over)
    return base


def canonical_generation_fp(pl, target):
    """The exact per-target fingerprint of the canonical 010-a request builder.

    The V1 payload binds the bare instruction digest; the stored plan
    field is admitted tagged and normalized to that bare form.
    """
    return fingerprint(
        {
            "version": 1,
            "kind": "contextualization-generation",
            "parent": pl["parent_view_fingerprint"],
            "target_chunk_id": target["chunk_id"],
            "target_text_sha256": target["target_text_sha256"],
            "model": pl["model"],
            "adapter": pl["adapter"],
            "model_revision": pl["model_revision"],
            "template_id": pl["template_id"],
            "instruction_sha256": pl["instruction_sha256"].removeprefix("sha256:"),
            "temperature": float(pl["temperature"]),
            "top_p": float(pl["top_p"]) if pl["top_p"] is not None else None,
            "max_output_tokens": pl["max_output_tokens"],
        }
    )


def output_metadata(job_id, results):
    return wire({"format": "annotation-job-output-v3", "job_id": job_id, "results": results})


def result(chunk_id, generation_fp, payload):
    digest = None if payload is None else "sha256:" + hashlib.sha256(payload).hexdigest()
    return {
        "chunk_id": chunk_id,
        "generation_fingerprint": generation_fp,
        "accepted": payload is not None,
        "payload_sha256": digest,
    }


def make_store(tmp_path, name="store"):
    root = tmp_path / name
    root.mkdir(mode=0o700)
    return derived_store.Store(root)


def publish(store, metadata, payloads):
    members = tuple(
        derived_store.Member(name="t%d" % index, data=data) for index, data in enumerate(payloads)
    )
    return store.publish(metadata, members)


def state(job, status, owner=None, attempt=None, timestamp=10000000000000, output=None):
    return wire(
        {
            "version": 1,
            "job_id": job,
            "status": status,
            "attempt_id": attempt,
            "owner_id": owner,
            "updated_ms": timestamp,
            "output": output,
        }
    )


def attempt_record(
    job, attempt_id, outcome, started, ended, output=None, diagnostic=None, request_id=None
):
    return wire(
        {
            "version": 1,
            "job_id": job,
            "attempt_id": attempt_id,
            "request_id": request_id,
            "outcome": outcome,
            "started_ms": started,
            "ended_ms": ended,
            "input_tokens": None,
            "output_tokens": None,
            "diagnostic_code": diagnostic,
            "output": output,
        }
    )


def raw_state(state_bytes):
    return records.serialize(records.admit(records.JobState, json.loads(state_bytes)))


def locator(container, metadata):
    return {
        "ref": "sha256:" + container,
        "fingerprint": "sha256:" + hashlib.sha256(metadata).hexdigest(),
        "availability": "verified",
    }


def test_plan_identity_and_admission():
    base = plan()
    target = base["targets"][0]
    frag = target["fragments"][0]
    spec = jobs.make_spec(wire(base))
    assert spec.kind == "annotation"
    assert spec.configuration.encoder == jobs.ENCODER_ABSENT
    # parent view + per-target identity + its canonical generation fingerprint
    assert len(spec.inputs) == 3
    assert spec.inputs[0].ref == base["parent_view_fingerprint"]
    assert spec.inputs[2].ref == canonical_generation_fp(base, target)
    shuffled = json.dumps(
        {key: base[key] for key in reversed(list(base))}, separators=(",", ":")
    ).encode()
    assert jobs.make_spec(shuffled).job_id == spec.job_id
    fps = jobs.plan_generation_fingerprints(base)
    assert fps == (canonical_generation_fp(base, target),)
    assert spec.job_id not in fps  # the JobSpec job_id stays distinct
    for over in (
        {"parent_view_fingerprint": H("9")},
        {"model": "other-model"},
        {"adapter": "chat-completions"},
        {"model_revision": "revision-2"},
        {"template_id": "other-template"},
        {"instruction_sha256": H("9")},
        {"temperature": 0.7},
        {"top_p": 0.9},
        {"max_output_tokens": 128},
        {"policy": H("9")},
        {"purpose": "evaluate"},
        {"runtime": H("9")},
        {"targets": [dict(target, chunk_id=H("9"))]},
        {"targets": [dict(target, target_text_sha256=X("9"))]},
        {"targets": [dict(target, fragments=[dict(frag, text_sha256=X("9"))])]},
        {"targets": [dict(target, fragments=[dict(frag, block_id="block_two")])]},
        {"targets": [dict(target, fragments=list(reversed(target["fragments"])))]},
    ):
        assert jobs.make_spec(wire(plan(**over))).job_id != spec.job_id
    for over in ({"policy": H("9")}, {"purpose": "evaluate"}, {"runtime": H("9")}):
        assert jobs.plan_generation_fingerprints(plan(**over)) == fps
    invalid = []

    def add(mutate):
        broken = json.loads(wire(base))
        mutate(broken)
        invalid.append(broken)

    add(lambda d: d.update(format="other"))
    add(lambda d: d.update(extra=1))
    add(lambda d: d.pop("model"))
    add(lambda d: d.update(model=""))
    add(lambda d: d.update(adapter="x" * 257))
    add(lambda d: d.update(instruction_sha256="not-a-digest"))
    add(lambda d: d.update(temperature="0.5"))
    add(lambda d: d.update(temperature=2.5))
    add(lambda d: d.update(temperature=True))
    add(lambda d: d.update(top_p=0))
    add(lambda d: d.update(top_p=1.5))
    add(lambda d: d.update(max_output_tokens=0))
    add(lambda d: d.update(max_output_tokens=161))
    add(lambda d: d.update(policy="not-a-digest"))
    add(lambda d: d.update(runtime="not-a-digest"))
    # the legacy opaque chunk identity is no longer admitted
    add(lambda d: d.update(targets=[dict(target, chunk_id="chunk_one")]))
    add(lambda d: d.update(targets=[]))
    add(lambda d: d.update(targets=base["targets"] * 17))
    add(lambda d: d.update(targets=[target, dict(target)]))
    add(lambda d: d.update(targets=[dict(target, target_text_sha256="x")]))
    add(lambda d: d.update(targets=[dict(target, fragments=[])]))
    add(lambda d: d.update(targets=[dict(target, fragments=[dict(frag, start=9)])]))
    add(lambda d: d.update(targets=[dict(target, fragments=[dict(frag, start=10, end=9)])]))
    add(lambda d: d.update(targets=[dict(target, fragments=[dict(frag, end=2**31)])]))
    for obj in invalid:
        with pytest.raises(jobs.JobError):
            jobs.make_spec(wire(obj))
    # documented finite canonical form: non-canonical, non-finite or boolean
    # numbers are refused
    with pytest.raises(jobs.JobError):
        jobs.make_spec(wire(base).replace(b'"temperature":0.5', b'"temperature":0.50'))
    with pytest.raises(jobs.JobError):
        jobs.make_spec(wire(base).replace(b'"temperature":0.5', b'"temperature":NaN'))
    with pytest.raises(jobs.JobError):
        jobs.make_spec(wire(base).replace(b'"top_p":null', b'"top_p":true'))
    for raw in (b" ", b"\xff", b'{"format":1,"format":2}', b" " * 131073):
        with pytest.raises(jobs.JobError):
            jobs.make_spec(raw)


def test_registry_chunk_identity_witness():
    source = Source(
        logical_id="doc",
        relative_path="a",
        display_uri="urn:x",
        corpus="c",
        access_labels=("private",),
        processing_approved=True,
        redistribution_rights="prohibited",
        media_type="text/plain",
        size=1,
        sha256="a" * 64,
        version="v1",
    )
    rev = Revision(
        schema_version=1,
        revision_id=fingerprint(
            {"version": 1, "kind": "source-revision", "source": source.model_dump()}
        ),
        source=source,
        blob=source.sha256,
    )
    dep = p.Dependency(
        schema_version=1,
        revision_id=rev.revision_id,
        extraction_id=p.extraction_id("synthetic"),
        definition="synthetic",
    )
    text = "alpha beta gamma delta epsilon"
    block = p.Block(
        schema_version=1,
        block_id="b",
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        order=0,
        kind="text",
        anchor="page 1",
        text=text,
        text_sha256=hashlib.sha256(text.encode()).hexdigest(),
        origin="native",
    )
    registry = p.Registry((rev,), (dep,), (block,))
    first = p.SourceFragment(
        schema_version=1, kind="source", block_id="b", start=0, end=5, copied_text=text[0:5]
    )
    second = p.SourceFragment(
        schema_version=1, kind="source", block_id="b", start=6, end=26, copied_text=text[6:26]
    )
    separator = p.Separator(schema_version=1, kind="separator", text=" / ")
    chunk_text = first.copied_text + separator.text + second.copied_text
    chunk = p.Chunk(
        schema_version=1,
        chunk_id="temporary",
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        policy_id=p.policy_id("fixture"),
        fragments=(first, separator, second),
        text=chunk_text,
        text_sha256=hashlib.sha256(chunk_text.encode()).hexdigest(),
    )
    chunk = chunk.model_copy(update={"chunk_id": p.chunk_id(chunk)})
    registry.bind_chunk(chunk)  # the real gate admits ordered same-block fragments
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", chunk.chunk_id)
    target = {
        "chunk_id": chunk.chunk_id,
        "target_text_sha256": chunk.text_sha256,
        "fragments": [
            {
                "block_id": first.block_id,
                "start": first.start,
                "end": first.end,
                "text_sha256": hashlib.sha256(first.copied_text.encode()).hexdigest(),
            },
            {
                "block_id": second.block_id,
                "start": second.start,
                "end": second.end,
                "text_sha256": hashlib.sha256(second.copied_text.encode()).hexdigest(),
            },
        ],
    }
    pl = plan(targets=[target])
    spec = jobs.make_spec(wire(pl))
    assert spec.inputs[2].ref == canonical_generation_fp(pl, target)
    assert jobs.plan_generation_fingerprints(pl) == (canonical_generation_fp(pl, target),)


def test_matching_reuse_converges_one_artifact(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as handle:
        envelope, rev = handle.read()
        assert envelope["events"][0]["state"]["status"] == "PENDING"
        assert envelope["outputs"] == []
        job = handle.spec.job_id
        owner = handle.owner_id
        t = 10000000000000
        generation_fp = jobs.plan_generation_fingerprints(handle.plan)[0]
        chunk_id = handle.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        out = locator(publish(store, metadata, [payload]), metadata)
        _, rev = handle.append(state(job, "CLAIMED", owner, "attempt1"), None, rev)
        _, rev = handle.append(state(job, "RUNNING", owner, "attempt1"), None, rev)
        failed = attempt_record(
            job, "attempt1", "RETRYABLE_FAILED", t, t, diagnostic="SYNTHETIC_RETRY"
        )
        _, rev = handle.append(state(job, "RETRYABLE_FAILED", None, "attempt1"), failed, rev)
        _, rev = handle.append(state(job, "PENDING", None, "attempt1"), None, rev)
        _, rev = handle.append(state(job, "CLAIMED", owner, "attempt2"), None, rev)
        # The compatible second attempt publishes the same artifact bytes.
        container2 = publish(store, metadata, [payload])
        assert container2 == out["ref"][7:]
        _, rev = handle.append(
            state(job, "RUNNING", owner, "attempt2"),
            None,
            rev,
            store=store,
            metadata_bytes=metadata,
            container_id=container2,
        )
        envelope, rev = handle.read()
        assert [e["attempt_id"] for e in envelope["outputs"]] == ["attempt2"]
        assert envelope["outputs"][0]["output"] == out  # the durable locator
        done = attempt_record(job, "attempt2", "COMPLETE", t, t, output=out)
        handle.append(
            state(job, "COMPLETE", None, "attempt2", output=out),
            done,
            rev,
            store=store,
            metadata_bytes=metadata,
        )
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        assert second.owner_id != owner
        envelope, _ = second.read()
        assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
        verified = second.verified_output(store)
        assert verified == records.admit(records.OutputRef, out)
        assert verified.availability == "verified"
        assert publish(store, metadata, [payload]) == out["ref"][7:]
    store.close()


def test_parent_or_prompt_identity_invalidation(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    payload = b"synthetic context for the target chunk"
    t = 10000000000000
    pl_a = plan()
    pl_b = plan(template_id="other-template")
    assert jobs.make_spec(wire(pl_a)).job_id != jobs.make_spec(wire(pl_b)).job_id
    fp_a = jobs.plan_generation_fingerprints(pl_a)[0]
    fp_b = jobs.plan_generation_fingerprints(pl_b)[0]
    assert fp_a != fp_b
    with jobs.AnnotationJournal(tmp_path).own(wire(pl_a)) as first:
        envelope, rev = first.read()
        job_a = first.spec.job_id
        owner = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata_a = output_metadata(job_a, [result(chunk_id, fp_a, payload)])
        container = publish(store, metadata_a, [payload])
        out_a = locator(container, metadata_a)
        _, rev = first.append(state(job_a, "CLAIMED", owner, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job_a, "RUNNING", owner, "attempt1", timestamp=t0), None, rev)
        first.attach_running_locator(
            rev,
            raw_state(wire(first.read()[0]["events"][-1]["state"])),
            store=store,
            metadata_bytes=metadata_a,
            container_id=container,
        )
    # A different generation identity cannot publish or finalize on artifact A.
    with jobs.AnnotationJournal(tmp_path).own(wire(pl_b)) as second:
        job_b = second.spec.job_id
        owner_b = second.owner_id
        _, rev_b = second.append(
            state(job_b, "CLAIMED", owner_b, "attempt1"), None, second.read()[1]
        )
        with pytest.raises(jobs.JobError) as publish_err:
            second.append(
                state(job_b, "RUNNING", owner_b, "attempt1"),
                None,
                rev_b,
                store=store,
                metadata_bytes=metadata_a,
                container_id=container,
            )
        assert publish_err.value.classification == "unverified"
        assert second.read()[1] == rev_b  # the journal is unchanged
    # A different policy carries the equal generation identity but a distinct
    # job identity: plan A's artifact is unverified there on attach and on
    # completion, and each refusal leaves the journal unchanged.
    pl_c = plan(policy=H("9"))
    assert jobs.plan_generation_fingerprints(pl_c)[0] == fp_a
    with jobs.AnnotationJournal(tmp_path).own(wire(pl_c)) as policy_other:
        job_c = policy_other.spec.job_id
        owner_c = policy_other.owner_id
        assert job_c != job_a
        envelope_p, rev_p = policy_other.append(
            state(job_c, "CLAIMED", owner_c, "attempt1"), None, policy_other.read()[1]
        )
        envelope_p, rev_p = policy_other.append(
            state(job_c, "RUNNING", owner_c, "attempt1"), None, rev_p
        )
        running_p = raw_state(wire(envelope_p["events"][-1]["state"]))
        with pytest.raises(jobs.JobError) as attach_err:
            policy_other.attach_running_locator(
                rev_p,
                running_p,
                store=store,
                metadata_bytes=metadata_a,
                container_id=container,
            )
        assert attach_err.value.classification == "unverified"
        assert policy_other.read()[1] == rev_p
        complete_c = attempt_record(job_c, "attempt1", "COMPLETE", t, t, output=out_a)
        with pytest.raises(jobs.JobError) as complete_err:
            policy_other.append(
                state(job_c, "COMPLETE", None, "attempt1", timestamp=t, output=out_a),
                complete_c,
                rev_p,
                store=store,
                metadata_bytes=metadata_a,
            )
        assert complete_err.value.classification == "unverified"
        assert policy_other.read()[1] == rev_p
    # Identity A finalizes on its own artifact: the fresh owner must use the
    # explicit repair path for the predecessor's RUNNING.
    with jobs.AnnotationJournal(tmp_path).own(wire(pl_a)) as resumed:
        envelope, rev_d = resumed.read()
        running = envelope["events"][-1]["state"]
        assert running["status"] == "RUNNING"
        epoch = hashlib.sha256(b"identity-epoch").hexdigest()

        def stable(plan_bytes, stage):
            return epoch

        repaired = resumed.repair_running_output(
            rev_d, raw_state(wire(running)), store=store, validate_current=stable
        )
        assert repaired.output == records.admit(records.OutputRef, out_a)
        assert resumed.verified_output(store) == records.admit(records.OutputRef, out_a)
    store.close()


def test_second_owner_refused_while_held(tmp_path):
    tmp_path.chmod(0o700)
    p_bytes = wire(plan())
    with jobs.AnnotationJournal(tmp_path).own(p_bytes):
        with pytest.raises(jobs.JobError):
            with jobs.AnnotationJournal(tmp_path).own(p_bytes):
                pass


def test_attach_running_locator_lifecycle(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with pytest.raises(KeyboardInterrupt) as interrupted:
        with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
            envelope, rev = first.read()
            job = first.spec.job_id
            owner1 = first.owner_id
            t0 = envelope["events"][0]["state"]["updated_ms"]
            generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
            chunk_id = first.plan["targets"][0]["chunk_id"]
            metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
            _, rev = first.append(
                state(job, "CLAIMED", owner1, "attempt1", timestamp=t0), None, rev
            )
            _, rev = first.append(
                state(job, "RUNNING", owner1, "attempt1", timestamp=t0), None, rev
            )
            envelope, rev = first.read()
            running = envelope["events"][-1]["state"]
            events_before = list(envelope["events"])
            # The artifact is published after the RUNNING transition; the
            # attach records the durable locator on the unchanged RUNNING.
            container = publish(store, metadata, [payload])
            out = locator(container, metadata)
            first.attach_running_locator(
                rev,
                raw_state(wire(running)),
                store=store,
                metadata_bytes=metadata,
                container_id=container,
            )
            envelope, rev = first.read()
            assert envelope["events"] == events_before  # the events are unchanged
            assert [e["attempt_id"] for e in envelope["outputs"]] == ["attempt1"]
            assert envelope["outputs"][0]["output"] == out
            raise KeyboardInterrupt("owner interrupted")
    assert interrupted.value.args == ("owner interrupted",)
    store.close()
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        owner2 = second.owner_id
        assert owner2 != owner1
        envelope, rev2 = second.read()
        running = envelope["events"][-1]["state"]
        assert running["status"] == "RUNNING"
        # The new owner derives the expectation and the locator from durable
        # reads only.
        running_raw = raw_state(wire(running))
        assert envelope["outputs"][0]["output"] == out
        store = derived_store.Store(tmp_path / "store")
        epoch = hashlib.sha256(b"attach-epoch").hexdigest()

        def stable(plan_bytes, stage):
            return epoch

        repaired = second.repair_running_output(
            rev2, running_raw, store=store, validate_current=stable
        )
        assert repaired.output == records.admit(records.OutputRef, out)
        assert second.verified_output(store) == records.admit(records.OutputRef, out)
        store.close()
    # A publication that never reached the attach stays uncertain across a
    # reopen: the repair refuses missing although the artifact exists.
    p_uncertain = wire(plan(parent_view_fingerprint=H("8")))
    store_u = make_store(tmp_path, "uncertain")
    with pytest.raises(KeyboardInterrupt):
        with jobs.AnnotationJournal(tmp_path).own(p_uncertain) as predecessor:
            envelope, rev = predecessor.read()
            job_u = predecessor.spec.job_id
            owner_u = predecessor.owner_id
            t0 = envelope["events"][0]["state"]["updated_ms"]
            generation_fp = jobs.plan_generation_fingerprints(predecessor.plan)[0]
            chunk_id = predecessor.plan["targets"][0]["chunk_id"]
            metadata_u = output_metadata(job_u, [result(chunk_id, generation_fp, payload)])
            _, rev = predecessor.append(
                state(job_u, "CLAIMED", owner_u, "attempt1", timestamp=t0), None, rev
            )
            _, rev = predecessor.append(
                state(job_u, "RUNNING", owner_u, "attempt1", timestamp=t0), None, rev
            )
            publish(store_u, metadata_u, [payload])  # published, never attached
            raise KeyboardInterrupt("predecessor lost")
    store_u.close()
    with jobs.AnnotationJournal(tmp_path).own(p_uncertain) as successor:
        envelope, rev_s = successor.read()
        running_raw = raw_state(wire(envelope["events"][-1]["state"]))
        store_u = derived_store.Store(tmp_path / "uncertain")
        epoch_u = hashlib.sha256(b"uncertain-epoch").hexdigest()

        def stable_u(plan_bytes, stage):
            return epoch_u

        with pytest.raises(jobs.JobError) as missing_err:
            successor.repair_running_output(
                rev_s, running_raw, store=store_u, validate_current=stable_u
            )
        assert missing_err.value.classification == "missing"
        store_u.close()


def test_repair_stale_running_with_verified_output(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner1 = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        _, rev = first.append(state(job, "CLAIMED", owner1, "attempt1", timestamp=t0), None, rev)
        claimed_raw = raw_state(wire(first.read()[0]["events"][-1]["state"]))
        _, rev = first.append(state(job, "RUNNING", owner1, "attempt1", timestamp=t0), None, rev)
        # The artifact is published after the RUNNING transition and the
        # durable locator is attached before the owner exits.
        container = publish(store, metadata, [payload])
        out = locator(container, metadata)
        envelope, rev = first.read()
        first.attach_running_locator(
            rev,
            raw_state(wire(envelope["events"][-1]["state"])),
            store=store,
            metadata_bytes=metadata,
            container_id=container,
        )
        running_raw = raw_state(wire(first.read()[0]["events"][-1]["state"]))
    store.close()
    epoch = hashlib.sha256(b"stable-artifact-epoch").hexdigest()

    def stable(plan_bytes, stage):
        return epoch

    store = derived_store.Store(tmp_path / "store")
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        owner2 = second.owner_id
        assert owner2 != owner1
        envelope, rev2 = second.read()
        assert envelope["events"][-1]["state"]["status"] == "RUNNING"
        assert envelope["outputs"][0]["output"] == out  # the retained locator
        with pytest.raises(jobs.JobError):
            second.repair_running_output(
                "0" * 64, running_raw, store=store, validate_current=stable
            )
        assert second.read()[1] == rev2
        with pytest.raises(jobs.JobError):
            second.repair_running_output(rev2, b"{}", store=store, validate_current=stable)
        assert second.read()[1] == rev2
        with pytest.raises(jobs.JobError):
            second.repair_running_output(rev2, claimed_raw, store=store, validate_current=stable)
        assert second.read()[1] == rev2
        changing = {"n": 0}

        def unstable(plan_bytes, stage):
            changing["n"] += 1
            return epoch if changing["n"] % 2 == 1 else "f" * 64

        with pytest.raises(jobs.JobError):
            second.repair_running_output(rev2, running_raw, store=store, validate_current=unstable)
        assert second.read()[1] == rev2
        repaired = second.repair_running_output(
            rev2, running_raw, store=store, validate_current=stable
        )
        assert repaired.output == records.admit(records.OutputRef, out)
        assert repaired.old_owner_id == owner1
        assert repaired.repair_owner_id == owner2
        assert second.verified_output(store) == records.admit(records.OutputRef, out)
    store.close()


def test_durable_locator_missing_unavailable_unverified(tmp_path):
    tmp_path.chmod(0o700)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    epoch = hashlib.sha256(b"locator-epoch").hexdigest()

    def stable(plan_bytes, stage):
        return epoch

    # Missing locator: the predecessor crashed before the attach.
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner1 = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        _, rev = first.append(state(job, "CLAIMED", owner1, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner1, "attempt1", timestamp=t0), None, rev)
        envelope, rev = first.read()
        running_raw = raw_state(wire(envelope["events"][-1]["state"]))
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        with pytest.raises(jobs.JobError) as missing_err:
            second.repair_running_output(
                second.read()[1],
                running_raw,
                store=make_store(tmp_path, "empty"),
                validate_current=stable,
            )
        assert missing_err.value.classification == "missing"
    # The locator is durable; unverified and unavailable are distinct refusals.
    p2 = wire(plan(parent_view_fingerprint=H("8")))
    known = make_store(tmp_path, "known")
    with jobs.AnnotationJournal(tmp_path).own(p2) as predecessor:
        envelope, rev = predecessor.read()
        job = predecessor.spec.job_id
        owner = predecessor.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        generation_fp = jobs.plan_generation_fingerprints(predecessor.plan)[0]
        chunk_id = predecessor.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        _, rev = predecessor.append(
            state(job, "CLAIMED", owner, "attempt1", timestamp=t0), None, rev
        )
        _, rev = predecessor.append(
            state(job, "RUNNING", owner, "attempt1", timestamp=t0), None, rev
        )
        foreign_job = plan(parent_view_fingerprint=H("8"), template_id="other-template")
        fp_f = jobs.plan_generation_fingerprints(foreign_job)[0]
        foreign_chunk = foreign_job["targets"][0]["chunk_id"]
        foreign_meta = output_metadata(
            jobs.make_spec(wire(foreign_job)).job_id,
            [result(foreign_chunk, fp_f, payload)],
        )
        foreign_container = publish(known, foreign_meta, [payload])
        # Unverified: the container exists but does not bind to this job.
        with pytest.raises(jobs.JobError) as unverified_err:
            predecessor.attach_running_locator(
                rev,
                raw_state(wire(predecessor.read()[0]["events"][-1]["state"])),
                store=known,
                metadata_bytes=foreign_meta,
                container_id=foreign_container,
            )
        assert unverified_err.value.classification == "unverified"
        assert predecessor.read()[1] == rev
        container = publish(known, metadata, [payload])
        out = locator(container, metadata)
        predecessor.attach_running_locator(
            rev,
            raw_state(wire(predecessor.read()[0]["events"][-1]["state"])),
            store=known,
            metadata_bytes=metadata,
            container_id=container,
        )
    with jobs.AnnotationJournal(tmp_path).own(p2) as next_owner:
        envelope_n, rev_n = next_owner.read()
        running_raw = raw_state(wire(envelope_n["events"][-1]["state"]))
        # Unavailable: the store cannot produce the retained container.
        with pytest.raises(jobs.JobError) as unavailable_err:
            next_owner.repair_running_output(
                next_owner.read()[1],
                running_raw,
                store=make_store(tmp_path, "empty2"),
                validate_current=stable,
            )
        assert unavailable_err.value.classification == "unavailable"
        assert next_owner.read()[1] == rev_n
        # The same durable locator verifies on the store that holds the artifact.
        assert next_owner.repair_running_output(
            next_owner.read()[1], running_raw, store=known, validate_current=stable
        ).output == records.admit(records.OutputRef, out)
    known.close()


def test_cross_owner_complete_append_refused(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner1 = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        _, rev = first.append(state(job, "CLAIMED", owner1, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner1, "attempt1", timestamp=t0), None, rev)
        container = publish(store, metadata, [payload])
        out = locator(container, metadata)
        envelope, rev = first.read()
        first.attach_running_locator(
            rev,
            raw_state(wire(envelope["events"][-1]["state"])),
            store=store,
            metadata_bytes=metadata,
            container_id=container,
        )
        envelope, rev = first.read()
        running_raw = raw_state(wire(envelope["events"][-1]["state"]))
    store.close()
    epoch = hashlib.sha256(b"cross-owner-epoch").hexdigest()

    def stable(plan_bytes, stage):
        return epoch

    store = derived_store.Store(tmp_path / "store")
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        done = attempt_record(job, "attempt1", "COMPLETE", t0, t0, output=out)
        with pytest.raises(jobs.JobError):
            second.append(
                state(job, "COMPLETE", None, "attempt1", timestamp=t0, output=out),
                done,
                second.read()[1],
                store=store,
                metadata_bytes=metadata,
            )
        assert second.read()[1] == rev  # the journal is unchanged
        repaired = second.repair_running_output(
            second.read()[1], running_raw, store=store, validate_current=stable
        )
        assert repaired.output == records.admit(records.OutputRef, out)
    store.close()


def test_interrupted_publication_preserves_running(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner1 = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        _, rev = first.append(state(job, "CLAIMED", owner1, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner1, "attempt1", timestamp=t0), None, rev)
        container = publish(store, metadata, [payload])
        out = locator(container, metadata)
        envelope, rev = first.read()
        first.attach_running_locator(
            rev,
            raw_state(wire(envelope["events"][-1]["state"])),
            store=store,
            metadata_bytes=metadata,
            container_id=container,
        )
        # The completion never lands: the owner exits with the job still RUNNING.
    store.close()
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        envelope, rev2 = second.read()
        running = envelope["events"][-1]["state"]
        assert running["status"] == "RUNNING"
        assert running["owner_id"] == owner1
        assert running["attempt_id"] == "attempt1"
        assert [e["output"] for e in envelope["outputs"]] == [out]  # durable locator survived
        store = derived_store.Store(tmp_path / "store")
        epoch = hashlib.sha256(b"interrupted-epoch").hexdigest()

        def stable(plan_bytes, stage):
            return epoch

        repaired = second.repair_running_output(
            rev2, raw_state(wire(running)), store=store, validate_current=stable
        )
        assert repaired.output == records.admit(records.OutputRef, out)
        assert repaired.execution_origin == "SUPPLIED_UNVERIFIED"
        assert repaired.materialization == "REPAIRED_VALID_OUTPUT"
        store.close()


def test_complete_missing_or_mismatched_output_is_recovery_error(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    payload = b"synthetic context for the target chunk"
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner = first.owner_id
        t = 10000000000000
        generation_fp = jobs.plan_generation_fingerprints(first.plan)[0]
        chunk_id = first.plan["targets"][0]["chunk_id"]
        metadata = output_metadata(job, [result(chunk_id, generation_fp, payload)])
        _, rev = first.append(state(job, "CLAIMED", owner, "attempt1"), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner, "attempt1"), None, rev)
        envelope, rev = first.read()
        # Missing: the claimed ref does not exist in the store and the attempt
        # carries no retained locator.
        missing = locator("f" * 64, metadata)
        with pytest.raises(jobs.JobError) as missing_err:
            first.append(
                state(job, "COMPLETE", None, "attempt1", output=missing),
                attempt_record(job, "attempt1", "COMPLETE", t, t, output=missing),
                rev,
                store=store,
                metadata_bytes=metadata,
            )
        assert missing_err.value.classification == "unavailable"
        # Mismatch: the container holds different metadata bytes.
        other = output_metadata(job, [result(chunk_id, generation_fp, b"other payload")])
        container = publish(store, other, [b"other payload"])
        mismatched = locator(container, metadata)
        with pytest.raises(jobs.JobError) as mismatched_err:
            first.append(
                state(job, "COMPLETE", None, "attempt1", output=mismatched),
                attempt_record(job, "attempt1", "COMPLETE", t, t, output=mismatched),
                rev,
                store=store,
                metadata_bytes=metadata,
            )
        assert mismatched_err.value.classification == "unverified"
        envelope, rev = first.read()
        assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    store.close()


def test_uncertain_attempt_preserved(tmp_path):
    tmp_path.chmod(0o700)
    store = make_store(tmp_path)
    p_bytes = wire(plan())
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as first:
        envelope, rev = first.read()
        job = first.spec.job_id
        owner = first.owner_id
        t0 = envelope["events"][0]["state"]["updated_ms"]
        _, rev = first.append(state(job, "CLAIMED", owner, "attempt1", timestamp=t0), None, rev)
        _, rev = first.append(state(job, "RUNNING", owner, "attempt1", timestamp=t0), None, rev)
        envelope, rev = first.read()
        uncertain = attempt_record(
            job,
            "attempt1",
            "UNKNOWN_COMPLETION",
            t0,
            t0,
            diagnostic="COMPLETION_UNKNOWN",
            request_id="req-1",
        )
        first.append(
            state(job, "UNKNOWN_COMPLETION", None, "attempt1", timestamp=t0), uncertain, rev
        )
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as second:
        envelope, rev2 = second.read()
        final = envelope["events"][-1]["state"]
        assert final["status"] == "UNKNOWN_COMPLETION"
        assert final["attempt_id"] == "attempt1"
        assert envelope["outputs"] == []  # no verified output was recorded

        def stable(plan_bytes, stage):
            return "e" * 64

        # A terminal uncertain attempt cannot be repaired from a stale RUNNING.
        with pytest.raises(jobs.JobError):
            second.repair_running_output(
                rev2, raw_state(wire(final)), store=store, validate_current=stable
            )
    store.close()


def test_exit_preserves_first_interruption(tmp_path, monkeypatch):
    tmp_path.chmod(0o700)
    p_bytes = wire(plan())
    with pytest.raises(KeyboardInterrupt) as interrupted:
        with jobs.AnnotationJournal(tmp_path).own(p_bytes) as handle:
            job = handle.spec.job_id
            envelope, rev = handle.read()
            handle.append(state(job, "CLAIMED", handle.owner_id, "attempt1"), None, rev)

            def cleanup_fault(self):
                raise KeyboardInterrupt("cleanup")

            monkeypatch.setattr(type(handle.lease), "close", cleanup_fault)
            raise KeyboardInterrupt("body")
    assert interrupted.value.args == ("body",)
    assert "journal cleanup failed" in "".join(interrupted.value.__notes__)


def test_creator_thread_owner_rule(tmp_path):
    tmp_path.chmod(0o700)
    p_bytes = wire(plan())
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as handle:
        job = handle.spec.job_id
        seen = {}
        claim = state(job, "CLAIMED", handle.owner_id, "a1")

        def foreign_read():
            try:
                handle.read()
            except jobs.JobError:
                seen["read"] = "refused"

        def foreign_append():
            try:
                handle.append(claim, None, "0" * 64)
            except jobs.JobError:
                seen["append"] = "refused"

        for worker in (foreign_read, foreign_append):
            thread = threading.Thread(target=worker)
            thread.start()
            thread.join()
        assert seen == {"read": "refused", "append": "refused"}
        # The creator thread keeps the live owner.
        envelope, rev = handle.read()
        assert envelope["events"][0]["state"]["status"] == "PENDING"
        assert rev


def test_journal_file_boundaries(tmp_path):
    tmp_path.chmod(0o700)
    p_bytes = wire(plan())
    with jobs.AnnotationJournal(tmp_path).own(p_bytes) as handle:
        name = tmp_path / "annotation_job_journals" / handle.spec.job_id[7:]
        data = name.read_bytes()
        name.write_bytes(data[:-1])
        with pytest.raises(jobs.JobError):
            handle.read()
        name.write_bytes(data)
        name.unlink()
        os.symlink(tmp_path / "elsewhere", name)
        with pytest.raises(jobs.JobError):
            handle.read()
        os.unlink(name)
        name.write_bytes(data)
    with pytest.raises(jobs.JobError):
        handle.read()  # the closed handle is refused
