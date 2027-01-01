"""Installed private chunk preparation, inspection, target listing and PDF verification."""

import argparse
import json
import re
import sys
import time

from . import ingestion_prepare, ingestion_profile


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError


def _decimal(value):
    if re.fullmatch(r'0|[1-9][0-9]{0,3}', value) is None:
        raise ValueError
    return int(value)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    targets = bool(args) and args[0] == 'targets'
    verify_pdf = bool(args) and args[0] == 'verify-pdf'
    read_only = targets or verify_pdf
    end = time.monotonic() + (30 if read_only else 180)
    parser = Parser(
        prog='raggedized chunk',
        epilog=('Use targets --help to list private chunk IDs from a verified bundle. '
                'Use verify-pdf --help to check native PDF agreement.'),
    )
    parser.add_argument('--original-store', required=True)
    parser.add_argument('--derived-store', required=True)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--adapter', required=True, choices=('structured_text', 'pdf_extraction'))
    parser.add_argument('--profile', required=True)
    parser.add_argument('--query', default='')
    inspect_parser = Parser(prog='raggedized chunk inspect')
    inspect_parser.add_argument('--original-store', required=True)
    inspect_parser.add_argument('--derived-store', required=True)
    inspect_parser.add_argument('--bundle', required=True)
    try:
        if targets:
            from .private_chunk_targets import MAX_LIMIT, list_chunk_targets

            targets_parser = Parser(
                prog='raggedized chunk targets',
                description='List private chunk IDs from one explicitly selected verified bundle.',
                allow_abbrev=False,
            )
            targets_parser.add_argument('--original-store', required=True)
            targets_parser.add_argument('--derived-store', required=True)
            targets_parser.add_argument('--bundle', required=True, help='Bare lowercase SHA-256 ID')
            targets_parser.add_argument('--offset', type=_decimal, default=0,
                                        help='Zero-based offset (default: 0)')
            targets_parser.add_argument('--limit', type=_decimal, default=MAX_LIMIT,
                                        help='Page size from 1 to 128 (default: 128)')
            parsed = targets_parser.parse_args(args[1:])
            result = list_chunk_targets(
                parsed.original_store, parsed.derived_store, parsed.bundle,
                offset=parsed.offset, limit=parsed.limit, end=end,
            )
        elif verify_pdf:
            from .private_chunk_targets import verify_pdf as check_pdf

            verify_parser = Parser(
                prog='raggedized chunk verify-pdf',
                description='Check native PDF agreement for one private bundle.',
                allow_abbrev=False,
            )
            verify_parser.add_argument('--original-store', required=True)
            verify_parser.add_argument('--derived-store', required=True)
            verify_parser.add_argument('--bundle', required=True, help='Bare lowercase SHA-256 ID')
            verify_parser.add_argument('--profile', required=True)
            parsed = verify_parser.parse_args(args[1:])
            result = check_pdf(
                parsed.original_store, parsed.derived_store, parsed.bundle, parsed.profile, end=end,
            )
        elif args and args[0] == 'inspect':
            parsed = inspect_parser.parse_args(args[1:])
            result = ingestion_prepare.inspect(parsed.original_store, parsed.derived_store,
                                               parsed.bundle, end)
        else:
            parsed = parser.parse_args(args)
            if len(parsed.query) > 10000:
                raise ValueError
            parsed.query.encode('utf-8')
            profile = ingestion_profile.load_profile(parsed.profile)
            result = ingestion_prepare.prepare(parsed.original_store, parsed.derived_store,
                                               parsed.revision, parsed.adapter, profile,
                                               parsed.query, end)
        try:
            output = json.dumps(result, sort_keys=True)
        except (TypeError, ValueError, OverflowError):
            published_id = None if read_only else result.get('bundle_id')
            raise ingestion_prepare.PrepareError(published_id) from None
        if len(output) > 65536 or time.monotonic() >= end:
            raise ingestion_prepare.PrepareError(None if read_only else result.get('bundle_id'))
        print(output)
        return 1 if not read_only and result['status'] == 'no_native_chunks' else 0
    except (ValueError, UnicodeError, ingestion_profile.ProfileError) as exc:
        if isinstance(exc, ingestion_prepare.PrepareError):
            result = {'error': 'ingestion_failed'}
            if exc.published_bundle_id:
                result['published_bundle_id'] = exc.published_bundle_id
            print(json.dumps(result, sort_keys=True))
            return 1
        print(json.dumps({'error': 'invalid_input'}))
        return 2
