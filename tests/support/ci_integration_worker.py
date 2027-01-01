"""One private exact-collection or whole-file integration trial child."""

import json
import os
from pathlib import Path
import stat
import sys
import tempfile

_ROLES = ("collect", "0", "1")
_PHASES = ("setup", "call", "teardown")


class Refused(ValueError):
    """Fixed child trial refusal."""


def _check(condition):
    if not condition:
        raise Refused("integration trial refused")


def _file_for(root, item):
    node_id = item.nodeid
    _check(type(node_id) is str and not any(char in node_id for char in "\r\n\0"))
    name, delimiter, suffix = node_id.partition("::")
    directory, slash, leaf = name.rpartition("/")
    _check(directory == "tests/integration" and slash and leaf.endswith(".py")
           and len(leaf) > 3 and delimiter and suffix)
    path = root / name
    _check(path.is_file() and path.resolve(strict=True) == path and item.path == path)
    module = item.module
    _check(module.__file__ == str(path) and module.__spec__.origin == str(path))
    return name


class Worker:
    def __init__(self, root, role):
        _check(role in _ROLES)
        self.root = root
        self.role = role
        self.session = None
        self.all = None
        self.selected = ()
        self.expected = ()
        self.started = 0
        self.phase = 0
        self.passed = []
        self.invalid = False
        self.selecting = False

    def pytest_collectreport(self, report):
        if report.outcome != "passed":
            self.invalid = True

    def pytest_deselected(self, items):
        if items and not self.selecting:
            self.invalid = True

    def pytest_collection_modifyitems(self, session, config, items):
        _check(self.session is None)
        self.session = session
        original = tuple(items)
        files = tuple(_file_for(self.root, item) for item in original)
        self.all = tuple(item.nodeid for item in original)
        _check(len(set(self.all)) == len(self.all))
        ordered_files = sorted(set(files))
        _check(len(ordered_files) >= 2)

        result = yield
        self._same_items(items, original, self.all)
        _check(not self.invalid)
        if self.role == "collect":
            self.selected = original
            self.expected = self.all
        else:
            group = set(ordered_files[int(self.role)::2])
            self.selected = tuple(item for item, name in zip(original, files) if name in group)
            self.expected = tuple(item.nodeid for item in self.selected)
            omitted = [item for item, name in zip(original, files) if name not in group]
            items[:] = self.selected
            self.selecting = True
            try:
                config.hook.pytest_deselected(items=omitted)
            finally:
                self.selecting = False
        return result

    @staticmethod
    def _same_items(actual, expected, node_ids):
        _check(len(actual) == len(expected))
        _check(all(a is b and a.nodeid == node_id
                   for a, b, node_id in zip(actual, expected, node_ids)))

    def pytest_runtestloop(self, session):
        self._same_items(session.items, self.selected, self.expected)
        _check(not self.invalid)
        # Another hook still owns the genuine pytest execution.

    def pytest_runtest_protocol(self, item, nextitem):
        index = self.started
        _check(self.role != "collect" and index < len(self.selected))
        _check(item is self.selected[index] and item.nodeid == self.expected[index])
        _file_for(self.root, item)
        self.started += 1

    def pytest_runtest_logreport(self, report):
        index = len(self.passed)
        if (self.role == "collect" or index >= len(self.expected)
                or self.started != index + 1 or report.nodeid != self.expected[index]
                or report.when != _PHASES[self.phase] or report.outcome != "passed"
                or hasattr(report, "wasxfail")):
            self.invalid = True
            return
        self.phase += 1
        if self.phase == len(_PHASES):
            self.passed.append(report.nodeid)
            self.phase = 0

    def receipt(self, exit_code):
        _check(exit_code == 0 and not self.invalid and self.session is not None and self.all)
        self._same_items(self.session.items, self.selected, self.expected)
        if self.role == "collect":
            _check(self.started == 0 and not self.passed)
        else:
            _check(tuple(self.passed) == self.expected and self.started == len(self.expected))
        _check(self.phase == 0)
        return {"role": self.role, "all": list(self.all), "passed": self.passed.copy()}


def _publish(receipt_path, document):
    # The final name appears only after writing and closing the complete payload.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=receipt_path.parent, delete=False,
    ) as stream:
        temporary = stream.name
        try:
            json.dump(document, stream)
            stream.write("\n")
        except BaseException:
            os.unlink(temporary)
            raise
    try:
        os.link(temporary, receipt_path, follow_symlinks=False)
    finally:
        os.unlink(temporary)


def main(args):
    try:
        _check(len(args) == 2 and args[0] in _ROLES)
        role, name = args
        receipt_path = Path(name)
        directory = receipt_path.parent
        basetemp = directory / "t"
        _check(receipt_path.is_absolute() and directory.resolve(strict=True) == directory)
        info = directory.stat()
        _check(stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o700
               and info.st_uid == os.geteuid())
        _check(receipt_path != basetemp and not os.path.lexists(receipt_path)
               and not os.path.lexists(basetemp))
        _check(not any(os.environ.get(key) for key in
                       ("PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD")))
        root = Path(__file__).resolve().parents[2]
        _check(Path.cwd() == root)

        import pytest

        pytest.hookimpl(wrapper=True, tryfirst=True)(Worker.pytest_collection_modifyitems)
        pytest.hookimpl(tryfirst=True)(Worker.pytest_runtestloop)
        pytest.hookimpl(tryfirst=True)(Worker.pytest_runtest_protocol)
        worker = Worker(root, role)
        options = ["tests/integration", "-q", "-p", "no:cacheprovider", "--basetemp", str(basetemp)]
        if role == "collect":
            options.append("--collect-only")
        code = pytest.main(options, plugins=[worker])
        if code:
            return int(code)
        _publish(receipt_path, worker.receipt(code))
        return 0
    except (Refused, OSError):
        print("integration trial refused", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
