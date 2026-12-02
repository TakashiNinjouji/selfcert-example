# SPDX-License-Identifier: Apache-2.0
"""Capture private linker diagnostics and optionally publish a path-free summary."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import re
import shlex
import subprocess
import tempfile

from binary import TARGET, dump, executable_hashes, inspect_elf, sha

PROGRAM = 'selfcert-example'
STARTUP = ('Scrt1.o', 'crti.o', 'crtn.o', 'crtbeginS.o', 'crtendS.o')
FOCUS = (('cargo-target', 'memchr'), ('toolchain', 'memchr'), ('cargo-target', 'serde_core'))
RUST_ARCHIVE = re.compile(r'lib([a-zA-Z0-9_]+)-[0-9a-f]+\.rlib')
SHARED_OBJECT = re.compile(r'[a-zA-Z0-9_.+-]+\.so(?:\.[0-9]+)*')
SECTION_FAMILY = re.compile(
    r'^(\.(?:note\.ABI-tag|eh_frame|init_array|fini_array|data|text|rodata|bss|init|fini))(?=[.()+]|$)'
)
GLIBC_VERSION = re.compile(r'GLIBC_[0-9.]+')
PUBLIC_RUNNER_VALUES = {
    'RUNNER_OS': r'Linux',
    'RUNNER_ARCH': r'X64',
    'RUNNER_ENVIRONMENT': r'github-hosted|self-hosted',
    'ImageOS': r'ubuntu[0-9]+',
    'ImageVersion': r'[0-9]+(?:\.[0-9]+)+',
}


class EvidenceError(ValueError):
    """A collection stage failed. Its message is safe for the public report."""


def call(*args):
    return subprocess.check_output(args, text=True, stderr=subprocess.PIPE)


def public_elf(observed):
    return {
        'needed': [name for name in observed['needed'] if SHARED_OBJECT.fullmatch(name)],
        'interpreter': [Path(path).name for path in observed['interpreter']
                        if path == '/lib64/ld-linux-x86-64.so.2'],
        'glibcSymbolVersions': [version for version in observed['glibcSymbolVersions']
                                if GLIBC_VERSION.fullmatch(version)],
    }


def observe_link(args_text, map_text, target_dir, sysroot):
    commands = [line for line in args_text.splitlines() if line.startswith('LC_ALL=')]
    if len(commands) != 1:
        raise EvidenceError('link-arguments-missing-or-ambiguous')
    args = shlex.split(commands[0])
    archives = {}
    for arg in args:
        path = Path(arg)
        match = RUST_ARCHIVE.fullmatch(path.name)
        if match:
            path = path.resolve()
            origin = ('toolchain' if path.is_relative_to(sysroot)
                      else 'cargo-target' if path.is_relative_to(target_dir) else 'other')
            archives[path] = (origin, match[1])
    if not archives:
        raise EvidenceError('rust-archive-arguments-missing')
    by_basename = {}
    for path in archives:
        by_basename.setdefault(path.name, []).append(path)
    native_input = {Path(arg).name for arg in args}
    for line in args_text.splitlines():
        trace_path = line.strip().removeprefix('warning: linker stdout: ')
        if trace_path.startswith('/') and trace_path.endswith('.o'):
            native_input.add(Path(trace_path).name)

    rows = map_text.splitlines()
    if not rows or rows[0].split() != ['VMA', 'LMA', 'Size', 'Align', 'Out', 'In', 'Symbol']:
        raise EvidenceError('unsupported-link-map')
    positive_archives = Counter()
    positive_objects = Counter()
    section_families = {}
    unattributed_rows = 0
    for row in rows[1:]:
        columns = row.split(maxsplit=4)
        if len(columns) != 5 or not re.fullmatch(r'[0-9a-fA-F]+', columns[2]) or int(columns[2], 16) == 0:
            continue
        item, separator, section = columns[4].partition(':(')
        family = SECTION_FAMILY.match(section)
        archive = re.fullmatch(r'(.+\.rlib)\([^()]+\)', item)
        if archive and separator:
            path = Path(archive[1])
            matches = by_basename.get(path.name, [])
            if path.name == str(path) and len(matches) == 1:
                path = matches[0]
            path = path.resolve()
            if path in archives:
                positive_archives[path] += 1
                if family:
                    section_families.setdefault(path, set()).add(family[1])
            else:
                unattributed_rows += 1
        elif separator and Path(item).name in STARTUP:
            name = Path(item).name
            positive_objects[name] += 1
            if family:
                section_families.setdefault(name, set()).add(family[1])
    if not positive_archives:
        raise EvidenceError('no-recognized-positive-archive-sections')
    return {
        'rustArchiveInputs': len(archives),
        'rustArchivesWithPositiveMemberRows': len(positive_archives),
        'unattributedPositiveArchiveRows': unattributed_rows,
        'focusedRustArchives': [
            {
                'origin': origin,
                'crate': crate,
                'linkerInputs': sum(value == (origin, crate) for value in archives.values()),
                'positiveMemberRows': sum(count for path, count in positive_archives.items()
                                          if archives[path] == (origin, crate)),
                'sectionFamilies': sorted({family for path, value in archives.items()
                                           if value == (origin, crate)
                                           for family in section_families.get(path, ())}),
            }
            for origin, crate in FOCUS
        ],
        'startupObjects': [
            {'name': name, 'observedInput': name in native_input, 'positiveRows': positive_objects[name],
             'sectionFamilies': sorted(section_families.get(name, ()))}
            for name in STARTUP
        ],
    }


def compare(reference, diagnostic):
    reference_digests = executable_hashes(reference)
    diagnostic_digests = executable_hashes(diagnostic)
    equal = diagnostic == reference
    return {
        'referenceExecutable': reference_digests,
        'diagnosticExecutable': diagnostic_digests,
        'byteIdentical': equal,
        'referenceSize': len(reference),
        'diagnosticSize': len(diagnostic),
        'firstDifferentByte': None if equal else next(
            (i for i, (a, b) in enumerate(zip(reference, diagnostic)) if a != b),
            min(len(reference), len(diagnostic)),
        ),
    }


def evidence_scope(comparison, map_observed):
    if not map_observed:
        return 'none'
    equivalent = (comparison['byteIdentical']
                  and comparison['referenceExecutable'] == comparison['diagnosticExecutable'])
    return 'normal-and-diagnostic' if equivalent else 'diagnostic-only'


def collect(*, announce=True, public=None):
    root = Path.cwd()
    cache = root / '.cache'
    cache.mkdir(exist_ok=True)
    normal_target = Path(os.environ.get('CARGO_TARGET_DIR', 'target'))
    binary_path = Path(TARGET) / 'release' / PROGRAM
    commit = call('git', 'rev-parse', 'HEAD').strip()
    worktree_dirty = bool(call('git', 'status', '--porcelain'))
    lock_hash = sha(root / 'Cargo.lock')
    rustc = call('rustc', '-Vv')
    if public is not None and not (normal_target / binary_path).is_file():
        raise EvidenceError('normal-build-executable-missing')
    reference = (normal_target / binary_path).read_bytes()
    if public is not None:
        info = json.loads((root / 'output/binary-info.json').read_text())
        public.update(
            commit=commit, worktreeDirty=worktree_dirty, lockSha256=lock_hash,
            referenceExecutable=executable_hashes(reference),
        )
        # Project the expected version fields instead of publishing raw tool output.
        rust_lines = dict(line.split(': ', 1) for line in rustc.splitlines() if ': ' in line)
        facts = {'release': r'[0-9]+\.[0-9]+\.[0-9]+', 'commit-hash': r'[0-9a-f]{40}',
                 'host': r'x86_64-unknown-linux-gnu', 'LLVM version': r'[0-9]+\.[0-9]+\.[0-9]+'}
        public['rustc'] = {field: rust_lines[field] for field, pattern in facts.items()
                           if re.fullmatch(pattern, rust_lines.get(field, ''))}
        checked_in_lock = subprocess.check_output(['git', 'show', 'HEAD:Cargo.lock'], stderr=subprocess.PIPE)
        if (not isinstance(info, dict) or info.get('commit') != commit
                or os.getenv('GITHUB_SHA', commit) != commit or info.get('target') != TARGET
                or lock_hash != sha256(checked_in_lock).hexdigest() or info.get('lockSha256') != lock_hash
                or info.get('rustc') != rustc or any(info.get(a) != value
                                                    for a, value in public['referenceExecutable'].items())):
            raise EvidenceError('normal-build-record-mismatch')

    run = Path(tempfile.mkdtemp(prefix='link-evidence-', dir=cache))
    target = run / 'target'
    link_map = run / 'link.map'
    link_args = run / 'link-args.log'
    env = dict(os.environ, CARGO_TARGET_DIR=str(target))
    command = [
        'cargo', 'auditable', 'rustc', '--release', '--locked',
        '--target', TARGET, '--bin', PROGRAM, '--', '--print=link-args',
        '-Clink-arg=-Wl,--trace', f'-Clink-arg=-Wl,-Map={link_map}',
    ]
    if announce:
        print(f'Link evidence directory: {run.relative_to(root)}', flush=True)
    with link_args.open('w') as log:
        result = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT)
    if public is not None:
        public['diagnosticBuildExit'] = result.returncode
        public['privateReportSha256'] = {link_args.name: sha(link_args)}
    if result.returncode:
        raise EvidenceError('diagnostic-build-failed')
    diagnostic = (target / binary_path).read_bytes()
    comparison = compare(reference, diagnostic)
    if public is not None:
        public.update(comparison)
    if not link_map.is_file() or link_map.stat().st_size == 0:
        raise EvidenceError('link-map-missing')
    observed, report = inspect_elf(target / binary_path, read=call)
    elf = run / 'elf.txt'
    elf.write_text(report)
    reports = {file.name: sha(file) for file in (link_map, link_args, elf)}
    dump(run / 'evidence.json', {
        'commit': commit, 'worktreeDirty': worktree_dirty, 'target': TARGET,
        'lockSha256': lock_hash, 'rustc': rustc, 'command': command,
        **comparison, 'elf': observed, 'reports': reports,
    })
    if public is not None:
        sysroot = Path(call('rustc', '--print', 'sysroot').strip()).resolve()
        public['observations'] = observe_link(link_args.read_text(), link_map.read_text(), target, sysroot)
        public['referenceElf'] = public_elf(info)
        public['diagnosticElf'] = public_elf(observed)
        public['elfMetadataMatches'] = all(info.get(key) == value for key, value in observed.items())
        public['privateReportSha256'] = reports
        public['evidenceScope'] = evidence_scope(comparison, map_observed=True)
        public['status'] = 'MATCHED' if public['evidenceScope'] == 'normal-and-diagnostic' else 'MISMATCH'
    return run


def collect_public(path):
    report = {
        'status': 'ERROR',
        'evidenceScope': 'none',
        'target': TARGET,
        'github': {key: os.environ[key] for key in ('GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT')
                   if re.fullmatch(r'[1-9][0-9]*', os.getenv(key, ''))},
        'runner': {
            'system': platform.system(), 'machine': platform.machine(),
            **{key: os.environ[key] for key, pattern in PUBLIC_RUNNER_VALUES.items()
               if re.fullmatch(pattern, os.getenv(key, ''))},
        },
    }
    try:
        collect(announce=False, public=report)
    except EvidenceError as error:
        report['stage'] = str(error)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        report['stage'] = 'link-evidence-collection-failed'
    dump(path, report)
    print(f"Link evidence: {report['status']} ({report['evidenceScope']})")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public-report', type=Path)
    args = parser.parse_args()
    if args.public_report:
        collect_public(args.public_report)
    else:
        collect()
