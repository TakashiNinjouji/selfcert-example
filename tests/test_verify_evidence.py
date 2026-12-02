# SPDX-License-Identifier: Apache-2.0
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import supply_records as s  # noqa: E402
import verify_evidence as v  # noqa: E402

HEAD = 'a' * 40
REPO = 'owner/repo'
FILES = {name: json.dumps({'name': name}).encode() for name in s.ATTESTED}
COPIES = 'records/supply/20261203T120000Z-aaaaaaaaaaaa/'


def record(**changes):
    r = {'schema': s.SCHEMA, 'kind': 'supply', 'commit': HEAD, 'recordedAt': '2026-12-03T12:00:00Z',
         'run': {'id': '42'}, 'evaluation': {'result': 'success'},
         'digests': {name: s.sha256(data) for name, data in FILES.items()},
         'attestation': {'signerWorkflow': f'{REPO}/{s.SIGNER_WORKFLOW}', 'predicateType': s.PREDICATE_TYPE,
                         'subjects': list(s.ATTESTED), 'copies': COPIES}}
    r.update(changes)
    return r


def reader(files):
    return lambda path: files[path[len(COPIES):]]


def gh(predicate, code=0):
    out = json.dumps([{'verificationResult': {'statement': {'predicate': predicate}}}])
    return lambda args, **kw: subprocess.CompletedProcess(args, code, out, 'no attestation')


class VerifyEvidence(unittest.TestCase):
    def test_matching_copies_and_signatures_pass(self):
        files = v.check_copies(record(), reader(FILES), REPO)
        v.verify_signatures(record(), files, REPO, run=gh({'commit': HEAD, 'runId': '42'}))

    def test_changed_copy_fails(self):
        changed = {**FILES, 'readiness.json': b'{"status": "DECLARED"}'}
        with self.assertRaisesRegex(ValueError, 'readiness.json'):
            v.check_copies(record(), reader(changed), REPO)

    def test_changed_record_digest_fails(self):
        r = record()
        r['digests']['selfcert.cdxa.json'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'selfcert.cdxa.json'):
            v.check_copies(r, reader(FILES), REPO)

    def test_unexpected_signer_or_signature_fails(self):
        r = record()
        r['attestation']['signerWorkflow'] = 'other/repo/.github/workflows/ci.yml'
        with self.assertRaisesRegex(ValueError, 'signer workflow'):
            v.check_copies(r, reader(FILES), REPO)
        for run in (gh({'commit': 'b' * 40, 'runId': '42'}), gh({}, code=1)):
            with self.assertRaises(ValueError):
                v.verify_signatures(record(), FILES, REPO, run=run)

    def test_records_without_attestation_are_reported(self):
        unsigned = record()
        del unsigned['attestation']
        with self.assertRaisesRegex(ValueError, 'predate signing'):
            v.select([unsigned], HEAD)
        later = record(recordedAt='2026-12-03T18:00:00Z')
        self.assertIs(v.select([record(), later, unsigned], HEAD), later)


    def test_commit_prefix_resolves_to_the_full_sha(self):
        other = record(commit='a' * 7 + 'b' * 33)
        none = lambda value: None
        self.assertEqual(v.resolve_commit(HEAD, [], none), HEAD)
        self.assertEqual(v.resolve_commit('A' * 40, [], none), HEAD)
        self.assertEqual(v.resolve_commit('a' * 8, [record(), other], none), HEAD)
        self.assertEqual(v.resolve_commit('c' * 7, [], lambda value: 'c' * 40), 'c' * 40)
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            v.resolve_commit('a' * 7, [record(), other], none)
        with self.assertRaisesRegex(ValueError, 'No record'):
            v.resolve_commit('d' * 7, [record()], none)
        for value in ('a' * 6, 'g' * 7, 'a' * 41, ''):
            with self.assertRaisesRegex(ValueError, 'hexadecimal'):
                v.resolve_commit(value, [record()], none)


if __name__ == '__main__':
    unittest.main()
