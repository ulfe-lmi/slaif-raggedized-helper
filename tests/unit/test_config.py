"""Strict configuration behavior: cross-field invariants, not type mirrors."""

from __future__ import annotations

import io
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from slaif_raggedized_helper import config as cfg

REPO_ROOT = Path(__file__).resolve().parents[2]


def base_config() -> dict:
    return {
        "schema_version": 1,
        "generator": {
            "route": {
                "base_url": "http://gateway.invalid/v1",
                "model": "Qwen3.8-27B-Q6",
                "api": "v1-responses",
                "timeout_seconds": 60,
            },
            "context_expected_tokens": 32768,
            "output_reserve_tokens": 1536,
            "deadline_seconds": 120,
            "max_inflight": 1,
        },
        "profiles": [
            {"name": "q", "purpose": "online_query_embedding", "device": "cpu", "dtype": "fp32"},
            {"name": "r", "purpose": "online_rerank", "device": "gpu", "dtype": "fp16"},
            {"name": "e", "purpose": "offline_embed", "device": "gpu", "dtype": "fp16"},
        ],
        "embedding": {"exclusive_offline_gpu": True, "store_dtype": "fp32"},
        "direct_generation": {"enabled": False},
        "secrets": {},
        "model_locks": [],
    }


def test_example_config_loads():
    config = cfg.load_config(REPO_ROOT / "config/examples/example-config.json")
    assert config.generator.route is not None
    assert config.generator.route.host == "gateway.invalid"


def test_unknown_field_rejected_at_every_level():
    data = base_config()
    data["unexpected_top"] = 1
    with pytest.raises(ValidationError, match="unexpected_top"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["generator"]["surprise"] = True
    with pytest.raises(ValidationError, match="surprise"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["profiles"][0]["gpu"] = True
    with pytest.raises(ValidationError, match="gpu"):
        cfg.RaggedizedConfig.model_validate(data)


@pytest.mark.parametrize(
    "field, value",
    [
        ("generator.deadline_seconds", float("inf")),
        ("generator.deadline_seconds", float("nan")),
        ("generator.route.timeout_seconds", float("inf")),
        ("generator.route.timeout_seconds", float("nan")),
        ("generator.context_expected_tokens", 0),
        ("generator.context_expected_tokens", -5),
        ("generator.output_reserve_tokens", 0),
        ("generator.max_inflight", 0),
    ],
)
def test_invalid_budgets_rejected(field, value):
    data = base_config()
    node = data
    parts = field.split(".")
    for part in parts[:-1]:
        node = node[part]
    node[parts[-1]] = value
    with pytest.raises(ValidationError):
        cfg.RaggedizedConfig.model_validate(data)


def test_nonpositive_timeout_rejected():
    data = base_config()
    data["generator"]["route"]["timeout_seconds"] = 0
    with pytest.raises(ValidationError):
        cfg.RaggedizedConfig.model_validate(data)


def test_output_reserve_must_fit_inside_context():
    data = base_config()
    data["generator"]["context_expected_tokens"] = 100
    data["generator"]["output_reserve_tokens"] = 200
    with pytest.raises(ValidationError, match="strictly smaller"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["generator"]["context_expected_tokens"] = 100
    data["generator"]["output_reserve_tokens"] = 100
    with pytest.raises(ValidationError, match="strictly smaller"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["generator"]["context_expected_tokens"] = 100
    data["generator"]["output_reserve_tokens"] = 99
    cfg.RaggedizedConfig.model_validate(data)


def test_stored_vectors_must_be_fp32():
    data = base_config()
    data["embedding"]["store_dtype"] = "fp16"
    with pytest.raises(ValidationError, match="FP32"):
        cfg.RaggedizedConfig.model_validate(data)
    data = base_config()
    data["embedding"]["store_dtype"] = "fp32"
    cfg.RaggedizedConfig.model_validate(data)


def test_route_url_query_credentials_refused():
    for base_url in (
        "http://gateway.invalid/v1?api_key=secret-value",
        "http://gateway.invalid/v1#token=secret-value",
    ):
        data = base_config()
        data["generator"]["route"]["base_url"] = base_url
        with pytest.raises(ValidationError, match="forbidden"):
            cfg.RaggedizedConfig.model_validate(data)


def test_offline_embed_allows_qualified_gpu_fp32_corpus_mode():
    data = base_config()
    data["profiles"] = [{"name": "e", "purpose": "offline_embed", "device": "gpu", "dtype": "fp32"}]
    cfg.RaggedizedConfig.model_validate(data)
    # but CPU offline embedding remains forbidden
    data["profiles"] = [{"name": "e", "purpose": "offline_embed", "device": "cpu", "dtype": "fp32"}]
    with pytest.raises(ValidationError, match="does not permit"):
        cfg.RaggedizedConfig.model_validate(data)


def test_env_secret_reference_uses_env_name_grammar():
    for name in ("9BAD", "has-dash", "with space", "SLAIF_GATEWAY_KEY/extra"):
        with pytest.raises(ValidationError, match="environment variable name"):
            cfg.SecretRef.model_validate({"kind": "env", "name": name})
    cfg.SecretRef.model_validate({"kind": "env", "name": "SLAIF_GATEWAY_KEY"})
    cfg.SecretRef.model_validate({"kind": "env", "name": "_A1"})
    # file references remain path-shaped
    cfg.SecretRef.model_validate({"kind": "file", "name": "/etc/slaif/key.pem"})


def test_rejected_config_error_never_echoes_embedded_secret(tmp_path):
    secret = "FAKE_TEST_SECRET-002"
    data = base_config()
    data["generator"]["route"]["base_url"] = f"http://user:{secret}@example.invalid/v1"
    with pytest.raises(cfg.ConfigLoadError) as excinfo:
        import json as _json

        path = tmp_path / "secret.json"
        path.write_text(_json.dumps(data), encoding="utf-8")
        cfg.load_config(path)
    assert secret not in str(excinfo.value)
@pytest.mark.parametrize(
    ("purpose", "device", "dtype", "allowed"),
    [
        ("online_query_embedding", "cpu", "fp32", True),
        ("online_query_embedding", "gpu", "fp16", False),
        ("online_query_embedding", "cpu", "fp16", False),
        ("online_rerank", "gpu", "fp16", True),
        ("online_rerank", "cpu", "fp32", False),
        ("offline_embed", "gpu", "fp16", True),
        ("offline_embed", "cpu", "fp32", False),
        ("offline_context", "gpu", "fp16", True),
    ],
)
def test_profile_purpose_device_dtype_matrix(purpose, device, dtype, allowed):
    data = base_config()
    data["profiles"] = [{"name": "p", "purpose": purpose, "device": device, "dtype": dtype}]
    if allowed:
        config = cfg.RaggedizedConfig.model_validate(data)
        assert len(config.profiles) == 1
    else:
        with pytest.raises(ValidationError, match="does not permit"):
            cfg.RaggedizedConfig.model_validate(data)


def test_direct_online_generation_refused():
    data = base_config()
    data["direct_generation"]["enabled"] = True
    with pytest.raises(ValidationError, match="direct generation is not permitted"):
        cfg.RaggedizedConfig.model_validate(data)


# ---------------------------------------------------------------------------
# native direct configuration (003-e: reference registry, template identity)
# ---------------------------------------------------------------------------

def test_native_json_grammar_capability_is_default_deny():
    """The native JSON/schema grammar control is default deny: the tested
    capability flag is False unless an operator records an actual
    build-tested qualification."""
    assert cfg.DirectCapabilities().json_grammar_tested is False
    assert cfg.DirectCapabilities(json_grammar_tested=True).json_grammar_tested is True
    # other capability fields are unaffected
    caps = cfg.DirectCapabilities(cache_prompt_tested=True, slot_tested=True)
    assert caps.json_grammar_tested is False


def test_pinned_reference_registry_matches_upstream_source():
    """The reference registry is the actual pinned 3b4d6ab --chat-template
    list: versioned mistral/phi entries present, the false five-name set
    (llava / bare mistral / phi-2) absent."""
    names = cfg.PINNED_LLAMA_BUILTIN_CHAT_TEMPLATES
    for name in ("mistral-v1", "mistral-v3", "mistral-v7", "phi3", "phi4",
                 "chatml", "zephyr", "llama3"):
        assert name in names
    for name in ("llava", "mistral", "phi-2"):
        assert name not in names
    assert len(names) == len(set(names))


def _direct_offline(**overrides):
    from datetime import datetime, timezone

    direct = {
        "mode": "offline_diagnostic",
        "destination": {"base_url": "http://127.0.0.1:8080"},
        "trusted_policy": "private_trusted",
        "model": "synthetic-qwen",
        "chat_template": None,
        "template_qualification": {
            "template": None,
            "build_id": "b1",
            "method": "apply-template",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        },
        "max_output_tokens": 64,
        "deadline_seconds": 30.0,
    }
    direct.update(overrides)
    return cfg.DirectGenerationConfig.model_validate(direct)


def test_model_metadata_default_template_is_supported():
    """chat_template None = the server's model-metadata default template
    (Jinja enabled on the pinned reference); the qualification record must
    carry the matching None identity."""
    config = _direct_offline()
    assert config.chat_template is None
    assert config.template_qualification.template is None


def test_operator_jinja_template_name_is_not_allowlisted():
    """No arbitrary local-name allowlist: a declared operator Jinja
    template identity outside the reference registry is valid config; the
    server renders it via /apply-template and refuses unknown templates
    itself (the name is an identity, not a local renderer claim)."""
    config = _direct_offline(
        chat_template="my-project-jinja-template",
        template_qualification={"template": "my-project-jinja-template",
                                "build_id": "b1", "method": "apply-template",
                                "recorded_at": "2026-11-10T00:00:00+00:00"},
    )
    assert config.chat_template == "my-project-jinja-template"
    # a pinned reference built-in remains a valid declared identity too
    config = _direct_offline(
        chat_template="mistral-v3",
        template_qualification={"template": "mistral-v3",
                                "build_id": "b1", "method": "apply-template",
                                "recorded_at": "2026-11-10T00:00:00+00:00"},
    )
    assert config.chat_template == "mistral-v3"


@pytest.mark.parametrize(
    "bad_template",
    [
        "has space",
        "with\ttab",
        "path/to/template",
        "./relative",
        "close" + chr(60) + "/tool_call" + chr(62) + "marker",  # the native closing-marker sequence
    ],
)
def test_template_identity_token_rules(bad_template):
    with pytest.raises(ValidationError):
        _direct_offline(
            chat_template=bad_template,
            template_qualification={"template": bad_template, "build_id": "b1",
                                    "method": "apply-template",
                                    "recorded_at": "2026-11-10T00:00:00+00:00"},
        )


def test_qualification_must_match_declared_template_identity():
    with pytest.raises(ValidationError, match="does not match"):
        _direct_offline(
            chat_template="mistral-v3",
            template_qualification={"template": "zephyr", "build_id": "b1",
                                    "method": "apply-template",
                                    "recorded_at": "2026-11-10T00:00:00+00:00"},
        )
    # a named declaration must not be qualified by the model-default record
    with pytest.raises(ValidationError, match="does not match"):
        _direct_offline(
            chat_template="mistral-v3",
            template_qualification={"template": None, "build_id": "b1",
                                    "method": "apply-template",
                                    "recorded_at": "2026-11-10T00:00:00+00:00"},
        )


def test_offline_diagnostic_requires_declared_model_identity():
    with pytest.raises(ValidationError, match="model identity"):
        _direct_offline(model=None)


def test_implicit_degradation_rejected():
    data = base_config()
    data["generator"]["fallback"] = "smaller-context"
    with pytest.raises(ValidationError, match="implicit degradation"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["generator"]["degradation"] = {"enabled": True, "allow": [{"name": "other"}]}
    data["generator"]["fallback"] = "smaller-context"
    with pytest.raises(ValidationError, match="not one of the explicitly allowed"):
        cfg.RaggedizedConfig.model_validate(data)

    data = base_config()
    data["generator"]["degradation"] = {
        "enabled": True,
        "allow": [{"name": "smaller-context"}],
    }
    data["generator"]["fallback"] = "smaller-context"
    config = cfg.RaggedizedConfig.model_validate(data)
    assert config.generator.fallback == "smaller-context"


def test_enabled_degradation_without_steps_rejected():
    data = base_config()
    data["generator"]["degradation"] = {"enabled": True, "allow": []}
    with pytest.raises(ValidationError, match="must name at least one explicit"):
        cfg.RaggedizedConfig.model_validate(data)


@pytest.mark.parametrize(
    "base_url",
    [
        "http://user:pass@gateway.invalid/v1",
        "https://token@gateway.invalid/v1",
        "ftp://gateway.invalid/v1",
        "http:///v1",
    ],
)
def test_route_url_credentials_and_schemes_refused(base_url):
    data = base_config()
    data["generator"]["route"]["base_url"] = base_url
    with pytest.raises(ValidationError):
        cfg.RaggedizedConfig.model_validate(data)


def test_missing_route_is_valid_config_with_honest_gap():
    data = base_config()
    data["generator"]["route"] = None
    config = cfg.RaggedizedConfig.model_validate(data)
    assert config.generator.route is None


def test_secrets_store_names_not_values():
    data = base_config()
    data["secrets"] = {"gateway_key": {"kind": "env", "name": "SLAIF_GATEWAY_KEY"}}
    config = cfg.RaggedizedConfig.model_validate(data)
    dumped = config.model_dump_json()
    assert "SLAIF_GATEWAY_KEY" in dumped
    # no value field exists to serialize; nothing secret-shaped is present
    assert '"value"' not in dumped


def test_shared_offline_embedding_policy_refused():
    data = base_config()
    data["embedding"]["exclusive_offline_gpu"] = False
    with pytest.raises(ValidationError, match="exclusive-GPU"):
        cfg.RaggedizedConfig.model_validate(data)


def test_duplicate_profile_names_rejected():
    data = base_config()
    data["profiles"] = [
        {"name": "p", "purpose": "online_query_embedding", "device": "cpu", "dtype": "fp32"},
        {"name": "p", "purpose": "online_rerank", "device": "gpu", "dtype": "fp16"},
    ]
    with pytest.raises(ValidationError, match="unique"):
        cfg.RaggedizedConfig.model_validate(data)


def test_config_load_errors_are_typed(tmp_path):
    with pytest.raises(cfg.ConfigLoadError, match="cannot read config"):
        cfg.load_config(tmp_path / "absent.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(cfg.ConfigLoadError, match="not valid JSON"):
        cfg.load_config(bad)


# ---------------------------------------------------------------------------
# private serving process timing selection
# (014: PAR-014-PRIVATE-SERVING-PROCESS-CONFIG-A)
# ---------------------------------------------------------------------------


def test_serving_process_opt_in_loads_the_exact_floats(tmp_path):
    """The ordinary opt-in fixture: a private listener plus the two
    independent timing values load through the normal application
    loader, with a JSON integer and a decimal both becoming exact
    finite positive floats."""
    import json as _json

    data = base_config()
    data["serving_listener"] = {"host": "127.0.0.1", "port": 8471,
                                "backlog": 8}
    data["serving_process"] = {
        "accept_wait_seconds": 2,
        "operation_duration_seconds": 90.5,
    }
    path = tmp_path / "opt-in.json"
    path.write_text(_json.dumps(data), encoding="utf-8")
    config = cfg.load_config(path)
    assert config.serving_listener is not None
    process = config.serving_process
    assert process is not None
    assert process.accept_wait_seconds == 2.0
    assert type(process.accept_wait_seconds) is float
    assert process.operation_duration_seconds == 90.5
    assert type(process.operation_duration_seconds) is float


def test_listener_only_forms_retain_their_tested_behavior(tmp_path):
    """The current example and the prior listener-only forms retain
    their tested behavior: they load with their current listener
    meaning and no process timing selection."""
    data = base_config()
    data["serving_listener"] = {"host": "127.0.0.1", "port": 8471,
                                "backlog": 8}
    config = cfg.RaggedizedConfig.model_validate(data)
    assert config.serving_listener is not None
    assert config.serving_process is None
    example = cfg.load_config(
        REPO_ROOT / "config/examples/example-config.json")
    assert example.serving_process is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("accept_wait_seconds", True),
        ("accept_wait_seconds", "1.5"),
        ("accept_wait_seconds", float("inf")),
        ("accept_wait_seconds", float("nan")),
        ("accept_wait_seconds", 0),
        ("accept_wait_seconds", -2),
        ("operation_duration_seconds", False),
        ("operation_duration_seconds", "30"),
        ("operation_duration_seconds", float("inf")),
        ("operation_duration_seconds", float("nan")),
        ("operation_duration_seconds", 0),
        ("operation_duration_seconds", -0.5),
        ("accept_wait_seconds", None),
        ("accept_wait_seconds", [5]),
        ("operation_duration_seconds", {"seconds": 5}),
    ],
    ids=[
        "wait-boolean", "wait-number-like-string", "wait-infinite",
        "wait-nan", "wait-zero", "wait-negative", "duration-boolean",
        "duration-number-like-string", "duration-infinite",
        "duration-nan", "duration-zero", "duration-negative",
        "wait-null", "wait-sequence", "duration-mapping",
    ],
)
def test_malformed_serving_process_block_keeps_the_safe_validation_outcome(
        field, value):
    """The bounded validation fixture: a malformed process block
    keeps the existing safe validation outcome at the pure
    validation boundary - no socket is started, no request is
    processed and no external resource is resolved."""
    data = base_config()
    data["serving_process"] = {
        "accept_wait_seconds": 2.0,
        "operation_duration_seconds": 90.5,
    }
    data["serving_process"][field] = value
    with pytest.raises(ValidationError):
        cfg.RaggedizedConfig.model_validate(data)


@pytest.mark.parametrize(
    "missing",
    ["accept_wait_seconds", "operation_duration_seconds"],
    ids=["missing-wait", "missing-duration"],
)
def test_serving_process_block_requires_both_timings(missing):
    data = base_config()
    block = {
        "accept_wait_seconds": 2.0,
        "operation_duration_seconds": 90.5,
    }
    del block[missing]
    data["serving_process"] = block
    with pytest.raises(ValidationError):
        cfg.RaggedizedConfig.model_validate(data)


def test_serving_process_block_forbids_extra_fields():
    data = base_config()
    data["serving_process"] = {
        "accept_wait_seconds": 2.0,
        "operation_duration_seconds": 90.5,
        "spare": 1,
    }
    with pytest.raises(ValidationError, match="spare"):
        cfg.RaggedizedConfig.model_validate(data)


def _serving_roots():
    return {
        "originals": "/synthetic/originals",
        "derived": "/synthetic/derived space",
        "snapshots": "/synthetic/publication",
    }


def test_serving_roots_loader_keeps_exact_roles_without_root_io(tmp_path, monkeypatch):
    data = base_config()
    roots = _serving_roots()
    data["serving_store_roots"] = roots
    data["serving_listener"] = {"host": "127.0.0.1", "port": 8471, "backlog": 8}
    data["serving_process"] = {
        "accept_wait_seconds": 2, "operation_duration_seconds": 90.5,
    }
    config_path = tmp_path / "synthetic-roots.json"
    config_path.write_text(json.dumps(data), encoding="utf-8")
    real_open = io.open
    reads = []

    def unexpected_io(*args, **kwargs):
        pytest.fail("the configuration validator accessed a resource")

    def only_config_read(path, *args, **kwargs):
        assert os.fspath(path) == str(config_path)
        reads.append(path)
        return real_open(path, *args, **kwargs)

    file_operations = ("open", "stat", "lstat", "readlink", "access", "scandir", "listdir", "mkdir")
    with monkeypatch.context() as scoped:
        for operation in file_operations:
            scoped.setattr(os, operation, unexpected_io)
        scoped.setattr(socket, "socket", unexpected_io)
        scoped.setattr("builtins.open", unexpected_io)
        scoped.setattr(io, "open", only_config_read)
        direct = cfg.RaggedizedConfig.model_validate(data)
        loaded = cfg.load_config(config_path)

    assert len(reads) == 1
    assert direct == loaded
    assert type(loaded.serving_store_roots) is cfg.ServingStoreRootsConfig
    assert loaded.serving_store_roots.model_dump() == roots
    assert loaded.serving_listener.port == 8471
    assert loaded.serving_process.operation_duration_seconds == 90.5
    with pytest.raises(ValidationError, match="Instance is frozen"):
        loaded.serving_store_roots.originals = "/synthetic/replacement"
    with pytest.raises(ValidationError, match="Instance is frozen"):
        loaded.serving_store_roots = None


def test_serving_roots_omission_and_explicit_null_preserve_legacy_configurations():
    data = base_config()
    data["serving_listener"] = {"host": "127.0.0.1", "port": 8471, "backlog": 8}
    omitted = cfg.RaggedizedConfig.model_validate(data)
    explicit = cfg.RaggedizedConfig.model_validate(dict(data, serving_store_roots=None))
    assert omitted == explicit
    assert omitted.serving_listener is not None
    assert omitted.serving_store_roots is None
    example = cfg.load_config(REPO_ROOT / "config/examples/example-config.json")
    assert example.serving_store_roots is None


_COMPONENT_AT_BYTE_LIMIT = "é" * 127 + "x"
_PATH_AT_BYTE_LIMIT = ("/" + _COMPONENT_AT_BYTE_LIMIT) * 16
_PATH_OVER_BYTE_LIMIT = ("/" + _COMPONENT_AT_BYTE_LIMIT) * 15 + "/" + "é" * 127 + "/b"


@pytest.mark.parametrize("path", [
    "/synthetic/é",
    "/synthetic/" + "é" * 127 + "x",
    "/" + "/".join(["a"] * 64),
    _PATH_AT_BYTE_LIMIT,
], ids=["utf8", "max-component-bytes", "max-components", "max-path-bytes"])
def test_serving_store_roots_preserve_paths_at_the_lexical_bounds(path):
    roots = _serving_roots()
    roots["snapshots"] = path
    result = cfg.ServingStoreRootsConfig.model_validate(roots)
    assert result.snapshots == path


class _StringSubclass(str):
    pass


@pytest.mark.parametrize("value", [
    False, 8, 8.5, None, b"/synthetic/source", Path("/synthetic/source"),
    _StringSubclass("/synthetic/source"), [], {},
    "", "/", "synthetic/source", "//synthetic/source", "/synthetic//source",
    "/synthetic/source/", "/synthetic/./source", "/synthetic/../source",
    "/synthetic/a\x00b", "/synthetic/a\x7fb", "/synthetic/\ud800",
    "/synthetic/" + "é" * 128, "/" + "/".join(["a"] * 65), _PATH_OVER_BYTE_LIMIT,
], ids=[
    "boolean", "integer", "float", "null", "bytes", "path-object",
    "string-subclass", "sequence", "mapping", "empty", "root-only", "relative",
    "leading-empty-segment", "middle-empty-segment", "trailing-separator",
    "dot-segment", "dot-dot-segment", "nul", "delete-control", "surrogate",
    "over-component-bytes", "over-components", "over-path-bytes",
])
def test_serving_store_roots_path_controls_keep_the_fixed_diagnostic(value):
    roots = dict(_serving_roots(), originals=value)
    with pytest.raises(ValidationError) as caught:
        cfg.RaggedizedConfig.model_validate(dict(base_config(), serving_store_roots=roots))
    assert cfg.safe_validation_errors(caught.value) == (
        "serving_store_roots.originals: Value error, "
        "serving store root must be a bounded absolute POSIX path"
    )


@pytest.mark.parametrize("role", ["originals", "derived", "snapshots"])
def test_serving_store_roots_require_each_role(role):
    roots = _serving_roots()
    del roots[role]
    with pytest.raises(ValidationError) as caught:
        cfg.RaggedizedConfig.model_validate(dict(base_config(), serving_store_roots=roots))
    assert cfg.safe_validation_errors(caught.value) == f"serving_store_roots.{role}: Field required"


@pytest.mark.parametrize("role", ["originals", "derived", "snapshots"])
def test_serving_store_roots_enforce_the_same_path_rule_for_each_role(role):
    roots = _serving_roots()
    roots[role] = "synthetic-relative-path"
    with pytest.raises(ValidationError) as caught:
        cfg.RaggedizedConfig.model_validate(dict(base_config(), serving_store_roots=roots))
    assert cfg.safe_validation_errors(caught.value) == (
        f"serving_store_roots.{role}: Value error, "
        "serving store root must be a bounded absolute POSIX path"
    )


def test_serving_store_roots_unknown_roles_keep_the_fixed_loader_diagnostic(tmp_path):
    extra_role = "/synthetic/unrecognized-role"
    roots = _serving_roots()
    del roots["originals"]
    roots[extra_role] = "/synthetic/path-canary"
    config_path = tmp_path / "unknown-role.json"
    config_path.write_text(json.dumps(dict(base_config(), serving_store_roots=roots)),
                           encoding="utf-8")
    with pytest.raises(cfg.ConfigLoadError) as caught:
        cfg.load_config(config_path)
    assert str(caught.value) == (
        "config validation failed: serving_store_roots: Value error, "
        "serving store roots accept only originals, derived and snapshots"
    )


@pytest.mark.parametrize("value", [[], "/synthetic/root", 7])
def test_serving_store_roots_nonobject_controls_keep_the_fixed_diagnostic(value):
    with pytest.raises(ValidationError) as caught:
        cfg.RaggedizedConfig.model_validate(dict(base_config(), serving_store_roots=value))
    assert cfg.safe_validation_errors(caught.value) == (
        "serving_store_roots: Value error, serving store roots must be an object"
    )


def test_serving_store_roots_cold_validation_keeps_the_config_import_boundary():
    code = """
import sys
from slaif_raggedized_helper.config import ServingStoreRootsConfig

ServingStoreRootsConfig(
    originals="/synthetic/originals",
    derived="/synthetic/derived",
    snapshots="/synthetic/snapshots",
)
assert {name for name in sys.modules if name.startswith("slaif_raggedized_helper.")} == {
    "slaif_raggedized_helper._constraints",
    "slaif_raggedized_helper.config",
    "slaif_raggedized_helper.schema",
}
assert "numpy" not in sys.modules
"""
    subprocess.run([sys.executable, "-B", "-c", code], check=True, timeout=15)


def test_generated_schema_bytes_match_the_checked_in_schema():
    """The checked-in application schema is the exact deterministic
    regeneration of the current model (indent 2, sorted keys), and
    the two required process timings carry the positive budget as
    exclusiveMinimum 0."""
    import json as _json

    schema = cfg.RaggedizedConfig.model_json_schema()
    generated = _json.dumps(schema, indent=2, sort_keys=True) + "\n"
    checked_in = (REPO_ROOT / "config/schema/app-config.schema.json"
                  ).read_text(encoding="utf-8")
    assert checked_in == generated
    block = schema["$defs"]["ServingProcessConfig"]
    assert block["required"] == [
        "accept_wait_seconds", "operation_duration_seconds"
    ]
    for field in ("accept_wait_seconds", "operation_duration_seconds"):
        property_schema = block["properties"][field]
        assert property_schema["type"] == "number"
        assert property_schema["exclusiveMinimum"] == 0
    root_property = schema["properties"]["serving_store_roots"]
    assert root_property == {
        "anyOf": [{"$ref": "#/$defs/ServingStoreRootsConfig"}, {"type": "null"}],
        "default": None,
    }
    roots = schema["$defs"]["ServingStoreRootsConfig"]
    assert roots["type"] == "object"
    assert roots["additionalProperties"] is False
    assert roots["required"] == ["originals", "derived", "snapshots"]
    assert set(roots["properties"]) == set(roots["required"])
    for role in roots["required"]:
        field = roots["properties"][role]
        assert field["type"] == "string"
        assert field["minLength"] == 2 and field["maxLength"] == 4096
        assert field["pattern"] == "^/"
