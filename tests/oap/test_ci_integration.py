"""Stdlib tests of the parent protocol using owned, disposable worker scripts."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))
import ci_integration as ci  # noqa: E402

_WORKER = """
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

role, receipt = sys.argv[1:]
receipt = Path(receipt)
root = Path(__file__).parent
config = json.loads((root / "case.json").read_text())
nodes = config["nodes"]
selected = {
    "collect": [],
    "0": [node for node in nodes if "/test_b.py::" not in node],
    "1": [node for node in nodes if "/test_b.py::" in node],
}[role]
marker = root / f"{role}.new"
marker.write_text(json.dumps({
    "pid": os.getpid(),
    "cwd": os.getcwd(),
    "home": os.environ["HOME"],
    "tmp": os.environ["TMPDIR"],
    "overrides": [name for name in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS",
                                   "PYTEST_DISABLE_PLUGIN_AUTOLOAD") if name in os.environ],
    "path": os.environ["PATH"],
    "venv": os.environ["VIRTUAL_ENV"],
    "backend": os.environ["SLAIF_NATIVE_TEST_ROOT"],
    "receipt": str(receipt),
    "bytecode": sys.dont_write_bytecode,
}))
marker.rename(root / f"{role}.json")
mode = config["mode"]
if role != "collect":
    if mode == "hang":
        time.sleep(30)
    if mode == "descendant" and role == "0":
        child = subprocess.Popen([sys.executable, "-B", "-c", "import time; time.sleep(30)"])
        def settle(signum, frame):
            child.wait(timeout=2)
            sys.exit(143)
        signal.signal(signal.SIGTERM, settle)
        (root / "descendant.pid").write_text(str(child.pid))
        time.sleep(30)
    if mode == "descendant":
        time.sleep(30)
    other = root / ("1.json" if role == "0" else "0.json")
    end = time.monotonic() + 4
    while not other.exists():
        if time.monotonic() >= end:
            sys.exit(71)
        time.sleep(0.01)
    if role == "1" and mode == "nonzero":
        end = time.monotonic() + 4
        first = Path(json.loads(other.read_text())["receipt"])
        while not first.exists():
            if time.monotonic() >= end:
                sys.exit(72)
            time.sleep(0.01)
        print("worker diagnostic \\x1b[31m")
        sys.exit(73)
if role == "1" and mode == "missing_receipt":
    sys.exit(0)
if role == "0":
    if mode == "substitution":
        selected[-1] = "tests/integration/test_b.py::foreign"
    elif mode == "substituted_collection":
        nodes = [*nodes[:-1], "tests/integration/test_c.py::other"]
    elif mode == "duplicate":
        selected[-1] = selected[0]
    elif mode == "swapped":
        selected.reverse()
    elif mode == "missing":
        selected.pop()
if role == "collect":
    if mode == "duplicate_canonical":
        nodes[-1] = nodes[0]
    if mode == "invalid_id":
        nodes[-1] += "\\n"
    if mode == "malformed":
        receipt.write_bytes(b"\\xff")
        sys.exit(0)
    if mode == "duplicate_key":
        receipt.write_text('{"role":"collect","role":"collect","all":[],"passed":[]}')
        sys.exit(0)
with receipt.open("x", encoding="utf-8") as handle:
    json.dump({"role": role, "all": nodes, "passed": selected}, handle)
"""


class IntegrationSupervisorTest(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(self.directory)
        self.worker = self.root / "ci_integration_worker.py"
        self.worker.write_text(_WORKER, encoding="utf-8")
        self.nodes = [
            "tests/integration/test_c.py::first[漢]",
            "tests/integration/test_b.py::middle",
            f"tests/integration/test_a.py::last[{'x' * 110_000}]",
        ]
        self.env = {"VIRTUAL_ENV": "/test/venv", "SLAIF_NATIVE_TEST_ROOT": "/trusted/backend"}
        self.enterContext(patch.dict(os.environ, self.env | {
            "PYTEST_ADDOPTS": "", "PYTEST_PLUGINS": "", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "",
        }))
        self.output = self.enterContext(redirect_stderr(io.StringIO()))

    def _invoke(self, mode, seconds=6):
        (self.root / "case.json").write_text(json.dumps({"mode": mode, "nodes": self.nodes}))
        return ci._run(self.worker, self.root, time.monotonic() + seconds)

    def _records(self):
        return {p.stem: json.loads(p.read_bytes()) for p in self.root.glob("*.json")
                if p.stem != "case"}

    def _settled(self, roles):
        records = self._records()
        self.assertEqual(set(records), set(roles))
        for record in records.values():
            with self.assertRaises(ProcessLookupError):
                os.killpg(record["pid"], 0)
            self.assertFalse(Path(record["tmp"]).exists())

    def _wait_for_marker(self, name):
        end = time.monotonic() + 3
        while not (self.root / name).exists():
            if time.monotonic() >= end:
                self.fail(f"worker never marked {name}")
            time.sleep(0.01)

    def test_exact_concurrent_groups_and_isolation(self):
        frames = self._invoke("pass")
        expected = []
        for role, group in zip(("collect", "0", "1"),
                               (self.nodes, [self.nodes[0], self.nodes[2]], [self.nodes[1]]),
                               strict=True):
            raw = "".join(node + "\n" for node in group).encode()
            expected.append(f"ci-integration-v1 role={role} count={len(group)} "
                            f"sha256={hashlib.sha256(raw).hexdigest()}")
        self.assertEqual(frames, expected)
        records = self._records()
        self.assertEqual(len({record["home"] for record in records.values()}), 3)
        for record in records.values():
            self.assertEqual(record["cwd"], str(self.root))
            self.assertEqual(record["path"], os.environ["PATH"])
            self.assertEqual(record["venv"], self.env["VIRTUAL_ENV"])
            self.assertEqual(record["backend"], self.env["SLAIF_NATIVE_TEST_ROOT"])
            self.assertEqual(record["home"], record["tmp"] + "/home")
            self.assertEqual(record["receipt"], record["tmp"] + "/receipt.json")
            self.assertEqual(record["overrides"], [])
            self.assertTrue(record["bytecode"])
        self.assertEqual(self.output.getvalue(), "")
        self._settled(("collect", "0", "1"))

    def test_refuses_pytest_overrides_before_launch(self):
        for key in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD"):
            with self.subTest(key=key), patch.dict(os.environ, {key: "synthetic"}):
                with self.assertRaisesRegex(ci.IntegrationFailure, "pytest overrides"):
                    self._invoke("pass")
                self.assertEqual(self._records(), {})

    def test_malformed_collector_receipts(self):
        for mode, reason in (
            ("malformed", "invalid receipt"), ("duplicate_key", "invalid receipt"),
            ("duplicate_canonical", "duplicate canonical"), ("invalid_id", "invalid canonical"),
        ):
            with self.subTest(mode=mode), self.assertRaisesRegex(ci.IntegrationFailure, reason):
                try:
                    self._invoke(mode)
                finally:
                    self._settled(("collect",))

    def test_rejects_bad_execution_receipts(self):
        for mode in ("substitution", "substituted_collection", "duplicate", "swapped", "missing",
                     "missing_receipt"):
            with self.subTest(mode=mode):
                for record in self._records():
                    (self.root / f"{record}.json").unlink()
                with self.assertRaises(ci.IntegrationFailure):
                    self._invoke(mode)
                self._settled(("collect", "0", "1"))

    def test_second_launch_failure_settles_first_worker(self):
        popen = ci.subprocess.Popen

        def start(args, **kwargs):
            if args[3] == "1":
                self._wait_for_marker("0.json")
                raise OSError("second launch failed")
            return popen(args, **kwargs)

        with patch.object(ci.subprocess, "Popen", side_effect=start):
            with self.assertRaisesRegex(OSError, "second launch failed"):
                self._invoke("hang")
        self._settled(("collect", "0"))

    def test_nonzero_after_other_worker_receipt(self):
        with self.assertRaisesRegex(ci.IntegrationFailure, "worker 1 exited with status 73"):
            self._invoke("nonzero")
        self.assertIn("worker diagnostic \\x1b[31m", self.output.getvalue())
        self.assertNotIn(chr(27), self.output.getvalue())
        self._settled(("collect", "0", "1"))

    def test_interruption_settles_both_and_preserves_exception(self):
        wait = ci._wait
        interrupt = KeyboardInterrupt()

        def during_group(children, end):
            if "0" in children:
                self._wait_for_marker("0.json")
                self._wait_for_marker("1.json")
                raise interrupt
            wait(children, end)

        with patch.object(ci, "_wait", side_effect=during_group):
            with self.assertRaises(KeyboardInterrupt) as caught:
                self._invoke("hang")
        self.assertIs(caught.exception, interrupt)
        self._settled(("collect", "0", "1"))

    def test_deadline_settles_both_worker_groups_and_owned_descendant(self):
        with self.assertRaisesRegex(ci.IntegrationFailure, "deadline expired"):
            self._invoke("descendant", seconds=1.5)
        self._settled(("collect", "0", "1"))
        pid = int((self.root / "descendant.pid").read_text())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_main_prints_status_only_after_success(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["ci_integration.py"]), redirect_stdout(output):
            with patch.object(ci, "_run", return_value=["frame"]):
                self.assertEqual(ci.main(), 0)
            self.assertEqual(output.getvalue(), "frame\nci-integration-v1 status=OK\n")
        output = io.StringIO()
        with patch.object(sys, "argv", ["ci_integration.py"]), redirect_stdout(output):
            with patch.object(ci, "_run", side_effect=ci.IntegrationFailure("refused")):
                self.assertEqual(ci.main(), 1)
            self.assertEqual(output.getvalue(), "")
