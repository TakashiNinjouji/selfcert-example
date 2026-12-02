# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from link_evidence import TARGET, collect_public, compare, evidence_scope, observe_link, public_elf


class LinkEvidenceTest(unittest.TestCase):
    def test_report_separates_cargo_sysroot_and_startup_observations(self):
        trace = (
            'LC_ALL="C" PATH="/private/env-token" "cc" '
            '"/private/target/libmemchr-a1.rlib" "/private/sysroot/libmemchr-b2.rlib" '
            '"/private/target/libserde_core-c3.rlib"\n'
            'warning: linker stdout: /private/native/Scrt1.o\n'
            '     /private/native/crtendS.o\n'
        )
        link_map = (
            'VMA LMA Size Align Out In Symbol\n'
            '1 1 4 1 libmemchr-b2.rlib(member.o):(.text.private-symbol)\n'
            '1 1 4 1 /private/native/Scrt1.o:(.text)\n'
            '1 1 4 1 libunobserved-a1.rlib(member.o):(.text)\n'
            '5 5 0 1 /private/native/crtendS.o:(.tm_clone_table)\n'
        )
        result = observe_link(trace, link_map, Path('/private/target'), Path('/private/sysroot'))
        self.assertEqual(result['rustArchiveInputs'], 3)
        self.assertEqual(result['rustArchivesWithPositiveMemberRows'], 1)
        self.assertEqual(result['unattributedPositiveArchiveRows'], 1)
        self.assertEqual(result['focusedRustArchives'][1]['sectionFamilies'], ['.text'])
        self.assertEqual(
            [(row['linkerInputs'], row['positiveMemberRows']) for row in result['focusedRustArchives']],
            [(1, 0), (1, 1), (1, 0)],
        )
        native = {row['name']: row for row in result['startupObjects']}
        self.assertTrue(native['Scrt1.o']['observedInput'])
        self.assertEqual(native['Scrt1.o']['positiveRows'], 1)
        self.assertTrue(native['crtendS.o']['observedInput'])
        self.assertEqual(native['crtendS.o']['positiveRows'], 0)
        for private in ('/private/', 'env-token', 'private-symbol', 'member.o'):
            self.assertNotIn(private, json.dumps(result))

    def test_only_matched_bytes_and_both_hashes_bind_the_normal_build(self):
        matched = compare(b'ABC', b'ABC')
        self.assertIsNone(matched['firstDifferentByte'])
        self.assertEqual(evidence_scope(matched, True), 'normal-and-diagnostic')
        self.assertEqual(evidence_scope(matched, False), 'none')
        changed = compare(b'ABC', b'ADC')
        self.assertEqual(changed['firstDifferentByte'], 1)
        self.assertEqual(evidence_scope(changed, True), 'diagnostic-only')
        changed['byteIdentical'] = True
        changed['diagnosticExecutable']['sha256'] = changed['referenceExecutable']['sha256']
        self.assertEqual(evidence_scope(changed, True), 'diagnostic-only')

    def test_missing_map_keeps_digests_without_binding_normal_build(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            run = root / '.cache/diagnostic'
            binary_path = Path(TARGET) / 'release/selfcert-example'
            for target in (root / 'target', run / 'target'):
                executable = target / binary_path
                executable.parent.mkdir(parents=True)
                executable.write_bytes(b'equal binaries')
            output = root / 'output'
            output.mkdir()
            lock = b'version = 4\n'
            (root / 'Cargo.lock').write_bytes(lock)
            commit = 'a' * 40
            rustc = 'rustc 1.100.1\nrelease: 1.100.1\nhost: x86_64-unknown-linux-gnu\n'
            (output / 'binary-info.json').write_text(json.dumps({
                'commit': commit, 'target': TARGET, 'lockSha256': hashlib.sha256(lock).hexdigest(),
                'rustc': rustc, **compare(b'equal binaries', b'equal binaries')['referenceExecutable'],
            }))
            path = output / 'link-evidence.json'
            with (
                patch('builtins.print') as log_public,
                patch('link_evidence.Path.cwd', return_value=root),
                patch('link_evidence.call', side_effect=[commit + '\n', '', rustc]),
                patch('link_evidence.subprocess.check_output', return_value=lock),
                patch('link_evidence.tempfile.mkdtemp', return_value=str(run)),
                patch('link_evidence.subprocess.run', return_value=subprocess.CompletedProcess([], 0)),
                patch.dict(os.environ, {'GITHUB_SHA': commit, 'CARGO_TARGET_DIR': str(root / 'target'),
                                        'RUNNER_NAME': '/private/runner', 'ImageVersion': '/private/version'}),
            ):
                collect_public(path)
            log_public.assert_called_once_with('Link evidence: ERROR (none)')
            report = json.loads(path.read_text())
            self.assertEqual(report['status'], 'ERROR')
            self.assertEqual(report['stage'], 'link-map-missing')
            self.assertEqual(report['evidenceScope'], 'none')
            self.assertTrue(report['byteIdentical'])
            self.assertNotIn('observations', report)
            self.assertNotIn('/private/', path.read_text())

    def test_public_elf_preserves_known_metadata_and_omits_paths(self):
        result = public_elf({
            'needed': ['libc.so.6', '/private/library.so.1'],
            'interpreter': ['/lib64/ld-linux-x86-64.so.2', '/private/loader'],
            'glibcSymbolVersions': ['GLIBC_2.34', '/private/label'],
        })
        self.assertEqual(result, {
            'needed': ['libc.so.6'],
            'interpreter': ['ld-linux-x86-64.so.2'],
            'glibcSymbolVersions': ['GLIBC_2.34'],
        })
