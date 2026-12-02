# SPDX-License-Identifier: Apache-2.0
"""Project an existing Q17 development result into unsigned CycloneDX 1.7 evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from jsonschema import Draft7Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

ITEM = 'OC-18974-17'
SCHEMA = 'bom-1.7.schema.json'
SCHEMA_BASE = 'http://cyclonedx.org/schema/'
SCHEMA_DIGESTS = {
    SCHEMA: 'df472ef4aaf593904c479293723a1a5c191d6672715c93b3c0b5c318f3914221',
    'cryptography-defs.schema.json': '018ea7f78b5208ec647cfd10f669cc9c26aba6aceb79c4da7f9c0ef4c99b60de',
    'jsf-0.82.schema.json': '8bae002c25e723db7ee1f26afde680ae1a2b1a8f6b4b4b0fd65dc3becb090aae',
    'spdx.schema.json': '54a6288292bc6c90b0d3952f5f939f17436fa76704ffe68a46e5b78539c7cc1b',
}
FILES = ('development-audit.json', 'audit.log', 'technical-results.json')
REPOSITORY = 'https://github.com/TakashiNinjouji/selfcert-example'
OPENCHAIN = (
    'https://github.com/OpenChain-Project/Reference-Material/blob/'
    '53c2d2122f3cede7668917e65ff194db77c26a0c/'
    'OpenChain-Standards-Self-Certification/Checklist/ISO-IEC-18974/en/'
    'iso-18974-2023-Self-Certification-Checklist.md'
)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def project(directory):
    readiness_bytes = (directory / 'readiness.json').read_bytes()
    readiness = json.loads(readiness_bytes)
    matching = [row for row in readiness['checklist'] if row['id'] == ITEM]
    if len(matching) != 1:
        raise ValueError('Expected exactly one Q17 source row')
    row = matching[0]
    if row['answer'] != 'pending' or row['review']['answer'] != 'pending' or row['result'] not in ('Unknown', 'Failed'):
        raise ValueError('The trial requires a pending human assessment')
    scan = row['developmentRustSecEvidence']
    if scan['scope'] != 'development' or scan['status'] != 'PASS':
        raise ValueError('The trial requires matched development scan evidence')
    if sorted(scan['evidenceFiles']) != sorted(FILES):
        raise ValueError('Q17 evidence references do not match the trial files')
    commit = scan['target']['commit']
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Invalid source commit')
    artifacts = {name: (directory / name).read_bytes() for name in FILES}
    recorded = json.loads(artifacts['development-audit.json'])
    technical = json.loads(artifacts['technical-results.json'])
    audit_exits = [item['exit'] for item in technical if item['id'] == 'audit']
    if (
        recorded['scope'] != scan['scope']
        or recorded['target'] != scan['target']
        or recorded['advisoryDatabaseCommit'] != scan['advisoryDatabaseCommit']
        or recorded['status'] != scan['scannerStatus']
        or audit_exits != [recorded['auditExit']]
        or recorded['auditSha256'] != scan['auditSha256']
        or sha256(artifacts['audit.log']) != scan['auditSha256']
    ):
        raise ValueError('Evidence contradicts the canonical Q17 references')
    artifacts['readiness.json'] = readiness_bytes

    properties = {
        'purpose': 'unsigned-q17-experiment',
        'item-id': row['id'],
        'source-commit': commit,
        'machine-result': scan['status'],
        'human-answer': row['answer'],
        'checklist-result': row['result'],
    }
    evidence = [
        {
            'bom-ref': f'evidence:{name}',
            'data': [{'name': name, 'contents': {'url': name}}],
        }
        for name in artifacts
    ]
    references = [
        {'type': 'evidence', 'url': name, 'hashes': [{'alg': 'SHA-256', 'content': sha256(content)}]}
        for name, content in artifacts.items()
    ]
    return {
        '$schema': SCHEMA_BASE + SCHEMA,
        'bomFormat': 'CycloneDX',
        'specVersion': '1.7',
        'version': 1,
        'properties': [{'name': f'selfcert-example:q17:{key}', 'value': value}
                       for key, value in properties.items()],
        'definitions': {'standards': [{
            'bom-ref': 'iso-iec-18974:2023',
            'name': 'ISO/IEC 18974',
            'version': '2023',
            'requirements': [{
                'bom-ref': row['id'],
                'title': 'Detect known vulnerabilities in supplied software',
                'externalReferences': [{'type': 'documentation', 'url': OPENCHAIN}],
            }],
        }]},
        'declarations': {
            'targets': {'services': [{
                'bom-ref': 'development-rustsec-audit',
                'name': 'selfcert-example development RustSec audit',
                'externalReferences': [{'type': 'vcs', 'url': f'{REPOSITORY}/tree/{commit}'}],
            }]},
            'claims': [{
                'bom-ref': f'claim:{row["id"]}:development',
                'target': 'development-rustsec-audit',
                'predicate': f'{row["id"]} development scan evidence binding: {scan["status"]}',
                'reasoning': 'Machine evidence for one development scan. The human assessment is pending.',
                'evidence': [item['bom-ref'] for item in evidence],
                'externalReferences': references,
            }],
            'evidence': evidence,
        },
    }


def validator(schema_dir):
    schemas = {}
    for filename, expected in SCHEMA_DIGESTS.items():
        content = (schema_dir / filename).read_bytes()
        if sha256(content) != expected:
            raise ValueError(f'Official schema hash mismatch: {filename}')
        schemas[filename] = json.loads(content)
    registry = Registry().with_resources(
        (schema['$id'], Resource.from_contents(schema)) for schema in schemas.values()
    )
    return Draft7Validator(schemas[SCHEMA], registry=registry, format_checker=Draft7Validator.FORMAT_CHECKER)


def validate_projection(document, directory, schema_validator):
    schema_validator.validate(document)
    if document != project(directory):
        raise ValueError('CDXA projection differs from the pending Q17 source or its evidence')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, default=Path('output'))
    parser.add_argument('--schemas', type=Path, default=Path('.cache/cdxa-1.7'))
    parser.add_argument('--check', action='store_true', help='Verify an existing export without writing it')
    args = parser.parse_args()
    path = args.evidence / 'experimental-q17.cdxa.json'
    try:
        schema_validator = validator(args.schemas)
        if args.check:
            document = json.loads(path.read_bytes())
            validate_projection(document, args.evidence, schema_validator)
        else:
            document = project(args.evidence)
            schema_validator.validate(document)
            path.write_text(json.dumps(document, indent=2) + '\n')
    except (OSError, KeyError, ValueError, TypeError, ValidationError) as exc:
        parser.exit(1, f'Q17 CDXA experiment failed: {exc}\n')
    print(f'Official schema and Q17 projection validated: {path}')


if __name__ == '__main__':
    main()
