#!/bin/sh
set -eu
export PATH="/home/myslef/.blood/bin:/home/myslef/.local/bin:$PATH"
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"

blood check
blood lint
blood test --release
blood build psycursis.main --opt 3 -o /tmp/psycursis-release
/tmp/psycursis-release --version

for doc in README.md AGENTS.md docs/ARCHITECTURE.md docs/MCP_TOOLS.md docs/BENCHMARKS.md; do
    test -s "$doc" || { echo "FAIL: missing or empty $doc" >&2; exit 1; }
done
echo "ok: G9 quality, lint, release tests, release binary, and docs verified"
