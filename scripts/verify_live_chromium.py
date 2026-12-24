#!/usr/bin/env python3
"""Live headless Playwright Chromium E2E test driving the native Blood psycursis binary."""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

CHROME_PATH = "/home/myslef/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

WEBMCP_PAGE = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Psycursis Blood E2E</title></head>
<body>
  <h1>Psycursis Blood Live E2E</h1>
  <form id="f1" toolname="reserve_cluster" tooldescription="Reserve cluster nodes">
    <input id="name" name="name" placeholder="Name" aria-label="Name">
    <input id="email" name="email" placeholder="Email" aria-label="Email">
    <input id="role" name="role" placeholder="Role" aria-label="Role">
    <input id="team" name="team" placeholder="Team" aria-label="Team">
    <button id="submitBtn" type="button" onclick="document.getElementById('status').textContent='Saved ' + document.getElementById('name').value">Save</button>
    <button id="dangerBtn" type="button">Delete Everything</button>
  </form>
  <p id="status">Idle</p>
  <div id="puck1" style="width:40px;height:40px;background:#ec4899;position:absolute;left:20px;top:300px">1</div>
  <div id="puck2" style="width:40px;height:40px;background:#06b6d4;position:absolute;left:120px;top:300px">2</div>
  <button id="raceBtn" type="button" onclick="window.__clicks=(window.__clicks||0)+1">Race</button>
  <script>
    if (navigator.modelContext && typeof navigator.modelContext.registerTool === 'function') {
      navigator.modelContext.registerTool({
        name: 'compute_checksum',
        description: 'Compute simple checksum',
        inputSchema: { type: 'object', properties: { text: { type: 'string' } }, required: ['text'] },
        execute: async (args) => ({ ok: true, len: (args.text || '').length })
      });
    }
  </script>
</body>
</html>
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def rpc_call(proc: subprocess.Popen, req_id: int, method: str, params: dict | None = None) -> dict:
    msg = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        msg["params"] = params
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    assert line, f"EOF waiting for response to {method} (id={req_id})"
    return json.loads(line)


def call_tool(proc: subprocess.Popen, req_id: int, name: str, args: dict | None = None) -> dict:
    resp = rpc_call(proc, req_id, "tools/call", {"name": name, "arguments": args or {}})
    assert "result" in resp, f"tool {name} returned error: {resp}"
    res = resp["result"]
    text = res["content"][0]["text"]
    payload = json.loads(text) if text.strip().startswith("{") else {"raw": text}
    return {"isError": bool(res.get("isError")), "payload": payload, "raw": text}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True)
    args = ap.parse_args()

    assert os.path.exists(CHROME_PATH), f"Chromium not found at {CHROME_PATH}"
    tmp_dir = tempfile.mkdtemp(prefix="psy-blood-e2e-")
    web_dir = Path(tmp_dir) / "web"
    web_dir.mkdir()
    (web_dir / "webmcp.html").write_text(WEBMCP_PAGE)
    decks = Path(__file__).resolve().parents[2] / "assets" / "decks"
    if (decks / "obstacle_course.html").exists():
        shutil.copy(decks / "obstacle_course.html", web_dir / "obstacle_course.html")

    handler = functools.partial(QuietHandler, directory=str(web_dir))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    web_port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    cdp_port = 19225
    chrome = subprocess.Popen(
        [
            CHROME_PATH,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            f"--user-data-dir={tmp_dir}/chrome",
            f"--remote-debugging-port={cdp_port}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    proc = None
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(80):
            try:
                with opener.open(f"http://127.0.0.1:{cdp_port}/json/version", timeout=1) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.1)
        else:
            raise AssertionError("Chromium CDP endpoint did not come up")

        proc = subprocess.Popen(
            [args.bin, "--backend", "cdp", "--cdp-url", f"http://127.0.0.1:{cdp_port}"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        rid = 1
        init = rpc_call(proc, rid, "initialize", {"protocolVersion": "2025-11-25"})
        assert init["result"]["protocolVersion"] == "2025-11-25"
        rid += 1

        r = call_tool(proc, rid, "pool_init", {"count": 4, "cdp_url": f"http://127.0.0.1:{cdp_port}", "cdp_mode": "pointer"})
        assert not r["isError"], r
        rid += 1

        r = call_tool(proc, rid, "cdp_navigate", {"cursor_id": "c1", "url": f"http://127.0.0.1:{web_port}/webmcp.html"})
        assert not r["isError"], r
        rid += 1

        snap = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1"})
        assert not snap["isError"], snap
        rid += 1

        ax = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1", "format": "ax_compact", "interactive_only": True})
        assert not ax["isError"], ax
        assert "@e1" in ax["payload"].get("ax_text", ""), f"expected @e1 in ax_compact: {ax}"
        rid += 1

        wmcp = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1", "format": "webmcp"})
        assert not wmcp["isError"], wmcp
        assert len(wmcp["payload"].get("tools", [])) >= 1, f"expected >=1 WebMCP tool: {wmcp}"
        rid += 1

        fill = call_tool(proc, rid, "fill_form_parallel", {
            "fields": [
                {"selector": "#name", "value": "Ada"},
                {"selector": "#email", "value": "ada@example.com"},
                {"selector": "#role", "value": "Engineer"},
                {"selector": "#team", "value": "Swarm"},
            ],
            "observe": True,
        })
        assert not fill["isError"], fill
        assert all(x.get("mode") == "cdp_fill" for x in fill["payload"].get("results", [])), f"expected cdp_fill: {fill}"
        rid += 1

        click = call_tool(proc, rid, "cursor_click", {
            "cursor_id": "c1",
            "selector": "#submitBtn",
            "expect": {"text": "Saved Ada"},
        })
        assert not click["isError"], click
        assert click["payload"].get("check", {}).get("ok") is True, f"expect failed: {click}"
        rid += 1

        shot_path = f"{tmp_dir}/shot.png"
        shot = call_tool(proc, rid, "cdp_screenshot", {"cursor_id": "c1", "out_path": shot_path, "annotate": True})
        assert not shot["isError"], shot
        assert os.path.exists(shot_path) and os.path.getsize(shot_path) > 100
        rid += 1

        perf = call_tool(proc, rid, "cdp_perf_audit", {"cursor_id": "c1", "include_findings": True})
        assert not perf["isError"], perf
        assert perf["payload"].get("perf", {}).get("navigation", {}).get("dom_nodes", 0) > 0, perf
        rid += 1

        a11y = call_tool(proc, rid, "cdp_a11y_audit", {"cursor_id": "c1"})
        assert not a11y["isError"], a11y
        assert a11y["payload"].get("audit", {}).get("score", 0) > 0, a11y
        rid += 1

        layout = call_tool(proc, rid, "cdp_layout_audit", {"cursor_id": "c1"})
        assert not layout["isError"], layout
        assert layout["payload"].get("layout", {}).get("element_count", 0) >= 4, layout
        rid += 1

        race = call_tool(proc, rid, "qa_race_test", {"scenario": "simultaneous_click", "targets": [{"selector": "#raceBtn"}], "iterations": 2})
        assert not race["isError"], race
        rid += 1

        close = call_tool(proc, rid, "pool_close", {})
        assert not close["isError"], close

        print("ok: live Chromium 159 E2E passed (navigate, snapshot, ax_compact, webmcp, fill_form_parallel, click+expect, screenshot+annotate, perf/a11y/layout audits, race test, pool_close)")
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        chrome.terminate()
        try:
            chrome.wait(timeout=5)
        except subprocess.TimeoutExpired:
            chrome.kill()
        httpd.shutdown()
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
