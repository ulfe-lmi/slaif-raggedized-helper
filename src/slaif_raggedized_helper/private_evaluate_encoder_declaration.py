"""Pure byte admission for the private named evaluation CPU encoder declaration.

This module is under construction and does not expose a product interface.

``admit`` accepts exactly one ``bytes`` object of length 1..65,536 and
returns one closed immutable :class:`EncoderDeclaration` for the existing
isolated CPU embedding owner.  It performs no filesystem or clock work, no
encoder or snapshot setup, no selected policy, no pin, no model and no CLI
command: every path and digest in a passed declaration is a bounded
reference or identity, and a supplied declaration cannot mint runtime
authority.  File reads, the actual manifest envelope, the artifact wire
and inventory checks and the genuine runtime keep their existing owners.

Safety structure:

1. exact ``bytes`` type and the hard 1..65,536-byte envelope, checked
   inside the one fixed refusal boundary;
2. UTF-8 strict decode of the admitted bytes;
3. the existing pure quote-aware depth check
   (``qualification.parity_io._depth_check``, the 64-container envelope
   already used by specio) before decoding;
4. the standard strict JSON decoder with the exact pre-conversion bounded
   hooks reused from the named evaluation declaration:
   duplicate-decoded-key rejection, integer tokens of at most 16 digits
   before conversion, no float tokens and no nonstandard constants;
5. exact schema validation: the ten exact top-level keys, exact int
   schema 1, the manifest, artifact root and the four runtime path
   strings each under the existing bounded absolute reference grammar
   (including the refusal of slash-only paths), the actual lower-case
   40-hex checkpoint revision and 64-hex byte-digest grammars for the
   checkpoint, tokenizer and inventory identities, each runtime object
   as the exact two-string root/packages field set, and the worker
   policy as either null for the existing default
   :class:`cpu_embedding_worker.Policy` or the exact frozen Policy
   dataclass field set independent of serialization order holding exact
   bounded integer values at the corresponding current field position;
6. the tokenizer artifact is derived from the admitted artifact root
   and the existing tokenizer basename, and the same grammar applies to
   the constructed path;
7. the exact existing nominal
   :class:`schema.EmbeddingDefinition`,
   :class:`native_tokenizers.Definition`, the two explicit approved
   Python-version :class:`native_tokenizers.Runtime` records and the
   exact :class:`cpu_embedding_worker.Policy` are constructed only after
   the complete strict field-set and type validation, with the actual
   owner requirements (model, pooling, dimensions, backend, role,
   preprocessing, revision binding and the python3.12 runtimes);
8. the post-admission pure source-owner validators from
   :mod:`isolated_cpu_embedding` re-verify the constructed nominal
   definition, tokenizer definition, both runtimes and the policy;
   these validators are pure string and type checks with no file access.

The admitted byte length, the depth and the existing exact field
grammars bound the work.  Every ordinary refusal, including the
byte-envelope refusal, normalizes to :class:`EncoderDeclarationError`
with the exact fixed message
``private named evaluation encoder declaration refused`` and explicit
context suppression: no raw payload, key, path, digest or traceback
context escapes and no partial result is returned.  Actual first
interruptions (``KeyboardInterrupt``, ``SystemExit`` and the test
sentinels) propagate unchanged and keep identity.
"""

import json
import re
from dataclasses import dataclass, fields
from pathlib import Path

from . import cpu_embedding_worker as cpu
from . import isolated_cpu_embedding as session
from . import native_tokenizers
from .private_evaluate_declaration import (
    _constant_token,
    _float_token,
    _int_token,
    _object_pairs,
)
from .private_policy_capture import _root_path_ok
from .qualification.parity_io import _depth_check
from .schema import EmbeddingDefinition

__all__ = ("EncoderDeclaration", "EncoderDeclarationError", "admit")

_MESSAGE = "private named evaluation encoder declaration refused"

_MAX_RAW = 65536
_SCHEMA = 1
_MODEL = "BAAI/bge-m3"
_POOLING = "cls"
_DIMENSIONS = 1024
_BACKEND = "0.21.4"
_ROLE = "bge_representation"
_PREPROCESSING = "identity"
_PYTHON = "python3.12"
_TOKENIZER_BASENAME = "tokenizer.json"

_REVISION = re.compile(r"[0-9a-f]{40}\Z", re.ASCII)
_DIGEST = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)

_TOP_KEYS = frozenset((
    "schema", "manifest", "artifact_root", "checkpoint_revision",
    "checkpoint_sha256", "tokenizer_sha256", "inventory_id",
    "tokenizer_runtime", "cpu_runtime", "worker_policy",
))
_RUNTIME_KEYS = frozenset(("root", "packages"))
_POLICY_FIELDS = tuple(item.name for item in fields(cpu.Policy))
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


class EncoderDeclarationError(ValueError):
    """Content-free refusal of the entire encoder declaration admission."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class EncoderDeclaration:
    """One closed immutable non-disclosing nominal encoder declaration.

    ``repr=False`` keeps every path, digest and policy value out of the
    record repr, and slots close the record's own field inventory.
    ``definition``, ``tokenizer_definition``, ``tokenizer_runtime``,
    ``cpu_runtime`` and ``worker_policy`` are the exact existing nominal
    owner types, constructed only after the complete admission
    validation and re-verified by the post-admission pure source-owner
    validators.  The record is a declaration of references and
    identities; input acceptance is not a file, ownership, inventory or
    authority claim, and the genuine runtime later enforces its actual
    admission under its existing gates.
    """

    manifest: str
    artifact_root: str
    definition: EmbeddingDefinition
    tokenizer_definition: native_tokenizers.Definition
    inventory_id: str
    tokenizer_runtime: native_tokenizers.Runtime
    cpu_runtime: native_tokenizers.Runtime
    worker_policy: cpu.Policy


def _runtime_fields(value):
    """Validate one runtime object as the exact two-string field set."""
    if type(value) is not dict or frozenset(value) != _RUNTIME_KEYS:
        raise ValueError
    for key in _RUNTIME_KEYS:
        if not _root_path_ok(value[key]):
            raise ValueError
    return (value["root"], value["packages"])


def _policy_fields(value):
    """Validate the worker policy as null or the exact bounded field set.

    Null admits the existing default Policy.  Otherwise the keys must be
    exactly the current frozen Policy dataclass field names as a set,
    independent of serialization order, and every value must be an exact
    int of 1 to the cap at the corresponding dataclass field position.
    """
    if value is None:
        return None
    if type(value) is not dict or frozenset(value) != frozenset(_POLICY_FIELDS):
        raise ValueError
    out = []
    for name, cap in zip(_POLICY_FIELDS, _POLICY_CAPS, strict=True):
        item = value[name]
        if type(item) is not int or not 1 <= item <= cap:
            raise ValueError
        out.append(item)
    return tuple(out)


def _validate(root):
    """Apply the exact encoder declaration schema and construct the record.

    Every field-set and type gate holds before the exact existing nominal
    owner objects are constructed; the post-admission pure source-owner
    validators then re-verify the constructed definition, tokenizer
    definition, runtimes and policy.  No bound here is a runtime
    authority: the genuine owner later enforces its actual admission.
    """
    if type(root) is not dict or frozenset(root) != _TOP_KEYS:
        raise ValueError
    if type(root["schema"]) is not int or root["schema"] != _SCHEMA:
        raise ValueError
    manifest = root["manifest"]
    artifact_root = root["artifact_root"]
    if not _root_path_ok(manifest) or not _root_path_ok(artifact_root):
        raise ValueError
    revision = root["checkpoint_revision"]
    checkpoint_sha = root["checkpoint_sha256"]
    tokenizer_sha = root["tokenizer_sha256"]
    inventory_id = root["inventory_id"]
    if (
        type(revision) is not str or _REVISION.fullmatch(revision) is None
        or type(checkpoint_sha) is not str
        or _DIGEST.fullmatch(checkpoint_sha) is None
        or type(tokenizer_sha) is not str
        or _DIGEST.fullmatch(tokenizer_sha) is None
        or type(inventory_id) is not str
        or _DIGEST.fullmatch(inventory_id) is None
    ):
        raise ValueError
    token_values = _runtime_fields(root["tokenizer_runtime"])
    cpu_values = _runtime_fields(root["cpu_runtime"])
    policy_values = _policy_fields(root["worker_policy"])
    tokenizer_artifact = artifact_root + "/" + _TOKENIZER_BASENAME
    if not _root_path_ok(tokenizer_artifact):
        raise ValueError
    definition = EmbeddingDefinition(
        model_name=_MODEL,
        checkpoint_revision=revision,
        checkpoint_sha256=checkpoint_sha,
        tokenizer_revision=revision,
        pooling=_POOLING,
        dimensions=_DIMENSIONS,
    )
    tokenizer_definition = native_tokenizers.Definition(
        Path(tokenizer_artifact),
        tokenizer_sha,
        _BACKEND,
        _ROLE,
        revision,
        _PREPROCESSING,
    )
    tokenizer_runtime = native_tokenizers.Runtime(
        Path(token_values[0]), Path(token_values[1]), _PYTHON
    )
    cpu_runtime = native_tokenizers.Runtime(
        Path(cpu_values[0]), Path(cpu_values[1]), _PYTHON
    )
    policy = (
        cpu.Policy()
        if policy_values is None
        else cpu.Policy(**dict(zip(_POLICY_FIELDS, policy_values, strict=True)))
    )
    # Post-admission pure source-owner validators: the constructed
    # nominal values must satisfy the actual owner requirements exactly.
    session._definition_values(definition)
    session._token_values(tokenizer_definition, definition.checkpoint_revision)
    session._runtime_values(tokenizer_runtime)
    session._runtime_values(cpu_runtime)
    session._cpu_values(policy)
    return EncoderDeclaration(
        manifest,
        artifact_root,
        definition,
        tokenizer_definition,
        inventory_id,
        tokenizer_runtime,
        cpu_runtime,
        policy,
    )


def admit(raw):
    """Admit exact named evaluation CPU encoder declaration bytes.

    Pure byte admission: no filesystem or clock work, no file access, no
    resource work, no selected policy, no pin, no model and no CLI
    command.  One consistent fixed ordinary refusal boundary with
    explicit context suppression covers the byte envelope, the decode,
    the depth, the decoder hooks, the schema and the post-admission
    owner validation; actual first interruptions (``BaseException``
    subclasses) propagate unchanged and keep identity.
    """
    refused = False
    declaration = None
    try:
        if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_RAW:
            raise ValueError
        text = raw.decode("utf-8")
        _depth_check(text)
        root = json.loads(
            text,
            object_pairs_hook=_object_pairs,
            parse_int=_int_token,
            parse_float=_float_token,
            parse_constant=_constant_token,
        )
        declaration = _validate(root)
    except Exception:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as context; from
        # None keeps the suppression explicit for every ordinary
        # refusal, including the byte-envelope refusal.
        raise EncoderDeclarationError() from None
    return declaration
