# SPDX-License-Identifier: Apache-2.0
"""Record local diagnostic link evidence and its relation to the normal build."""

import os
from pathlib import Path
import subprocess
import tempfile

from binary import TARGET, call, dump, executable_hashes, inspect_elf, sha

PROGRAM = 'selfcert-example'


def collect():
    root = Path.cwd()
    cache = root / '.cache'
    cache.mkdir(exist_ok=True)
    normal_target = Path(os.environ.get('CARGO_TARGET_DIR', 'target'))
    binary_path = Path(TARGET) / 'release' / PROGRAM
    reference = (normal_target / binary_path).read_bytes()
    run = Path(tempfile.mkdtemp(prefix='link-evidence-', dir=cache))
    target = run / 'target'
    link_map = run / 'link.map'
    link_args = run / 'link-args.log'
    env = dict(os.environ, CARGO_TARGET_DIR=str(target))
    command = [
        'cargo', 'auditable', 'rustc', '--release', '--locked',
        '--target', TARGET, '--bin', PROGRAM, '--', '--print=link-args',
        '-Clink-arg=-Wl,--trace',
        f'-Clink-arg=-Wl,-Map={link_map}',
    ]
    print(f'Link evidence directory: {run.relative_to(root)}', flush=True)
    with link_args.open('w') as log:
        subprocess.run(command, check=True, env=env, stdout=log, stderr=subprocess.STDOUT)
    if link_map.stat().st_size == 0:
        raise ValueError('The diagnostic linker map is empty')
    observed, report = inspect_elf(target / binary_path)
    elf = run / 'elf.txt'
    elf.write_text(report)
    diagnostic = (target / binary_path).read_bytes()
    dump(run / 'evidence.json', {
        'commit': call('git', 'rev-parse', 'HEAD').strip(),
        'worktreeDirty': bool(call('git', 'status', '--porcelain')),
        'target': TARGET,
        'lockSha256': sha(root / 'Cargo.lock'),
        'rustc': call('rustc', '-Vv'),
        'command': command,
        'referenceExecutable': executable_hashes(reference),
        'diagnosticExecutable': executable_hashes(diagnostic),
        'byteIdentical': diagnostic == reference,
        'elf': observed,
        'reports': {file.name: sha(file) for file in (link_map, link_args, elf)},
    })


if __name__ == '__main__':
    collect()
