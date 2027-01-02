# Synorgy

**64 cursors. One safeword.**

Synorgy coordinates up to 64 independent AI cursors across browsers and desktop applications. Watch the swarm, intervene or pause work from the **Swarmsight** operator console. The native CLI provides 75 MCP tools across six profiles, 14 resources and five prompts.

Built with the pinned Blood toolchain. See [the ecosystem](ECOSYSTEM.md), [third-party notices](THIRD_PARTY_NOTICES.md) and the [Swarmsight design guide](docs/design/VISUAL_BIBLE.md).

> **Security notice:** Blood's `std.crypto` is documented upstream as early pre-alpha and unaudited. Do not rely on `AuthProfileStore` encryption for high-value production secrets until audited cryptography is linked.

## Upgrading from Blood-Orgy

The repository is now [Zero-State-LLC/Synorgy](https://github.com/Zero-State-LLC/Synorgy). Update existing clones with `git remote set-url origin https://github.com/Zero-State-LLC/Synorgy.git`. Use `synorgy` in new client configs. The existing `psycursis://` resources, server name, prompts, metrics and Swarmsight `/watch` page keep their wire identifiers. Historical release assets retain their original filenames. For an optional compatibility link on Unix, run `ln -s ./synorgy ./blood-orgy` where you built the new executable.

## Quickstart

Requires Blood `0.0.25+` and Clang `16+` (verified with LLVM/Clang `23.1.8` on Linux x86-64).

```bash
export PATH="$HOME/.blood/bin:$HOME/.local/bin:$PATH"

# Typecheck, test, lint, and build the optimized native binary (+ optional `borg` alias)
blood check
blood test --release
blood build synorgy.main --opt 3 -o ./synorgy
ln -sfn ./synorgy ./borg

# Inspect version, self-test MCP + ecosystem discovery, and check OS capabilities
./synorgy --version
./borg --version
./synorgy --doctor
./synorgy --backend mock --check-capabilities

# Print ready-to-paste configs for agent clients
./synorgy --print-config claude
./synorgy --print-config codex --tool-profile browser
./synorgy --print-config hermes
./synorgy --print-config cursor

# Run native System-0 vision, physics & ADR-0007 reflex benchmarks
./synorgy bench
./synorgy reflex-bench
./synorgy do conformance
blood bench pkg/psy_vision -k psy_
```

## Blood Community Ecosystem

[Component watch](docs/COMPONENTS.md) tracks upstream releases and revisions. [Daily checks](ECOSYSTEM.md#component-updates) propose tested package and BloodDB updates for review.

`Synorgy` composes **6 pinned `package.lock` dependencies**, **22 optional MIT / Apache-2.0 external adapters**, and **2 clean-room protocol-only boundaries** without bloating the `< 8 MiB` single-binary core (`4.57 MiB` measured). Full lockfile hashes and policy rules live in [`ECOSYSTEM.md`](./ECOSYSTEM.md) and [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).

### Pinned `package.lock` Dependencies (6 Verified)

| Package | Repository | License | `caps` | Role |
|---|---|---|---|---|
| `inet` | [`adonm/blood-inet`](https://github.com/adonm/blood-inet) | Apache-2.0 | `[]` | IPv4/IPv6 CIDR parsing, RFC 5952 canonicalization & SSRF guards |
| `bm25` | [`adonm/blood-bm25`](https://github.com/adonm/blood-bm25) | Apache-2.0 | `[]` | Pure BM25 lexical retrieval (`pkg/psy_domain/hybrid_retrieval.blood`) |
| `bitmap` | [`anomalyco/blood`](https://github.com/anomalyco/blood) (`pkg/bitmap`, transitive) | Apache-2.0 / MIT | `[]` | Transitive bitmap dependency via `bm25` (plus Blood `0.0.30` toolchain) |
| `hnsw` | [`adonm/blood-hnsw`](https://github.com/adonm/blood-hnsw) | Apache-2.0 | `[.Scheduler]` | SIMD cosine vector index fused via RRF (`pkg/psy_storage/hybrid_memory.blood`) |
| `raft` | [`AnonJon/blood-raft`](https://github.com/AnonJon/blood-raft) (`core`) | MIT | `[]` | Deterministic Raft lease quorum (`mesh_dispatch raft_elect`) |
| `yamux` | [`AnonJon/blood-yamux`](https://github.com/AnonJon/blood-yamux) (`core`) | MIT | `[]` | HashiCorp-compatible stream multiplexing (`mesh_dispatch yamux_loopback`) |

### External Ecosystem Adapters (22 MIT / Apache-2.0, Optional Out-of-Process)

- **Wave 0:** [`context-dot-dev/blood-browser`](https://github.com/context-dot-dev/blood-browser) (MIT), [`Thimorrow/bloodwright`](https://github.com/Thimorrow/bloodwright) (Apache-2.0), [`fahmiirsyadk/devour`](https://github.com/fahmiirsyadk/devour) (MIT), [`Zero-State-LLC/pawl-blood`](https://github.com/Zero-State-LLC/pawl-blood) (Apache-2.0)
- **Phase 2:** [`0xkernveil/BloodDB`](https://github.com/0xkernveil/BloodDB) (MIT, `v0.8.0`)
- **Phase 3:** [`ribelo/argos`](https://github.com/ribelo/argos) (MIT), [`robzilla1738/blood-computer-use`](https://github.com/robzilla1738/blood-computer-use) (MIT), [`ryuzcorp/blade`](https://github.com/ryuzcorp/blade) (Apache-2.0), [`danieljvdm/dracula`](https://github.com/danieljvdm/dracula) (MIT), [`phil65/acp-blood`](https://github.com/phil65/acp-blood) (MIT, ACP schema `507bb6e`), [`jimmystridh/claude-agents-sdk-blood`](https://github.com/jimmystridh/claude-agents-sdk-blood) (MIT), [`jimmystridh/codex-sdk-blood`](https://github.com/jimmystridh/codex-sdk-blood) (Apache-2.0), [`AndreaGriffiths11/blood-mcp`](https://github.com/AndreaGriffiths11/blood-mcp) (MIT, `v0.3.0`)
- **Phase 4:** [`bikinmotion/bloodmotion`](https://github.com/bikinmotion/bloodmotion) (Apache-2.0), [`anomalyco/bloodshot`](https://github.com/anomalyco/bloodshot) (MIT), [`orhun/batatui`](https://github.com/orhun/batatui) (MIT), [`CapacityLove/blood-rtc`](https://github.com/CapacityLove/blood-rtc) (MIT, *opt-in experimental/unaudited*), [`robzilla1738/blood-transfusion`](https://github.com/robzilla1738/blood-transfusion) (MIT), [`socialitehermit/blood-infer`](https://github.com/socialitehermit/blood-infer) (MIT), [`Traves-Theberge/llama.blood`](https://github.com/Traves-Theberge/llama.blood) (MIT), [`betterleaks/bloodleaks`](https://github.com/betterleaks/bloodleaks) (MIT), [`everruns/bashkit`](https://github.com/everruns/bashkit) (MIT)

### Clean-Room Protocol-Only Boundaries (Zero Source Copied)

- [`juliomatcom/xade-code`](https://github.com/juliomatcom/xade-code) (`MITNC-1.0`) — public ACP NDJSON JSON-RPC 2.0, CLI discovery, and markdown memory import only.
- [`ag-ui-protocol/ag-ui`](https://github.com/ag-ui-protocol/ag-ui) (`MIT`) — clean-room AG-UI 1.0 SSE wire bridge (`pkg/psy_domain/ag_ui_pawl.blood`).

## Transports & CLI Daemon

- **Stdio MCP (default):** `./synorgy --backend auto --tool-profile full` (clean NDJSON JSON-RPC 2.0 on stdout; diagnostics strictly on stderr; supports `--tool-profile core|browser|qa|cua|reflex|full`, `--mode fast|governed`, and `--grounder auto|llamacpp|onnx_gui_actor|jev`, where `cua` exposes the 12-tool 2027 surface and `reflex` exposes the 5-tool ADR-0007 projection via `McpServerConfig.reflex_profile`).
- **Browser engines & auto-launch:** Supports `--engine auto|blood-browser|bloodwright|bloodwright:chromium|bloodwright:firefox|bloodwright:webkit|chromium|lightpanda|remote`, `--launch-browser`, and `--cdp-port <PORT>` (default `9222`). Discovery honors `BLOOD_BROWSER_PATH`, `BLOODWRIGHT_PATH`, `BLOODWRIGHT_DIR`, `CHROME_PATH`, and `LIGHTPANDA_PATH`; `auto` prefers `blood-browser` when installed, falling back to Chromium, Bloodwright, then Lightpanda. `blood-browser` runs natively over CDP (`serve --cdp --shared --enable-features=WebMCP`), while `bloodwright` runs over POSIX stdio NDJSON pipes (`agent <chromium|firefox|webkit>`).
- **Xade Code, ACP 6-provider teams & Phase 3 adapters:** Clean-room protocol/CLI/file integration (no MITNC-1.0 source copied): `--print-config acp|xade|xade-team|blood-mcp`, `--doctor` (`ecosystem.phase3` probing `argos`, `blood-computer-use`, `blade`, `dracula`, `blood-mcp`, all 6 `agent_providers`, `acp_schema_rev: "507bb6e"`), `--xade-memory <file.md>`, `do team --provider <agy|opencode|grok|copilot|claude|codex>` (byte-buffered UTF-8 NDJSON client with ACP `session/load` & `session/set_mode`, native `claude -p --output-format stream-json --input-format stream-json --verbose` streaming, and native `codex app-server` `initialize`/`initialized`/`thread/start`/`turn/start`/`item/*`/`requestApproval`), `do blood-check [--tool ...] [--root ...] [--bin ...]` (compiler-in-the-loop MCP client), optional `do xade-check --root <dir> <paths...>`, durable actor checkpoints (`fleet_manage` `actor_checkpoint|actor_approve|actor_resume|actor_list` persisted in `actors.json`), and Swarmsight `/watch` **Pin spot** (`pin:x,y`).
- **Phase 4 GA (`v10.0.0`) mesh, reels, TUI, local GGUF & sandbox:** Pinned pure `caps: []` `yamux` & `raft` (`mesh_dispatch` `raft_elect`/`yamux_loopback`), built-in pure secret scanner + external `bloodleaks` (`do scan-secrets`, `trace_control scan_secrets`), Swiss-Optical proof reel HTML + external `bloodmotion`/`bloodshot` (`do reel`, `trace_control export_reel_html`), `bashkit` VFS sandbox (`do sandbox-exec`), `batatui` companion (`do tui`), `blood-transfusion`, `blood-infer`/`llama.blood`, and opt-in **experimental/unaudited** `blood-rtc` (`experimental_unaudited: true` in `--doctor` `"ecosystem.phase4"`).
- **Streamable HTTP/SSE MCP & Per-Principal Auth:** `./synorgy --transport http --host 127.0.0.1 --port 8790 --principals ~/.synorgy/principals.json` (mint hashed `0600` SHA-256 tokens via `synorgy do auth-mint --id <id> --role <admin|operator|reviewer|observer|agent>`, or use `--admin-token` / `--auth-token <secret>`):
  - Public liveness: `GET /health`
  - Bearer-authenticated routes (`Authorization: Bearer <token>` header only — query-string `?token=` is rejected with `401`; non-empty `POST` requires exact `Content-Type: application/json` or returns `415`): `POST /mcp` (`Mcp-Session-Id`, `404` on forged/unknown session), `DELETE /mcp`, `GET /`, `GET /metrics`, `GET /watch` (**Swarmsight** dual-polarity 2035 UI with `Aperture × Finish × Polarity`, strict CSP & `X-Frame-Options: DENY`, `0` unsafe DOM sinks, `0` CDNs), `GET /events` (`?format=ag-ui`), `GET /events/recent`, `POST /ag-ui`, `GET /stream`, `GET /stream/<cursor_id>` (`?after=<seq>` pushed `Page.startScreencast` JPEGs + `X-Frame`), `GET /stream/<cursor_id>/mjpeg`, `GET/POST /rooms/*` (real `k`-of-`n` multi-sig bound to `VerifiedPrincipal`; legacy single shared `--auth-token` defaults `/presence` to `observer` and rejects privileged role claims, `/takeover`, and `/approve` with `403`), `GET/POST /control/*` (incl. `POST /control/view`, profile-enforced `403` for disabled tools), and optional static decks at `/decks/*` (`--serve-decks`).
  - Refuses non-loopback binds without `--auth-token`, `--admin-token`, or `--principals` unless explicitly overridden, and exits `2` on unknown CLI flags.

## Swarmsight (`/watch`) & Layered Optical Overlay

- **Dual-polarity theme:** Daylight (`#ECEFF3`, `#0D1520`, `#1B5CFF`, `#D97706`) and Obsidian Night (`#0B1018`, `#E8EEF7`, `#2E74FF`, `#F59E0B`), with automatic host-surface luminance adaptation (`>= 0.52` daylight ink vs. `< 0.52` obsidian optical glass), Gordon `K(x)` coalescing Focus Lens, velocity-gated Beltrami curl, Kerr laminar Yield-Field deflection, and invariant crimson/emerald **Pawl Catch** / **Ratchet 12** accents.
- **Independent controls (zero hidden features):** **Aperture** (`0 Quiet` · `1 Working` · `2 Forecast` · `3 Full`), **Finish** (`Line` · `Glass` · `Optic`), and **Polarity** (`Day` · `Night` · `Auto`).
- **Three live views:** `Viewport` (uniform `640×360` contain projection with per-cursor RGB PNG markers and Shift+click **Yield Field**), `2D Map` (data-driven proportional sector map), and `3D Strata` (`PAGE`, `PAGE TOOLS`, `STREAM`, `PAWL CATCH` isometric stack with `Pause motion` / `Reset view` and `prefers-reduced-motion`).
- **Live operational wiring:** **Direct** command bar (`cursor_id` + `intent`, honest `"ok":false` status tone), `POST /control/view` (`ViewLayerConfig` sync), coupled cursor probe, `#pr-cell` / `#stat-pr` coherence PR collapse alert, `EXACT`/`MODEL`/`OPEN` evidence tier pills, `Cursors` table, `Page Tools` table (`tool_name` invocation), `Clearance` strip (`PURE`, `PAGE`, `NET`), `Stream` (`AG-UI 1.0`) polling `/events/recent`, pushed `?after=<seq>` / `X-Frame` screencast frames, and automatic `"No live picture"` tab-loss clearing & recovery.
- **Verified release suite (`v10.0.0` GA):** **220/220** release tests, `0` `blood lint` errors/warnings, **`6` verified `package.lock` dependencies**, live Chromium 159 E2E (`G7` green with `SYNORGY_HOME=<tmp_dir>`), **all 5 ecosystem E2E scripts green**, **`g1..g10` passing locally** (native `pawl-blood` `0/0/3/75/245414`), **3/3 blocking CI checks** (`blood-gates`, `windows-gates`, `pawl-blood-ratchet`), **`4,793,568 B` (`4.57 MiB` < `8 MiB` budget)** `-O3` release binary, 4-OS SHA256-pinned release artifacts (`linux-x86_64`, `linux-arm64`, `macos-arm64`, `windows-x86_64.exe`, `SHA256SUMS.txt`), `0` forbidden UI labels (`swarmsight_forbidden_ui_labels = 0`), hardened SSRF guards across `is_url_allowed`/`enforce_url_policy`/`validate_fleet_url`/`resolve_socket_addr_ssrf_safe`, exact `application/json` `415` CSRF guard, per-principal hashed auth (`0600` `principals.json`), **`std.sys.Poll`-backed HTTP/1.1 keep-alive** (`MAX_KEEPALIVE_REQS = 128`, 25 ms idle timeout, zero sleep) with pre-encoded `/watch` HTML bytes, and **Hallmark v2.0.0** polished `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`) plus **byte-identical** parity across all **7** deck/JS files with `Psycursis`.
- **2027 CUA Platform & `--guest-agent` (`#15`, `#16`):** Added 5 pure `caps: []` domain modules (`spatial_graph.blood`, `seat_fabric.blood`, `taint_firewall.blood`, `shadow_cascade.blood`, `rooms_colleagues.blood`), `pkg/psy_coord/coord_platform.blood` (60s sliding rate/fanout tracking, `shadow_recording` gate defaulting to `0.985` SSIM, `dagger_record`, atomic `export_proof`, `swarm_fork(fork_seats=true, seat_id=...)`), Bearer-only HTTP routes (`/rooms/*`, `/control/{receipts,colleagues,seats}`, `/guest/{delta,act}` with `404` on unknown rooms and registered-role RBAC), `--guest-agent` CLI flag, and Swarmsight `#rooms-bar` / `#receipt-badge` / spatial thread / 5s takeover controls (`0` unsafe DOM sinks, `0` forbidden labels). Also added [`GLOSSARY.md`](./GLOSSARY.md), [`CODING_STANDARDS.md`](./CODING_STANDARDS.md), [`docs/adr/0001..0004`](./docs/adr/), [`docs/specs/01..06`](./docs/specs/), `.claude/hooks/block-dangerous-git.sh`, and `.githooks/pre-commit`.
- **Sovereign Visual Reflex Engine (`ADR-0007` / Spec 07, `v9.3.0`):** Added `--tool-profile reflex` (5-tool lean projection keeping `75` MCP tools and the `4` pinned profiles unchanged), `--mode fast | governed`, `--grounder auto|llamacpp|onnx_gui_actor|jev`, `psycursis do run|eval|goal|conformance`, native `reflex-bench`, pure `caps: []` perceptual freshness / `Starlark-Core` / `WASM` MVP cartridges, and the Swarmsight `/watch` Reflex Observatory (`AG-UI 1.0` `reflex.*` events, `Aperture` `0..3` gating, `0` unsafe DOM sinks, `0` forbidden labels). Native Blood `0.0.23` `-O3` binary measures **`3,998,832 bytes`** (`3.813 MiB`, headroom `1,244,048 B` vs `5 MiB` budget) with `starlark_warm_s0_us = 46 µs` (`0.046 ms`). See [`docs/BENCHMARKS.md`](./docs/BENCHMARKS.md).
- **Built-in CDP overlay vs. WebGL2 showcase decks:** Blood injects a lightweight zero-unsafe-sink DOM cursor overlay (`#__psycursis_overlay`) directly into live CDP tabs for minimal overhead; the full WebGL2 optical effects (`Focus Lens`, `Swarm Light`, `Living Ink`, `Mitosis`, `Visible Futures`, `Pawl Catch`) ship across the 7 showcase deck assets served via `--serve-decks` (`/decks/*`).
- **`v9.2.4` security hardening & verification:** **`165/165`** Blood tests (`blood check` OK, `74` `.blood` files / `39,988` LOC, `scripts/check_loc_governance.sh` OK, `app/psycursis` release build prints `psycursis 9.2.4`, dead CLI flags like `--worker` exit `2`). Hardened HTTP/WS smuggling & Slowloris (`read_http_request_polled_deadline`, RFC 9112 checks, `decode_chunked_body_prefix` overflow guards, `constant_time_eq` SHA-256 + `ct_eq`, `check_host_allowed`/`check_origin_allowed`, `Fs.resolve`+`Fs.lstat` static serving), `AuthProfileStore` AES-256-GCM AEAD with AAD + PBKDF2 `iters` in `[10_000, 1_000_000]` (still noting `std.crypto` is pre-alpha/unaudited), `confine_artifact_path` using `Fs.lstat` + `Fs.resolve`, fail-closed `taint_firewall` + `u32` clamping, canonical Room RBAC (`403`/`409`/`404`) + `/guest/*` profile gates, and `X-Frame-Options: DENY` / `frame-ancestors 'none'` on `/watch`. Byte-identical parity maintained across all 3 HTML showcase decks (`v9.2.4`).
- **`v9.2.3` toolchain upgrade:** Upgraded to Anomaly Blood `0.0.23` across local dev, CI, and 4-OS releases (picks up the `#4872` triangular pair loop miscompile fix affecting pairwise vision/physics kernels, plus ARM64 SIMD and nested callback fixes).
- **`v9.2.2` CDP fixes:** Pipelined single-roundtrip `cursor_batch` fast path for move-only batches (`move_batch_xy`), real `cdp_windows(action="spawn")` with isolated `Target.createBrowserContext` and cursor binding, `vision_predict_intercept` nested `roi: {x, y, w, h}` + bounds clamping + `intercept` object, and `cdp_locate_healed` live DOM refresh with `selector`/`text` anchor aliases.
- **Ratchet & tamper guard (`pawl-blood`):** Configured via [`pawl.toml`](./pawl.toml), [`PAWL_DEBT.md`](./PAWL_DEBT.md), and `sh scripts/gates/g10_pawl_blood.sh` targeting [`Zero-State-LLC/pawl-blood`](https://github.com/Zero-State-LLC/pawl-blood) (`v0.4.0`, requires LLVM 18 `llc-18`/`clang-18` to compile its native binary). `.github/workflows/ci.yml` triggers on `pull_request` `[opened, synchronize, reopened, labeled, unlabeled]` so `pawl-approved` label events emit fresh guard checks.

## Companion Python/Rust Repo

`Synorgy` (`v10.0.0`) evolved in-place from `Psycursis-blood` and maintains full bidirectional parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) (including `ADR-0007..0011`, Tailscale `serve`/WireGuard parity, the 2027 CUA Platform, plus v9.0–v10.0.0 features): identical **75 MCP tools**, Dual-Polarity Hallmark-polished Swarmsight `/watch` (`0 FAIL, 0 REFLEX, 0 REJECTED`), byte-identical showcase decks (`7/7` assets), Kerr/Beltrami/Gordon `K(x)` + Tier 1+2 coherence/conformal math (all 4 opt-in runtime kernels wired), PR #41 closed-tab fail-fast, pushed `Page.startScreencast` (`?after=` / `X-Frame` / `unchanged=204`), `X-Psycursis-Viewport` dynamic scaling, pure `caps: []` `desktop_sort` / `desktop_windows` planning, `WindowsDesktopUiaAdapter` (`pkg/psy_backends/windows_desktop_uia.blood`), 4-OS prebuilt releases, blocking `windows-gates` CI, and `tls_crypto_readiness` in `--doctor`.
- **Persistent CLI daemon:**
  ```bash
  ./synorgy do serve --backend mock --port 8790
  ./synorgy do status
  ./synorgy do snap
  ./synorgy do act "click Approve Release"
  ./synorgy do webmcp
  ./synorgy do stop
  ```

## Workspace Architecture

```text
pkg/psy_types/      caps: []  Pure models, errors, tuning presets, version (10.0.0)
pkg/psy_vision/     caps: []  Pure PNG codec, BFS diff, SSIM+dHash, SAD, optical flow, 64c Boids + Kerr/Beltrami/ReachabilityCone, coherence/nematic/bootstrap/Nystrom, min-jerk, sweep-line, 5x7 annotator, RGBA compositor, reflex_vision (8x8 dHash, loop ring, noise mask, Sobel Stage-1, adaptive path)
pkg/psy_domain/     caps: []  Pure policy/SSRF (pinned `inet`), hybrid retrieval (`bm25`, transitive `bitmap`), mesh_consensus (`raft`, `yamux`, secret scanner, proof reel HTML), auth_principals, durable_actors, ActionChecks, AXTree, Kahn DAG, Wormhole, SmartAct, WebMCP, AG-UI 1.0 (incl. reflex.*), Pawl, Parcel/Sightlines, Conformal/Observability, desktop_ops, 2027 platform, ADR-0007 (reflex_core, starlark_vm, wasm_vm), overlay_js_guard, /watch UI + Reflex Observatory
pkg/psy_storage/    caps: [.Fs, .Env, .Random, .Clock, .Scheduler]  Atomic stores (incl. RAMP ActionCache.get_qualified), hybrid BM25+SIMD HNSW search (`hnsw`), redacted JSONL traces, encrypted auth profiles, 0600 hashed principals store, xade_memory, Pawl watcher
pkg/psy_net/        caps: [.Net, .Clock, .Random, .Fs, .Env, .Process, .Scheduler]  HTTP/1.1, RFC 6455 WS, CDP MultiTabPool, Bloodwright, byte-buffered ACP + native `claude`/`codex` adapters, BloodDB/Phase 3/Phase 4 adapters, ecosystem discovery, OTLP exporter, Launcher, FleetMesh, JevClient, visual_grounder
pkg/psy_backends/   caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Honest 4-tier Capabilities, Mock, MPX, MultiTouch, cua-driver, noca-lite, WindowsDesktopUiaAdapter, universal_surface (Wayland/bwrap/WGC/SCK/DesktopReplay)
pkg/psy_coord/      caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]  Linear Coordinator wiring all 75 tools, 14 resources, coord_platform, coord_actors, coord_memory, coord_phase4, coord_reflex
pkg/psy_mcp/        caps: [.Net, .Fs, .Process, .Env, .Stdio, .Clock, .Random, .Scheduler]  Protected 75-tool catalog, mcp (reflex_profile), http_auth, stdio, Streamable HTTP/SSE, 9 harness configs, --doctor
app/synorgy/     Entry binary (`synorgy` / `borg`): CLI flags, bench, reflex-bench, overlay-probe, `do` daemon (incl. auth-mint, team, blood-check, xade-check, scan-secrets, sandbox-exec, reel, tui, run|eval|goal|conformance)
```

## Measured Highlights (Linux x86-64, `-O3`)

| Metric | Blood `-O3` | Notes |
|---|---:|---|
| Release binary (`v10.0.0` GA, `linux-x86_64`) | **4.57 MiB** (`4,793,568 B`) | Single native executable (`< 8 MiB` budget), 6 pinned deps, **220/220** tests |
| Release binary (`v9.2.1` baseline) | **3.31 MB** (`3,306,168 B`) | Pre-Phase 2–4 ecosystem integrations |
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

See [docs/ATLAS.md](./docs/ATLAS.md), [docs/design/VISUAL_BIBLE.md](./docs/design/VISUAL_BIBLE.md), [docs/BENCHMARKS.md](./docs/BENCHMARKS.md), [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md), [docs/MCP_TOOLS.md](./docs/MCP_TOOLS.md), [GLOSSARY.md](./GLOSSARY.md), [CODING_STANDARDS.md](./CODING_STANDARDS.md), [docs/adr/](./docs/adr/), and [docs/specs/](./docs/specs/).

## Observability with Devour (OTLP + Prometheus)

`synorgy` supports **opt-in, zero-dependency OTLP/HTTP JSON** export for [`fahmiirsyadk/devour`](https://github.com/fahmiirsyadk/devour) (`127.0.0.1:4318`) and standard collectors alongside expanded Prometheus exposition on `GET /metrics`:

```bash
devour serve --uptime examples/devour-uptime.json
synorgy --transport http --port 8790 --otlp-endpoint http://127.0.0.1:4318
```

Supports `--otlp-endpoint`, `--otlp-bearer-token`, `--otlp-service-name`, `--otlp-env`.

## Environment variables

`SYNORGY_*` takes precedence over `BLOOD_ORGY_*`, followed by the older `PSYCURSIS_*` variables shown below. New installations default to `~/.synorgy`. An existing `~/.blood-orgy` directory is used in place when no new directory or home override exists. To select a directory explicitly set `SYNORGY_HOME`. No files are moved.

| Primary | Legacy Fallback | Purpose |
|---|---|---|
| `SYNORGY_AUTH_TOKEN` | `PSYCURSIS_AUTH_TOKEN` | Legacy single Bearer token for HTTP transport (`observer`-scoped on room routes) |
| `SYNORGY_ADMIN_TOKEN` | — | Optional admin Bearer token for privileged room role assignment |
| `SYNORGY_PRINCIPALS_FILE` | — | Path to `0600` SHA-256 hashed `principals.json` (minted via `do auth-mint`) |
| `SYNORGY_HOME` | `PSYCURSIS_HOME` | State directory (default `$HOME/.synorgy`) |
| `SYNORGY_DAEMON_DIR` | `PSYCURSIS_DAEMON_DIR` | Persistent `do serve` daemon directory |
| `SYNORGY_XADE_MEMORY` | `PSYCURSIS_XADE_MEMORY` | Markdown memory file to import on startup |
| `SYNORGY_OTLP_ENDPOINT` | `PSYCURSIS_OTLP_ENDPOINT` / `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP/HTTP JSON collector URL |
| `SYNORGY_OTLP_BEARER_TOKEN` | `PSYCURSIS_OTLP_BEARER_TOKEN` | Bearer token for OTLP collector |
| `SYNORGY_ENV` | `PSYCURSIS_ENV` | Deployment environment label (default `local`) |
| `SYNORGY_NOCA_BIN` | `PSYCURSIS_NOCA_BIN` | Override path to `noca` CLI |
| `SYNORGY_CDP_URL` | `PSYCURSIS_CDP_URL` | CDP endpoint probe URL |
| `SYNORGY_PROFILE_PASSPHRASE` | `PSYCURSIS_PROFILE_PASSPHRASE` | Auth profile encryption passphrase |

## License

Apache License 2.0 — Copyright © 2026 Zero-State LLC. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE).
