#!/usr/bin/env python3
"""Verify native Blood psycursis CLI flags, configs, bench, overlay-probe, and `do` daemon."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import shutil

CLIENTS = ["hermes", "hermes-noca", "openclaw", "codex", "claude", "cursor", "antigravity", "windsurf", "http"]


def run(cmd: list[str], env: dict | None = None, timeout: int = 15) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    assert res.returncode == 0, f"cmd failed ({res.returncode}): {cmd}\nstdout={res.stdout}\nstderr={res.stderr}"
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True)
    args = ap.parse_args()
    b = args.bin

    ver = run([b, "--version"]).stdout.strip()
    assert "9.0.0" in ver, f"unexpected --version: {ver}"

    doc = run([b, "--doctor"]).stdout
    assert "9.0.0" in doc and "75" in doc, f"unexpected --doctor: {doc}"

    caps = json.loads(run([b, "--backend", "mock", "--check-capabilities"]).stdout)
    assert "parallel_drag_mode" in caps and "display_server" in caps

    for c in CLIENTS:
        cfg = run([b, "--print-config", c]).stdout
        assert len(cfg.strip()) > 10, f"empty config for {c}"

    bench = run([b, "bench"]).stdout
    assert "boids" in bench.lower() or "ssim" in bench.lower(), f"unexpected bench output: {bench}"

    probe = run([b, "overlay-probe"]).stdout
    assert "ok" in probe.lower() or "width" in probe.lower(), f"unexpected overlay-probe: {probe}"

    tmp = tempfile.mkdtemp(prefix="psy-blood-daemon-")
    env = {**os.environ, "PSYCURSIS_HOME": tmp, "PSYCURSIS_DAEMON_DIR": tmp}
    try:
        run([b, "do", "serve", "--backend", "mock", "--port", "18799"], env=env)
        st = run([b, "do", "status"], env=env).stdout
        assert "running" in st.lower() or "ok" in st.lower(), f"unexpected do status: {st}"
        run([b, "do", "stop"], env=env)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("ok: CLI (--version, --doctor, --check-capabilities, 9x --print-config, bench, overlay-probe, do serve/status/stop)")


if __name__ == "__main__":
    main()
