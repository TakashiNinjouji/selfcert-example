# SPDX-License-Identifier: Apache-2.0
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import supply_records as s  # noqa: E402

HEAD = 'a' * 40
LOCK = 'b' * 64
AT = dt.datetime(2026, 12, 3, 12, tzinfo=dt.timezone.utc)


def supply(commit=HEAD, lock=LOCK):
    return {'schema': s.SCHEMA, 'kind': 'supply', 'commit': commit,
            'recordedAt': '2026-12-03T00:00:00Z', 'digests': {'Cargo.lock': lock}}


def monitor(when):
    return {'schema': s.SCHEMA, 'kind': 'monitor', 'commit': HEAD, 'recordedAt': when, 'digests': {}}


def results(records, head=HEAD):
    return {r['id']: r for r in s.check(records, head, AT, lock_digest=lambda c: LOCK if c == HEAD else None)}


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

    def test_monitor_record_must_be_recent(self):
        self.assertEqual(results([supply(), monitor('2026-12-03T06:00:00Z')])['monitor']['exit'], 0)
        self.assertEqual(results([supply(), monitor('2026-12-01T06:00:00Z')])['monitor']['exit'], 1)
        self.assertEqual(results([supply(), monitor('2026-12-04T06:00:00Z')])['monitor']['exit'], 1)

    def test_record_holds_digests_and_results_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'Cargo.lock').write_text('version = 4\n')
            (out / 'technical-results.json').write_text(json.dumps([{'id': 'build', 'exit': 0, 'start': 'x'}]))
            (out / 'readiness.json').write_text(json.dumps({'technicalResult': 'Passed', 'pending': 69,
                                                            'coverage': {}, 'status': 'NOT_DECLARED', 'checklist': []}))
            record = s.build_record('supply', out, commit=HEAD, when=AT)
            self.assertEqual(record['technical'], [{'id': 'build', 'exit': 0}])
            self.assertEqual(set(record['digests']), {'Cargo.lock', 'technical-results.json'} - {'technical-results.json'} | {'readiness.json'})
            self.assertNotIn('checklist', record['checklist'])
            self.assertEqual(s.record_path(record), 'records/supply/20261203T120000Z-aaaaaaaaaaaa.json')


if __name__ == '__main__':
    unittest.main()
