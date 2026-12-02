# SPDX-License-Identifier: Apache-2.0
"""Evaluate selected requirements for the project's SPDX 3.0.1 export shape."""
from binary import executable_hashes
from export import generator_tools

SPDX_CONTEXT = 'https://spdx.org/rdf/3.0.1/spdx-context.jsonld'
BASELINES = {
    'Telco-1.2': 'M3-TELCO-1.2-VERIFICATION.md',
    'CISA-2026': 'M3-CISA-2026-VERIFICATION.md',
    'BSI-2.1.0': 'M3-BSI-2.1.0-VERIFICATION.md',
}


def result(locator, passed, detail):
    return {
        'reference': locator,
        'status': 'UNKNOWN' if passed is None else 'PASS' if passed else 'FAIL',
        'detail': detail,
    }


def select(nodes, kind):
    return [node for node in nodes if node.get('type') == kind]


def primary_file_digest(graph, boms, executable, digests, algorithm):
    if digests is None:
        return None, 'No readable executable bytes supplied for this SBOM.'
    roots = boms[0].get('rootElement', []) if len(boms) == 1 else []
    files = [
        node for node in select(graph, 'software_File')
        if node.get('spdxId') and roots == [node['spdxId']]
    ]
    if len(files) != 1 or files[0].get('name') != executable.name:
        return False, 'Expected a single file at the SBOM root for the supplied executable.'
    values = [
        item.get('hashValue') for item in files[0].get('verifiedUsing', [])
        if item.get('type') == 'Hash' and item.get('algorithm') == algorithm
    ]
    if values != [digests[algorithm]]:
        return False, f'Expected one {algorithm} value matching the supplied executable.'
    return True, f'{algorithm} matches the supplied local executable bytes.'


CARGO_LOCATORS = {
    'Telco-1.2': ('§3.2, component identifiers', '§3.2, component dependency relationship'),
    'CISA-2026': ('p. 12, Component Identifiers', 'p. 11, Component Dependency Relationship'),
    'BSI-2.1.0': ('§5.2.4, Table 5, other identifiers', '§5.2.2, Table 3, dependencies'),
}


def cargo_rules(checks, locked, has_registry_packages):
    purl_status = (checks['uniqueIds'] and checks['registryPurls']) if has_registry_packages else None
    dependency_status = all(checks[key] for key in ('uniqueIds', 'dependencyEdges', 'relationshipReferences'))
    purl_detail = 'Compare expected crates.io PURLs and their SPDX property to the resolved Cargo identities.'
    edge_detail = 'Compare directed Cargo dependsOn edges to Cargo metadata and require resolved endpoints.'
    if not locked:
        purl_status = dependency_status = False
        purl_detail = edge_detail = 'Cargo resolution could not be bound to the checked-in lockfile.'
    elif not has_registry_packages:
        purl_detail = 'No crates.io packages are in the resolved Cargo graph.'
    return {
        profile: {
            'registryCargoPurls': result(purl_ref, purl_status, purl_detail),
            'resolvedCargoDependencies': result(edge_ref, dependency_status, edge_detail),
        }
        for profile, (purl_ref, edge_ref) in CARGO_LOCATORS.items()
    }


def evaluate(doc, kind, filename, executable=None):
    graph = doc.get('@graph', [])
    documents = select(graph, 'SpdxDocument')
    boms = select(graph, 'software_Sbom')
    creation = select(graph, 'CreationInfo')
    document_creation = [
        node for node in creation
        if len(documents) == 1 and node.get('@id')
        and node['@id'] == documents[0].get('creationInfo')
    ]
    version = (
        doc.get('@context') == SPDX_CONTEXT and len(document_creation) == 1
        and all(node.get('specVersion') == '3.0.1' for node in creation)
    )
    version_detail = 'Exact SPDX 3.0.1 JSON-LD context and linked CreationInfo version.'
    tools = select(graph, 'Tool')
    using = document_creation[0].get('createdUsing', []) if document_creation else []
    linked = [node for node in tools if isinstance(using, list) and node.get('spdxId') in using]
    tool_link = (
        isinstance(using, list) and bool(using) and all(isinstance(ref, str) and ref for ref in using)
        and len(using) == len(set(using)) == len(linked)
        and {node['spdxId'] for node in linked} == set(using)
        and all(isinstance(node.get('name'), str) and node['name'].strip() for node in linked)
    )
    expected_tools = {tool['name']: tool['verifiedUsing'] for tool in generator_tools(kind).values()}
    tool_version = (
        tool_link and len(linked) == len(expected_tools)
        and {node['name']: node.get('verifiedUsing') for node in linked} == expected_tools
    )
    phase = len(boms) == 1 and boms[0].get('software_sbomType') == [kind]
    digests = None
    if kind == 'build' and executable is not None:
        try:
            digests = executable_hashes(executable.read_bytes())
        except OSError:
            pass
    return {
        'Telco-1.2': {
            'spdxVersion': result('§§3.1–3.2', version, version_detail),
            'filenameSuffix': result(
                '§3.5', filename.endswith(('.json', '.jsonld')),
                'Evaluates the local SBOM filename against the allowed JSON suffixes.',
            ),
            'toolNameLink': result(
                '§§3.2, 3.6', tool_link,
                'Expected createdUsing to resolve to unique named Tool nodes.',
            ),
            'toolVersion': result(
                '§§3.2, 3.6', tool_version,
                'Expected the linked exporter names and SHA-256 revisions to match the local generator scripts.',
            ),
        },
        'CISA-2026': {
            'formatVersion': result('p. 9, SBOM Data Format Version', version, version_detail),
            'generationContextField': result(
                'p. 9, SBOM Generation Context', phase,
                f'Expected the SPDX SBOM type for this collection path ({kind}).',
            ),
            'primaryExecutableSha256': result(
                'p. 11, Component Hash Value',
                *primary_file_digest(graph, boms, executable, digests, 'sha256'),
            ),
        },
        'BSI-2.1.0': {
            'formatDeclaration': result('§4, format and version declaration', version, version_detail),
            'primaryDeployableFileSha512': result(
                '§5.2.2, Table 3, deployable SHA-512',
                *primary_file_digest(graph, boms, executable, digests, 'sha512'),
            ),
        },
    }
