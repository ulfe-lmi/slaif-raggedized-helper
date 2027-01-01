"""Installed native PDF comparison and target discovery over authored fixtures.

The digest binds verified native evidence. Job preparation still requires
operator inputs and independent grants, and performs no inference.
"""

from dataclasses import asdict
import json
import re
import shutil
import subprocess
from time import monotonic

import pytest

from slaif_raggedized_helper.ingestion_profile import load_profile
from slaif_raggedized_helper.private_online_serving_document_job import (
    ServingDocumentJobRefused,
    prepare_serving_document_job,
)
from test_contextualization_native_page_inputs import (
    GRANTS,
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    pdf_stores,  # noqa: F401 - dependency of pinned_pdf
    pinned_pdf,  # noqa: F401 - independently computed native_page_pin
    publish_pdf,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_parent_request_seam_composition import SAMPLING
from test_pdf_extraction_composition import visual_pdf


def _write_profile(path, profile):
    def artifact(definition):
        return dict(
            artifact=str(definition.artifact), sha256=definition.sha256,
            backend_version=definition.backend_version, model_revision=definition.model_revision,
            preprocessing=definition.preprocessing,
        )

    path.write_text(json.dumps(dict(
        schema_version=1,
        native_runtime=dict(
            root=str(profile.native_runtime.root), packages=str(profile.native_runtime.packages),
            python=profile.native_runtime.python,
        ),
        bge=artifact(profile.bge_body),
        reranker=artifact(profile.reranker_pair),
        pdf_runtime=dict(
            runtime_dir=str(profile.pdf_runtime.runtime_dir),
            packages_dir=str(profile.pdf_runtime.packages_dir),
        ),
        chunk_policy=asdict(profile.chunk_policy),
    )), encoding="utf-8")


@pytest.fixture(scope="module")
def comparison_inputs(pinned_pdf, pdf_stores, tmp_path_factory):  # noqa: F811
    profile_path = tmp_path_factory.mktemp("comparison-profile") / "profile.json"
    profile = pdf_stores[3]
    _write_profile(profile_path, profile)
    (original, derived, bundle_id, target), verified, expected_pin = pinned_pdf
    partial_args, partial = publish_pdf(pdf_stores, visual_pdf("vector"))
    return (original, derived, bundle_id, target, verified, expected_pin,
            partial_args[2], partial, profile_path, profile)


def _prepare(original, derived, bundle_id, target, pin):
    return prepare_serving_document_job(
        original, derived, bundle_id, target, grants=GRANTS, restrictions=None,
        model=MODEL_ROUTE, sampling=SAMPLING, output_reserve=SAMPLING.max_output_tokens,
        policy=POLICY, end=monotonic() + 25.0, native_page_sha256=pin,
    )


def test_native_chunk_comparison_setup(comparison_inputs):
    (original, derived, bundle_id, target, verified, pin,
     _, partial, profile_path, profile) = comparison_inputs
    assert load_profile(str(profile_path)) == profile
    assert verified.pages == ((1, "native_text"), (2, "native_text"))
    assert verified.revision.source.title and verified.revision.source.version
    assert partial.status == "partial_visual_needed" and partial.chunks
    assert re.fullmatch(r"[0-9a-f]{64}", pin)
    result = _prepare(original, derived, bundle_id, target, pin)
    assert result.inputs.target == verified.chunks[0]
    assert result.inputs.native_page.native_page_sha256 == pin


def test_installed_native_chunk_comparison_to_job(comparison_inputs, tmp_path):
    (original, derived, bundle_id, _, verified, expected_pin,
     partial_id, _, profile_path, _) = comparison_inputs
    executable = shutil.which("raggedized")
    assert executable is not None, "the joint proof requires the installed console script"

    def invoke(command, ident, *options, originals=original):
        return subprocess.run(
            [executable, "chunk", command, "--original-store", str(originals),
             "--derived-store", derived, "--bundle", ident, *map(str, options)],
            capture_output=True, timeout=40, check=False,
        )

    targets = invoke("targets", bundle_id, "--limit", 1)
    assert targets.returncode == 0 and targets.stderr == b""
    target, = json.loads(targets.stdout)["chunk_ids"]
    assert target == verified.chunks[0].chunk_id

    comparison = invoke("verify-pdf", bundle_id, "--profile", profile_path)
    assert comparison.returncode == 0 and comparison.stderr == b""
    payload = json.loads(comparison.stdout)
    assert payload == {"bundle_id": bundle_id, "native_page_sha256": expected_pin}
    pin = payload["native_page_sha256"]
    result = _prepare(original, derived, bundle_id, target, pin)
    assert result.inputs.target == verified.chunks[0]
    assert result.inputs.scope == verified.scope and result.inputs.grants is GRANTS
    assert result.inputs.native_page.native_page_sha256 == pin
    assert len(json.loads(result.plan.plan_bytes)["targets"]) == 1

    changed_pin = ("1" if pin[0] == "0" else "0") + pin[1:]
    with pytest.raises(ServingDocumentJobRefused, match="^private serving document job refused$"):
        _prepare(original, derived, bundle_id, target, changed_pin)

    mismatch = tmp_path / "synthetic-changed-original"
    shutil.copytree(original, mismatch)
    blob = mismatch / "blobs" / verified.revision.blob
    blob.chmod(0o600)
    body = blob.read_bytes()
    blob.write_bytes(body[:-1] + bytes([body[-1] ^ 1]))
    for failed in (
        invoke("verify-pdf", partial_id, "--profile", profile_path),
        invoke("verify-pdf", bundle_id, "--profile", profile_path, originals=mismatch),
    ):
        assert failed.returncode == 1 and failed.stderr == b""
        assert json.loads(failed.stdout) == {"error": "ingestion_failed"}
