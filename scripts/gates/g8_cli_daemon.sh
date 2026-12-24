#!/bin/sh
set -eu
export PATH="/home/myslef/.blood/bin:/home/myslef/.local/bin:$PATH"
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"

BIN="/tmp/psycursis-blood-g8"
blood build psycursis.main -o "$BIN"
python3 scripts/verify_cli_daemon.py --bin "$BIN"
