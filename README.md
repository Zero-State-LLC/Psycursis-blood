# Psycursis (Blood Edition v9.2.3)

Native **Blood** rewrite of [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) — **1–64 parallel AI cursors** (`AI-01`..`AI-64`) over a single **3.31 MB** self-contained native binary with **zero external runtime dependencies**, compile-time capability isolation, typed effects, exact **75 MCP tool** parity (`core: 15`, `browser: 35`, `qa: 47`, `full: 75`), **14 live resources**, and **5 workflow prompts**.

Replaces the Python `3.10+` runtime and both Rust crates (`psycursis-core` + `psycursis-overlay`) from v8.6.0 with a single 9-member Blood workspace.

> **Security notice:** Blood's `std.crypto` is documented upstream as early pre-alpha and unaudited. Do not rely on `AuthProfileStore` encryption for high-value production secrets until audited cryptography is linked.

## Quickstart

Requires Blood `0.0.23+` and Clang `16+` (verified with LLVM/Clang `23.1.8` on Linux x86-64).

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
  - Bearer-authenticated routes (`Authorization: Bearer <token>` header only — query-string `?token=` is rejected with `401`): `POST /mcp` (`Mcp-Session-Id`, `404` on forged/unknown session), `DELETE /mcp`, `GET /`, `GET /metrics`, `GET /watch` (**Swarmsight** dual-polarity 2035 UI with `Aperture × Finish × Polarity`, `0` unsafe DOM sinks, `0` CDNs), `GET /events` (`?format=ag-ui`), `GET /events/recent`, `POST /ag-ui`, `GET /stream`, `GET /stream/<cursor_id>` (`?after=<seq>` pushed `Page.startScreencast` JPEGs + `X-Frame`), `GET /stream/<cursor_id>/mjpeg`, `GET/POST /control/*` (incl. `POST /control/view`, profile-enforced `403` for disabled tools), and optional static decks at `/decks/*` (`--serve-decks`).
  - Refuses non-loopback binds without `--auth-token` unless explicitly overridden, and exits `2` on unknown CLI flags.

## Swarmsight (`/watch`) & Layered Optical Overlay

- **Dual-polarity theme:** Daylight (`#ECEFF3`, `#0D1520`, `#1B5CFF`, `#D97706`) and Obsidian Night (`#0B1018`, `#E8EEF7`, `#2E74FF`, `#F59E0B`), with automatic host-surface luminance adaptation (`>= 0.52` daylight ink vs. `< 0.52` obsidian optical glass), Gordon `K(x)` coalescing Focus Lens, velocity-gated Beltrami curl, Kerr laminar Yield-Field deflection, and invariant crimson/emerald **Pawl Catch** / **Ratchet 12** accents.
- **Independent controls (zero hidden features):** **Aperture** (`0 Quiet` · `1 Working` · `2 Forecast` · `3 Full`), **Finish** (`Line` · `Glass` · `Optic`), and **Polarity** (`Day` · `Night` · `Auto`).
- **Three live views:** `Viewport` (uniform `640×360` contain projection with per-cursor RGB PNG markers and Shift+click **Yield Field**), `2D Map` (data-driven proportional sector map), and `3D Strata` (`PAGE`, `PAGE TOOLS`, `STREAM`, `PAWL CATCH` isometric stack with `Pause motion` / `Reset view` and `prefers-reduced-motion`).
- **Live operational wiring:** **Direct** command bar (`cursor_id` + `intent`, honest `"ok":false` status tone), `POST /control/view` (`ViewLayerConfig` sync), coupled cursor probe, `#pr-cell` / `#stat-pr` coherence PR collapse alert, `EXACT`/`MODEL`/`OPEN` evidence tier pills, `Cursors` table, `Page Tools` table (`tool_name` invocation), `Clearance` strip (`PURE`, `PAGE`, `NET`), `Stream` (`AG-UI 1.0`) polling `/events/recent`, pushed `?after=<seq>` / `X-Frame` screencast frames, and automatic `"No live picture"` tab-loss clearing & recovery.
- **Verified release suite:** **157/157** release tests, `0` `blood lint` warnings/errors, live Chromium 159 E2E (`G7`), blocking `windows-gates` CI, 4-OS SHA256-pinned prebuilt binaries (`linux-x86_64`, `linux-arm64`, `macos-arm64`, `windows-x86_64.exe`, `SHA256SUMS.txt`), `0` forbidden UI labels (`swarmsight_forbidden_ui_labels = 0`), **`std.sys.Poll`-backed HTTP/1.1 keep-alive** (`MAX_KEEPALIVE_REQS = 128`, 25 ms idle timeout, zero sleep) with pre-encoded `/watch` HTML bytes, and **Hallmark v2.0.0** polished `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`, `--font-outlier`, `:root` `--dark-*` aliases, dark AA `--psy-cobalt-fill: #1d4ed8` + `#7aa2ff` ink, dynamic viewport scaling via `X-Psycursis-Viewport`, `unchanged=204`, `createImageBitmap`, single loop, `<img id="frame">` intact; the 5 Python-only `/watch` DOM IDs `orb-canvas`, `panel-*`, `psy-boot-data` are intentionally omitted on Blood) plus **byte-identical** parity across all **7** deck/JS files with `Psycursis` (`0px` overflow across `375–1920px`, 32 inline SVGs replacing emoji tofu, accessible `Playbook` emerald fill).
- **2027 CUA Platform & `--guest-agent` (`#15`, `#16`):** Added 5 pure `caps: []` domain modules (`spatial_graph.blood`, `seat_fabric.blood`, `taint_firewall.blood`, `shadow_cascade.blood`, `rooms_colleagues.blood`), `pkg/psy_coord/coord_platform.blood` (60s sliding rate/fanout tracking, `shadow_recording` gate defaulting to `0.985` SSIM, `dagger_record`, atomic `export_proof`, `swarm_fork(fork_seats=true, seat_id=...)`), Bearer-only HTTP routes (`/rooms/*`, `/control/{receipts,colleagues,seats}`, `/guest/{delta,act}` with `404` on unknown rooms and registered-role RBAC), `--guest-agent` CLI flag, and Swarmsight `#rooms-bar` / `#receipt-badge` / spatial thread / 5s takeover controls (`0` unsafe DOM sinks, `0` forbidden labels). Also added [`GLOSSARY.md`](./GLOSSARY.md), [`CODING_STANDARDS.md`](./CODING_STANDARDS.md), [`docs/adr/0001..0004`](./docs/adr/), [`docs/specs/01..06`](./docs/specs/), `.claude/hooks/block-dangerous-git.sh`, and `.githooks/pre-commit`.
- **Built-in CDP overlay vs. WebGL2 showcase decks:** Blood injects a lightweight zero-unsafe-sink DOM cursor overlay (`#__psycursis_overlay`) directly into live CDP tabs for minimal overhead; the full WebGL2 optical effects (`Focus Lens`, `Swarm Light`, `Living Ink`, `Mitosis`, `Visible Futures`, `Pawl Catch`) ship across the 7 showcase deck assets served via `--serve-decks` (`/decks/*`).
- **`v9.2.3` toolchain upgrade:** Upgraded to Anomaly Blood `0.0.23` across local dev, CI, and 4-OS releases (picks up the `#4872` triangular pair loop miscompile fix affecting pairwise vision/physics kernels, plus ARM64 SIMD and nested callback fixes).
- **`v9.2.2` CDP fixes:** Pipelined single-roundtrip `cursor_batch` fast path for move-only batches (`move_batch_xy`), real `cdp_windows(action="spawn")` with isolated `Target.createBrowserContext` and cursor binding, `vision_predict_intercept` nested `roi: {x, y, w, h}` + bounds clamping + `intercept` object, and `cdp_locate_healed` live DOM refresh with `selector`/`text` anchor aliases.
- **Ratchet & tamper guard (`pawl-blood`):** Configured via [`pawl.toml`](./pawl.toml), [`PAWL_DEBT.md`](./PAWL_DEBT.md), and `sh scripts/gates/g10_pawl_blood.sh` targeting [`Zero-State-LLC/pawl-blood`](https://github.com/Zero-State-LLC/pawl-blood) (`v0.4.0`, requires LLVM 18 `llc-18`/`clang-18` to compile its native binary). `.github/workflows/ci.yml` triggers on `pull_request` `[opened, synchronize, reopened, labeled, unlabeled]` so `pawl-approved` label events emit fresh guard checks.

## Companion Python/Rust Repo

`Psycursis-blood` (`v9.2.3`) maintains full bidirectional parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) (including the 2027 CUA Platform: [Psycursis #57](https://github.com/Zero-State-LLC/Psycursis/pull/57) & [Psycursis-blood #15](https://github.com/Zero-State-LLC/Psycursis-blood/pull/15) / [#16](https://github.com/Zero-State-LLC/Psycursis-blood/pull/16), plus v9.0–v9.2.2 parity PRs): identical **75 MCP tools**, Dual-Polarity Hallmark-polished Swarmsight `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`), byte-identical showcase decks (`7/7` assets), Kerr/Beltrami/Gordon `K(x)` + Tier 1+2 coherence/conformal math (all 4 opt-in runtime kernels wired), PR #41 closed-tab fail-fast, pushed `Page.startScreencast` (`?after=` / `X-Frame` / `unchanged=204`), `X-Psycursis-Viewport` dynamic scaling, pure `caps: []` `desktop_sort` / `desktop_windows` planning, `WindowsDesktopUiaAdapter` (`pkg/psy_backends/windows_desktop_uia.blood`), 4-OS prebuilt releases, blocking `windows-gates` CI, and `tls_crypto_readiness` in `--doctor`.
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
pkg/psy_types/      caps: []  Pure models, errors, tuning presets, version (9.2.3)
pkg/psy_vision/     caps: []  Pure PNG codec, BFS diff, SSIM+dHash, SAD, optical flow, 64c Boids + Kerr/Beltrami/ReachabilityCone, coherence/nematic/bootstrap/Nystrom, min-jerk, sweep-line, 5x7 annotator, RGBA compositor
pkg/psy_domain/     caps: []  Pure policy/SSRF/redaction, ActionChecks, AXTree, Kahn DAG, Wormhole, SmartAct, WebMCP, AG-UI 1.0, Pawl, Parcel/Sightlines, Conformal/Observability, desktop_ops (sort/lanes), 2027 platform (spatial_graph, seat_fabric, taint_firewall, shadow_cascade, rooms_colleagues), JS compactor, /watch UI
pkg/psy_storage/    caps: [.Fs, .Env, .Random, .Clock]  Atomic stores (incl. RAMP ActionCache.get_qualified), redacted JSONL traces, encrypted auth profiles, Pawl watcher
pkg/psy_net/        caps: [.Net, .Clock, .Random, .Fs, .Env, .Process, .Scheduler]  HTTP/1.1, RFC 6455 WS (recv_text_timeout), CDP MultiTabPool (closed-tab fail-fast + startScreencast), Launcher, FleetMesh, JevClient
pkg/psy_backends/   caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Honest 4-tier Capabilities, Mock, MPX, MultiTouch, cua-driver, noca-lite, WindowsDesktopUiaAdapter
pkg/psy_coord/      caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Linear Coordinator wiring all 75 tools & 14 resources
pkg/psy_mcp/        caps: [.Net, .Fs, .Process, .Env, .Stdio, .Clock, .Random, .Scheduler]  Exact catalog, stdio, Streamable HTTP/SSE, 9 harness configs, --doctor
app/psycursis/      Entry binary: CLI flags, bench, overlay-probe, `do` daemon
```

## Measured Highlights (Linux x86-64, `-O3`)

| Metric | Blood v9.2.1 (`-O3`) | Notes |
|---|---:|---|
| Release binary (`linux-x86_64`) | **3.31 MB** (`3,306,168 B`) | Single native executable, 0 runtime deps |
| Cold `--version` / RSS | **2.2 ms** (`2.8 MB`) | vs `119.3 ms` (`24.1 MB`) Python+Rust |
| Peak RSS (`blood bench`) | **1.8–2.5 MiB** | All 6 vision/physics benches |
| 64-cursor Boids step | **3.88 µs** | Native direct call (`44.9 µs` Python ctypes FFI) |
| 32-step min-jerk kinematics | **0.277 µs** | Native direct call (`20.7 µs` Python ctypes FFI) |
| `sweep_line_500` (flat `SweepRect`) | **50.43 µs** | Down from `83.74 µs` in `v9.2.0` (**1.66× faster**) |
| 320×180 SSIM + 64-bit dHash | **198.0 µs** | Down from `224.0 µs` in `v9.2.0` (`-11.6%`) |
| `mission_control_status` (MCP) | **0.085 ms** | Down from `0.240 ms` in `v9.2.0` (**2.82× faster**) |
| MCP stdio throughput (500 calls) | **9,986 ops/s** | Up from `7,653 ops/s` (`+30.5%`, `0` errors) |
| `GET /watch` (121.8 KB, cached) | **4,941 req/s** (`0.149 ms`) | Up from `4,128 req/s` (`0.224 ms`) |
| `POST /mcp` (per-req / keep-alive) | **3,529 req/s** / **3,813 req/s** | Up from `2,901 req/s` (`std.sys.Poll` keep-alive) |
| Live Chromium 159 E2E (`G7`) | **3.4 s** | Build + launch + 13 CDP tool calls |

See [docs/BENCHMARKS.md](./docs/BENCHMARKS.md), [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md), [docs/MCP_TOOLS.md](./docs/MCP_TOOLS.md), [GLOSSARY.md](./GLOSSARY.md), [CODING_STANDARDS.md](./CODING_STANDARDS.md), [docs/adr/](./docs/adr/), and [docs/specs/](./docs/specs/).

## License

Apache License 2.0 — Copyright © 2026 Zero-State LLC. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
