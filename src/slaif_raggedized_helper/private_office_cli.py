"""Private offline conversion of one independently approved Office file.

The operator attests the input type and purpose, conversion rights, installed
runtime and stable private directories. The PDF remains provisional and requires
independent fidelity review.
"""

import argparse
from hashlib import sha256
import json
import os
import stat
import sys
import tempfile
from time import monotonic

from .private_office_process import (
    _DIGEST,
    _FAILURE,
    _MAX_BYTES,
    _READ_BLOCK,
    _signature,
    convert_office_bytes,
)
from .private_page_render_process import _owned_cleanup, _remaining


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError


class _Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if hasattr(namespace, self.dest):
            raise ValueError
        setattr(namespace, self.dest, self.const if self.nargs == 0 else values)


def _parser():
    parser = _Parser(prog="raggedized office", description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    convert = commands.add_parser(
        "convert", help="Convert one approved original to a provisional PDF",
        allow_abbrev=False, argument_default=argparse.SUPPRESS,
    )
    convert.add_argument("--input", action=_Once, required=True, help="Approved regular input file")
    convert.add_argument("--format", action=_Once, required=True, choices=("docx", "pptx", "xlsx"))
    convert.add_argument("--source-sha256", action=_Once, required=True, help="Exact input pin")
    convert.add_argument(
        "--launcher-sha256", action=_Once, required=True, help="Office launcher pin",
    )
    convert.add_argument("--binary-sha256", action=_Once, required=True, help="Office binary pin")
    convert.add_argument("--output", action=_Once, required=True, help="New PDF path")
    convert.add_argument(
        "--approved", action=_Once, nargs=0, const=True, required=True,
        help="Attest input type, purpose, conversion rights, runtime and private directories",
    )
    return parser


def _read_input(path, end):
    _remaining(end)
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
    with _owned_cleanup(lambda: os.close(fd)):
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or not 1 <= before.st_size <= _MAX_BYTES:
            raise ValueError
        data = bytearray()
        while len(data) < before.st_size:
            _remaining(end)
            block = os.read(fd, min(_READ_BLOCK, before.st_size - len(data)))
            if not block:
                raise ValueError
            data.extend(block)
        _remaining(end)
        if (
            os.read(fd, 1)
            or _signature(os.fstat(fd)) != _signature(before)
            or _signature(os.stat(path, follow_symlinks=False)) != _signature(before)
        ):
            raise ValueError
    _remaining(end)
    return bytes(data)


def _publish_pdf(path, pdf, end):
    _remaining(end)
    directory = os.path.dirname(path) or "."
    fd, stage = tempfile.mkstemp(prefix=".office-pdf-", dir=directory)
    with _owned_cleanup(lambda: os.unlink(stage)):
        with _owned_cleanup(lambda: os.close(fd)):
            pending = memoryview(pdf)
            while pending:
                _remaining(end)
                written = os.write(fd, pending[:_READ_BLOCK])
                if written <= 0:
                    raise ValueError
                pending = pending[written:]
            _remaining(end)
            os.fsync(fd)
        _remaining(end)
        os.link(stage, path, follow_symlinks=False)


def main(argv: list[str] | None = None) -> int:
    end = monotonic() + 30.0
    try:
        args = _parser().parse_args(argv)
        if (
            not all(_DIGEST.fullmatch(pin) for pin in (
                args.source_sha256, args.launcher_sha256, args.binary_sha256,
            ))
            or not os.path.basename(args.output)
        ):
            raise ValueError
        data = _read_input(args.input, end)
        pdf = convert_office_bytes(
            data, args.format, original_sha256=args.source_sha256,
            launcher_sha256=args.launcher_sha256, binary_sha256=args.binary_sha256, end=end,
        )
        _remaining(end)
        receipt = json.dumps({
            "status": "provisional",
            "format": args.format,
            "source_sha256": args.source_sha256,
            "pdf_sha256": sha256(pdf).hexdigest(),
            "pdf_bytes": len(pdf),
            "launcher_sha256": args.launcher_sha256,
            "binary_sha256": args.binary_sha256,
        }, separators=(",", ":"))
        _publish_pdf(args.output, pdf, end)
        _remaining(end)
        print(receipt, flush=True)
        return 0
    except Exception:
        try:
            print(_FAILURE, file=sys.stderr, flush=True)
        except Exception:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(main())
