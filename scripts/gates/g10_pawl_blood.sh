#!/bin/sh
set -eu
export PATH="/home/myslef/.blood/bin:/home/myslef/.local/bin:$PATH"
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"

validate_pawl_toml() {
    python3 -c '
import tomllib
with open("pawl.toml", "rb") as f:
    cfg = tomllib.load(f)
assert isinstance(cfg.get("pawl"), dict), "missing [pawl] table"
metrics = cfg.get("metric")
assert isinstance(metrics, list) and len(metrics) > 0, "missing [[metric]] entries"
for m in metrics:
    name = m.get("name")
    assert m.get("direction") in ("up", "down"), "invalid direction for " + str(name)
    assert "command" in m and "extract" in m, "incomplete metric " + str(name)
print("ok: pawl.toml parsed via tomllib (" + str(len(metrics)) + " metrics)")
'
}

PAWL_BLOOD=""
if [ -n "${PAWL_BLOOD_BIN:-}" ] && [ -x "${PAWL_BLOOD_BIN}" ]; then
    PAWL_BLOOD="${PAWL_BLOOD_BIN}"
elif [ -x "/home/myslef/.gemini/antigravity/scratch/pawl-blood/build/pawl-blood" ]; then
    PAWL_BLOOD="/home/myslef/.gemini/antigravity/scratch/pawl-blood/build/pawl-blood"
elif command -v pawl-blood >/dev/null 2>&1; then
    PAWL_BLOOD="$(command -v pawl-blood)"
fi

if [ -z "$PAWL_BLOOD" ]; then
    echo "SKIP: pawl-blood executable not found (missing LLVM 18 toolchain: llc-18 / clang-18)." >&2
    echo "      Build with: BLOOD_ROOT=/tmp/pawl-blood-deps/blood /home/myslef/.gemini/antigravity/scratch/pawl-blood/scripts/build.sh" >&2
    validate_pawl_toml
    exit 0
fi

mkdir -p "$ROOT/.pawl"

set +e
"$PAWL_BLOOD" check --json > "$ROOT/.pawl/last-report.json"
check_rc=$?
set -e
if [ "$check_rc" -ne 0 ]; then
    echo "FAIL: pawl-blood check exited $check_rc (report: .pawl/last-report.json)" >&2
    cat "$ROOT/.pawl/last-report.json" >&2
    exit "$check_rc"
fi
echo "ok: pawl-blood check passed (report: .pawl/last-report.json)"

branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || printf 'DETACHED')"
if [ "$branch" = "main" ]; then
    echo "SKIP: pawl-blood guard skipped because HEAD is on main"
else
    base_ref="main"
    if ! git rev-parse --verify main >/dev/null 2>&1 && git rev-parse --verify origin/main >/dev/null 2>&1; then
        base_ref="origin/main"
    fi
    set +e
    guard_out="$("$PAWL_BLOOD" guard --base "$base_ref" --replay --json)"
    guard_rc=$?
    set -e
    printf '%s\n' "$guard_out" > "$ROOT/.pawl/last-guard.json"
    if [ "$guard_rc" -ne 0 ]; then
        echo "FAIL: pawl-blood guard exited $guard_rc (report: .pawl/last-guard.json)" >&2
        printf '%s\n' "$guard_out" >&2
        exit "$guard_rc"
    fi
    echo "ok: pawl-blood guard --base $base_ref --replay passed (report: .pawl/last-guard.json)"
fi
