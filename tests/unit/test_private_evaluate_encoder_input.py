"""Bounded private encoder declaration and manifest loading evidence.

Fully default-collected and offline; no model, network, native or
hosted work.  The valid node drives the exact named encoder path and
the admitted manifest path through owned synthetic files under a
private 0700 root with the genuine bounded reader and the genuine
pure encoder declaration parser, proving the inclusive 65,536-byte
declaration and 262,144-byte manifest caps with real transport, the
identical original end under every read, the four original-end
observations, the one actual parser call over the exact admitted
bytes, the exact nominal record with the parsed nominal owner types
and the exact raw manifest bytes intact, the non-disclosing repr, the
actual held and closed file bytes and the current known closure of
every opened descriptor.  The refusal node proves the exact
NamedDeclaration type gate, the bounded-end positive and negative
boundaries, the one-byte-over declaration and manifest leaves, the
actual late declaration phase and the actual late manifest result, a
synthetic ordinary reader or parser fault, and the first interruption
at each reader and parser seam: every ordinary refusal is the one
fixed content-free refusal with zero later file or parser work and no
result, the actual first interruption keeps its identity, and no
layer-owned transient raw value or partially assembled result is
retained in any retained frame of the layer.
"""

import dataclasses
import os
import time

import pytest

from slaif_raggedized_helper import cpu_embedding_worker as cpu
from slaif_raggedized_helper import native_tokenizers
from slaif_raggedized_helper import private_evaluate_declaration as declaration
from slaif_raggedized_helper import private_evaluate_encoder_declaration as parser
from slaif_raggedized_helper import private_evaluate_encoder_input as mod
from slaif_raggedized_helper import private_evaluate_input_file as input_file
from slaif_raggedized_helper import schema

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluate_encoder_declaration as parser_fixture
import test_private_evaluation_preflight as preflight_fixture

_MESSAGE = "private named evaluation encoder input loading refused"
_DECL_CAP = 65536
_MANIFEST_CAP = 262144


def _payload(kind, size):
    unit = (kind.encode("ascii") + b"-synthetic-") * 16
    return (unit * (size // len(unit) + 1))[:size]


def _encoder_raw(manifest_path, size=None):
    raw = parser_fixture._raw(parser_fixture._obj(manifest=str(manifest_path)))
    if size is not None:
        raw = raw + b" " * (size - len(raw))
    return raw


def _named(encoder_path):
    return declaration.admit(
        decl_fixture._raw(
            decl_fixture._obj(paths=decl_fixture._paths(encoder=str(encoder_path)))
        )
    )


def _is_file_open(flags):
    # Directory opens of the walk carry O_DIRECTORY and never O_NONBLOCK;
    # the owned leaf open is the only O_NONBLOCK open of the operation.
    return bool(flags & os.O_NONBLOCK)


def _leaf_opens_for(opens, name):
    return [item for item in opens if _is_file_open(item[2]) and item[1] == name]


def _retained_layer_refs(error):
    # Independent input-retention assertion: no retained frame of the
    # encoder input layer module may still hold an owned bytes
    # reference or a partially assembled result after a refusal.
    # Type observation only; no value is compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith(
            "/src/slaif_raggedized_helper/private_evaluate_encoder_input.py"
        ):
            for name, value in frame.f_locals.items():
                if type(value) is bytes or type(value) is mod.EncoderInput:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def test_valid_encoder_input_proves_exact_declaration_and_manifest_flow(tmp_path, monkeypatch):
    # The bounded forbidden execution seams normalize any touch to an
    # escaping sentinel, so a successful load proves the encoder input
    # loading boundary: no runtime access, staging, child work, plan
    # or pin selection or external result work.
    preflight_fixture.no_execution_boundaries(monkeypatch)

    open_events = []
    close_events = []
    real_open = os.open
    real_close = os.close

    def spying_open(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        open_events.append((fd, name, flags))
        return fd

    def spying_close(fd, *args, **kwargs):
        close_events.append(fd)
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    monkeypatch.setattr(os, "close", spying_close)

    observations = []

    class _Clock:
        def monotonic(self):
            value = time.monotonic()
            observations.append(value)
            return value

    monkeypatch.setattr(mod, "time", _Clock())

    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)

    # The owned declaration is exactly the actual inclusive encoder
    # declaration cap and the owned manifest is exactly the actual
    # inclusive embedding manifest cap, proving both caps with real
    # transport.
    manifest_path = root / "manifest.bin"
    enc_path = root / "encoder-declaration.json"
    enc_raw = _encoder_raw(manifest_path, size=_DECL_CAP)
    assert len(enc_raw) == _DECL_CAP
    manifest = _payload("embedding_manifest", _MANIFEST_CAP)
    assert len(manifest) == _MANIFEST_CAP
    enc_path.write_bytes(enc_raw)
    enc_path.chmod(0o400)
    manifest_path.write_bytes(manifest)
    manifest_path.chmod(0o600)

    named = _named(enc_path)
    assert named.encoder == str(enc_path)

    reads = []
    parses = []
    real_read = input_file.read
    real_admit = parser.admit

    def read_witness(kind, path, end):
        reads.append((kind, path, end))
        return real_read(kind, path, end)

    def admit_witness(raw):
        parses.append(raw)
        return real_admit(raw)

    monkeypatch.setattr(input_file, "read", read_witness)
    monkeypatch.setattr(parser, "admit", admit_witness)

    end = time.monotonic() + 10.0
    record = mod.load(named, end)

    # The genuine bounded reads happen in encoder declaration then
    # manifest order, each over the exact sole path and the identical
    # original end object.
    assert [item[0] for item in reads] == ["encoder_declaration", "embedding_manifest"]
    assert [item[1] for item in reads] == [str(enc_path), str(manifest_path)]
    for item in reads:
        assert item[2] is end

    # One actual encoder declaration parse over the exact admitted
    # bytes, after the actual declaration read and release.
    assert len(parses) == 1
    assert parses[0] == enc_raw

    # The identical original end is observed before the file work,
    # after the actual declaration read and release, after the actual
    # parse, and after the actual known manifest release, before the
    # result: exactly four observations under the one end.
    assert len(observations) == 4

    # The closed immutable non-disclosing record binds the exact
    # admitted encoder declaration and the held raw manifest bytes,
    # with the parsed nominal owner types left intact.
    assert type(record) is mod.EncoderInput
    assert type(record.declaration) is parser.EncoderDeclaration
    assert record.declaration.manifest == str(manifest_path)
    assert record.declaration.artifact_root == parser_fixture._ARTIFACT_ROOT
    assert record.declaration.inventory_id == parser_fixture._INVENTORY
    assert type(record.declaration.definition) is schema.EmbeddingDefinition
    assert type(record.declaration.tokenizer_definition) is native_tokenizers.Definition
    assert type(record.declaration.tokenizer_runtime) is native_tokenizers.Runtime
    assert type(record.declaration.cpu_runtime) is native_tokenizers.Runtime
    assert type(record.declaration.worker_policy) is cpu.Policy
    assert type(record.manifest) is bytes
    assert record.manifest == manifest
    # The record is frozen and its repr discloses nothing.
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.manifest = b"other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.declaration = None
    rendered = repr(record)
    for value in (str(enc_path), str(manifest_path), parser_fixture._INVENTORY,
                  "embedding_manifest-synthetic-"):
        assert value not in rendered

    # The load completed strictly under the one shared original
    # cutoff, with current known closure of every opened descriptor.
    assert time.monotonic() < end
    assert len(close_events) == len(open_events)
    for fd in {fd for fd, _, _ in open_events}:
        with pytest.raises(OSError):
            os.fstat(fd)


def test_bounded_encoder_input_refusal_proves_zero_later_work_and_identity(tmp_path, monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)

    open_events = []
    close_events = []
    real_open = os.open
    real_close = os.close

    def spying_open(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        open_events.append((fd, name, flags))
        return fd

    def spying_close(fd, *args, **kwargs):
        close_events.append(fd)
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    monkeypatch.setattr(os, "close", spying_close)

    advance = [0.0]

    class _Clock:
        def monotonic(self):
            return time.monotonic() + advance[0]

    monkeypatch.setattr(mod, "time", _Clock())

    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)

    manifest_path = root / "manifest.bin"
    enc_path = root / "encoder-declaration.json"
    enc_path.write_bytes(_encoder_raw(manifest_path))
    enc_path.chmod(0o400)
    manifest_path.write_bytes(b"m")
    manifest_path.chmod(0o600)
    named = _named(enc_path)

    reads = []
    parses = []
    real_read = input_file.read
    real_admit = parser.admit

    def read_witness(kind, path, end):
        reads.append((kind, path, end))
        return real_read(kind, path, end)

    def admit_witness(raw):
        parses.append(raw)
        return real_admit(raw)

    monkeypatch.setattr(input_file, "read", read_witness)
    monkeypatch.setattr(parser, "admit", admit_witness)

    def fixed_refusal(call):
        with pytest.raises(mod.EncoderInputLoadingError) as caught:
            call()
        # The one fixed input-free diagnostic: no path or value escapes.
        assert str(caught.value) == _MESSAGE
        return caught.value

    def no_leaf_open():
        assert not any(_is_file_open(flags) for _, _, flags in open_events)

    # --- the exact NamedDeclaration type and the bounded end keep the
    # refusal before any file work
    encoder_record = parser.admit(parser_fixture._raw(parser_fixture._obj()))
    for wrong in (None, b"", "/srv/raggedized/encoder.json", 5,
                  {"encoder": str(enc_path)}, encoder_record):
        open_events.clear()
        close_events.clear()
        fixed_refusal(lambda wrong=wrong: mod.load(wrong, time.monotonic() + 10.0))
        no_leaf_open()
        assert len(open_events) == 0
    for end in (30, 30.0, "30", float("nan"), float("inf"), float("-inf"),
                time.monotonic(), time.monotonic() - 1.0, time.monotonic() + 30.5):
        open_events.clear()
        close_events.clear()
        fixed_refusal(lambda end=end: mod.load(named, end))
        no_leaf_open()
        assert len(open_events) == 0

    # --- the actual inclusive 30-second remaining boundary is admitted
    # by the initial cooperative admission
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    record = mod.load(named, time.monotonic() + 30.0)
    assert type(record) is mod.EncoderInput
    assert record.manifest == b"m"
    assert len(close_events) == len(open_events)

    # --- the one-byte-over declaration leaf refuses at the actual cap
    # probe before any parser or manifest work
    big_enc = root / "encoder-declaration-big"
    big_enc.write_bytes(_payload("encoder_declaration", _DECL_CAP + 1))
    big_enc.chmod(0o400)
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    fixed_refusal(lambda: mod.load(_named(big_enc), time.monotonic() + 10.0))
    no_leaf_open()
    assert [item[0] for item in reads] == ["encoder_declaration"]
    assert parses == []
    assert len(close_events) == len(open_events)

    # --- the one-byte-over manifest leaf refuses at the actual cap
    # probe after the genuine declaration read and parse, with no
    # manifest payload and no result
    manifest_path.write_bytes(_payload("embedding_manifest", _MANIFEST_CAP + 1))
    manifest_path.chmod(0o600)
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    exc = fixed_refusal(lambda: mod.load(named, time.monotonic() + 10.0))
    assert [item[0] for item in reads] == ["encoder_declaration", "embedding_manifest"]
    assert len(parses) == 1
    assert _leaf_opens_for(open_events, "manifest.bin") == []
    assert _retained_layer_refs(exc) == []
    assert len(close_events) == len(open_events)
    # The one-byte manifest minimum is admitted.
    manifest_path.write_bytes(b"m")
    reads.clear()
    parses.clear()
    record = mod.load(named, time.monotonic() + 10.0)
    assert record.manifest == b"m"

    # --- actual late phase after the genuine declaration read and
    # release: zero declaration parses, zero manifest reads, no result
    def late_declaration_read(kind, path, end):
        reads.append((kind, path, end))
        if kind == "encoder_declaration":
            result = real_read(kind, path, end)
            advance[0] = 11.0
            return result
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", late_declaration_read)
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    exc = fixed_refusal(lambda: mod.load(named, time.monotonic() + 10.0))
    assert [item[0] for item in reads] == ["encoder_declaration"]
    assert parses == []
    assert _retained_layer_refs(exc) == []
    assert len(close_events) == len(open_events)
    advance[0] = 0.0
    monkeypatch.setattr(input_file, "read", read_witness)

    # --- actual late manifest result: the genuine manifest read and
    # known release complete, the terminal observation is late, and no
    # result is released with the layer-owned values cleared
    def late_manifest_read(kind, path, end):
        reads.append((kind, path, end))
        if kind == "embedding_manifest":
            result = real_read(kind, path, end)
            advance[0] = 11.0
            return result
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", late_manifest_read)
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    exc = fixed_refusal(lambda: mod.load(named, time.monotonic() + 10.0))
    assert [item[0] for item in reads] == ["encoder_declaration", "embedding_manifest"]
    assert len(parses) == 1
    assert _retained_layer_refs(exc) == []
    assert len(close_events) == len(open_events)
    advance[0] = 0.0
    monkeypatch.setattr(input_file, "read", read_witness)

    # --- a synthetic ordinary reader fault: zero parser work, zero
    # manifest work, no result
    missing = root / "encoder-declaration-missing"
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    exc = fixed_refusal(lambda: mod.load(_named(missing), time.monotonic() + 10.0))
    no_leaf_open()
    assert [item[0] for item in reads] == ["encoder_declaration"]
    assert parses == []
    assert _retained_layer_refs(exc) == []
    assert len(close_events) == len(open_events)

    # --- a synthetic ordinary parser fault: the genuine declaration
    # read completes, then zero manifest work, no result, and no
    # layer-owned transient raw value retained
    bad_enc = root / "encoder-declaration-bad"
    bad_enc.write_bytes(b"{malformed")
    bad_enc.chmod(0o400)
    reads.clear()
    parses.clear()
    open_events.clear()
    close_events.clear()
    exc = fixed_refusal(lambda: mod.load(_named(bad_enc), time.monotonic() + 10.0))
    assert [item[0] for item in reads] == ["encoder_declaration"]
    assert len(parses) == 1
    assert _leaf_opens_for(open_events, "manifest.bin") == []
    assert _retained_layer_refs(exc) == []
    assert len(close_events) == len(open_events)

    # --- the actual first interruption keeps its identity at every
    # reader and parser seam, with no layer-owned transient raw value
    # or partially assembled result retained
    class _Interrupt(BaseException):
        pass

    sentinel = _Interrupt()
    caught = []

    def interrupt_declaration_read(kind, path, end):
        if kind == "encoder_declaration":
            raise sentinel
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", interrupt_declaration_read)
    reads.clear()
    parses.clear()
    try:
        mod.load(named, time.monotonic() + 10.0)
    except _Interrupt as exc:
        caught.append(exc)
    assert len(caught) == 1
    assert caught[0] is sentinel
    assert parses == []
    assert _retained_layer_refs(sentinel) == []

    def interrupt_parse(raw):
        raise sentinel

    monkeypatch.setattr(input_file, "read", read_witness)
    monkeypatch.setattr(parser, "admit", interrupt_parse)
    reads.clear()
    parses.clear()
    caught.clear()
    try:
        mod.load(named, time.monotonic() + 10.0)
    except _Interrupt as exc:
        caught.append(exc)
    assert len(caught) == 1
    assert caught[0] is sentinel
    assert _retained_layer_refs(sentinel) == []
    monkeypatch.setattr(parser, "admit", admit_witness)

    def interrupt_manifest_read(kind, path, end):
        if kind == "embedding_manifest":
            raise sentinel
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", interrupt_manifest_read)
    reads.clear()
    parses.clear()
    caught.clear()
    try:
        mod.load(named, time.monotonic() + 10.0)
    except _Interrupt as exc:
        caught.append(exc)
    assert len(caught) == 1
    assert caught[0] is sentinel
    # The partially assembled result is released from every retained
    # frame of the layer.
    assert _retained_layer_refs(sentinel) == []
