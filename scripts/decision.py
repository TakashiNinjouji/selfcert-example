# SPDX-License-Identifier: Apache-2.0
"""Fail-closed readiness view. Never issue a declaration from incomplete evidence.

The kit decides on checklist completeness and technical results. The sample
project adds its SBOM quality gate and the trust features it has not built.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kit' / 'evaluate'))
import selfcert  # noqa: E402

NOT_IMPLEMENTED = [
    # Reviewer authorization is not yet authenticated against an approved workflow and commit.
    'AUTHORIZATION_VERIFICATION_NOT_IMPLEMENTED',
    # Signing and verification ran in CI, but no third party has verified the evidence outside CI.
    'INDEPENDENT_VERIFICATION_NOT_COMPLETE',
]


def decision(log, technical_ok, quality, authorization):
    """Decide from the checklist Evaluation Log (L5), the technical result and the SBOM quality gate."""
    extra = [] if quality.get('qualityGate') == 'PASS' else ['SBOM_QUALITY_NOT_PASSED']
    return selfcert.decide(log, technical_ok, authorization, extra + NOT_IMPLEMENTED)


if __name__ == '__main__':
    load = lambda p: json.loads(Path(p).read_text())
    config = selfcert.load_config('selfcert.json')
    technical = load(config['technicalResults'])
    print(json.dumps(decision(load('output/gemara-checklist-evaluation.json'),
                              selfcert.technical_passed(technical, config),
                              load('output/sbom-quality.json'), load('policies/automation.json')), indent=2))
