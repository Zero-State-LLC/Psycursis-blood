#!/bin/sh
set -eu
export PATH="/home/myslef/.blood/bin:/home/myslef/.local/bin:$PATH"
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"

blood test pkg/psy_domain

# Ensure zero unsafe DOM sinks in assets/overlay/ and assets/decks/
for pat in '\.innerHTML' '\.outerHTML' 'insertAdjacentHTML' 'document\.write' '\beval\(' 'new Function'; do
    if grep -rnE "$pat" assets/overlay/ assets/decks/ 2>/dev/null; then
        echo "FAIL: unsafe DOM sink matching '$pat' in assets/overlay/ or assets/decks/" >&2
        exit 1
    fi
done
echo "ok: zero unsafe DOM sinks in assets/overlay/ and assets/decks/"
