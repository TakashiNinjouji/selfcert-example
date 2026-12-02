# SPDX-License-Identifier: Apache-2.0
"""Local consistency and selected SBOM profile checks."""
import json
import subprocess
import tomllib
from pathlib import Path

from binary import (
    EXTERNAL_LIBRARY, RUST_STD, TARGET, binary_base, binary_id, call,
    cargo_observation, embedded_kinds, executable_hashes, inspect_elf, matches_executable, sha,
)
from export import cargo_graph, graph_base, package_identity, package_ids, package_url
from sbom_profiles import BASELINES, cargo_rules, evaluate


def check(doc, metadata, kind, info=None, binary=None, audit=None):
    root, packages, dependencies = cargo_graph(metadata)
    ids = package_ids(graph_base(packages), packages)
    if kind == 'build':
        base = binary_base(packages, info)
        ids = {key: binary_id(base, spdx_id) for key, spdx_id in ids.items()}
    graph = doc['@graph']
    elements = [node for node in graph if 'spdxId' in node]
    by_id = {node['spdxId']: node for node in elements}
    cargo_ids = set(ids.values())
    package_nodes = {node['spdxId'] for node in graph if node['type'] == 'software_Package'}
    relationships = {
        (node['relationshipType'], node['from'], target)
        for node in graph if node['type'] == 'Relationship'
        for target in node['to']
    }
    expected_edges = {
        ('dependsOn', ids[key], ids[dep])
        for key, deps in dependencies.items() for dep in deps
    }
    actual_edges = {edge for edge in relationships if edge[0] == 'dependsOn' and edge[1] in cargo_ids}
    expected_packages = set(cargo_ids)
    purls = {key: package_url(package) for key, package in packages.items()}
    boms = [node for node in graph if node['type'] == 'software_Sbom']
    documents = [node for node in graph if node['type'] == 'SpdxDocument']
    root_id = ids[root]
    checks = {
        'uniqueIds': len(elements) == len(by_id),
        'resolvedPackages': all(
            by_id.get(ids[key], {}).get('type') == 'software_Package'
            and by_id[ids[key]].get('name') == package['name']
            and by_id[ids[key]].get('software_packageVersion') == package['version']
            and by_id[ids[key]].get('software_packageUrl') == purls[key]
            for key, package in packages.items()
        ),
        'registryPurls': all(
            by_id.get(ids[key], {}).get('type') == 'software_Package'
            and by_id[ids[key]].get('software_packageUrl') == purl
            for key, purl in purls.items() if purl is not None
        ),
        'dependencyEdges': actual_edges == expected_edges,
        'relationshipReferences': all(source in by_id and target in by_id for _, source, target in relationships),
    }
    if kind == 'build':
        root_id = base + 'executable'
        std_id = base + 'rust-std'
        external = {base + 'external/' + name: name for name in info['needed']}
        expected_packages.update(external)
        expected_packages.add(std_id)
        files = [node for node in graph if node['type'] == 'software_File']
        checks['binaryHashes'] = (
            len(files) == 1 and files[0]['spdxId'] == root_id
            and matches_executable(files[0], info, executable_hashes(binary.read_bytes()))
        )
        checks['distributionArtifact'] = {
            edge for edge in relationships if edge[0] == 'hasDistributionArtifact'
        } == {('hasDistributionArtifact', ids[root], root_id)}
        checks['dynamicLinks'] = (
            {edge for edge in relationships if edge[0] == 'hasDynamicLink'}
            == {('hasDynamicLink', root_id, spdx_id) for spdx_id in external}
            and all(
                by_id.get(spdx_id, {}).get('name') == name
                and by_id[spdx_id].get('comment') == EXTERNAL_LIBRARY
                and 'software_packageVersion' not in by_id[spdx_id]
                for spdx_id, name in external.items()
            )
            and not any(
                target in external and relationship in ('contains', 'hasDistributionArtifact')
                for relationship, _, target in relationships
            )
        )
        checks['rustToolchain'] = (
            ('dependsOn', root_id, std_id) in relationships
            and by_id.get(std_id, {}).get('name') == RUST_STD
            and by_id[std_id].get('comment') == info['rustc']
        )
        kinds = embedded_kinds(metadata, audit)
        checks['embeddedCargo'] = all(
            by_id.get(ids[key], {}).get('comment') == cargo_observation(kinds.get(key))
            for key in packages
        )
    checks['packageSet'] = package_nodes == expected_packages
    checks['context'] = (
        len(boms) == len(documents) == 1 and boms[0]['software_sbomType'] == [kind]
        and boms[0]['rootElement'] == [root_id] and root_id in by_id
        and documents[0]['rootElement'] == [boms[0]['spdxId']]
        and set(documents[0]['element']) == by_id.keys() - {documents[0]['spdxId']}
        and set(boms[0]['element']) == by_id.keys() - {documents[0]['spdxId'], boms[0]['spdxId']}
    )
    return report(checks)


def report(checks):
    return {'status': 'PASS' if all(checks.values()) else 'FAIL', 'checks': checks}

def main():
    out=Path('output'); load=lambda n:json.loads((out/n).read_text())
    reports = {}
    profiles = {
        name: {
            'source': 'UNKNOWN', 'binary': 'UNKNOWN', 'verificationTable': table,
            'reason': 'Selected checks only. Full requirements, signature and delivery remain unverified.',
            'checks': {},
        }
        for name, table in BASELINES.items()
    }
    for label,kind,m in [('source','source','cargo-metadata.json'),('binary','build','cargo-metadata-target.json')]:
        try:
            metadata = load(m)
            filename = 'sbom-' + label + '.spdx.json'
            doc = load(filename)
            executable = Path('target') / TARGET / 'release/selfcert-example' if kind == 'build' else None
            for profile, checks in evaluate(doc, kind, filename, executable).items():
                profiles[profile]['checks'][label] = checks
            lock = out / 'Cargo.lock'
            lock_packages = {package_identity(pkg) for pkg in tomllib.loads(lock.read_text())['package']}
            _, resolved, _ = cargo_graph(metadata)
            lock_sha = sha(lock)
            locked = lock_sha == sha(Path('Cargo.lock')) and all(
                package_identity(package) in lock_packages for package in resolved.values()
            )
            if kind == 'build':
                info = load('binary-info.json')
                audit = load('embedded-dependencies.json')
                observed, _ = inspect_elf(executable)
                checks = check(doc, metadata, kind, info, executable, audit)['checks']
                checks['elfEvidence'] = info['target'] == TARGET and all(
                    info.get(key) == value for key, value in observed.items()
                )
                checks['embeddedEvidence'] = audit == json.loads(call('rust-audit-info', str(executable)))
                locked = locked and lock_sha == info['lockSha256']
            else:
                checks = check(doc, metadata, kind)['checks']
            checks['lockedResolution'] = locked
            reports[label] = report(checks)
            has_registry_packages = any(package_url(package) is not None for package in resolved.values())
            for profile, rules in cargo_rules(checks, locked, has_registry_packages).items():
                profiles[profile]['checks'][label].update(rules)
        except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as e:
            reports[label] = {'status': 'ERROR', 'reason': str(e)}
            for profile in profiles.values():
                profile['checks'].setdefault(label, {})

    result={'localConsistency':reports,'profiles':profiles,'qualityGate':'NOT_READY'}
    (out/'sbom-quality.json').write_text(json.dumps(result,indent=2)+'\n')
    return 0 if all(result['status'] == 'PASS' for result in reports.values()) else 1

if __name__=='__main__': raise SystemExit(main())
