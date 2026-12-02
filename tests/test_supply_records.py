# SPDX-License-Identifier: Apache-2.0
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import supply_records as s  # noqa: E402

HEAD = 'a' * 40
LOCK = 'b' * 64
AT = dt.datetime(2026, 12, 3, 12, tzinfo=dt.timezone.utc)


def supply(commit=HEAD, lock=LOCK, result='success'):
    return {'schema': s.SCHEMA, 'kind': 'supply', 'commit': commit, 'recordedAt': '2026-12-03T00:00:00Z',
            'evaluation': {'result': result}, 'lockfileSha256': lock, 'digests': {}}


def monitor(when, result='success', event='schedule', ref='refs/heads/main'):
    return {'schema': s.SCHEMA, 'kind': 'monitor', 'commit': HEAD, 'recordedAt': when,
            'run': {'id': '1', 'event': event, 'ref': ref},
            'evaluation': {'result': result}, 'lockfileSha256': LOCK, 'digests': {}}


def results(records, head=HEAD, invalid=()):
    return {r['id']: r for r in s.check(records, head, AT, lock_digest=lambda c: LOCK if c == HEAD else None,
                                        invalid=invalid)}


class SupplyRecords(unittest.TestCase):
    def test_absent_or_empty_ledger_is_unknown(self):
        for records in (None, []):
            r = results(records)
            self.assertEqual((r['supply']['exit'], r['monitor']['exit']), (127, 127))

    def test_supply_record_must_cover_the_supplied_head(self):
        self.assertEqual(results([supply()])['supply']['exit'], 0)
        self.assertEqual(results([supply(commit='c' * 40)])['supply']['exit'], 1)
        self.assertEqual(results([supply(lock='0' * 64)])['supply']['exit'], 1)
        self.assertEqual(results([supply()], head=None)['supply']['exit'], 127)

    def test_failed_evaluation_is_recorded_but_does_not_pass(self):
        r = results([supply(result='failure'), monitor('2026-12-03T06:00:00Z', result='failure')])
        self.assertEqual((r['supply']['exit'], r['monitor']['exit']), (1, 1))
        self.assertIn('failure', r['supply']['message'])

    def test_unreadable_records_are_reported(self):
        r = results([supply()], invalid=['records/supply/broken.json'])
        self.assertEqual((r['supply']['exit'], r['monitor']['exit']), (1, 1))
        self.assertIn('records/supply/broken.json', r['supply']['message'])

    def test_monitor_record_must_be_recent(self):
        self.assertEqual(results([supply(), monitor('2026-12-03T06:00:00Z')])['monitor']['exit'], 0)
        self.assertEqual(results([supply(), monitor('2026-12-01T06:00:00Z')])['monitor']['exit'], 1)
        self.assertEqual(results([supply(), monitor('2026-12-04T06:00:00Z')])['monitor']['exit'], 1)

    def test_manual_monitoring_run_on_main_counts_like_a_scheduled_one(self):
        r = results([supply(), monitor('2026-12-03T06:00:00Z', event='workflow_dispatch')])
        self.assertEqual(r['monitor']['exit'], 0)
        self.assertIn('workflow_dispatch', r['monitor']['message'])
        stale = monitor('2026-12-02T11:59:59Z', event='workflow_dispatch')
        self.assertEqual(results([supply(), stale])['monitor']['exit'], 1)

    def test_monitor_records_from_other_runs_do_not_count(self):
        for record in (monitor('2026-12-03T06:00:00Z', event='workflow_dispatch', ref='refs/heads/topic'),
                       monitor('2026-12-03T06:00:00Z', event='push'),
                       monitor('2026-12-03T06:00:00Z', event='pull_request', ref='refs/pull/1/merge'),
                       {**monitor('2026-12-03T06:00:00Z'), 'run': {}}):
            with self.subTest(run=record['run']):
                self.assertEqual(results([supply(), record])['monitor']['exit'], 127)

    def test_record_names_the_event_and_ref(self):
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.dict(
                os.environ, {'GITHUB_EVENT_NAME': 'workflow_dispatch', 'GITHUB_REF': 'refs/heads/main'}):
            record = s.build_record('monitor', Path(tmp), commit=HEAD, when=AT, result='success',
                                    lock_digest=lambda c: LOCK)
            self.assertEqual((record['run']['event'], record['run']['ref']), ('workflow_dispatch', 'refs/heads/main'))
            self.assertTrue(s.monitoring_run(record))

    def test_record_holds_digests_and_results_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'Cargo.lock').write_text('version = 4\n')
            (out / 'technical-results.json').write_text(json.dumps([{'id': 'build', 'exit': 0, 'start': 'x'}]))
            (out / 'readiness.json').write_text(json.dumps({'technicalResult': 'Passed', 'pending': 69,
                                                            'coverage': {}, 'status': 'NOT_DECLARED', 'checklist': []}))
            record = s.build_record('supply', out, commit=HEAD, when=AT, result='success',
                                    lock_digest=lambda c: LOCK)
            self.assertEqual(record['technical'], [{'id': 'build', 'exit': 0}])
            self.assertEqual((record['evaluation'], record['lockfileSha256']), ({'result': 'success'}, LOCK))
            self.assertEqual(set(record['digests']), {'Cargo.lock', 'technical-results.json'} - {'technical-results.json'} | {'readiness.json'})
            self.assertNotIn('checklist', record['checklist'])
            self.assertEqual(s.record_path(record), 'records/supply/20261203T120000Z-aaaaaaaaaaaa.json')

    def test_failed_run_without_outputs_still_yields_a_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            record = s.build_record('supply', Path(tmp) / 'missing', commit=HEAD, when=AT, result='failure',
                                    lock_digest=lambda c: LOCK)
            self.assertEqual((record['evaluation']['result'], record['lockfileSha256']), ('failure', LOCK))
            self.assertEqual((record['digests'], record['technical']), ({}, []))

    def signed_outputs(self, out):
        for name in s.ATTESTED:
            (out / name).write_text(json.dumps({'name': name}))
        (out / 'readiness.json').write_text(json.dumps({'status': 'NOT_DECLARED', 'coverage': {}}))

    def test_passed_record_names_the_attestation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.signed_outputs(out)
            with unittest.mock.patch.dict(os.environ, {'GITHUB_REPOSITORY': 'owner/repo'}):
                record = s.build_record('supply', out, commit=HEAD, when=AT, result='success',
                                        lock_digest=lambda c: LOCK)
                failed = s.build_record('supply', out, commit=HEAD, when=AT, result='failure',
                                        lock_digest=lambda c: LOCK)
            self.assertEqual(record['attestation'], {
                'signerWorkflow': 'owner/repo/.github/workflows/ci.yml',
                'predicateType': s.PREDICATE_TYPE,
                'subjects': list(s.ATTESTED),
                'copies': 'records/supply/20261203T120000Z-aaaaaaaaaaaa/',
            })
            self.assertTrue(set(s.ATTESTED) <= set(record['digests']))
            self.assertNotIn('attestation', failed)

    def test_append_stores_copies_and_ledger_skips_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.run(['git', '-C', str(root / 'repo'), *a], check=True, capture_output=True)
            subprocess.run(['git', 'init', '-q', '--bare', str(root / 'remote.git')], check=True)
            subprocess.run(['git', 'init', '-q', str(root / 'repo')], check=True)
            (root / 'repo' / 'README.md').write_text('main\n')
            git('add', 'README.md')
            git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'init')
            git('remote', 'add', 'origin', str(root / 'remote.git'))
            out = root / 'out'
            out.mkdir()
            self.signed_outputs(out)
            record = s.build_record('supply', out, commit=HEAD, when=AT, result='success', lock_digest=lambda c: LOCK)
            cwd = os.getcwd()
            os.chdir(root / 'repo')
            try:
                s.append(record, root / 'ledger', out=out)
                git('fetch', '-q', 'origin', f'{s.BRANCH}:{s.REMOTE_REF}')
                records, invalid = s.ledger_records()
            finally:
                os.chdir(cwd)
            self.assertEqual((len(records), invalid), (1, []))
            copy = subprocess.run(['git', '-C', str(root / 'repo'), 'show',
                                   f'{s.REMOTE_REF}:{record["attestation"]["copies"]}readiness.json'],
                                  check=True, capture_output=True).stdout
            self.assertEqual(s.sha256(copy), record['digests']['readiness.json'])


if __name__ == '__main__':
    unittest.main()
