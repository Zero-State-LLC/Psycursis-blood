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
  <form id="f1" toolname="reserve_cluster" tooldescription="Reserve cluster nodes" onsubmit="event.preventDefault();document.getElementById('status').textContent='DeclSubmitted '+(document.getElementById('name').value||'');">
    <input id="name" name="name" placeholder="Name" aria-label="Name">
    <input id="email" name="email" placeholder="Email" aria-label="Email">
    <input id="role" name="role" placeholder="Role" aria-label="Role">
    <input id="team" name="team" placeholder="Team" aria-label="Team">
    <button id="submitBtn" type="button" onclick="document.getElementById('status').textContent='Saved ' + document.getElementById('name').value">Save</button>
    <button id="dangerBtn" type="button">Delete Everything</button>
  </form>
  <p id="status">Idle</p>
  <p id="pdownLog">none</p>
  <div id="puck1" style="width:40px;height:40px;background:#ec4899;position:absolute;left:20px;top:300px">1</div>
  <div id="puck2" style="width:40px;height:40px;background:#06b6d4;position:absolute;left:120px;top:300px">2</div>
  <button id="raceBtn" type="button" onclick="window.__clicks=(window.__clicks||0)+1">Race</button>
  <div id="__psycursis_overlay" style="position:fixed;top:0;right:0;width:64px;height:64px;background:rgb(255,0,0);pointer-events:none;z-index:999999"></div>
  <script>
    window.__pdown = [];
    document.addEventListener('pointerdown', (e) => { window.__pdown.push(e.pointerId); document.getElementById('pdownLog').textContent = window.__pdown.join(','); });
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
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    cdp_port = 19225
    chrome = subprocess.Popen(
        [
            CHROME_PATH,
            "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
            f"--user-data-dir={tmp_dir}/chrome", f"--remote-debugging-port={cdp_port}", "about:blank",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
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
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        rid = 1
        init = rpc_call(proc, rid, "initialize", {"protocolVersion": "2025-11-25"})
        assert init["result"]["protocolVersion"] == "2025-11-25"; rid += 1

        r = call_tool(proc, rid, "pool_init", {"count": 4, "cdp_url": f"http://127.0.0.1:{cdp_port}", "cdp_mode": "pointer"})
        assert not r["isError"], r; rid += 1

        r = call_tool(proc, rid, "cdp_navigate", {"cursor_id": "c1", "url": f"http://127.0.0.1:{web_port}/webmcp.html"})
        assert not r["isError"], r; rid += 1

        # Snapshot default + ax_compact
        snap = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1"})
        assert not snap["isError"], snap; rid += 1
        ax = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1", "format": "ax_compact", "interactive_only": True})
        assert not ax["isError"] and "@e1" in ax["payload"].get("ax_text", ""), ax; rid += 1

        # WebMCP: BOTH declarative (reserve_cluster) AND imperative (compute_checksum)
        wmcp = call_tool(proc, rid, "cdp_snapshot", {"cursor_id": "c1", "format": "webmcp"})
        assert not wmcp["isError"], wmcp
        tool_names = {t.get("name") for t in wmcp["payload"].get("tools", [])}
        assert "reserve_cluster" in tool_names, f"missing declarative WebMCP tool: {wmcp}"
        assert "compute_checksum" in tool_names, f"missing imperative WebMCP tool: {wmcp}"
        rid += 1

        # Execute BOTH imperative (compute_checksum) AND declarative (reserve_cluster) WebMCP tools
        batch = call_tool(proc, rid, "cursor_batch", {
            "actions": [
                {"cursor_id": "c1", "action": "webmcp_call", "tool_name": "compute_checksum", "arguments": {"text": "hello"}},
                {"cursor_id": "c2", "action": "webmcp_call", "tool_name": "reserve_cluster", "arguments": {"name": "Ada"}},
            ]
        })
        assert not batch["isError"] and batch["payload"].get("ok") is True and batch["payload"].get("errors") == 0, batch
        assert batch["payload"]["results"][0].get("ok") is True, batch
        assert batch["payload"]["results"][1].get("ok") is True, batch
        rid += 1

        # Verify failing webmcp_call reports ok:false & errors:1
        batch_bad = call_tool(proc, rid, "cursor_batch", {
            "actions": [{"cursor_id": "c1", "action": "webmcp_call", "tool_name": "does_not_exist", "arguments": {}}]
        })
        assert batch_bad["payload"].get("ok") is False and batch_bad["payload"].get("errors", 0) >= 1, batch_bad
        rid += 1

        # Fill missing selector must report ok:false & errors:1
        fill_miss = call_tool(proc, rid, "fill_form_parallel", {
            "fields": [{"selector": "#definitely_missing", "value": "nope"}],
        })
        assert fill_miss["payload"].get("ok") is False and fill_miss["payload"].get("errors") == 1, fill_miss
        rid += 1

        # Fill form + click with expect
        fill = call_tool(proc, rid, "fill_form_parallel", {
            "fields": [
                {"selector": "#name", "value": "Ada"},
                {"selector": "#email", "value": "ada@example.com"},
                {"selector": "#role", "value": "Engineer"},
                {"selector": "#team", "value": "Swarm"},
            ],
            "observe": True,
        })
        assert not fill["isError"] and all(x.get("mode") == "cdp_fill" for x in fill["payload"].get("results", [])), fill
        rid += 1

        click = call_tool(proc, rid, "cursor_click", {
            "cursor_id": "c1", "selector": "#submitBtn", "expect": {"text": "Saved Ada"},
        })
        assert not click["isError"] and click["payload"].get("check", {}).get("ok") is True, click
        rid += 1

        # Intent + verify_visual smart_act click
        smart = call_tool(proc, rid, "cursor_click", {
            "cursor_id": "c1", "intent": "click Save", "verify_visual": True,
        })
        assert not smart["isError"], smart; rid += 1

        # True parallel multi-pointer drag with distinct pointerIds [101, 102]
        pdrag = call_tool(proc, rid, "cursor_parallel_drag", {
            "drags": [
                {"cursor_id": "c1", "from_x": 40, "from_y": 320, "to_x": 140, "to_y": 360, "steps": 4},
                {"cursor_id": "c2", "from_x": 140, "from_y": 320, "to_x": 240, "to_y": 360, "steps": 4},
            ]
        })
        assert not pdrag["isError"] and pdrag["payload"].get("execution_mode") == "cdp_pointer" and pdrag["payload"].get("warning") is None, pdrag
        rid += 1
        snap_ids = call_tool(proc, rid, "cdp_extract", {"cursor_id": "c1", "mode": "text"}); rid += 1
        assert not snap_ids["isError"]
        assert "101,102" in snap_ids["raw"], f"expected distinct pointerIds 101,102: {snap_ids}"

        # Screenshot hide_overlay=True (0 px leak) vs hide_overlay=False with REAL #__psycursis_overlay
        shown_path = f"{tmp_dir}/shown.png"
        hidden_path = f"{tmp_dir}/hidden.png"
        hidden2_path = f"{tmp_dir}/hidden2.png"
        shot_path = f"{tmp_dir}/shot.png"
        r_shown = call_tool(proc, rid, "cdp_screenshot", {"cursor_id": "c1", "out_path": shown_path, "hide_overlay": False}); rid += 1
        r_hidden = call_tool(proc, rid, "cdp_screenshot", {"cursor_id": "c1", "out_path": hidden_path, "hide_overlay": True}); rid += 1
        r_hidden2 = call_tool(proc, rid, "cdp_screenshot", {"cursor_id": "c1", "out_path": hidden2_path, "hide_overlay": True}); rid += 1
        assert not r_shown["isError"] and not r_hidden["isError"] and not r_hidden2["isError"]
        assert Path(shown_path).read_bytes() != Path(hidden_path).read_bytes(), "overlay was not hidden by hide_overlay=True!"
        assert Path(hidden_path).read_bytes() == Path(hidden2_path).read_bytes(), "hide_overlay=True screenshots differed!"
        shot = call_tool(proc, rid, "cdp_screenshot", {"cursor_id": "c1", "out_path": shot_path, "annotate": True})
        assert not shot["isError"] and os.path.exists(shot_path) and os.path.getsize(shot_path) > 100
        rid += 1

        # Audits + network fault + real CDP race test
        perf = call_tool(proc, rid, "cdp_perf_audit", {"cursor_id": "c1", "include_findings": True})
        assert not perf["isError"] and perf["payload"]["perf"]["navigation"]["dom_nodes"] > 0, perf; rid += 1

        a11y = call_tool(proc, rid, "cdp_a11y_audit", {"cursor_id": "c1"})
        assert not a11y["isError"] and a11y["payload"]["audit"]["score"] > 0, a11y; rid += 1

        layout = call_tool(proc, rid, "cdp_layout_audit", {"cursor_id": "c1"})
        assert not layout["isError"] and layout["payload"]["layout"]["element_count"] >= 4, layout; rid += 1

        fault = call_tool(proc, rid, "cdp_network_fault", {"action": "set", "rules": [{"url_pattern": "*missing*", "status": 503}]})
        assert not fault["isError"] and len(fault["payload"].get("applied", [])) == 1, fault; rid += 1
        fault_clr = call_tool(proc, rid, "cdp_network_fault", {"action": "clear"})
        assert not fault_clr["isError"], fault_clr; rid += 1

        race = call_tool(proc, rid, "qa_race_test", {"scenario": "simultaneous_click", "targets": [{"selector": "#raceBtn"}], "iterations": 3})
        assert not race["isError"] and race["payload"].get("mode") == "cdp", race
        assert race["payload"].get("errors", 0) == 0 and len(race["payload"].get("anomalies", [])) == 0, race
        rid += 1

        close = call_tool(proc, rid, "pool_close", {})
        assert not close["isError"], close

        print("ok: live Chromium 159 E2E passed (declarative+imperative WebMCP, batch err accounting, fill_form_parallel, click+expect, intent+verify_visual, parallel_drag cdp_pointer, 0-px clean screenshot+annotate, perf/a11y/layout audits, network fault, live CDP race test, 0 anomalies, pool_close)")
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
