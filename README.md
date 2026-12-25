# Psycursis (Blood Edition v9.2.1)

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
  - Bearer-authenticated routes (`Authorization: Bearer <token>` header only — query-string `?token=` is rejected with `401`): `POST /mcp` (`Mcp-Session-Id`, `404` on forged/unknown session), `DELETE /mcp`, `GET /`, `GET /metrics`, `GET /watch` (**Swarmsight** dual-polarity 2035 UI with `Aperture × Finish × Polarity`, `0` unsafe DOM sinks, `0` CDNs), `GET /events` (`?format=ag-ui`), `GET /events/recent`, `POST /ag-ui`, `GET /stream`, `GET /stream/<cursor_id>` (`?after=<seq>` pushed `Page.startScreencast` JPEGs + `X-Frame`), `GET /stream/<cursor_id>/mjpeg`, `GET/POST /control/*` (incl. `POST /control/view`, profile-enforced `403` for disabled tools), and optional static decks at `/decks/*` (`--serve-decks`).
  - Refuses non-loopback binds without `--auth-token` unless explicitly overridden, and exits `2` on unknown CLI flags.

## Swarmsight (`/watch`) & Layered Optical Overlay

- **Dual-polarity theme:** Daylight (`#ECEFF3`, `#0D1520`, `#1B5CFF`, `#D97706`) and Obsidian Night (`#0B1018`, `#E8EEF7`, `#2E74FF`, `#F59E0B`), with automatic host-surface luminance adaptation (`>= 0.52` daylight ink vs. `< 0.52` obsidian optical glass), Gordon `K(x)` coalescing Focus Lens, velocity-gated Beltrami curl, Kerr laminar Yield-Field deflection, and invariant crimson/emerald **Pawl Catch** / **Ratchet 12** accents.
- **Independent controls (zero hidden features):** **Aperture** (`0 Quiet` · `1 Working` · `2 Forecast` · `3 Full`), **Finish** (`Line` · `Glass` · `Optic`), and **Polarity** (`Day` · `Night` · `Auto`).
- **Three live views:** `Viewport` (uniform `640×360` contain projection with per-cursor RGB PNG markers and Shift+click **Yield Field**), `2D Map` (data-driven proportional sector map), and `3D Strata` (`PAGE`, `PAGE TOOLS`, `STREAM`, `PAWL CATCH` isometric stack with `Pause motion` / `Reset view` and `prefers-reduced-motion`).
- **Live operational wiring:** **Direct** command bar (`cursor_id` + `intent`, honest `"ok":false` status tone), `POST /control/view` (`ViewLayerConfig` sync), coupled cursor probe, `#pr-cell` / `#stat-pr` coherence PR collapse alert, `EXACT`/`MODEL`/`OPEN` evidence tier pills, `Cursors` table, `Page Tools` table (`tool_name` invocation), `Clearance` strip (`PURE`, `PAGE`, `NET`), `Stream` (`AG-UI 1.0`) polling `/events/recent`, pushed `?after=<seq>` / `X-Frame` screencast frames, and automatic `"No live picture"` tab-loss clearing & recovery.
- **Verified release suite:** **126/126** release tests, `0` `blood lint` warnings/errors, live Chromium 159 E2E (`G7`), `0` forbidden UI labels (`swarmsight_forbidden_ui_labels = 0`), and **Hallmark v2.0.0** polished `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`, `--font-outlier`, `:root` `--dark-*` aliases, dark AA `--psy-cobalt-fill: #1d4ed8` + `#7aa2ff` ink, dynamic viewport scaling via `X-Psycursis-Viewport`, `unchanged=204`, `createImageBitmap`, single loop, `<img id="frame">` intact; the 5 Python-only `/watch` DOM IDs `orb-canvas`, `panel-*`, `psy-boot-data` are intentionally omitted on Blood) plus **byte-identical** parity across all **7** deck/JS files with `Psycursis` (`0px` overflow across `375–1920px`, 32 inline SVGs replacing emoji tofu, accessible `Playbook` emerald fill).
- **Ratchet & tamper guard (`pawl-blood`):** Configured via [`pawl.toml`](./pawl.toml), [`PAWL_DEBT.md`](./PAWL_DEBT.md), and `sh scripts/gates/g10_pawl_blood.sh` targeting [`Zero-State-LLC/pawl-blood`](https://github.com/Zero-State-LLC/pawl-blood) (`v0.4.0`, requires LLVM 18 `llc-18`/`clang-18` to compile its native binary). `.github/workflows/ci.yml` triggers on `pull_request` `[opened, synchronize, reopened, labeled, unlabeled]` so `pawl-approved` label events emit fresh guard checks.

## Companion Python/Rust Repo

`Psycursis-blood` (`v9.2.1`) achieves full bidirectional **v9.2.1** parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) ([PR #42](https://github.com/Zero-State-LLC/Psycursis/pull/42), [PR #47](https://github.com/Zero-State-LLC/Psycursis/pull/47), [PR #48](https://github.com/Zero-State-LLC/Psycursis/pull/48) & [PR #1](https://github.com/Zero-State-LLC/Psycursis-blood/pull/1), [PR #3](https://github.com/Zero-State-LLC/Psycursis-blood/pull/3), [PR #4](https://github.com/Zero-State-LLC/Psycursis-blood/pull/4)): identical **75 MCP tools**, Dual-Polarity Hallmark-polished Swarmsight `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`), byte-identical showcase decks (`7/7` assets), Kerr/Beltrami/Gordon `K(x)` + Tier 1+2 coherence/conformal math, PR #41 closed-tab fail-fast, pushed `Page.startScreencast` (`?after=` / `X-Frame`), pure `caps: []` `desktop_sort` / `desktop_windows` planning, and `WindowsDesktopUiaAdapter` (`pkg/psy_backends/windows_desktop_uia.blood`: 6 modes, PowerShell escaping, safety guards, live `std.sys.Process` PowerShell dispatch on Windows, honest `background_unavailable` on non-Windows hosts).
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
pkg/psy_types/      caps: []  Pure models, errors, tuning presets, version (9.2.1)
pkg/psy_vision/     caps: []  Pure PNG codec, BFS diff, SSIM+dHash, SAD, optical flow, 64c Boids + Kerr/Beltrami/ReachabilityCone, coherence/nematic/bootstrap/Nystrom, min-jerk, sweep-line, 5x7 annotator, RGBA compositor
pkg/psy_domain/     caps: []  Pure policy/SSRF/redaction, ActionChecks, AXTree, Kahn DAG, Wormhole, SmartAct, WebMCP, AG-UI 1.0, Pawl, Parcel/Sightlines, Conformal/Observability, desktop_ops (sort/lanes), JS compactor, /watch UI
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
| Binary size | **2.63 MiB** (`2.76 MB`) | Single native executable, 0 runtime deps |
| Peak RSS (`blood bench`) | **1.8–2.5 MiB** | All 6 vision/physics benches |
| 64-cursor Boids step | **3.34 µs** | vs 7.02 µs Rust `abi=800` |
| 32-step min-jerk kinematics | **0.109 µs** | Native direct call (no FFI/ctypes) |
| 320×180 SSIM + 64-bit dHash | **200.19 µs** | vs 196.55 µs Rust `abi=800` |
| Live Chromium 159 E2E (`G7`) | **3.4 s** | Build + launch + 13 CDP tool calls |

See [docs/BENCHMARKS.md](./docs/BENCHMARKS.md), [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md), and [docs/MCP_TOOLS.md](./docs/MCP_TOOLS.md).

## License

Apache License 2.0 — Copyright © 2026 Zero-State LLC. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
