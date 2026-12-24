#!/bin/sh
set -eu
export PATH="/home/myslef/.blood/bin:/home/myslef/.local/bin:$PATH"
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"

# 1. Verify workspace typechecks cleanly
blood check

# 2. Verify pure packages declare caps: []
for pkg in psy_types psy_vision psy_domain; do
    grep -Eq 'caps:[[:space:]]*\[\]' "pkg/$pkg/package.blood" || {
        echo "FAIL: pkg/$pkg/package.blood must declare caps: []" >&2
        exit 1
    }
done

# 3. Verify VERSION matches all package.blood manifests and psy_types.VERSION
VER="$(tr -d '[:space:]' < VERSION)"
for mf in pkg/*/package.blood app/psycursis/package.blood; do
    grep -Fq "version: \"$VER\"" "$mf" || {
        echo "FAIL: $mf version out of sync with VERSION ($VER)" >&2
        exit 1
    }
done
grep -Fq "pub const VERSION: str = \"$VER\"" pkg/psy_types/version.blood || {
    echo "FAIL: pkg/psy_types/version.blood out of sync with VERSION ($VER)" >&2
    exit 1
}

# 4. Run psy_types unit & seeded tests
blood test pkg/psy_types
