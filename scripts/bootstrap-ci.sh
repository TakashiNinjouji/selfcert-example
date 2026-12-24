#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

rustup toolchain install --no-self-update
rustc -Vv
python --version
go version
python -m pip install -r requirements-dev.txt
python -m pip check

cargo install cargo-deny --version 0.22.2 --locked
cargo install cargo-audit --version 0.23.0 --locked
cargo install cargo-auditable --version 0.7.7 --locked
cargo install rust-audit-info --version 0.5.4 --locked
# Record the tool binaries in use, whether built here or restored from a cache.
sha256sum "$(command -v cargo-deny)" "$(command -v cargo-audit)" \
    "$(command -v cargo-auditable)" "$(command -v rust-audit-info)"

mkdir -p .cache/bin
GOBIN="$PWD/.cache/bin" GOTOOLCHAIN=local go install cuelang.org/go/cmd/cue@v0.15.1
if [[ ! -e .cache/gemara ]]; then
    git clone --depth 1 --branch v1.6.0 https://github.com/gemaraproj/gemara .cache/gemara
fi
test "$(git -C .cache/gemara rev-parse HEAD)" = 14a8b1c02e1b7152781c0af7b6bcd07012f9763c

spdx_base=https://raw.githubusercontent.com/spdx/spdx-spec/414545c631addfe29be98ef1ae1904f43a7290f2/v3.0.1/rdf
curl -fsSL --retry 5 --retry-all-errors --retry-delay 5 "$spdx_base/spdx-context.jsonld" -o .cache/context.jsonld.download
curl -fsSL --retry 5 --retry-all-errors --retry-delay 5 "$spdx_base/spdx-model.ttl" -o .cache/model.ttl.download
sha256sum --check <<'CHECKSUMS'
c72b0928f094c83e5c127784edb1ebca2af74a104fcacc007c332b23cbc788bd  .cache/context.jsonld.download
30ebb4af2d70a9809044ef46f44cc3dc5125226d70f818a50ed2e1d5f404c593  .cache/model.ttl.download
CHECKSUMS
mv .cache/context.jsonld.download .cache/context.jsonld
mv .cache/model.ttl.download .cache/model.ttl
