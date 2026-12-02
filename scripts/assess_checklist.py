# SPDX-License-Identifier: Apache-2.0
"""Evaluate the sample project's checklist with the kit; not certification.

The generic evaluation lives in kit/evaluate/selfcert.py. This wrapper adds
the sample project's own checks: verified RustSec evidence for Q17 and the
binary obligations approval for items that cite binary-review.json.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path('.').resolve()
sys.path.insert(0, str(ROOT / 'kit' / 'evaluate'))
import selfcert  # noqa: E402
from scan_evidence import review_development_audit  # noqa: E402

OUT = ROOT / 'output'
CONFIG = selfcert.load_config(ROOT / 'selfcert.json')
digest = selfcert.digest
has_standard = selfcert.has_standard


def read(path):
    return json.loads((ROOT / path).read_text())


def load_rows():
    return selfcert.load_rows(CONFIG, ROOT)


def binary_gate():
    try:
        from distribution import gate
        gate()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        return ['Binary obligations not approved: ' + str(exc)]
    return []


def binary_distributed():
    """True once a published release records a distributed binary archive."""
    try:
        archives = read('compliance/records/releases.json').get('artifactArchives', [])
    except (OSError, ValueError, AttributeError):
        return False
    return any(isinstance(x, dict) and x.get('type') == 'binary' for x in archives)


def conditions():
    return {'binaryDistributed': binary_distributed()}


def hooks(rustsec_check):
    def q17(row, review):
        issues = [] if (rustsec_check or {}).get('status') == 'PASS' else ['Missing verified development RustSec evidence']
        fields = {} if rustsec_check is None else {'developmentRustSecEvidence': rustsec_check}
        return issues, fields
    return {'OC-18974-17': q17}, {'compliance/records/binary-review.json': binary_gate}


def evaluate(rows, reviews, technical, today, *, rustsec_check=None):
    item_hooks, evidence_hooks = hooks(rustsec_check)
    return selfcert.evaluate(rows, reviews, technical, today, CONFIG, root=ROOT,
                             reader=lambda path: read(path),
                             item_hooks=item_hooks, evidence_hooks=evidence_hooks, conditions=conditions())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of', type=dt.date.fromisoformat, help='Evaluate evidence on this calendar date (YYYY-MM-DD)')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    technical = read(CONFIG['technicalResults'])
    item_hooks, evidence_hooks = hooks(review_development_audit(ROOT, OUT, technical))
    report = selfcert.run(CONFIG, args.as_of or selfcert.today(CONFIG), root=ROOT, item_hooks=item_hooks,
                          evidence_hooks=evidence_hooks, reader=lambda path: read(path), technical=technical,
                          conditions=conditions())
    print(json.dumps(report['coverage']), report['readiness'])


if __name__ == '__main__':
    main()
