"""Bounded private startup observation of the selected enriched
snapshot identity (objective 014,
PAR-014-STARTUP-SNAPSHOT-IDENTITY-A).

The fixed private entry
(``raw_snapshot_selection.observe_selected_enriched_startup``) adds
one bounded fixed-end identity observation to the selected enriched
owner.  The real selected product setup of the retained
``test_enriched_snapshot_query_composition`` is reused unchanged:
one actual final enriched publication on its own private root - the
actual staged builder output bound, before publication, to the
actual admitted encoder space, definition, query policy and
execution fingerprints of the separately controlled resident CPU
session over the controlled synthetic worker fixture - is selected
at generation 1, and the observation under the trusted exact finite
float original observation end confirms the exact selected snapshot
identity and generation: the actual current pointer compared under
the existing selection lock before the enriched load, the validated
final enriched core supplying the four query identity fields to the
existing bounded startup encoder check under the same absolute end,
the original absolute end checked across the post-confirmation
namespace operation, the existing bounded ownership cleanup run, and
the original absolute end checked once more after the fully
constructed bounded result is admitted, with the observation-time
work counted: exactly one bounded enriched load, and zero encoding,
model dispatch, request admission, publication mutation and encoder
close work, the borrowed stores and encoder left caller-owned.

Witnesses the bounded controls, each keeping the existing fixed
content-free refusal stable with the borrowed encoder left available
for normal use: the changed core identity, the wrong encoder
declaration over a second actual session of a different admitted
space, the selection change at the final observation, the ordinary
metadata failure, the ownership cleanup refusal, the final clock
crossing and the non-Exception interruption identity preserved.
The absent, raw-family, changed and wrong-generation pointers and
the foreign end, expectation and encoder are refused before any
load and any encoder check.

All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the approved pinned synthetic CPU setup
are the only execution, and the resident session runs the controlled
synthetic worker and loads no model package or weights.
Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import json
import os
import sys
import time
from dataclasses import FrozenInstanceError, fields, replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_cpu_embedding_backend import make_tree  # noqa: E402
from test_cpu_embedding_worker_composition import FAKE  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _build,
    _ids,
    _third_original,
)
from test_enriched_snapshot_query_composition import (  # noqa: E402
    TEXT,
    _bound_builder,
    _session,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    enc,
    final_id_of,
    publish,
    readback,
    select,
    tree,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_isolated_cpu_embedding import (FIXED_CLOCK_START,  # noqa: E402
                                         FixedClock)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    cpu_embedding_worker,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_artifacts,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_membership as membership,
    raw_snapshot_selection as selection,
    schema,
)

VALID_ID = "sha256:" + "e" * 64
OTHER_ID = "sha256:" + "f" * 64
SOURCE_VIEW = selection.observe_selected_enriched_startup_source_view


def _observed(identity):
    # The exact observed session declaration in the existing
    # downstream declaration order.
    return (
        identity["space"],
        identity["definition"],
        identity["policy"],
        identity["execution"],
    )


def _observe(
    w, snapshot_id, generation, end=None, encoder=None,
    *, observer=selection.observe_selected_enriched_startup,
):
    if end is None:
        end = time.monotonic() + 30.0
    d = w["d"]
    return observer(
        end,
        snapshot_id,
        generation,
        d["store"],
        d["derived"],
        str(w["root"]),
        encoder if encoder is not None else w["encoder"],
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def _count_encode(monkeypatch):
    # One class-level guard over the shared guarded encode: every
    # resident encode path reaches it, so a non-empty trace is
    # actual observation-time encoding work.
    encoded = []
    real_guarded = q.ResidentQueryEncoder._encode_guarded

    def counted_guarded(self, *args, **kwargs):
        encoded.append(1)
        return real_guarded(self, *args, **kwargs)

    monkeypatch.setattr(q.ResidentQueryEncoder, "_encode_guarded", counted_guarded)
    return encoded


def _count_loads(monkeypatch):
    loads = []
    real_load = selection.reader.load_enriched_directory

    def counting_load(*args, **kwargs):
        loads.append(1)
        return real_load(*args, **kwargs)

    monkeypatch.setattr(selection.reader, "load_enriched_directory", counting_load)
    return loads


def _light_world(tmp_path, monkeypatch):
    # The exact-type caller-owned encoder owner without a live
    # session: the light controls all refuse before any load and any
    # encoder work, and the class-level guard witnesses that no
    # startup identity check and no enriched load is even attempted.
    encoder = object.__new__(q.ResidentQueryEncoder)
    root = tmp_path / "root"
    root.mkdir(mode=0o700)
    checked = []

    def guarded_check(self, op_end, expected):
        checked.append(1)
        raise AssertionError("startup identity check must not begin")

    monkeypatch.setattr(q.ResidentQueryEncoder, "_check_startup_identity",
                        guarded_check)

    def guarded_load(*args, **kwargs):
        raise AssertionError("enriched load must not begin")

    loads = []

    def counting_load(*args, **kwargs):
        loads.append(1)
        return guarded_load(*args, **kwargs)

    monkeypatch.setattr(selection.reader, "load_enriched_directory", counting_load)
    return dict(encoder=encoder, root=root, checked=checked, loads=loads)


def _light_observe(
    w, snapshot_id, generation, end=None, encoder=None,
    *, observer=selection.observe_selected_enriched_startup,
):
    if end is None:
        end = time.monotonic() + 30.0
    return observer(
        end,
        snapshot_id,
        generation,
        None,
        None,
        str(w["root"]),
        encoder if encoder is not None else w["encoder"],
        owners=(),
        grants=None,
        restrictions=None,
        template_id=None,
        policy=None,
    )


def _write_pointer(root, pointer_bytes):
    path = root / "current.json"
    if os.path.exists(str(path)):
        os.chmod(str(path), 0o600)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, pointer_bytes)
        os.fchmod(fd, 0o400)
    finally:
        os.close(fd)


def _alt_session(d, tmp_path, monkeypatch):
    # The retained real product session setup under a different
    # worker policy: the same controlled synthetic worker fixture
    # over the same admitted space, so the actual admitted execution
    # declaration differs from the bound candidate.
    cpu_root = tmp_path / "alt-cpu-artifacts"
    manifest, _, _, definition, token = make_tree(cpu_root)
    data = d["defs"][1].artifact.read_bytes()
    (cpu_root / "tokenizer.json").write_bytes(data)
    entry = next(item for item in manifest["files"] if item["role"] == "tokenizer")
    entry.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, cpu_root)
    token = replace(token, sha256=entry["sha256"])
    script = tmp_path / "alt-synthetic-framework.py"
    script.write_text(FAKE)
    original = cpu_embedding_worker._argv

    def isolated_fixture(*args):
        argv = original(*args)
        argv[argv.index("/worker.py") - 1] = str(script)
        return argv

    monkeypatch.setattr(cpu_embedding_worker, "_argv", isolated_fixture)
    cpu_runtime = native_tokenizers.Runtime(
        Path(os.environ["SLAIF_CPU_V2_TEST_ROOT"]),
        Path(os.environ["SLAIF_CPU_V2_TEST_PACKAGES"]),
        "python3.12",
    )
    worker_policy = cpu_embedding_worker.Policy(
        address_bytes=1024**3, cpu_seconds=31, lifetime_seconds=120
    )
    encoder = q.ResidentQueryEncoder(
        raw,
        cpu_root,
        definition,
        token,
        inv.inventory_id,
        d["runtime"],
        cpu_runtime,
        worker_policy=worker_policy,
    )
    encoder.__enter__()
    query = encoder.encode_query(TEXT)
    return encoder, dict(
        space=query.space_id,
        definition=query.definition_fingerprint,
        policy=query.query_policy_id,
        execution=query.execution_fingerprint[7:],
    )


@pytest.fixture()
def startup_selected_world(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        staged = _bound_builder(d, _ids(d, bundle_e_id), identity)
        final_id = final_id_of(staged.core_bytes)
        published = publish(d, root, staged.core_bytes, staged.files)
        assert published.created and published.snapshot_id == final_id
        first = select(d, root, final_id)
        assert first.pointer.generation == 1
        yield dict(
            d=d,
            root=root,
            encoder=encoder,
            identity=identity,
            staged=staged,
            ids=_ids(d, bundle_e_id),
            final_id=final_id,
            pointer=first.pointer.pointer_bytes,
        )
    finally:
        encoder.close()


def test_startup_observation_confirms_the_exact_selected_identity_once(
        startup_selected_world, monkeypatch):
    # The positive synthetic fixture: the actual final enriched
    # publication bound to the actual admitted resident session is
    # selected at generation 1, and the fixed private startup
    # observation confirms the exact selected snapshot identity and
    # generation once under the trusted original observation end,
    # tracing exactly one bounded enriched load and zero encoding,
    # model dispatch, request admission, publication mutation and
    # encoder close work, leaving the borrowed encoder available for
    # normal use.
    w = startup_selected_world
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    before = tree(w["root"])
    identity = _observe(w, w["final_id"], 1)
    assert type(identity) is selection.StartupSelectionIdentity
    assert (identity.snapshot_id, identity.generation) == (w["final_id"], 1)
    # The observation-time work is the one bounded enriched load and
    # no encoder work of any kind.
    assert loads == [1]
    assert encoded == []
    # The pointer bytes and the private root stay unchanged.
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert tree(w["root"]) == before
    # The borrowed caller-owned encoder stays available for normal
    # use: the ordinary encode path runs unchanged on the same opened
    # session with the same actual admitted identity.
    result = w["encoder"].encode_query(TEXT)
    assert type(result) is q.QueryEmbedding
    assert result.payload_sha256 == w["identity"]["query"].payload_sha256
    assert (
        result.space_id,
        result.definition_fingerprint,
        result.query_policy_id,
        result.execution_fingerprint,
    ) == (
        w["identity"]["space"],
        w["identity"]["definition"],
        w["identity"]["policy"],
        "sha256:" + w["identity"]["execution"],
    )
    assert encoded == [1]
    assert loads == [1]
    assert w["encoder"]._state == "open"


def test_changed_core_identity_refused_and_owner_available(
        startup_selected_world, monkeypatch):
    # The selected candidate whose validated final core declares the
    # dual synthetic context identity instead of the actual admitted
    # session refuses at the existing bounded startup encoder check
    # with the fixed content-free refusal, and the borrowed encoder
    # keeps its normal encode path.
    w = startup_selected_world
    d = w["d"]
    # The same staged builder output with the dual synthetic context
    # identity instead of the actual admitted session.
    staged = _build(d, w["ids"])
    final_s = final_id_of(staged.core_bytes)
    assert final_s != w["final_id"]
    publish(d, w["root"], staged.core_bytes, staged.files)
    second = select(d, w["root"], final_s, w["pointer"])
    assert second.pointer.generation == 2
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    with pytest.raises(selection.SelectionError):
        _observe(w, final_s, 2)
    assert loads == [1]
    assert encoded == []
    # The borrowed encoder keeps its normal encode path.
    result = w["encoder"].encode_query(TEXT)
    assert type(result) is q.QueryEmbedding
    assert result.payload_sha256 == w["identity"]["query"].payload_sha256
    assert encoded == [1]


def test_wrong_encoder_declaration_refused_and_owner_available(
        startup_selected_world, tmp_path, monkeypatch):
    # A second actual resident session whose admitted execution
    # declaration differs from the bound candidate refuses at the
    # existing bounded startup encoder check, and both caller-owned
    # sessions stay available for normal use.
    w = startup_selected_world
    d = w["d"]
    encoder2, identity2 = _alt_session(d, tmp_path, monkeypatch)
    try:
        assert (
            identity2["space"] == w["identity"]["space"]
            and identity2["execution"] != w["identity"]["execution"]
        )
        encoded = _count_encode(monkeypatch)
        loads = _count_loads(monkeypatch)
        with pytest.raises(selection.SelectionError):
            _observe(w, w["final_id"], 1, encoder=encoder2)
        assert loads == [1]
        assert encoded == []
        # Both caller-owned sessions stay available for normal use.
        result = w["encoder"].encode_query(TEXT)
        assert type(result) is q.QueryEmbedding
        assert result.payload_sha256 == w["identity"]["query"].payload_sha256
        assert encoded == [1]
    finally:
        encoder2.close()


def test_selection_change_at_final_observation_refused(startup_selected_world, monkeypatch):
    _selection_change_at_final_observation_refused(startup_selected_world, monkeypatch)


def _selection_change_at_final_observation_refused(
    startup_selected_world, monkeypatch, observer=selection.observe_selected_enriched_startup,
):
    # The actual selection that crosses the final observation after
    # the encoder confirmation is refused by the exact pointer
    # recheck, and the real selection is kept for the re-read.
    w = startup_selected_world
    changed = selection._encode_enriched(2, w["final_id"])
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    checked = []
    real_check = w["encoder"]._check_startup_identity

    def check_then_change(op_end, expected):
        checked.append(1)
        result = real_check(op_end, expected)
        _write_pointer(w["root"], changed)
        return result

    monkeypatch.setattr(w["encoder"], "_check_startup_identity", check_then_change)
    with pytest.raises(selection.SelectionError):
        _observe(w, w["final_id"], 1, observer=observer)
    assert checked == [1]
    assert loads == [1]
    assert encoded == []
    # The actual selection that crossed the final observation is
    # kept, and the fixed enriched readback returns it.
    assert (w["root"] / "current.json").read_bytes() == changed
    current = readback(w["d"], w["root"])
    assert current.pointer.generation == 2
    assert current.pointer.pointer_bytes == changed


def test_ordinary_metadata_failure_refused_and_evidence_preserved(
        startup_selected_world, monkeypatch):
    # The altered final core (the fixed verification policy in failed
    # state) refuses at the real owner boundary before any encoder
    # work, with the altered durable evidence and the pointer
    # preserved and the borrowed encoder still available.
    w = startup_selected_world
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    core_path = w["root"] / "snapshots" / w["final_id"][7:] / ".core.json"
    core = json.loads(core_path.read_bytes())
    core["validation"] = {"state": "failed", "validator_fingerprint": "f" * 64}
    altered = enc(core)
    os.chmod(str(core_path), 0o600)
    core_path.write_bytes(altered)
    os.chmod(str(core_path), 0o400)
    with pytest.raises(selection.SelectionError):
        _observe(w, w["final_id"], 1)
    assert loads == [1]
    assert encoded == []
    # The altered durable evidence and the pointer stay preserved.
    assert core_path.read_bytes() == altered
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    # The borrowed encoder keeps its normal encode path.
    result = w["encoder"].encode_query(TEXT)
    assert type(result) is q.QueryEmbedding
    assert encoded == [1]


def test_ownership_cleanup_refusal_kept_and_pending(startup_selected_world, monkeypatch):
    _ownership_cleanup_refusal_kept_and_pending(startup_selected_world, monkeypatch)


def _ownership_cleanup_refusal_kept_and_pending(
    startup_selected_world, monkeypatch, observer=selection.observe_selected_enriched_startup,
):
    # The ordinary close fault armed after the actual encoder check
    # keeps the truthfully unknown close: the observation refuses
    # with the fixed refusal, the operation stays pending for its
    # one retry, and the retry reports the unknown close outcome.
    w = startup_selected_world
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    checked = []
    real_check = w["encoder"]._check_startup_identity
    real_close = selection.reader._Owner.close
    targets = {str(w["root"]), str(w["root"] / "snapshots")}

    def fault_close(self, fd):
        try:
            target = os.readlink("/proc/self/fd/%d" % fd)
        except OSError:
            target = None
        if target in targets:
            # The fault reports an uncertain result after the actual test fd closes.
            real_close(self, fd)
            self.unknown.add(fd)
            raise OSError("controlled close refusal")
        return real_close(self, fd)

    def check_then_arm(op_end, expected):
        checked.append(1)
        result = real_check(op_end, expected)
        monkeypatch.setattr(selection.reader._Owner, "close", fault_close)
        return result

    monkeypatch.setattr(w["encoder"], "_check_startup_identity", check_then_arm)
    before = len(selection._pending)
    with pytest.raises(selection.SelectionError):
        _observe(w, w["final_id"], 1, observer=observer)
    assert checked == [1]
    assert loads == [1]
    assert encoded == []
    # The ownership cleanup refusal is kept and the operation stays
    # pending for its one retry, which reports the unknown close.
    assert len(selection._pending) == before + 1
    op = selection._pending[before]
    assert type(op) is selection._Operation and op.path == str(w["root"])
    try:
        result = op.retry_cleanup()
        assert type(result) is selection.CleanupPendingError
    finally:
        selection._pending.remove(op)
    # The pointer and the private root stay intact with no staged
    # pointer residue.
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert not list(w["root"].glob(".selection-*"))
    assert w["encoder"]._state == "open"


def test_final_clock_crossing_refuses_the_identity(
        startup_selected_world, monkeypatch):
    # The controlled monotonic crossing after the actual encoder
    # confirmation reaches the original absolute end checked across
    # the post-confirmation namespace operation, and the same open
    # encoder still confirms under an unspent original end.
    w = startup_selected_world
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(time, "monotonic", clock)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    checked = []
    real_check = w["encoder"]._check_startup_identity

    def check_then_cross(op_end, expected):
        checked.append(1)
        result = real_check(op_end, expected)
        clock.advance(10.0)
        return result

    monkeypatch.setattr(w["encoder"], "_check_startup_identity", check_then_cross)
    with pytest.raises(selection.SelectionError):
        _observe(w, w["final_id"], 1, end=FIXED_CLOCK_START + 5.0)
    assert checked == [1]
    assert loads == [1]
    assert encoded == []
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    # The same open encoder still confirms under an unspent original
    # end while the controlled clock holds.
    confirmed = w["encoder"]._check_startup_identity(
        FIXED_CLOCK_START + 30.0, _observed(w["identity"]))
    assert type(confirmed) is q.QueryIdentityConfirmed


def test_interrupt_identity_preserved_and_root_untouched(startup_selected_world, monkeypatch):
    _interrupt_identity_preserved_and_root_untouched(startup_selected_world, monkeypatch)


def _interrupt_identity_preserved_and_root_untouched(
    startup_selected_world, monkeypatch, observer=selection.observe_selected_enriched_startup,
):
    # The original non-Exception interruption raised at the encoder
    # check passes through with its identity preserved, no pending
    # operation and the private root untouched.
    w = startup_selected_world
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)

    class Uncooperative(BaseException):
        def __setattr__(self, name, value):
            raise AssertionError("interruption identity must stay original")

    interrupt = Uncooperative("observed interruption")

    def interrupting(op_end, expected):
        raise interrupt

    monkeypatch.setattr(w["encoder"], "_check_startup_identity", interrupting)
    before = len(selection._pending)
    before_tree = tree(w["root"])
    with pytest.raises(type(interrupt)) as exc:
        _observe(w, w["final_id"], 1, observer=observer)
    assert exc.value is interrupt
    assert loads == [1]
    assert encoded == []
    # The original interruption passes through with no pending
    # operation and the private root untouched.
    assert len(selection._pending) == before
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert tree(w["root"]) == before_tree
    assert w["encoder"]._state == "open"


def test_absent_pointer_refused_before_load(tmp_path, monkeypatch):
    # The configured private root without any current pointer
    # refuses before any load and any encoder check, and the shared
    # selection lock stays released and available.
    w = _light_world(tmp_path, monkeypatch)
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1)
    assert w["loads"] == []
    assert w["checked"] == []
    # The shared selection lock is released and the namespace stays
    # available to the fixed enriched readback.
    assert selection.read_selected_enriched_data(
        None,
        None,
        str(w["root"]),
        owners=(),
        grants=None,
        restrictions=None,
        template_id=None,
        policy=None,
    ) is None
    assert w["loads"] == []
    assert w["checked"] == []


def test_raw_family_pointer_refused_before_load(tmp_path, monkeypatch):
    # The raw-family pointer bytes refuse at the closed canonical
    # pointer parse before any load and any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    _write_pointer(w["root"], selection._encode(1, VALID_ID))
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1)
    assert w["loads"] == []
    assert w["checked"] == []


def test_changed_pointer_refused_before_load(tmp_path, monkeypatch):
    _changed_pointer_refused_before_load(tmp_path, monkeypatch)


def _changed_pointer_refused_before_load(
    tmp_path, monkeypatch, observer=selection.observe_selected_enriched_startup,
):
    # The current pointer of the exact family but a different
    # snapshot identity refuses the expectation comparison before
    # any load and any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    _write_pointer(w["root"], selection._encode_enriched(1, OTHER_ID))
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1, observer=observer)
    assert w["loads"] == []
    assert w["checked"] == []


def test_wrong_generation_refused_before_load(tmp_path, monkeypatch):
    _wrong_generation_refused_before_load(tmp_path, monkeypatch)


def _wrong_generation_refused_before_load(
    tmp_path, monkeypatch, observer=selection.observe_selected_enriched_startup,
):
    # The current pointer of the exact family and identity at a
    # different generation refuses the expectation comparison before
    # any load and any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    _write_pointer(w["root"], selection._encode_enriched(2, VALID_ID))
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1, observer=observer)
    assert w["loads"] == []
    assert w["checked"] == []


@pytest.mark.parametrize(
    "end",
    [None, True, b"x", 30, "1.0", float("nan"), float("inf"),
     "spent", "late-budget"],
    ids=("none", "bool", "bytes", "int", "str", "nan", "inf",
         "spent", "late-budget"),
)
def test_foreign_end_refused_before_work(tmp_path, monkeypatch, end):
    # The exact finite float original observation end is required
    # before any work: the foreign, spent and over-budget ends all
    # refuse before any load and any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    if end == "spent":
        end = time.monotonic() - 1.0
    elif end == "late-budget":
        end = time.monotonic() + 121.0
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1, end=end)
    assert w["loads"] == []
    assert w["checked"] == []


@pytest.mark.parametrize(
    ("snapshot_id", "generation"),
    [
        ("e" * 64, 1),
        ("sha256:" + "g" * 64, 1),
        ("sha256:" + "e" * 63, 1),
        ("sha256:" + "e" * 64, 0),
        ("sha256:" + "e" * 64, -1),
        ("sha256:" + "e" * 64, True),
        ("sha256:" + "e" * 64, "1"),
    ],
    ids=("bare-id", "non-hex-id", "short-id", "zero-generation",
         "negative-generation", "bool-generation", "str-generation"),
)
def test_foreign_expectation_refused_before_work(
        tmp_path, monkeypatch, snapshot_id, generation):
    # The exact expected enriched snapshot identity and generation
    # are required before any work: the foreign expectation forms all
    # refuse before any load and any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    with pytest.raises(selection.SelectionError):
        _light_observe(w, snapshot_id, generation)
    assert w["loads"] == []
    assert w["checked"] == []


def test_foreign_encoder_refused_before_work(tmp_path, monkeypatch):
    # The exact caller-owned open resident encoder owner is required
    # before any work: a foreign encoder refuses before any load and
    # any encoder check.
    w = _light_world(tmp_path, monkeypatch)
    with pytest.raises(selection.SelectionError):
        _light_observe(w, VALID_ID, 1, encoder="not-an-encoder")
    assert w["loads"] == []
    assert w["checked"] == []


def test_source_view_projects_the_complete_actual_selected_membership(
    startup_selected_world, monkeypatch,
):
    w = startup_selected_world
    staged = w["staged"]
    core = json.loads(staged.core_bytes)
    entries = json.loads(dict(staged.files)[core["membership_path"]])["entries"]
    expected = tuple(
        (entry["revision_id"], schema.fingerprint({
            "kind": "embedding-source-scope-v1", "scope": entry["scope"],
        })[7:])
        for entry in entries
    )
    assert len({revision_id for revision_id, _ in expected}) == 3
    assert any(not entry["ordinals"] for entry in entries)
    active = tuple(core["sources"]["active_revisions"])
    assert tuple(revision_id for revision_id, _ in expected) == active
    assert expected == tuple(sorted(expected))
    before = tree(w["root"])
    encoded = _count_encode(monkeypatch)
    loads = []
    checks = []
    real_load = selection._Operation.load
    real_check = w["encoder"]._check_startup_identity

    def observe_load(op, originals, derived, pointer):
        loads.append((op.end, originals, derived, pointer.pointer_bytes))
        return real_load(op, originals, derived, pointer)

    def observe_identity(end, observed):
        checks.append((end, observed))
        return real_check(end, observed)

    monkeypatch.setattr(selection._Operation, "load", observe_load)
    monkeypatch.setattr(w["encoder"], "_check_startup_identity", observe_identity)
    end = time.monotonic() + 30.0
    result = _observe(w, w["final_id"], 1, end=end,
                      observer=SOURCE_VIEW)
    assert type(result) is selection.StartupSelectionSourceView
    result_fields = tuple(field.name for field in fields(result))
    assert result_fields == ("snapshot_id", "generation", "revisions")
    assert (result.snapshot_id, result.generation, result.revisions) == (w["final_id"], 1, expected)
    assert type(result.revisions) is tuple
    assert all(type(pair) is tuple and all(type(value) is str for value in pair)
               for pair in result.revisions)
    with pytest.raises(FrozenInstanceError):
        result.generation = 2
    (load_end, originals, derived, pointer_bytes), = loads
    (identity_end, observed_identity), = checks
    assert load_end is identity_end is end
    assert originals is w["d"]["store"] and derived is w["d"]["derived"]
    assert pointer_bytes == w["pointer"] and observed_identity == _observed(w["identity"])
    assert encoded == []
    assert tree(w["root"]) == before

    # The caller still owns the same usable store handles and resident encoder.
    revision, original_bytes = originals.read_verified(expected[0][0], max_bytes=2_000_000)
    assert revision.revision_id == expected[0][0] and len(original_bytes) == revision.source.size
    bundle_id = entries[0]["bundle_container_id"]
    assert hashlib.sha256(derived.load(bundle_id).manifest).hexdigest() == bundle_id
    query = w["encoder"].encode_query(TEXT)
    assert type(query) is q.QueryEmbedding
    assert query.payload_sha256 == w["identity"]["query"].payload_sha256
    assert w["encoder"]._state == "open" and encoded == [1]


def test_source_view_final_cutoff_after_cleanup_withholds_roster(
    startup_selected_world, monkeypatch,
):
    w = startup_selected_world
    before = tree(w["root"])
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(time, "monotonic", clock)
    end = FIXED_CLOCK_START + 20.0
    cleanups = []
    staged = []
    loads = _count_loads(monkeypatch)
    real_cleanup = selection._Operation.cleanup
    real_view = selection.StartupSelectionSourceView

    def observe_view(snapshot_id, generation, revisions):
        result = real_view(snapshot_id, generation, revisions)
        staged.append(result)
        return result

    def cleanup_then_cross(op):
        outcome = real_cleanup(op)
        held_fds = (tuple(op.owner.fds), tuple(op.owner.unknown))
        cleanups.append((op.end, outcome, *held_fds, tuple(staged)))
        clock.advance(20.0)
        return outcome

    monkeypatch.setattr(selection, "StartupSelectionSourceView", observe_view)
    monkeypatch.setattr(selection._Operation, "cleanup", cleanup_then_cross)
    with pytest.raises(selection.SelectionError, match="^snapshot selection refused$"):
        _observe(w, w["final_id"], 1, end=end,
                 observer=SOURCE_VIEW)
    assert loads == [1]
    view, = staged
    assert type(view) is real_view and len(view.revisions) == 3
    assert (view.snapshot_id, view.generation) == (w["final_id"], 1)
    assert cleanups == [(end, None, (), (), (view,))]
    assert cleanups[0][0] is end and time.monotonic() == end
    assert tree(w["root"]) == before and w["encoder"]._state == "open"


@pytest.fixture
def bounded_source_membership():
    # The pure projection control supplies exact nominal records. The actual
    # selection witness above supplies the independently verified membership.
    entries = tuple(
        membership.Entry(
            f"sha256:{index:064x}", VALID_ID, "a" * 64, "b" * 64, "c" * 64,
            f"{127 - index:064x}", OTHER_ID, b"", (),
        )
        for index in range(128)
    )
    return membership.EnrichedMembership(b"", "d" * 64, "e" * 64, 0, entries, (), ())


def test_roster_projection_keeps_all_entries_at_existing_bound(bounded_source_membership):
    result = selection._startup_source_revisions(bounded_source_membership)
    assert result == tuple((f"sha256:{index:064x}", f"{127 - index:064x}") for index in range(128))
    assert selection._startup_source_revisions(replace(bounded_source_membership, entries=())) == ()


@pytest.mark.parametrize("case", ("over-bound", "changed-order", "repeated", "digest-shape"))
def test_roster_projection_refuses_outside_verified_membership_contract(
    bounded_source_membership, case,
):
    entries = bounded_source_membership.entries
    if case == "over-bound":
        entries += (replace(entries[-1], revision_id=f"sha256:{128:064x}"),)
    elif case == "changed-order":
        entries = (entries[1], entries[0], *entries[2:])
    elif case == "repeated":
        entries = (*entries[:-1], entries[-2])
    else:
        entries = (*entries[:-1], replace(entries[-1], source_scope_sha256="g" * 64))
    with pytest.raises(ValueError):
        selection._startup_source_revisions(replace(bounded_source_membership, entries=entries))


def test_source_view_selection_change_at_final_observation_refused(
    startup_selected_world, monkeypatch,
):
    _selection_change_at_final_observation_refused(
        startup_selected_world, monkeypatch, observer=SOURCE_VIEW,
    )


def test_source_view_ownership_cleanup_refusal_kept_and_pending(
    startup_selected_world, monkeypatch,
):
    _ownership_cleanup_refusal_kept_and_pending(
        startup_selected_world, monkeypatch, observer=SOURCE_VIEW,
    )


def test_source_view_interrupt_identity_preserved_and_root_untouched(
    startup_selected_world, monkeypatch,
):
    _interrupt_identity_preserved_and_root_untouched(
        startup_selected_world, monkeypatch, observer=SOURCE_VIEW,
    )


def test_source_view_changed_pointer_refused_before_load(
    tmp_path, monkeypatch,
):
    _changed_pointer_refused_before_load(tmp_path, monkeypatch, observer=SOURCE_VIEW)


def test_source_view_wrong_generation_refused_before_load(
    tmp_path, monkeypatch,
):
    _wrong_generation_refused_before_load(tmp_path, monkeypatch, observer=SOURCE_VIEW)
