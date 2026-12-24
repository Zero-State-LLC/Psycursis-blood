# Psycursis (Blood Edition v9.0.0)

Native **Blood** rewrite of [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) — **1–64 parallel AI cursors** (`AI-01`..`AI-64`) over a single **2.63 MiB (2.76 MB)** self-contained native binary with **zero external runtime dependencies**, compile-time capability isolation, typed effects, exact **75 MCP tool** parity (`core: 15`, `browser: 35`, `qa: 47`, `full: 75`), **14 live resources**, and **5 workflow prompts**.

Replaces the Python `3.10+` runtime and both Rust crates (`psycursis-core` + `psycursis-overlay`) from v8.6.0 with a single 9-member Blood workspace.

> **Security notice:** Blood's `std.crypto` is documented upstream as early pre-alpha and unaudited. Do not rely on `AuthProfileStore` encryption for high-value production secrets until audited cryptography is linked.

## Quickstart

Requires Blood `0.0.22+` and Clang `16+` (verified with LLVM/Clang `23.1.8` on Linux x86-64).

```bash
export PATH="$HOME/.blood/bin:$HOME/.local/bin:$PATH"

# Typecheck, test, lint, and build the optimized native binary
blood check
blood test --release
blood build psycursis.main --opt 3 -o ./psycursis

# Inspect version, self-test MCP, and check honest OS capabilities
./psycursis --version
./psycursis --doctor
./psycursis --backend mock --check-capabilities

# Print ready-to-paste configs for 9 agent clients
./psycursis --print-config claude
./psycursis --print-config codex --tool-profile browser
./psycursis --print-config hermes
./psycursis --print-config cursor

# Run native System-0 vision & physics benchmarks
./psycursis bench
blood bench pkg/psy_vision -k psy_
```

## Transports & CLI Daemon

- **Stdio MCP (default):** `./psycursis --backend auto --tool-profile full` (clean NDJSON JSON-RPC 2.0 on stdout; diagnostics strictly on stderr).
- **Streamable HTTP/SSE MCP:** `./psycursis --transport http --host 127.0.0.1 --port 8790 --auth-token <secret>`
  - Public liveness: `GET /health`
  - Bearer-authenticated routes (`Authorization: Bearer <token>` header only — query-string `?token=` is rejected with `401`): `POST /mcp` (`Mcp-Session-Id`, `404` on forged/unknown session), `DELETE /mcp`, `GET /`, `GET /metrics`, `GET /watch` (Hallmark v2.0.0 Wayfind UI, `sloplint`: `0 FAIL, 0 WARN`, 0 unsafe DOM sinks, 0 CDNs), `GET /events` (`?format=ag-ui`), `GET /events/recent`, `POST /ag-ui`, `GET /stream`, `GET /stream/<cursor_id>`, `GET /stream/<cursor_id>/mjpeg`, `GET/POST /control/*` (profile-enforced `403` for disabled tools), and optional static decks at `/decks/*` (`--serve-decks`).
  - Refuses non-loopback binds without `--auth-token` unless explicitly overridden, and exits `2` on unknown CLI flags.

## Wayfind `/watch` Mission Control

- **Daylight signage theme:** Hallmark v2.0.0 **Wayfind** (`platform` colourway, `app` scope) — cool grey paper, blue-black ink, cobalt live/primary control, amber departure-board numerals, and square `2px` ink borders.
- **Three live views:** `Viewport` (uniform `640×360` contain projection with per-cursor RGB PNG markers matching table swatches and Shift+click human safety bubble), `2D Map` (data-driven proportional sector map), and `3D Strata` (drag-to-orbit isometric stack with `Pause motion` / `Reset view` and `prefers-reduced-motion`).
- **Live operational wiring:** Smart-Act command bar (`cursor_id` + `intent`, honest `"ok":false` status tone), `Cursors` table, `WebMCP tools` table (`tool_name` invocation), and `AG-UI 1.0 stream` polling `/events/recent` with UTC `HH:MM:SS` times and `lastEventSeq` deduplication.

## Companion Python/Rust Repo

`Psycursis-blood` (`v9.0.0`) achieves security, zero-`innerHTML`, and Wayfind `/watch` UI parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) (`v8.6.0` + [PR #39](https://github.com/Zero-State-LLC/Psycursis/pull/39)).
- **Persistent CLI daemon:**
  ```bash
  ./psycursis do serve --backend mock --port 8790
  ./psycursis do status
  ./psycursis do snap
  ./psycursis do act "click Approve Release"
  ./psycursis do webmcp
  ./psycursis do stop
  ```

## Workspace Architecture

```text
pkg/psy_types/      caps: []  Pure models, errors, tuning presets, version (9.0.0)
pkg/psy_vision/     caps: []  Pure PNG codec, BFS diff, SSIM+dHash, SAD, optical flow, 64c Boids, min-jerk, sweep-line, 5x7 annotator, RGBA compositor
pkg/psy_domain/     caps: []  Pure policy/SSRF/redaction, ActionChecks, AXTree, Kahn DAG, Wormhole, SmartAct, WebMCP, AG-UI 1.0, Pawl, JS compactor, /watch UI
pkg/psy_storage/    caps: [.Fs, .Env, .Random, .Clock]  Atomic stores, redacted JSONL traces, encrypted auth profiles, Pawl watcher
pkg/psy_net/        caps: [.Net, .Clock, .Random, .Fs, .Env, .Process, .Scheduler]  HTTP/1.1, RFC 6455 WS, CDP MultiTabPool, Launcher, FleetMesh, JevClient
pkg/psy_backends/   caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Honest 4-tier Capabilities, Mock, MPX, MultiTouch, cua-driver, noca-lite
pkg/psy_coord/      caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Linear Coordinator wiring all 75 tools & 14 resources
pkg/psy_mcp/        caps: [.Net, .Fs, .Process, .Env, .Stdio, .Clock, .Random, .Scheduler]  Exact catalog, stdio, Streamable HTTP/SSE, 9 harness configs, --doctor
app/psycursis/      Entry binary: CLI flags, bench, overlay-probe, `do` daemon
```

## Measured Highlights (Linux x86-64, `-O3`)

| Metric | Blood v9.0.0 (`-O3`) | Notes |
|---|---:|---|
| Binary size | **2.63 MiB** (`2.76 MB`) | Single native executable, 0 runtime deps |
| Peak RSS (`blood bench`) | **1.8–2.5 MiB** | All 6 vision/physics benches |
| 64-cursor Boids step | **3.34 µs** | vs 7.02 µs Rust `abi=800` |
| 32-step min-jerk kinematics | **0.109 µs** | Native direct call (no FFI/ctypes) |
| 320×180 SSIM + 64-bit dHash | **200.19 µs** | vs 196.55 µs Rust `abi=800` |
| Live Chromium 159 E2E (`G7`) | **3.4 s** | Build + launch + 13 CDP tool calls |

See [docs/BENCHMARKS.md](./docs/BENCHMARKS.md), [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md), and [docs/MCP_TOOLS.md](./docs/MCP_TOOLS.md).

## License

Apache License 2.0 — Copyright © 2026 Zero-State LLC. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
