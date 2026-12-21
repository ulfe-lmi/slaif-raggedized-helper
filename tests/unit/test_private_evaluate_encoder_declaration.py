"""Pure named evaluation CPU encoder declaration evidence.

Fully default-collected and offline; no model, network, native or hosted
work.  The valid node reconstructs the genuine current nominal owner
arguments - the exact existing nominal EmbeddingDefinition, tokenizer
Definition, the two explicit approved python3.12 Runtime records and the
exact bounded Policy, with the tokenizer artifact derived from the
admitted root and the existing tokenizer basename - and demonstrates
zero file, model and runtime work during admission with the filesystem
and clock sentinels installed, the no-model-framework import witness,
the post-admission pure source-owner validators, the closed frozen
non-disclosing record, the inclusive 65,536-byte boundary and the
ordered-versus-sorted JSON equivalence of the exact bounded policy
field set mapping to identical exact nominal fields with nonzero
inclusive-cap values.  The refusal matrix is a bounded fixed list of
byte-envelope, malformed, oversized, nested, duplicate, wrong-type,
unsupported-field, invalid-path, invalid-digest, policy-limit and
constructed-tokenizer-path cases, each driving one fixed content-free
refusal with explicit context suppression; the construction-unreached
regression installs a ``BaseException`` sentinel as ``json.loads``: it
escapes the implementation's broad ``Exception`` handling, so if the
strict depth check, the decoder's pre-conversion hooks or the schema
gates failed to refuse an input, the sentinel would surface instead of
:class:`EncoderDeclarationError`.  The sentinel is a monkeypatched
attribute of the real ``json`` module (auto-restored): no fake modules,
no ``sys.modules`` pollution.
"""

import builtins
import dataclasses
import json
import os
import sys
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import cpu_embedding_worker as cpu
from slaif_raggedized_helper import native_tokenizers
from slaif_raggedized_helper import private_evaluate_encoder_declaration as decl
from slaif_raggedized_helper import schema
from slaif_raggedized_helper.isolated_cpu_embedding import (
    _cpu_values,
    _definition_values,
    _runtime_values,
    _token_values,
)

_MESSAGE = "private named evaluation encoder declaration refused"
_MAX_RAW = 65536
_POLICY_FIELDS = tuple(item.name for item in dataclasses.fields(cpu.Policy))
_POLICY_CAPS = (
    128,
    2 * 1024**2,
    8 * 1024**2,
    120,
    120,
    3600,
    600,
    16 * 1024**3,
    1024,
    32 * 1024**2,
    256 * 1024**2,
)

_REVISION = "1" * 40
_CHECKPOINT = "2" * 64
_TOKENIZER = "3" * 64
_INVENTORY = "4" * 64
_MANIFEST = "/srv/raggedized/evaluation/manifest.json"
_ARTIFACT_ROOT = "/srv/raggedized/artifacts"
_TOKENIZER_RUNTIME = (
    "/srv/raggedized/runtime/native",
    "/srv/raggedized/packages/native",
)
_CPU_RUNTIME = ("/srv/raggedized/runtime/cpu", "/srv/raggedized/packages/cpu")


def _obj(**overrides):
    obj = {
        "schema": 1,
        "manifest": _MANIFEST,
        "artifact_root": _ARTIFACT_ROOT,
        "checkpoint_revision": _REVISION,
        "checkpoint_sha256": _CHECKPOINT,
        "tokenizer_sha256": _TOKENIZER,
        "inventory_id": _INVENTORY,
        "tokenizer_runtime": {
            "root": _TOKENIZER_RUNTIME[0],
            "packages": _TOKENIZER_RUNTIME[1],
        },
        "cpu_runtime": {
            "root": _CPU_RUNTIME[0],
            "packages": _CPU_RUNTIME[1],
        },
        "worker_policy": None,
    }
    obj.update(overrides)
    return obj


def _raw(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def test_valid_declaration_proves_exact_nominal_owner_arguments(monkeypatch):
    # The filesystem and clock sentinels normalize any touch to the
    # fixed refusal, so admission success proves the pure boundary.
    touch = type("FSClockTouch", (Exception,), {})()

    def refuse(*args, **kwargs):
        raise touch

    for module, name in (
        (builtins, "open"),
        (os, "open"),
        (os, "stat"),
        (os, "access"),
        (time, "time"),
        (time, "monotonic"),
        (time, "perf_counter"),
    ):
        monkeypatch.setattr(module, name, refuse)
    assert "torch" not in sys.modules

    original = _raw(_obj())
    record = decl.admit(original)
    assert original == _raw(_obj())
    assert "torch" not in sys.modules

    # The genuine current nominal owner arguments, constructed
    # independently as the actual hosted fixtures construct them.
    definition = schema.EmbeddingDefinition(
        model_name="BAAI/bge-m3",
        checkpoint_revision=_REVISION,
        checkpoint_sha256=_CHECKPOINT,
        tokenizer_revision=_REVISION,
        pooling="cls",
        dimensions=1024,
    )
    token = native_tokenizers.Definition(
        Path(_ARTIFACT_ROOT + "/tokenizer.json"),
        _TOKENIZER,
        "0.21.4",
        "bge_representation",
        _REVISION,
        "identity",
    )
    token_runtime = native_tokenizers.Runtime(
        Path(_TOKENIZER_RUNTIME[0]), Path(_TOKENIZER_RUNTIME[1]), "python3.12"
    )
    cpu_runtime = native_tokenizers.Runtime(
        Path(_CPU_RUNTIME[0]), Path(_CPU_RUNTIME[1]), "python3.12"
    )
    policy = cpu.Policy()

    assert type(record) is decl.EncoderDeclaration
    assert record.manifest == _MANIFEST
    assert record.artifact_root == _ARTIFACT_ROOT
    assert record.definition == definition
    assert record.tokenizer_definition == token
    assert record.inventory_id == _INVENTORY
    assert record.tokenizer_runtime == token_runtime
    assert record.cpu_runtime == cpu_runtime
    assert record.worker_policy == policy
    # The tokenizer artifact is derived from the admitted root and the
    # existing tokenizer basename, not supplied.
    assert record.tokenizer_definition.artifact == Path(
        _ARTIFACT_ROOT + "/tokenizer.json"
    )
    assert str(record.tokenizer_definition.artifact) == (
        _ARTIFACT_ROOT + "/tokenizer.json"
    )
    # The post-admission pure source-owner validators accept the exact
    # nominal owner arguments.
    _definition_values(record.definition)
    _token_values(record.tokenizer_definition, record.definition.checkpoint_revision)
    _runtime_values(record.tokenizer_runtime)
    _runtime_values(record.cpu_runtime)
    _cpu_values(record.worker_policy)

    # The closed record is immutable and its repr carries no path,
    # digest or policy value.
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.manifest = "other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.worker_policy.max_rows = 1
    rendered = repr(record)
    for value in (
        _MANIFEST,
        _ARTIFACT_ROOT,
        _INVENTORY,
        _REVISION,
        "BAAI/bge-m3",
    ):
        assert value not in rendered

    # The hard length boundary: exactly 65,536 bytes is admitted with
    # the identical content...
    padded = original + b" " * (_MAX_RAW - len(original))
    assert len(padded) == _MAX_RAW
    assert decl.admit(padded).manifest == record.manifest

    # The same bounded policy field set with sorted JSON keys admits to
    # the identical exact nominal fields, independent of serialization
    # order, always built in the current dataclass field order with the
    # matching cap positions, here with nonzero inclusive-cap values.
    policy_obj = {
        name: cap
        for name, cap in zip(_POLICY_FIELDS, _POLICY_CAPS, strict=True)
    }
    capped = _obj(worker_policy=policy_obj)
    ordered_raw = json.dumps(capped, separators=(",", ":"), ensure_ascii=True).encode()
    sorted_raw = json.dumps(
        capped, separators=(",", ":"), ensure_ascii=True, sort_keys=True
    ).encode()
    ordered_record = decl.admit(ordered_raw)
    sorted_record = decl.admit(sorted_raw)
    assert tuple(
        getattr(ordered_record, item.name)
        for item in dataclasses.fields(decl.EncoderDeclaration)
    ) == tuple(
        getattr(sorted_record, item.name)
        for item in dataclasses.fields(decl.EncoderDeclaration)
    )
    assert tuple(
        getattr(ordered_record.worker_policy, item.name)
        for item in dataclasses.fields(cpu.Policy)
    ) == _POLICY_CAPS
    # Null keeps the existing default Policy.
    assert decl.admit(_raw(_obj())).worker_policy == cpu.Policy()


def _refusal_cases():
    """The bounded fixed refusal matrix."""
    cases = []

    def case(name, raw):
        cases.append((name, raw))

    # exact bytes type and the hard 1..65,536 envelope
    case("not-bytes-str", "x" * 4096)
    case("not-bytes-bytearray", bytearray(b"{}"))
    case("not-bytes-memoryview", memoryview(b"{}"))
    case("not-bytes-none", None)
    case("not-bytes-int", 0)
    case("empty-bytes", b"")
    case("oversized-bytes", b" " * (_MAX_RAW + 1))

    # UTF-8 strict decode and strict JSON escapes
    case("invalid-utf8", b"\xff\xfe{}")
    case(
        "lone-surrogate-escape",
        _raw(_obj()).replace(b"manifest.json", b"\\ud800.json"),
    )
    case(
        "unpaired-high-surrogate",
        _raw(_obj()).replace(b"artifacts", b"\\ud83d"),
    )

    # one JSON document, exact lexical form
    case("truncated", _raw(_obj())[:-1])
    case("trailing-content", _raw(_obj()) + b"{}")
    case("trailing-content-2", _raw(_obj()) + b" 1")
    case("root-array", b"[]")
    case("root-string", b'"x"')
    case("root-int", b"1")
    case("root-true", b"true")
    case("root-null", b"null")
    case("whitespace-only", b"   ")
    case("unclosed-string", b'{"schema":1,"manifest":')
    case("bad-escape", b'{"manifest":"a\\qb"}')
    case("short-u-escape", b'{"manifest":"a\\u00"}')
    case("non-hex-u-escape", b'{"manifest":"a\\u00ZZ"}')
    case("raw-control-in-string", b'{"manifest":"a\nb"}')
    case("missing-colon", b'{"schema" 1}')
    case("trailing-comma", b'{"schema":1,}')
    case("nested-beyond-depth", b'{"a":' * 65 + b"1" + b"}" * 65)

    # float and nonstandard constant refusals
    case("float-value", b'{"schema":1.0}')
    case("exponent-value", b'{"schema":1e3}')
    case("negative-zero-float", b'{"schema":-0.0}')
    case("const-nan", b'{"schema":NaN}')
    case("const-infinity", b'{"schema":Infinity}')
    case("const-neg-infinity", b'{"schema":-Infinity}')

    # integer token bound (16 digits before conversion)
    case("int-17-digits", b'{"schema":10000000000000000}')
    case("int-leading-zero", b'{"schema":01}')
    case("int-plus-sign", b'{"schema":+1}')
    case("int-minus-alone", b'{"schema":-}')

    # duplicate keys, including equivalent escapes and nested objects
    case("duplicate-top-key", b'{"schema":1,"schema":1}')
    case(
        "duplicate-escape-key",
        b'{"schema":1,"\\u0061rtifact_root":"x","artifact_root":"y"}',
    )
    case(
        "duplicate-runtime-key",
        _raw(_obj()).replace(
            b"\"root\":\"/srv/raggedized/runtime/native\"",
            b"\"root\":\"/a\",\"root\":\"/b\"",
        ),
    )
    capped_policy = json.dumps(
        _obj(worker_policy={
            name: cap
            for name, cap in zip(_POLICY_FIELDS, _POLICY_CAPS, strict=True)
        }),
        separators=(",", ":"), ensure_ascii=True,
    ).encode()
    case(
        "duplicate-policy-field",
        capped_policy.replace(b"\"max_rows\":128", b"\"max_rows\":128,\"max_rows\":128"),
    )

    # exact top-level key set
    missing = dict(_obj())
    del missing["worker_policy"]
    case("missing-top-key", _raw(missing))
    extra = dict(_obj())
    extra["parent"] = "/srv/raggedized/parent"
    case("extra-top-key", _raw(extra))

    # schema
    case("schema-two", _raw(_obj(schema=2)))
    case("schema-string", _raw(_obj(schema="1")))
    case("schema-true", _raw(_obj(schema=True)))

    # manifest: the existing bounded absolute reference grammar
    bad_manifests = {
        "manifest-relative": "srv/manifest.json",
        "manifest-slash-only": "/",
        "manifest-double-slash": "/a//b",
        "manifest-dot-component": "/./a",
        "manifest-dotdot-component": "/a/../b",
        "manifest-65-components": "/a" * 64 + "/b",
        "manifest-long-total": "/" + "/".join("a" * 255 for _ in range(17)),
        "manifest-long-component": "/" + "a" * 256,
        "manifest-control-char": "/a\x01b",
        "manifest-empty": "",
        "manifest-not-string": 5,
    }
    for name, value in bad_manifests.items():
        case(name, _raw(_obj(manifest=value)))

    # artifact root grammar and the constructed tokenizer path
    case(
        "artifact-root-64-components",
        _raw(_obj(artifact_root="/a" * 63 + "/b")),
    )
    case(
        "artifact-root-slash-only",
        _raw(_obj(artifact_root="/")),
    )
    case("artifact-root-relative", _raw(_obj(artifact_root="artifacts")))

    # checkpoint revision and byte digests: the actual lower-case grammars
    case("revision-39-hex", _raw(_obj(checkpoint_revision=_REVISION[:39])))
    case("revision-41-hex", _raw(_obj(checkpoint_revision=_REVISION + "a")))
    case("revision-upper-hex", _raw(_obj(checkpoint_revision="A" * 40)))
    case("revision-non-hex", _raw(_obj(checkpoint_revision="g" * 40)))
    case("revision-not-string", _raw(_obj(checkpoint_revision=1)))
    case("checkpoint-63-hex", _raw(_obj(checkpoint_sha256=_CHECKPOINT[:63])))
    case("checkpoint-65-hex", _raw(_obj(checkpoint_sha256=_CHECKPOINT + "a")))
    case("checkpoint-upper-hex", _raw(_obj(checkpoint_sha256="F" * 64)))
    case(
        "checkpoint-prefixed",
        _raw(_obj(checkpoint_sha256="sha256:" + _CHECKPOINT)),
    )
    case("tokenizer-63-hex", _raw(_obj(tokenizer_sha256=_TOKENIZER[:63])))
    case("tokenizer-upper-hex", _raw(_obj(tokenizer_sha256="C" * 64)))
    case("inventory-65-hex", _raw(_obj(inventory_id=_INVENTORY + "a")))
    case("inventory-non-hex", _raw(_obj(inventory_id="0" * 63 + "z")))

    # runtime objects: exact two-string field sets under the path grammar
    case(
        "tokenizer-runtime-not-object",
        _raw(_obj(tokenizer_runtime="/srv/raggedized/runtime/native")),
    )
    case("tokenizer-runtime-list", _raw(_obj(tokenizer_runtime=["/a", "/b"])))
    case(
        "tokenizer-runtime-missing-packages",
        _raw(_obj(tokenizer_runtime={"root": _TOKENIZER_RUNTIME[0]})),
    )
    case(
        "tokenizer-runtime-missing-root",
        _raw(_obj(tokenizer_runtime={"packages": _TOKENIZER_RUNTIME[1]})),
    )
    case(
        "tokenizer-runtime-extra-key",
        _raw(_obj(tokenizer_runtime={
            "root": _TOKENIZER_RUNTIME[0],
            "packages": _TOKENIZER_RUNTIME[1],
            "python": "python3.12",
        })),
    )
    case(
        "tokenizer-runtime-empty-string",
        _raw(_obj(tokenizer_runtime={"root": "", "packages": _TOKENIZER_RUNTIME[1]})),
    )
    case(
        "tokenizer-runtime-relative",
        _raw(_obj(tokenizer_runtime={"root": "runtime", "packages": _TOKENIZER_RUNTIME[1]})),
    )
    case(
        "tokenizer-runtime-not-string",
        _raw(_obj(tokenizer_runtime={"root": 7, "packages": _TOKENIZER_RUNTIME[1]})),
    )
    case(
        "cpu-runtime-double-slash",
        _raw(_obj(cpu_runtime={"root": "/a//b", "packages": _CPU_RUNTIME[1]})),
    )
    case(
        "cpu-runtime-dot-component",
        _raw(_obj(cpu_runtime={"root": "/./b", "packages": _CPU_RUNTIME[1]})),
    )
    case(
        "cpu-runtime-65-components",
        _raw(_obj(cpu_runtime={"root": "/a" * 64 + "/b", "packages": _CPU_RUNTIME[1]})),
    )
    case(
        "cpu-runtime-control-char",
        _raw(_obj(cpu_runtime={"root": "/a\x01b", "packages": _CPU_RUNTIME[1]})),
    )

    # worker policy: null or the exact frozen bounded field set
    case("policy-string", _raw(_obj(worker_policy="x")))
    case("policy-int", _raw(_obj(worker_policy=0)))
    case("policy-list", _raw(_obj(worker_policy=[0] * 11)))
    case("policy-true", _raw(_obj(worker_policy=True)))
    policy_missing = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    del policy_missing[_POLICY_FIELDS[-1]]
    case("policy-missing-field", _raw(_obj(worker_policy=policy_missing)))
    policy_extra = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_extra["extra_field"] = 1
    case("policy-extra-field", _raw(_obj(worker_policy=policy_extra)))
    policy_zero = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_zero[_POLICY_FIELDS[0]] = 0
    case("policy-zero", _raw(_obj(worker_policy=policy_zero)))
    policy_negative = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_negative[_POLICY_FIELDS[1]] = -1
    case("policy-negative", _raw(_obj(worker_policy=policy_negative)))
    policy_over = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_over[_POLICY_FIELDS[0]] = _POLICY_CAPS[0] + 1
    case("policy-over-cap", _raw(_obj(worker_policy=policy_over)))
    policy_over_last = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_over_last[_POLICY_FIELDS[-1]] = _POLICY_CAPS[-1] + 1
    case("policy-over-cap-last", _raw(_obj(worker_policy=policy_over_last)))
    policy_string = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_string[_POLICY_FIELDS[2]] = "1"
    case("policy-string-value", _raw(_obj(worker_policy=policy_string)))
    policy_bool = dict(zip(_POLICY_FIELDS, (1,) * 11, strict=True))
    policy_bool[_POLICY_FIELDS[3]] = True
    case("policy-bool", _raw(_obj(worker_policy=policy_bool)))

    return cases


def test_bounded_refusal_matrix(monkeypatch):
    for name, raw in _refusal_cases():
        with pytest.raises(decl.EncoderDeclarationError) as excinfo:
            decl.admit(raw)
        assert str(excinfo.value) == _MESSAGE
        assert excinfo.value.__cause__ is None
        assert excinfo.value.__context__ is None

    # first non-Exception identity: the sentinel escapes the broad
    # Exception handling unchanged and keeps identity while the
    # scan-refused input still normalizes to the fixed refusal
    sentinel = type("InterruptSentinel", (BaseException,), {})()

    def interrupt(*args, **kwargs):
        raise sentinel

    monkeypatch.setattr(json, "loads", interrupt)
    with pytest.raises(type(sentinel)) as sentinel_info:
        decl.admit(_raw(_obj()))
    assert sentinel_info.value is sentinel
    with pytest.raises(decl.EncoderDeclarationError):
        decl.admit(b"")
