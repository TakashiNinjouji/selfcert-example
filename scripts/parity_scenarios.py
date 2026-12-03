# SPDX-License-Identifier: Apache-2.0
"""Compare the kit's Python evaluator with the pvtr-selfassess plugin in synthetic scenarios.

  python scripts/parity_scenarios.py .cache/bin/pvtr-selfassess

Each scenario runs in a copy of the repository with this run's outputs, so
the real records and outputs are not changed. A scenario moves the
evaluation date or changes technical results, so that results other than
Passed and Needs Review occur. Exit 1 if any item differs.
"""
import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'kit' / 'evaluate'))
import parity  # noqa: E402

SCENARIOS = [
    # name, evaluation date offset in days, technical exit codes to set
    ('reviews-stale', 400, {}),
    ('conformance-review-expired', 600, {}),
    ('technical-failed-and-missing', 0, {'audit': 1, 'license': 1, 'monitor': 127, 'supply': 127}),
]


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)


def scenario(plugin, base, days, exits):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / 'repo'
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns('.git', '.cache', 'target', '__pycache__'))
        results = work / 'output' / 'technical-results.json'
        technical = json.loads(results.read_text())
        for entry in technical:
            if entry['id'] in exits:
                entry['exit'] = exits[entry['id']]
        results.write_text(json.dumps(technical, indent=2) + '\n')
        as_of = (base + dt.timedelta(days=days)).isoformat()
        py = sys.executable
        run([py, 'scripts/assess_checklist.py', '--as-of', as_of], work)
        run([py, 'kit/export/gemara.py', 'policy'], work)
        run([py, 'kit/export/gemara.py', 'reviews'], work)
        run([str(plugin), 'evaluate', '--root', '.', '--as-of', as_of,
             '--out', 'output/pvtr-checklist-evaluation.json'], work)
        read = lambda name: json.loads((work / 'output' / name).read_text())
        reference, other = read('gemara-checklist-evaluation.json'), read('pvtr-checklist-evaluation.json')
        counts, differences = parity.compare(reference, other)
        steps = parity.step_differences(reference, other)
        evidence = parity.evidence_differences(reference, other)
        return {'asOf': as_of, 'technical': exits, 'matchingResults': counts, 'differences': differences,
                'stepDifferences': steps, 'evidenceDifferences': evidence}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('plugin', type=Path)
    parser.add_argument('--as-of', type=dt.date.fromisoformat, default=dt.date.today())
    parser.add_argument('--report', type=Path)
    args = parser.parse_args(argv)
    report, ok = {}, True
    for name, days, exits in SCENARIOS:
        result = scenario(args.plugin.resolve(), args.as_of, days, exits)
        report[name] = result
        ok = ok and not result['differences'] and not result['stepDifferences'] and not result['evidenceDifferences']
        print(name, result['asOf'], 'differences:', len(result['differences']),
              'rule differences:', len(result['stepDifferences']),
              'evidence differences:', len(result['evidenceDifferences']),
              json.dumps(result['matchingResults'], sort_keys=True))
        for d in result['differences']:
            print(f"  {d['id']}: kit {d['reference']}, plugin {d['other']}")
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
