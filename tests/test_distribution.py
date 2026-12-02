# SPDX-License-Identifier: Apache-2.0
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path('scripts').resolve()))
from binary import sha
from distribution import collect_toolchain_notices


class ToolchainNoticeTests(unittest.TestCase):
    def test_installed_notice_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            sysroot = workspace / 'rust'
            docs = sysroot / 'share/doc/rust'
            docs.mkdir(parents=True)
            (docs / 'COPYRIGHT-library.html').write_text('fixture copyright')
            (docs / 'LICENSE-MIT').write_text('fixture license')
            (docs / 'README.md').write_text('unrelated')
            output = workspace / 'output'

            entries = collect_toolchain_notices(sysroot, output)

            self.assertEqual(
                [entry['origin'] for entry in entries],
                ['share/doc/rust/COPYRIGHT-library.html', 'share/doc/rust/LICENSE-MIT'],
            )
            for entry in entries:
                source = sysroot / entry['origin']
                copy = output / entry['path']
                self.assertEqual(copy.read_bytes(), source.read_bytes())
                self.assertEqual(entry['sha256'], sha(source))
            (docs / 'LICENSE-MIT').unlink()
            self.assertEqual(len(collect_toolchain_notices(sysroot, output)), 1)
