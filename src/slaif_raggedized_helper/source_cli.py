"""Private operator-local manifest preparation, original import and inspection.

Preparation measures explicitly approved originals and emits private manifest
metadata. It creates no store and performs no extraction or source serving.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import time
from pathlib import Path

from . import provenance_records, schema
from .source_admission import AdmissionError, MAX_MANIFEST, OriginalStore, _changed, parse_manifest


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise ValueError("invalid arguments")


def _manifest_bytes(path: str) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_MANIFEST:
            raise ValueError
        data = bytearray()
        # Bounded to the captured initial regular size plus one: the
        # first unexpected extra byte or early EOF ends the read and
        # the excess is refused immediately below; work is
        # O(captured size), reaching the existing global limit when
        # the captured size is that large.
        while len(data) <= before.st_size:
            part = os.read(fd, min(65536, before.st_size + 1 - len(data)))
            if not part:
                break
            data.extend(part)
        if (
            len(data) > MAX_MANIFEST
            or len(data) != before.st_size
            or _changed(before, os.fstat(fd))
        ):
            raise ValueError
        return bytes(data)
    finally:
        os.close(fd)


def _rule_json(root: str, revision_id: str) -> str:
    end = time.monotonic() + 30.0
    store = OriginalStore._open_existing(root, end=end)
    interrupted = False
    try:
        scope, = provenance_records.catalog((store.inspect(revision_id),))
        digest = schema.fingerprint(
            {"kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json")}
        ).removeprefix("sha256:")
        result = json.dumps({
            "status": "complete",
            "document_id": scope.document_id,
            "revision_id": scope.revision_id,
            "scope_digest": digest,
        })
    except BaseException as error:
        interrupted = not isinstance(error, Exception)
        raise
    finally:
        try:
            store.close()
        except BaseException:
            # Preserve the first interruption from this operation.
            if not interrupted:
                raise
    if not time.monotonic() < end:
        raise ValueError
    return result


def _parser() -> Parser:
    parser = Parser(description="Import or inspect local originals in a private operator store.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    imp = commands.add_parser("import", help="Import an approved manifest")
    imp.add_argument("--root", required=True, help="Operator-approved source directory")
    imp.add_argument("--store", required=True, help="Private local store directory")
    imp.add_argument("--manifest", required=True, help="Manifest JSON file")
    inspect = commands.add_parser("inspect", help="Inspect a stored revision")
    inspect.add_argument("--store", required=True, help="Private local store directory")
    inspect.add_argument("--revision", required=True, help="Revision fingerprint")
    rule = commands.add_parser("rule", help="Read a document rule from an existing private store")
    rule.add_argument("--store", required=True, help="Absolute existing private store directory")
    rule.add_argument("--revision", required=True, help="Revision fingerprint")
    prepare = commands.add_parser("prepare", help="Measure the originals in an approved manifest")
    prepare.add_argument("--root", required=True, help="Operator-approved source directory")
    prepare.add_argument("--input", required=True, help="Manifest JSON without size or SHA-256")
    return parser


def main(argv: list[str] | None = None) -> int:
    completed: list[str] = []
    stage = "arguments"
    store = None
    try:
        args = _parser().parse_args(argv)
        if args.command == "import":
            stage = "manifest"
            manifest = parse_manifest(_manifest_bytes(args.manifest))
            if any(not source.processing_approved for source in manifest.sources):
                raise ValueError
            stage = "root"
            root_fd = os.open(args.root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            os.close(root_fd)
            stage = "store"
            store = OriginalStore(Path(args.store))
            stage = "import"
            for source in manifest.sources:
                completed.append(store.admit(Path(args.root), source).revision_id)
            print(json.dumps({"status": "complete", "revisions": completed}))
        elif args.command == "prepare":
            stage = "prepare"
            data = _manifest_bytes(args.input)
            from .private_source_measurement import prepare_manifest

            sys.stdout.buffer.write(prepare_manifest(args.root, data) + b"\n")
        elif args.command == "rule":
            stage = "rule"
            try:
                result = _rule_json(args.store, args.revision)
            except Exception:
                raise ValueError from None
            print(result)
        else:
            stage = "store"
            store = OriginalStore(Path(args.store))
            stage = "inspect"
            revision = store.inspect(args.revision)
            print(
                json.dumps(
                    {"status": "complete", "revision": revision.model_dump(mode="json")},
                    ensure_ascii=True,
                )
            )
        return 0
    except (AdmissionError, ValueError, TypeError, OSError, UnicodeError, RecursionError):
        print(
            json.dumps(
                {
                    "status": "failed",
                    "stage": stage,
                    "completed_revisions": completed,
                    "current_document": "unknown" if stage == "import" else None,
                }
            ),
            file=sys.stderr,
        )
        return 1
    finally:
        if store is not None:
            store.close()


if __name__ == "__main__":
    sys.exit(main())
