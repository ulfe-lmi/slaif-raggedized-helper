"""Track selection, transition and publication evidence on disposable Git histories."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'oap/bin'))
import oaplib as oap


class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.repo = self.home / 'č š ž'
        for directory in ('governance', 'orders', 'reports', 'reviews'):
            (self.repo / 'oap' / directory).mkdir(parents=True)
        (self.repo / 'CRITICAL.md').write_text('# Empty fixture\n')
        (self.repo / 'ARCHITECTURE.md').write_bytes(b'fixture')
        self.manifest = self.repo / 'oap/governance/MANIFEST.json'
        self.manifest.write_text(json.dumps(dict(files={}, coding_read_set=[],
            coding_byte_ceiling=1, architecture_sha256=oap.digest(b'fixture'))))
        self.config = dict(github_repository='fixture/project')
        self.git('init', '-b', 'main')
        self.main = self.commit()
        self.prs = []
        remote = patch.object(oap, 'gh', side_effect=self.remote)
        remote.start()
        self.addCleanup(remote.stop)

    def git(self, *args):
        return oap.git(self.repo, *args)

    def commit(self):
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid',
                 'commit', '-m', 'fixture')
        return self.git('rev-parse', 'HEAD')

    def remote(self, *args):
        if args[0] == 'api':
            return {'object': {'sha': self.main}}
        if args[:2] == ('pr', 'list'):
            return self.prs
        if args[:2] == ('pr', 'view'):
            return next(p for p in self.prs if p['number'] == int(args[2]))
        raise AssertionError(args)

    def order(self, ident='000-a', prior='NONE', base=None):
        path = self.home / (ident + '-fixture.md')
        text = (ROOT / 'oap/templates/order.md').read_text()
        text = text.replace('NNN-a', ident).replace('NNN-purpose', ident.split('-')[0].lower() + '-fixture')
        text = text.replace('DRAFT UNTIL STRATEGIC RECONCILIATION', 'FINAL')
        for name, value in [('Base commit', base or self.main), ('Expected active', prior),
                            ('Architecture SHA256', oap.digest(b'fixture')),
                            ('Governance SHA256', oap.digest(self.manifest.read_bytes()))]:
            text = text.replace(name + ': UNRESOLVED', name + ': ' + value)
        if not ident.endswith('-a'):
            text = text.replace('CREATE_NEW_PR', 'AMEND_EXISTING_PR').replace('PR number: NEW', 'PR number: 12')
        path.write_text(text)
        return path


class ProductPins(Fixture):
    def test_literal_id_and_types(self):
        class Text(str):
            pass
        value = Text('014-am')
        self.assertIs(oap.identifier(value), value)
        for bad in ('M000-a', '000-A', '014-aaa', '０１４-am', '014-ž', '014-am\n', '00-a'):
            with self.subTest(bad=bad), self.assertRaises(oap.ProtocolError):
                oap.identifier(bad)
        for bad in (None, float('nan'), False, b'014-am', 14):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                oap.identifier(bad)

    def test_header_identity(self):
        self.assertEqual(oap.metadata('Title: č š ž\nNaN: NaN'), {'Title': 'č š ž', 'NaN': 'NaN'})
        with self.assertRaisesRegex(oap.ProtocolError, 'Duplicate'):
            oap.metadata('Identifier: 000-a\nIdentifier: 000-a')

    def test_default_publication_and_replay(self):
        source = self.order()
        for status in ('PUBLISHED', 'UNCHANGED'):
            self.assertEqual(oap.publish_order(self.repo, source, self.config)['status'], status)
        self.assertEqual((self.repo / 'oap/active').read_bytes(), b'000-a\n')
        self.assertEqual(oap.check_state(self.repo)['active'], '000-a')
        (self.repo / 'oap/reports/000-a-fixture.md').write_bytes(b'done')
        with self.assertRaisesRegex(oap.ProtocolError, 'reactivated'):
            oap.publish_order(self.repo, source, self.config)

    def test_product_prior_pr_ambiguity(self):
        (self.repo / 'oap/active').write_bytes(b'014-am\n')
        self.prs = [dict(headRefName='oap/014-fixture', state='MERGED')] * 101
        with self.assertRaisesRegex(oap.ProtocolError, 'Duplicate'):
            oap.publish_order(self.repo, self.order('014-an', '014-am'), self.config)
        with self.assertRaisesRegex(oap.ProtocolError, 'Regular file'):
            oap.publish_order(self.repo, self.order('015-a', '014-am'), self.config)


class Maintenance(Fixture):
    def setUp(self):
        super().setUp()
        self.config.update(track='maintenance')
        self.pointer = self.repo / 'oap/maintenance/active'
        self.source = self.order('M000-a')
        self.target = self.repo / 'oap/orders' / self.source.name
        self.report = self.repo / 'oap/reports' / self.source.name
        self.product = self.repo / 'oap/active'
        self.pr = dict(number=12, state='OPEN', headRefName='oap/m000-fixture',
                       baseRefName='main', mergedAt=None)

    def publish(self, source=None, dry=False):
        return oap.publish_order(self.repo, source or self.source, self.config, dry, track='maintenance')['status']

    def verify(self):
        return oap.verify_report(self.repo, 'fixture/project', 'M000-a', track='maintenance')

    def complete(self, extra=False, pointer=None, product_change=False):
        self.publish()
        if pointer:
            self.pointer.write_bytes(pointer)
        if product_change:
            self.product.write_bytes(b'000-a\n')
        # A reviewed candidate can legitimately change governance after activation.
        self.manifest.write_bytes(self.manifest.read_bytes() + b'\n')
        self.impl = self.commit()
        self.report.write_text(f"""# OAP Coding Report — M000-a

Identifier: M000-a
Result: COMPLETE
Repository: fixture/project
PR number: 12
Branch: oap/m000-fixture
Base branch: main
Implementation head SHA: {self.impl}
Report publication commit: SELF
""")
        if extra:
            (self.repo / 'extra').touch()
        self.pr['headRefOid'] = self.commit()
        self.prs.append(self.pr)

    def test_isolation_and_recovery(self):
        self.prs = [dict(headRefName='oap/000-fixture', state='MERGED')] * 101
        self.product.write_bytes(b'000-a\n')
        (self.repo / 'oap/orders/000-a-fixture.md').write_bytes(self.order().read_bytes())
        self.assertEqual(self.publish(dry=True), 'VALID_DRY_RUN')
        self.assertFalse(self.pointer.exists())
        self.assertFalse(self.target.exists())
        self.target.write_bytes(self.source.read_bytes())
        self.assertEqual(self.publish(), 'PUBLISHED')
        self.assertEqual(self.publish(), 'UNCHANGED')
        self.assertEqual(self.pointer.read_bytes(), b'M000-a\n')
        self.assertEqual(self.product.read_bytes(), b'000-a\n')
        self.assertEqual(oap.check_state(self.repo)['active'], '000-a')
        self.assertEqual(oap.check_state(self.repo, track='maintenance')['active'], 'M000-a')
        self.source.write_bytes(self.source.read_bytes() + b'\n')
        with self.assertRaisesRegex(oap.ProtocolError, 'immutable'):
            self.publish()
        self.assertNotEqual(self.source.read_bytes(), self.target.read_bytes())

    def test_report_and_order_replay(self):
        self.publish()
        alias = self.home / 'M000-a-alias.md'
        alias.write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(oap.ProtocolError, 'immutable'):
            self.publish(alias)
        self.report.touch()
        with self.assertRaisesRegex(oap.ProtocolError, 'reactivated'):
            self.publish()

    def test_literal_track(self):
        class Text(str):
            pass
        for bad in (Text('M000-a'), '000-a', 'm000-a', 'M000-š', 'M000-aaa', float('nan'), False):
            with self.subTest(bad=bad), self.assertRaises(oap.ProtocolError):
                oap.identifier(bad, 'maintenance')
        self.assertEqual(oap.identifier('M999-zz', 'maintenance'), 'M999-zz')
        self.pointer.parent.mkdir()
        for bad in (b'M000-a', b'M000-a\r\n', b'000-a\n', b'M000-a\n\n'):
            self.pointer.write_bytes(bad)
            with self.assertRaises(oap.ProtocolError):
                oap.active(self.repo, 'maintenance')

    def test_order_mismatch(self):
        text = self.source.read_text()
        for a, b in [('m000-', '000-'), ('NONE', '000-a'), ('Decision: NONE', 'Decision: APPEND CRIT-0001'),
                     ('Identifier:', 'Identifier: M000-a\nIdentifier:'), ('M000-a', '000-a'),
                     (oap.digest(b'fixture'), '0' * 64)]:
            self.source.write_text(text.replace(a, b))
            with self.subTest(a=a), self.assertRaises(oap.ProtocolError):
                oap.validate_order(self.repo, self.source, track='maintenance')
        self.source.write_text(text)
        with self.assertRaises(oap.ProtocolError):
            oap.validate_order(self.repo, self.source)
        with self.assertRaises(oap.ProtocolError):
            oap.verify_report(self.repo, 'fixture/project', 'M000-a')

    def test_runtime_and_transport(self):
        runtime = self.home / 'runtime.json'
        strategy = self.home / 'strategy'
        strategy.mkdir()
        config = dict(self.config, repo_root=str(self.repo), strategic_home=str(strategy))
        runtime.write_text(json.dumps(config))
        self.assertEqual(oap.load_runtime(runtime, self.repo, track='maintenance')['track'], 'maintenance')
        with self.assertRaisesRegex(oap.ProtocolError, 'Runtime track'):
            oap.load_runtime(runtime, self.repo)
        del config['track']
        runtime.write_text(json.dumps(config))
        with self.assertRaisesRegex(oap.ProtocolError, 'Runtime track'):
            oap.load_runtime(runtime, self.repo, track='maintenance')
        with self.assertRaisesRegex(oap.ProtocolError, 'Runtime track'):
            oap.publish_order(self.repo, self.source, config, True, track='maintenance')
        for func, args in [(oap.wait_control, ()), (oap.signal_wait, ('000-a',)), (oap.respond, ('000-a',))]:
            with self.assertRaisesRegex(oap.ProtocolError, 'Runtime track'):
                func(self.repo, self.config, *args, dry_run=True)

    def test_remote_ambiguity_and_base(self):
        for prs in ([self.pr] * 2, [dict(self.pr, headRefName='oap/014-other')],
                    [dict(self.pr, headRefName='oap/m000-other')], [dict(self.pr, baseRefName='other')]):
            self.prs = prs
            with self.subTest(prs=prs), self.assertRaises(oap.ProtocolError):
                self.publish()
        self.prs = []
        with self.assertRaisesRegex(oap.ProtocolError, 'first'):
            self.publish(self.order('M001-a'))
        self.main = 'a' * 40
        with self.assertRaisesRegex(oap.ProtocolError, 'verified main'):
            self.publish()
        self.assertFalse(self.pointer.exists())

    def test_report_and_continuation(self):
        self.complete()
        self.assertEqual(self.verify()['implementation'], self.impl)
        self.assertFalse(oap.check_state(self.repo, track='maintenance')['activation_matches_current_governance'])
        for ident, base in [('M000-c', self.pr['headRefOid']), ('M000-b', self.impl)]:
            with self.subTest(ident=ident), self.assertRaises(oap.ProtocolError):
                self.publish(self.order(ident, 'M000-a', base))
        source = self.order('M000-b', 'M000-a', self.pr['headRefOid'])
        self.assertEqual(self.publish(source), 'PUBLISHED')
        self.assertEqual(self.publish(source), 'UNCHANGED')
        with self.assertRaisesRegex(oap.ProtocolError, 'not active'):
            self.verify()

    def test_report_confusion(self):
        self.complete()
        original = self.report.read_text()
        for a, b in [('SELF', 'HEAD'), ('M000-a', '000-a'), ('m000-', '000-'),
                     ('COMPLETE', 'NaN'), (self.impl, self.main), ('COMPLETE', 'COMPLETE\nResult: FAILED'),
                     ('main', 'other'), ('SELF', 'SELF\n')]:
            self.report.write_text(original.replace(a, b))
            with self.subTest(a=a), self.assertRaises(oap.ProtocolError):
                self.verify()
        self.report.write_text(original)
        self.prs.append(self.pr)
        with self.assertRaisesRegex(oap.ProtocolError, 'unique'):
            self.verify()
        self.prs.pop()
        self.target.write_bytes(self.target.read_bytes() + b'\n')
        with self.assertRaisesRegex(oap.ProtocolError, 'activation'):
            self.verify()

    def test_implementation_pointer(self):
        self.complete(pointer=b'000-a\n')
        self.pointer.write_bytes(b'M000-a\n')
        with self.assertRaisesRegex(oap.ProtocolError, 'identifier'):
            self.verify()

    def test_implementation_product_change(self):
        self.complete(product_change=True)
        with self.assertRaisesRegex(oap.ProtocolError, 'transcript'):
            self.verify()

    def test_report_only(self):
        self.complete(extra=True)
        with self.assertRaisesRegex(oap.ProtocolError, 'only'):
            self.verify()

    def test_resolution(self):
        self.complete()
        self.main = self.pr['headRefOid']
        self.pr.update(state='MERGED', mergedAt='time', mergeCommit=dict(oid=self.main))
        source = self.order('M001-a', 'M000-a')
        resolution = dict(pr=12, decision='MERGED', accepted_head=self.main, merge_commit=self.main)
        path = self.repo / 'oap/reviews/M000-resolution.json'
        path.with_name('000-resolution.json').write_text(json.dumps(resolution))
        with self.assertRaisesRegex(oap.ProtocolError, 'Regular file'):
            self.publish(source, True)
        for changes in [dict(pr=12.0), dict(pr=1), dict(accepted_head=self.impl),
                        dict(merge_commit=self.impl), dict(decision='ACCEPTED')]:
            path.write_text(json.dumps(resolution | changes))
            with self.subTest(changes=changes), self.assertRaises(oap.ProtocolError):
                self.publish(source, True)
        path.write_text(json.dumps(resolution))
        self.assertEqual(self.publish(source, True), 'VALID_DRY_RUN')
        self.pr.update(state='CLOSED', mergedAt=None)
        with self.assertRaisesRegex(oap.ProtocolError, 'merge/head'):
            self.publish(source, True)
        for reason in ('', ' ', float('nan'), True):
            path.write_text(json.dumps(dict(pr=12, decision='ABANDONED', dependency_reassessment=reason)))
            with self.assertRaises(oap.ProtocolError):
                self.publish(source, True)
        path.write_text(json.dumps(dict(pr=12, decision='ABANDONED', dependency_reassessment='č š ž')))
        self.assertEqual(self.publish(source, True), 'VALID_DRY_RUN')

    def test_cli_selection_and_gates(self):
        import contextlib
        import io
        runtime = self.home / 'runtime.json'
        strategy = self.home / 'strategy'
        strategy.mkdir()
        config = dict(self.config, repo_root=str(self.repo), strategic_home=str(strategy),
                      activation_enabled=True, activation_authority_reference='synthetic', human_stopped=False,
                      client_qualification_status='QUALIFIED')
        runtime.write_text(json.dumps(config))
        options = ['--track', 'maintenance', '--repo-root', str(self.repo), '--runtime', str(runtime)]
        publication = ['publish-order', '--source', str(self.source), '--role', 'STRATEGIC', *options]
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(oap.main(['validate-order', '--source', str(self.source), *options]), 0)
            self.assertEqual(oap.main(publication + ['--dry-run']), 0)
            self.assertFalse(self.pointer.exists())
            for key, value in [('human_stopped', True), ('activation_enabled', False),
                               ('client_qualification_status', 'PENDING')]:
                runtime.write_text(json.dumps(config | {key: value}))
                self.assertEqual(oap.main(publication), 2)
                self.assertFalse(self.pointer.exists())
            runtime.write_text(json.dumps(config))
            self.assertEqual(oap.main(publication), 0)
            self.assertEqual(oap.main(['check', *options]), 0)
            for op in ('wait-control', 'respond', 'signal-wait', 'append-critical', 'verify-human'):
                self.assertEqual(oap.main([op, *options]), 2)
            self.complete()
            self.assertEqual(oap.main(['verify-report', '--identifier', 'M000-a', *options]), 0)

    def test_activation_digest_and_report_binding(self):
        self.complete()
        original = self.target.read_text()
        changed = original.replace(oap.metadata(original)['Governance SHA256'],
                                   oap.digest(self.manifest.read_bytes()))
        self.target.write_text(changed)
        with self.assertRaisesRegex(oap.ProtocolError, 'activation base'):
            oap.check_state(self.repo, track='maintenance')
        self.target.write_text(original)
        self.report.write_text('Identifier: 000-a\n')
        with self.assertRaisesRegex(oap.ProtocolError, 'identifier'):
            oap.check_state(self.repo, track='maintenance')

    def test_product_resolution_is_reserved(self):
        (self.repo / 'oap/reviews/014-resolution.json').write_text('{}')
        self.complete()
        with self.assertRaisesRegex(oap.ProtocolError, 'product review'):
            self.verify()

    def test_existing_pr_prevents_republication_from_stale_checkout(self):
        # The local base lacks the remote report. A matching open PR still
        # requires recovery, even when the local order is byte-identical.
        self.complete()
        self.verify()
        stale = self.home / 'stale'
        self.git('clone', '--no-checkout', str(self.repo), str(stale))
        oap.git(stale, 'checkout', '--detach', self.main)
        self.repo = stale
        self.assertFalse((stale / 'oap/reports' / self.source.name).exists())
        for dry in (True, False):
            with self.assertRaisesRegex(oap.ProtocolError, 'recovery'):
                self.publish(dry=dry)
        self.assertFalse((stale / 'oap/maintenance/active').exists())
        (stale / 'oap/maintenance').mkdir()
        (stale / 'oap/orders').mkdir()
        (stale / 'oap/maintenance/active').write_bytes(b'M000-a\n')
        (stale / 'oap/orders' / self.source.name).write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(oap.ProtocolError, 'recovery'):
            self.publish()

    def test_strict_operational_authority(self):
        strategy = self.home / 'strategy'
        strategy.mkdir()
        runtime = self.home / 'runtime.json'
        config = dict(self.config, repo_root=str(self.repo), strategic_home=str(strategy),
                      activation_enabled=True, activation_authority_reference='synthetic',
                      human_stopped=False, client_qualification_status='QUALIFIED')
        for key in ('activation_authority_reference', 'human_stopped'):
            for value in (None, '', '  ', 0, 1, True, ['text'], {}, float('nan')):
                runtime.write_text(json.dumps(config | {key: value}))
                with self.subTest(key=key, value=value), self.assertRaises(oap.ProtocolError):
                    oap.load_runtime(runtime, self.repo, True, track='maintenance')
            runtime.write_text(json.dumps({k: v for k, v in config.items() if k != key}))
            with self.assertRaises(oap.ProtocolError):
                oap.load_runtime(runtime, self.repo, True, track='maintenance')
            runtime.write_text('{"' + key + '": true,' + json.dumps(config)[1:])
            with self.assertRaisesRegex(oap.ProtocolError, 'Duplicate'):
                oap.load_runtime(runtime, self.repo, True, track='maintenance')
