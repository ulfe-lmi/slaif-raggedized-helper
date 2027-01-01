"""One private prepare job over checked synthetic originals and real stores."""

import json
import socket
import time
from dataclasses import FrozenInstanceError

import pytest

from slaif_raggedized_helper import context_worker
from slaif_raggedized_helper import ingestion_store
from slaif_raggedized_helper import private_online_serving_document_job as document
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_bundle_inputs import GRANTS_OK, fd_count, namespace
from test_contextualization_bundle_inputs import fixture as publish_text
from test_contextualization_native_page_inputs import (
    GRANTS as PDF_GRANTS,
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    no_pdf_work,
    pdf_stores,  # noqa: F401 - dependency of pinned_pdf
    pinned_pdf,  # noqa: F401 - independently compared original
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_parent_request_seam_composition import SAMPLING, TEMPLATE_ID, make_builder

RUNTIME = fingerprint({"kind": "owned document preparation runtime"})


@pytest.fixture
def text_input(tmp_path):
    original, derived, bundle_id, revision, extracted, produced = publish_text(tmp_path)
    target = produced.chunks[1]
    return (original, derived, bundle_id, target.chunk_id), revision, extracted, target


def prepare(args, **overrides):
    options = dict(
        grants=GRANTS_OK,
        restrictions=None,
        model=MODEL_ROUTE,
        sampling=SAMPLING,
        output_reserve=SAMPLING.max_output_tokens,
        policy=POLICY,
        end=time.monotonic() + 25.0,
    )
    options.update(overrides)
    return document.prepare_serving_document_job(*args, **options)


def assert_refused(args, **options):
    with pytest.raises(
        document.ServingDocumentJobRefused, match="^private serving document job refused$"
    ) as failure:
        prepare(args, **options)
    assert failure.value.__cause__ is None
    assert failure.value.__context__ is None


def independent_plan(revision, dependency, blocks, target, grants, restrictions, runtime):
    registry = provenance.Registry((revision,), (dependency,), blocks)
    builder = make_builder(
        registry, grants=grants, restrictions=restrictions, model=MODEL_ROUTE,
        deadline_seconds=1.0,
    )
    request = builder.build_request(revision.revision_id, dependency.extraction_id, blocks, target)
    return build_job_plan(request, target, template_id=TEMPLATE_ID, policy=POLICY, runtime=runtime)


@pytest.mark.parametrize("media", ["text", "pdf"])
def test_real_document_prepares_exact_one_target_plan(media, request, monkeypatch):
    if media == "text":
        args, revision, extracted, target = request.getfixturevalue("text_input")
        dependency, blocks = extracted.dependency, extracted.blocks
        grants, pin, runtime = GRANTS_OK, None, RUNTIME
    else:
        args, verified, pin = request.getfixturevalue("pinned_pdf")
        revision, dependency, blocks = verified.revision, verified.dependency, verified.blocks
        target = verified.chunks[0]
        grants, runtime = PDF_GRANTS, None

    restrictions = provenance.Restrictions(schema_version=1, versions=("v1",))
    expected = independent_plan(revision, dependency, blocks, target, grants, restrictions, runtime)
    before = tuple(namespace(root) for root in args[:2])
    fds = fd_count()
    no_pdf_work(monkeypatch)

    def unexpected_transport(*args, **kwargs):
        pytest.fail("the preparation test reached transport")

    monkeypatch.setattr(socket.socket, "connect", unexpected_transport)
    monkeypatch.setattr(socket.socket, "connect_ex", unexpected_transport)
    rebuild = document.commands.rebuild_command
    observed = []

    def observe_admission(inputs, plan_bytes, **kwargs):
        builder = rebuild(inputs, plan_bytes, **kwargs)
        observed.append((inputs, plan_bytes, kwargs, builder))
        return builder

    monkeypatch.setattr(document.commands, "rebuild_command", observe_admission)
    end = time.monotonic() + 25.0
    options = dict(
        grants=grants, restrictions=restrictions, native_page_sha256=pin, runtime=runtime,
    )
    result = prepare(args, end=end, **options)
    again = prepare(args, **options)
    assert result.plan == again.plan == expected
    assert result.inputs.revision == revision and result.inputs.dependency == dependency
    assert result.inputs.blocks == blocks and result.inputs.target == target
    assert result.inputs.grants is grants and result.inputs.restrictions is restrictions
    assert result.inputs.scope == result.inputs.registry.bind_chunk(target)
    assert len(observed) == 2
    inputs, plan_bytes, declarations, builder = observed[0]
    assert inputs is result.inputs and plan_bytes is result.plan.plan_bytes
    assert builder is result.builder
    assert declarations["end"] is end
    assert declarations["output_reserve"] == SAMPLING.max_output_tokens
    assert declarations["model"] is MODEL_ROUTE
    assert declarations["runtime"] == runtime and declarations["policy"] == POLICY
    binding = result.inputs.native_page
    if pin is None:
        assert binding is None
    else:
        assert binding.native_page_sha256 == pin and binding.target == target
        assert [(block.page_ref, block.text) for block in blocks] == [
            ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
        ]
    assert builder._native_page is binding
    wire = json.loads(result.plan.plan_bytes)
    assert wire["format"] == "annotation-job-plan-v2" and wire["purpose"] == "prepare"
    assert len(wire["targets"]) == 1
    assert wire["targets"][0]["chunk_id"] == target.chunk_id
    with pytest.raises(FrozenInstanceError):
        result.plan = again.plan
    assert result.plan.job_id not in repr(result)
    assert tuple(namespace(root) for root in args[:2]) == before
    assert fd_count() == fds


def test_scope_and_target_refusals_precede_request_construction(text_input, monkeypatch):
    args, *_ = text_input
    fds = fd_count()

    def unexpected_builder(*args, **kwargs):
        pytest.fail("the scope or target refusal reached request construction")

    monkeypatch.setattr(document, "ParentRequestBuilder", unexpected_builder)
    assert_refused(args, grants=GRANTS_OK.model_copy(update={"labels": ()}))
    assert_refused(args, restrictions=provenance.Restrictions(schema_version=1, versions=("v2",)))
    assert_refused((*args[:3], "sha256:" + "0" * 64))
    assert fd_count() == fds


def test_missing_or_different_native_pin_refuses(pinned_pdf, monkeypatch):  # noqa: F811
    args, _, pin = pinned_pdf
    different_pin = ("0" if pin[0] != "0" else "1") + pin[1:]
    no_pdf_work(monkeypatch)
    fds = fd_count()
    assert_refused(args, grants=PDF_GRANTS)
    assert_refused(args, grants=PDF_GRANTS, native_page_sha256=different_pin)
    assert fd_count() == fds


def test_valid_but_incompatible_reserve_refuses_in_reconstruction(text_input):
    args, *_ = text_input
    assert_refused(args, output_reserve=SAMPLING.max_output_tokens - 1)


def test_malformed_inputs_and_expired_or_excessive_allowance_precede_store_work(monkeypatch):
    def unexpected_open(*args, **kwargs):
        pytest.fail("the malformed input test reached a store")

    monkeypatch.setattr(OriginalStore, "_open_existing", unexpected_open)
    monkeypatch.setattr(Store, "_open_existing", unexpected_open)
    inputs = ("/owned/original", "/owned/derived", "a" * 64, "sha256:" + "b" * 64)
    for position, malformed in enumerate(("/owned/../original", "relative", "bad", "bad")):
        args = list(inputs)
        args[position] = malformed
        assert_refused(args)
    for options in (
        {"grants": GRANTS_OK.model_copy(update={"labels": (1,)})},
        {"restrictions": object()},
        {"native_page_sha256": "bad"},
        {"model": MODEL_ROUTE.model_copy(update={"name": ""})},
        {"sampling": object()},
        {"output_reserve": True},
        {"policy": "bad"},
        {"runtime": "bad"},
        {"end": float("inf")},
        {"end": float("nan")},
        {"end": time.monotonic() - 1.0},
        {"end": time.monotonic() + 31.0},
    ):
        assert_refused(inputs, **options)


def test_expiry_during_store_cleanup_refuses_before_build(text_input, monkeypatch):
    args, *_ = text_input
    end = time.monotonic() + 25.0
    fds = fd_count()
    original_close = OriginalStore.close
    derived_close = Store.close
    closed = []

    def close_original(store):
        original_close(store)
        closed.append("original")
        monkeypatch.setattr(document, "_now", lambda: end)

    def close_derived(store):
        derived_close(store)
        closed.append("derived")

    def unexpected_builder(*args, **kwargs):
        pytest.fail("the cleanup expiry test reached request construction")

    monkeypatch.setattr(OriginalStore, "close", close_original)
    monkeypatch.setattr(Store, "close", close_derived)
    monkeypatch.setattr(document, "ParentRequestBuilder", unexpected_builder)
    assert_refused(args, end=end)
    assert closed == ["derived", "original"]
    assert fd_count() == fds


def test_expiry_after_pure_admission_refuses(text_input, monkeypatch):
    args, *_ = text_input
    end = time.monotonic() + 25.0
    now = time.monotonic
    admit = context_worker._admit
    expired = False

    def observe_admission(*args, **kwargs):
        nonlocal expired
        result = admit(*args, **kwargs)
        expired = True
        return result

    monkeypatch.setattr(context_worker, "_admit", observe_admission)
    monkeypatch.setattr(document, "_now", lambda: end if expired else now())
    assert_refused(args, end=end)
    assert expired


def test_nonordinary_load_interruption_propagates_after_both_closes(text_input, monkeypatch):
    args, *_ = text_input
    fds = fd_count()
    marker = KeyboardInterrupt("synthetic non-authoritative interruption")
    original_close = OriginalStore.close
    derived_close = Store.close
    closed = []

    def interrupted_load(*args):
        raise marker

    def close_derived(store):
        derived_close(store)
        closed.append("derived")
        raise OSError("synthetic cleanup fault")

    def close_original(store):
        original_close(store)
        closed.append("original")

    monkeypatch.setattr(ingestion_store, "load", interrupted_load)
    monkeypatch.setattr(OriginalStore, "close", close_original)
    monkeypatch.setattr(Store, "close", close_derived)
    with pytest.raises(KeyboardInterrupt) as failure:
        prepare(args)
    assert failure.value is marker
    assert closed == ["derived", "original"]
    assert fd_count() == fds
