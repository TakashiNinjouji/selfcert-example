# SPDX-License-Identifier: Apache-2.0
"""Express the SBOM quality checks as a Gemara v1.6.0 Control Catalog and Evaluation Log.

  python scripts/gemara_sbom.py catalog [--check]   # compliance/gemara-sbom-quality-controls.json
  python scripts/gemara_sbom.py log                 # output/gemara-sbom-quality-evaluation.json

The catalog has one control for local consistency and one for each
guideline profile, with one assessment requirement per selected rule. The
rules come from scripts/sbom_profiles.py, so the catalog cannot drift from
the checks. The log is built from output/sbom-quality.json. A profile stays
Unknown even when every selected rule passes, because only selected
requirements are checked. The quality gate in sbom-quality.json is not
changed.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from sbom_profiles import BASELINES, cargo_rules, evaluate  # noqa: E402

CATALOG = ROOT / 'compliance' / 'gemara-sbom-quality-controls.json'
OUT = ROOT / 'output'
CATALOG_ID = 'SBOM-QUALITY'
GEMARA_VERSION = '1.6.0'
LABELS = {'source': 'Source SBOM', 'binary': 'Build SBOM for the GNU executable'}
GROUP = {'id': 'sbom', 'title': 'SBOM quality', 'description': 'Source and build SPDX 3.0.1 SBOMs'}
CONSISTENCY = 'SBOM-CONSISTENCY'
# Pinned guideline sources, as recorded in selfassess-lab milestones/M3-PROFILE-BASELINES.md.
REFERENCES = {
    'Telco-1.2': {'id': 'OPENCHAIN-TELCO-SBOM-1.2', 'title': 'OpenChain Telco SBOM Guide', 'version': '1.2',
                  'description': 'Published 1.2 at 681dbf694bb00eaa8c14984df06771bd637d51dc, SHA-256 '
                                 'e99c130d527389a06c6792bd41406dee1bd0343ae359e20c3929b9aa224595fe',
                  'url': 'https://github.com/OpenChain-Project/Telco-WG/blob/'
                         '681dbf694bb00eaa8c14984df06771bd637d51dc/OpenChain-Telco-SBOM-Guide_EN.md'},
    'CISA-2026': {'id': 'CISA-SBOM-MINIMUM-ELEMENTS-2026', 'title': 'CISA Minimum Elements for an SBOM',
                  'version': '2026 v2.1',
                  'description': 'Supplied PDF, SHA-256 1faeda1ee6c4420a84991edf3c1d526bd3789716c41214a1139822c8ec3c3873',
                  'url': 'https://www.cisa.gov/resources-tools/resources/2026-minimum-elements-software-bill-materials-sbom'},
    'BSI-2.1.0': {'id': 'BSI-TR-03183-2', 'title': 'BSI TR-03183-2', 'version': '2.1.0',
                  'description': 'Supplied PDF, SHA-256 dda0ccd9b6148571d1d12241a1618b30027f22bc15e24248fdd21a011e62845c',
                  'url': 'https://www.bsi.bund.de/dok/TR-03183-en'},
}
RESULTS = {'PASS': 'Passed', 'FAIL': 'Failed', 'UNKNOWN': 'Unknown', 'ERROR': 'Failed'}


def control_id(profile):
    return 'SBOM-' + profile.upper()


def selected_rules():
    """{profile: {rule: reference}} for the rules sbom_profiles.py evaluates."""
    rules = {}
    for kind in ('source', 'build'):
        for profile, checks in evaluate({}, kind, 'sbom.spdx.json').items():
            rules.setdefault(profile, {}).update({name: r['reference'] for name, r in checks.items()})
    ok = {'uniqueIds': True, 'registryPurls': True, 'dependencyEdges': True, 'relationshipReferences': True}
    for profile, checks in cargo_rules(ok, True, True).items():
        rules[profile].update({name: r['reference'] for name, r in checks.items()})
    return {p: dict(sorted(r.items())) for p, r in rules.items()}


def applicability():
    return [{'id': label, 'title': title, 'description': title} for label, title in LABELS.items()]


def build_catalog():
    controls = [{
        'id': CONSISTENCY,
        'title': 'Local consistency of each SBOM',
        'objective': 'Each SBOM agrees with the Cargo resolution, the lockfile and, for the build SBOM, the executable',
        'group': GROUP['id'],
        'assessment-requirements': [{
            'id': CONSISTENCY + '-01',
            'text': 'The SBOM MUST pass every local consistency check in scripts/sbom_quality.py.',
            'applicability': list(LABELS), 'state': 'Active'}],
        'state': 'Active',
    }]
    for profile, rules in selected_rules().items():
        ref = REFERENCES[profile]
        controls.append({
            'id': control_id(profile),
            'title': f"{ref['title']} {ref['version']}, selected requirements",
            'objective': f"The SBOM meets the selected {ref['title']} requirements that can be checked from the document",
            'group': GROUP['id'],
            'assessment-requirements': [{
                'id': f'{control_id(profile)}.{rule}',
                'text': f'The SBOM MUST satisfy the {rule} rule ({reference}).',
                'applicability': list(LABELS), 'state': 'Active'} for rule, reference in rules.items()],
            'guidelines': [{'reference-id': ref['id'],
                            'entries': [{'reference-id': reference} for reference in sorted(set(rules.values()))]}],
            'state': 'Active',
        })
    return {
        'metadata': {
            'id': CATALOG_ID, 'type': 'ControlCatalog', 'gemara-version': GEMARA_VERSION,
            'description': ('Selected SBOM quality checks for the source and build SPDX 3.0.1 SBOMs. '
                            'They cover part of each guideline only. Generated by scripts/gemara_sbom.py.'),
            'author': {'id': 'selfcert-example', 'name': 'selfcert-example contributors', 'type': 'Human'},
            'mapping-references': list(REFERENCES.values()),
            'applicability-groups': applicability(),
        },
        'title': 'SBOM quality controls',
        'groups': [GROUP],
        'controls': controls,
    }


def build_log(quality, target, stamp):
    ref = lambda entry: {'reference-id': CATALOG_ID, 'entry-id': entry}
    evaluations = []
    logs = []
    for label, report in quality.get('localConsistency', {}).items():
        result = RESULTS.get(report.get('status'), 'Unknown')
        failed = [k for k, v in report.get('checks', {}).items() if not v]
        message = report.get('reason') or ('Failed checks: ' + ', '.join(failed) if failed else 'All checks passed')
        logs.append({'requirement': ref(CONSISTENCY + '-01'), 'description': LABELS.get(label, label),
                     'result': result, 'message': message, 'applicability': [label], 'steps': [message],
                     'steps-executed': 1, 'start': stamp, 'end': stamp})
    overall = ('Failed' if any(x['result'] == 'Failed' for x in logs)
               else 'Passed' if logs and all(x['result'] == 'Passed' for x in logs) else 'Unknown')
    evaluations.append({'name': 'Local consistency of each SBOM', 'result': overall,
                        'message': f'{len(logs)} SBOMs checked', 'control': ref(CONSISTENCY),
                        'assessment-logs': logs or [{
                            'requirement': ref(CONSISTENCY + '-01'), 'description': 'No SBOM report',
                            'result': 'Unknown', 'message': 'No local consistency report', 'applicability': list(LABELS),
                            'steps': ['No local consistency report'], 'steps-executed': 0, 'start': stamp, 'end': stamp}]})
    for profile in BASELINES:
        data = quality.get('profiles', {}).get(profile, {})
        logs = []
        for label in LABELS:
            for rule, r in sorted(data.get('checks', {}).get(label, {}).items()):
                result = RESULTS.get(r.get('status'), 'Unknown')
                logs.append({'requirement': ref(f'{control_id(profile)}.{rule}'),
                             'description': f"{LABELS[label]}: {rule} ({r.get('reference')})", 'result': result,
                             'message': r.get('detail', ''), 'applicability': [label], 'steps': [r.get('detail', rule)],
                             'steps-executed': 1, 'start': stamp, 'end': stamp})
        failed = any(x['result'] == 'Failed' for x in logs)
        message = data.get('reason', 'No profile report') + ' Profile status: ' + ', '.join(
            f'{label} {data.get(label, "UNKNOWN")}' for label in LABELS)
        evaluations.append({
            'name': f"{REFERENCES[profile]['title']} {REFERENCES[profile]['version']}",
            # Selected rules only: the profile is never Passed from these checks.
            'result': 'Failed' if failed else 'Unknown',
            'message': message, 'control': ref(control_id(profile)),
            'assessment-logs': logs or [{
                'requirement': ref(control_id(profile)), 'description': 'No rule results', 'result': 'Unknown',
                'message': 'No rule results', 'applicability': list(LABELS), 'steps': ['No rule results'],
                'steps-executed': 0, 'start': stamp, 'end': stamp}],
        })
    worst = ('Failed' if any(e['result'] == 'Failed' for e in evaluations)
             else 'Passed' if all(e['result'] == 'Passed' for e in evaluations) else 'Unknown')
    return {
        'metadata': {'id': CATALOG_ID + '-EVAL', 'type': 'EvaluationLog', 'gemara-version': GEMARA_VERSION,
                     'description': 'Selected SBOM quality checks; the quality gate stays in sbom-quality.json',
                     'author': {'id': 'ci', 'name': 'selfcert CI', 'type': 'Software'}},
        'target': target, 'result': worst, 'evaluations': evaluations,
    }


def render_catalog():
    return json.dumps(build_catalog(), indent=2) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('catalog', 'log'))
    parser.add_argument('--check', action='store_true', help='With catalog: fail if the committed catalog is stale')
    args = parser.parse_args(argv)
    if args.command == 'catalog':
        text = render_catalog()
        if args.check:
            if not CATALOG.is_file() or CATALOG.read_text() != text:
                sys.exit('SBOM quality catalog is stale; run python scripts/gemara_sbom.py catalog')
            return
        CATALOG.write_text(text)
        return
    import datetime as dt
    quality = json.loads((OUT / 'sbom-quality.json').read_text())
    target = {'id': 'selfcert-example', 'name': 'selfcert-example', 'type': 'Software',
              'version': os.getenv('GITHUB_SHA', 'local')}
    stamp = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    (OUT / 'gemara-sbom-quality-evaluation.json').write_text(json.dumps(build_log(quality, target, stamp), indent=2) + '\n')
    print('wrote output/gemara-sbom-quality-evaluation.json')


if __name__ == '__main__':
    main()
