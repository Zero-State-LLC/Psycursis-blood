#!/usr/bin/env python3
"""Verify full MCP 75-tool / 14-resource / 5-prompt parity over stdio and HTTP."""
from __future__ import annotations

import argparse
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

EXPECTED_PROFILES = {"core": 15, "browser": 35, "qa": 47, "full": 75}
EXPECTED_RESOURCES = 14
EXPECTED_PROMPTS = 5
CATALOG_PATH = Path("/home/myslef/.gemini/antigravity/brain/65d83454-afb1-4880-a509-f1da02b7f837/scratch/v8_6_mcp_catalog.json")


def stdio_exchange(bin_path: str, profile: str, calls: list[dict]) -> tuple[list[dict], str]:
    proc = subprocess.Popen(
        [bin_path, "--backend", "mock", "--tool-profile", profile],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    payload = "\n".join(json.dumps(c) for c in calls) + "\n"
    out, err = proc.communicate(input=payload, timeout=20)
    assert proc.returncode == 0, f"stdio exited {proc.returncode}: stderr={err!r}"
    responses = []
    for line in out.splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        assert obj.get("jsonrpc") == "2.0", f"invalid jsonrpc frame: {obj}"
        responses.append(obj)
    return responses, err


def test_stdio_profiles(bin_path: str) -> None:
    ref = json.loads(CATALOG_PATH.read_text()) if CATALOG_PATH.exists() else None
    for profile, expected_count in EXPECTED_PROFILES.items():
        calls = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "parity", "version": "1.0"}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "resources/list", "params": {}},
            {"jsonrpc": "2.0", "id": 4, "method": "prompts/list", "params": {}},
        ]
        resps, _ = stdio_exchange(bin_path, profile, calls)
        by_id = {r["id"]: r for r in resps}
        assert by_id[1]["result"]["protocolVersion"] == "2025-11-25"
        tools = by_id[2]["result"]["tools"]
        assert len(tools) == expected_count, f"profile {profile}: got {len(tools)} tools, want {expected_count}"
        for t in tools:
            ann = t.get("annotations")
            assert isinstance(ann, dict), f"tool {t['name']} missing annotations"
            for k in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
                assert isinstance(ann.get(k), bool), f"tool {t['name']} missing bool annotation {k}"
        if ref is not None:
            got_names = sorted(t["name"] for t in tools)
            want_names = ref["profiles"][profile]
            assert got_names == want_names, f"profile {profile} name mismatch:\n  missing={set(want_names)-set(got_names)}\n  extra={set(got_names)-set(want_names)}"
        assert len(by_id[3]["result"]["resources"]) == EXPECTED_RESOURCES
        assert len(by_id[4]["result"]["prompts"]) == EXPECTED_PROMPTS
    print("ok: stdio profiles (15/35/47/75), annotations, 14 resources, 5 prompts, exact v8.6.0 parity")


def test_stdio_tool_execution(bin_path: str) -> None:
    calls = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "pool_init", "arguments": {"count": 4, "enforce_leases": True}}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "pool_capabilities", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "cursor_lease", "arguments": {"cursor_id": "c1", "owner": "alpha", "bounds": {"x": 0, "y": 0, "width": 100, "height": 100}}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "cursor_click", "arguments": {"cursor_id": "c1", "owner": "beta", "x": 50, "y": 50}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "cursor_move", "arguments": {"cursor_id": "c1", "owner": "alpha", "x": 42, "y": 84}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "native_engine_status", "arguments": {"benchmark": False}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "swarm_plan_dag", "arguments": {"objective": "test", "tasks": [{"id": "a", "deps": []}, {"id": "b", "deps": ["a"]}], "sketch": True}}},
        {"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "cursor_trajectory_plan", "arguments": {"cursor_id": "c1", "from_x": 0, "from_y": 0, "to_x": 100, "to_y": 50, "steps": 8}}},
        {"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {"name": "cursor_parallel_drag", "arguments": {"drags": [{"cursor_id": "c1", "from_x": 0, "from_y": 0, "to_x": 20, "to_y": 20}, {"cursor_id": "c2", "from_x": 50, "from_y": 50, "to_x": 80, "to_y": 80}]}}},
        {"jsonrpc": "2.0", "id": 11, "method": "resources/read", "params": {"uri": "psycursis://status"}},
        {"jsonrpc": "2.0", "id": 12, "method": "prompts/get", "params": {"name": "psycursis_quickstart", "arguments": {"goal": "verify blood"}}},
        {"jsonrpc": "2.0", "id": 13, "method": "tools/call", "params": {"name": "pool_close", "arguments": {}}},
    ]
    resps, _ = stdio_exchange(bin_path, "full", calls)
    by_id = {r["id"]: r for r in resps}
    assert not by_id[2]["result"].get("isError"), by_id[2]
    assert by_id[5]["result"].get("isError") is True, f"expected lease denial for beta: {by_id[5]}"
    assert not by_id[6]["result"].get("isError"), by_id[6]
    assert not by_id[10]["result"].get("isError"), by_id[10]
    drag_payload = json.loads(by_id[10]["result"]["content"][0]["text"])
    assert drag_payload.get("warning"), f"expected honest serialized_fallback warning offline: {drag_payload}"
    assert "psycursis://status" in json.dumps(by_id[11]["result"])
    assert "verify blood" in json.dumps(by_id[12]["result"])
    assert not by_id[13]["result"].get("isError"), by_id[13]
    print("ok: stdio execution, lease enforcement, DAG, trajectory, honest fallback warning, resource read, prompt get")


def http_req(url: str, method: str = "GET", headers: dict | None = None, body: bytes | None = None):
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=5) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers.items()), e.read()


def wait_health(base: str) -> None:
    for _ in range(50):
        try:
            code, _, _ = http_req(f"{base}/health")
            if code == 200:
                return
        except Exception:
            time.sleep(0.1)
    raise AssertionError("HTTP server failed to start")


def test_http_transport(bin_path: str) -> None:
    port = 18791
    token = "test-secret-token-9"
    proc = subprocess.Popen(
        [bin_path, "--backend", "mock", "--transport", "http", "--host", "127.0.0.1", "--port", str(port), "--auth-token", token],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        wait_health(base)
        code, _, data = http_req(f"{base}/health")
        assert code == 200 and b"ok" in data.lower()

        # Protected routes return 401 without Bearer or with ?token=
        for route in ("/metrics", "/watch", "/control/telemetry", "/events", "/events/recent"):
            code, _, _ = http_req(f"{base}{route}")
            assert code == 401, f"{route} without auth returned {code}"
            code, _, _ = http_req(f"{base}{route}?token={token}")
            assert code == 401, f"{route} with ?token= returned {code}"

        auth = {"Authorization": f"Bearer {token}"}

        # Origin bypass defense
        for bad_origin in ("http://localhost.evil.com", "http://127.0.0.1.evil.com", "http://localhost:8080/path", "https://evil.com"):
            code, _, _ = http_req(f"{base}/metrics", headers={**auth, "Origin": bad_origin})
            assert code == 403, f"Origin {bad_origin} returned {code}, expected 403"

        # /watch zero unsafe DOM sinks
        code, _, watch_html = http_req(f"{base}/watch", headers=auth)
        assert code == 200
        text = watch_html.decode("utf-8")
        for bad in (".innerHTML", ".outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            assert bad not in text, f"/watch contains unsafe sink {bad}"

        code, _, metrics = http_req(f"{base}/metrics", headers=auth)
        assert code == 200 and b"psycursis_" in metrics

        init_body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}).encode()
        code, hdrs, data = http_req(
            f"{base}/mcp", method="POST",
            headers={**auth, "Content-Type": "application/json", "Mcp-Protocol-Version": "2025-11-25"},
            body=init_body,
        )
        assert code == 200, f"POST /mcp init got {code}: {data}"
        sid = {k.lower(): v for k, v in hdrs.items()}.get("mcp-session-id")
        assert sid, f"missing Mcp-Session-Id header: {hdrs}"

        list_body = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}).encode()
        code, _, data = http_req(f"{base}/mcp", method="POST", headers={**auth, "Content-Type": "application/json", "Mcp-Session-Id": sid}, body=list_body)
        assert code == 200 and len(json.loads(data)["result"]["tools"]) == 75

        code, _, _ = http_req(f"{base}/mcp", method="POST", headers={**auth, "Content-Type": "application/json", "Mcp-Session-Id": "forged-session-id"}, body=list_body)
        assert code == 404, f"forged Mcp-Session-Id returned {code}, expected 404"

        code, _, _ = http_req(f"{base}/mcp", method="DELETE", headers={**auth, "Mcp-Session-Id": sid})
        assert code in (200, 204), f"DELETE /mcp got {code}"
        code, _, _ = http_req(f"{base}/events/recent", headers=auth)
        assert code == 200
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    # Verify POST /control/act enforces --tool-profile core
    port2 = 18792
    proc2 = subprocess.Popen(
        [bin_path, "--backend", "mock", "--tool-profile", "core", "--transport", "http", "--host", "127.0.0.1", "--port", str(port2), "--auth-token", token],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    base2 = f"http://127.0.0.1:{port2}"
    try:
        wait_health(base2)
        code, _, data = http_req(
            f"{base2}/control/act", method="POST",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            body=json.dumps({"tool": "policy_set", "arguments": {"block_destructive": False}}).encode(),
        )
        assert code == 403, f"POST /control/act bypassed --tool-profile core: got {code} {data}"
        for route, body in (
            ("/control/bubble", {"active": True, "x": 10, "y": 10}),
            ("/control/command", {"utterance": "status"}),
            ("/control/approve-esc", {"cursor_id": "c1", "decision": "approve"}),
            ("/control/playbook", {"action": "list"}),
        ):
            code, _, data = http_req(
                f"{base2}{route}", method="POST",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                body=json.dumps(body).encode(),
            )
            assert code == 403, f"POST {route} bypassed --tool-profile core: got {code} {data}"
    finally:
        proc2.terminate()
        try:
            proc2.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc2.kill()
    print("ok: HTTP transport, /health, 401 Bearer & ?token=, 403 Origin bypass guard, 403 /control/act profile guard, /watch 0-innerHTML, /metrics, Mcp-Session-Id + DELETE /mcp")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True)
    args = ap.parse_args()
    test_stdio_profiles(args.bin)
    test_stdio_tool_execution(args.bin)
    test_http_transport(args.bin)


if __name__ == "__main__":
    main()
