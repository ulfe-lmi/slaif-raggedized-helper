"""Stdlib-only checks of integration worker selection and completion."""

import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

_SCRIPT = Path(__file__).resolve().parents[1] / "support" / "ci_integration_worker.py"
_SPEC = importlib.util.spec_from_file_location("ci_integration_worker_test_subject", _SCRIPT)
worker = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(worker)


class IntegrationWorkerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        (self.root / "tests/integration").mkdir(parents=True)
        self.items = [
            self.item("test_b.py", "test_two[p]"),
            self.item("test_a.py", "test_first[" + "x" * 100001 + "]"),
            self.item("test_c.py", "test_three"),
            self.item("test_a.py", "test_four"),
        ]

    def item(self, file, suffix):
        name = f"tests/integration/{file}"
        path = self.root / name
        path.touch()
        origin = str(path)
        module = SimpleNamespace(__file__=origin, __spec__=SimpleNamespace(origin=origin))
        return SimpleNamespace(path=path, nodeid=f"{name}::{suffix}", module=module)

    def collect(self, role="0", alter=lambda items: None):
        subject = worker.Worker(self.root, role)
        items = self.items.copy()
        session = SimpleNamespace(items=items)
        config = SimpleNamespace(hook=SimpleNamespace(pytest_deselected=subject.pytest_deselected))
        hook = subject.pytest_collection_modifyitems(session, config, items)
        next(hook)
        alter(items)
        with self.assertRaises(StopIteration):
            next(hook)
        return subject

    @staticmethod
    def report(subject, item, phase, outcome="passed", **extra):
        subject.pytest_runtest_logreport(SimpleNamespace(
            nodeid=item.nodeid, when=phase, outcome=outcome, **extra,
        ))

    def execute(self, subject):
        subject.pytest_runtestloop(subject.session)
        for item in subject.selected:
            subject.pytest_runtest_protocol(item, None)
            for phase in ("setup", "call", "teardown"):
                self.report(subject, item, phase)

    def test_exact_whole_file_selection_and_receipts(self):
        all_ids = [item.nodeid for item in self.items]
        self.assertEqual(self.collect("collect").receipt(0), {
            "role": "collect", "all": all_ids, "passed": [],
        })
        for role, indices in (("0", (1, 2, 3)), ("1", (0,))):
            with self.subTest(role=role):
                subject = self.collect(role)
                self.execute(subject)
                self.assertEqual(subject.receipt(0), {
                    "role": role, "all": all_ids, "passed": [all_ids[i] for i in indices],
                })

    def test_file_module_and_node_mismatches_refuse(self):
        original = self.items[0]
        for field, value in (
            ("path", self.items[1].path),
            ("module", self.items[1].module),
            ("nodeid", "tests/integration/test_b.py::"),
            ("nodeid", "tests/integration/test_b.py::a\nb"),
            ("nodeid", "tests/integration/test_b.py::a\rb"),
            ("nodeid", "tests/integration/test_b.py::a\0b"),
        ):
            with self.subTest(field=field, value=value):
                self.items[0] = SimpleNamespace(**(vars(original) | {field: value}))
                with self.assertRaises(worker.Refused):
                    self.collect()

    def test_empty_duplicate_and_preexisting_collection_changes_refuse(self):
        for alter in (list.clear, list.reverse, list.pop):
            with self.subTest(alter=alter), self.assertRaises(worker.Refused):
                self.collect(alter=alter)
        self.items.append(self.items[0])
        with self.assertRaises(worker.Refused):
            self.collect()
        self.items.clear()
        with self.assertRaises(worker.Refused):
            self.collect()

    def test_collection_error_and_deselection_never_authorize_receipt(self):
        for hook in ("pytest_collectreport", "pytest_deselected"):
            with self.subTest(hook=hook):
                subject = self.collect("collect")
                value = SimpleNamespace(outcome="failed") if hook == "pytest_collectreport" else [1]
                getattr(subject, hook)(value)
                with self.assertRaises(worker.Refused):
                    subject.receipt(0)

    def test_runtime_drift_and_missing_item_refuse(self):
        subject = self.collect()
        with self.assertRaises(worker.Refused):
            subject.pytest_runtest_protocol(subject.selected[-1], None)
        with self.assertRaises(worker.Refused):
            subject.receipt(0)
        subject.session.items.pop()
        with self.assertRaises(worker.Refused):
            subject.pytest_runtestloop(subject.session)

    def test_only_exact_passed_phases_authorize_completion(self):
        outcomes = (
            ("missing", (("setup", "passed"), ("call", "passed")), {}),
            ("repeat", (("setup", "passed"), ("setup", "passed")), {}),
            ("failed teardown", (("setup", "passed"), ("call", "passed"),
                                 ("teardown", "failed")), {}),
            ("skip", (("setup", "skipped"),), {}),
            ("unexpected pass", (("setup", "passed"),), {"wasxfail": ""}),
        )
        for name, phases, extra in outcomes:
            with self.subTest(name=name):
                subject = self.collect("1")
                item, = subject.selected
                subject.pytest_runtest_protocol(item, None)
                for phase, outcome in phases:
                    self.report(subject, item, phase, outcome, **extra)
                with self.assertRaises(worker.Refused):
                    subject.receipt(0)
        subject = self.collect("1")
        self.execute(subject)
        with self.assertRaises(worker.Refused):
            subject.receipt(2)
        self.report(subject, subject.selected[0], "teardown")
        with self.assertRaises(worker.Refused):
            subject.receipt(0)

    def test_publish_is_exclusive_and_exact(self):
        subject = self.collect("collect")
        path = self.root / "receipt.json"
        expected = subject.receipt(0)
        worker._publish(path, expected)
        self.assertEqual(json.loads(path.read_bytes()), expected)
        with self.assertRaises(FileExistsError):
            worker._publish(path, {"role": "incorrect"})
        self.assertEqual(json.loads(path.read_bytes()), expected)
