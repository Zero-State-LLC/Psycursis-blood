#!/usr/bin/env python3
"""Verify native Blood psycursis CLI flags, configs, bench, overlay-probe, and full `do` daemon."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile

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
    assert "9.2.0" in ver, f"unexpected --version: {ver}"

    doc = run([b, "--doctor"]).stdout
    assert "9.2.0" in doc and "75" in doc, f"unexpected --doctor: {doc}"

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
        snap = run([b, "do", "snap"], env=env).stdout
        assert "snapshot" in snap.lower() or "ok" in snap.lower() or "mode" in snap.lower(), f"unexpected do snap: {snap}"
        click = run([b, "do", "click", "@e1"], env=env).stdout
        assert "ok" in click.lower() or "cursor" in click.lower(), f"unexpected do click: {click}"
        act = run([b, "do", "act", "click Approve Release"], env=env).stdout
        assert "cursor" in act.lower() or "smart" in act.lower() or "ok" in act.lower(), f"unexpected do act: {act}"
        assert '"intent":"status"' not in act, f"do act routed to swarm_command instead of cursor_click: {act}"
        webmcp = run([b, "do", "webmcp"], env=env).stdout
        assert "webmcp" in webmcp.lower() or "tools" in webmcp.lower(), f"unexpected do webmcp: {webmcp}"
        run([b, "do", "stop"], env=env)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("ok: CLI (--version, --doctor, --check-capabilities, 9x --print-config, bench, overlay-probe, do serve/status/snap/click/act/webmcp/stop)")


if __name__ == "__main__":
    main()
