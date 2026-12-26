# Changelog

All notable changes to `Psycursis-blood` are documented in this file.

## [Unreleased] — 2027 CUA Platform, `--guest-agent` & Matt Pocock Setup (`#15`, `#16`)

### Added
- **5 pure `caps: []` 2027 domain modules (`pkg/psy_domain/`):** `spatial_graph.blood` (`@w:e` refs, Foveated Tile planner, settle oracle, tx batch validator), `seat_fabric.blood` (CoW snapshot/fork/collapse + `/guest/delta` builder), `taint_firewall.blood` (provenance taint + `CapabilityManifest` + pure SHA-256 `ReceiptChain`, empty-origin allowlist closed), `shadow_cascade.blood` (pre-disk exclusion/redaction, reflex distillation, DAgger SFT/DPO with `chosen != rejected`, 3-tier Cognitive Cascade), and `rooms_colleagues.blood` (`RoomHumanBubble` multi-bubble radial+orthogonal deflection, 5s takeover RBAC, `K-of-N` multi-sig, Colleague inbox/call lifecycle, honest `av_pipe_unavailable` probe).
- **Coordinator, HTTP & `--guest-agent` integration (`pkg/psy_coord/coord_platform.blood`, `pkg/psy_mcp/http_server.blood`, `app/psycursis/main.blood`):** Wired additive `fleet_manage` (`seat_*`/`colleague_*`), `trace_control` (`receipts`/`verify_receipts`/`export_proof`/`shadow_*`/`dagger_record`/`export_dagger`), `policy_set`, `swarm_fork(fork_seats=true, seat_id=...)`, `swarm_step`/`swarm_command(cascade_mode=...)`, `cursor_batch(mode="tx")`, `window_state`/`cdp_snapshot(spatial/vision)`, 60s sliding rate/fanout tracking, `shadow_recording` gate (`0.985` default SSIM), atomic `export_proof` via `psy_storage`, Bearer-only `/rooms/*` (`404` on unknown rooms, registered-role anti-spoofing), `/control/{receipts,colleagues,seats}`, `/guest/{delta,act}`, and `--guest-agent`.
- **Swarmsight `/watch` multiplayer chrome (`pkg/psy_domain/overlay_watch.blood`):** Added `#rooms-bar`, `#receipt-badge`, spatial thread panel, and 5s takeover/hand-back controls gated on successful connect (`0` unsafe DOM sinks, `0` forbidden UI labels).
- **Matt Pocock setup & verification:** Added `GLOSSARY.md`, `CODING_STANDARDS.md`, `docs/adr/0001..0004-*.md`, `docs/specs/01..06-*.md`, `.claude/hooks/block-dangerous-git.sh` + `.claude/settings.json`, and `.githooks/pre-commit`. Verified **`157/157`** release tests and green `blood-gates`, `windows-gates`, and `pawl-blood-ratchet` CI.

## v9.2.3 — Anomaly Blood 0.0.23 Toolchain Upgrade

### Toolchain & CI
- **Upgraded Anomaly Blood `0.0.22` → `0.0.23`** across `.github/workflows/ci.yml` (`blood-gates`, `windows-gates`) and `.github/workflows/release.yml` (SHA256-pinned `linux-x86_64`, `linux-arm64`, `macos-arm64`, `windows-x86_64`). `jkindrix/blood` pins for `pawl-blood-ratchet` remain unchanged.
- Picks up upstream Anomaly Blood `0.0.23` fixes including triangular pair loop miscompile (`#4872`, relevant to pairwise kernels in `pkg/psy_vision/`), ARM64 SIMD checked-int overflow (`#5140`), `wasm32` `f16` FMA (`#4522`), shard ref-slot hash ordering (`#4528`), reproducible move-twin symbols (`#4973`), borrow-free nested callback returns (`#5221`), and call-return pattern view promotion (`#5236`).
- Verified `blood check`, `blood lint` (0 warnings/errors), **133/133** release tests, gates `G1–G6`, `G8`, and `G9` on Blood `0.0.23`.

## v9.2.2 — CDP Pipelining, Real Window Spawn, ROI Intercept & Docs Fix

### Fixes & Performance
- **Pipelined `cursor_batch` move fast path (`pkg/psy_net/cdp.blood`, `pkg/psy_coord/coord_pool_actions.blood`):** Added `CdpSession.move_batch_xy` using `send_cdp_fire_and_forget` + a single trailing ack so move-only batches flush in **1 WebSocket roundtrip** instead of `N` sequential roundtrips.
- **Real `cdp_windows(action="spawn")` (`pkg/psy_net/cdp.blood`, `pkg/psy_coord/coord_cdp.blood`):** Added `spawn_cdp_window` via browser-level `Target.createBrowserContext` + `Target.createTarget(newWindow: true)` with graceful fallback to `new_cdp_tab`, returning `target_id`, `browser_context_id`, `ws_url`, `planned_bounds`, and optional `bind_cursors` (`c1..cN`).
- **`vision_predict_intercept` nested `roi` support (`pkg/psy_coord/coord_swarm.blood`):** Reads `roi: {x, y, w, h}`, clamps safely inside image dimensions, and emits `intercept: {x, y}` alongside flat `pred_x`/`pred_y`.
- **`cdp_locate_healed` live DOM refresh & aliases (`pkg/psy_coord/coord_cdp.blood`):** Refreshes live DOM via `snapshot_dom(true, 160)` when `elements` is omitted on a live CDP session and accepts `selector`/`text` anchor aliases alongside `css_path`/`label`.
- **Docs fixes (`README.md`, `docs/MCP_TOOLS.md`):** Updated binary size line to `3.31 MB`, bumped docs to `v9.2.2`, fixed the broken `## 14 MCP Resources` table, documented `psycursis do` daemon subcommands, `--print-config` (9 harnesses), and the lightweight built-in DOM overlay vs. WebGL2 showcase decks.
- Added 4 focused unit tests (`133/133` release tests).

## v9.2.1 — Performance & Parity Pass

### Performance
- **Cached Playbook Count & Coherence (`pkg/psy_coord/coord.blood`, `pkg/psy_coord/coord_swarm.blood`):** Cached `playbook_count` (invalidated on `save`, `delete`, and `trace_compile_playbook`) and cursor-position-keyed `coherence` JSON in `tool_mission_control_status` (`0.240 ms → 0.085 ms`, **2.82× faster**), lifting MCP stdio throughput from `7,653 → 9,986 ops/s` (`+30.5%`).
- **`std.sys.Poll`-Backed HTTP/1.1 Keep-Alive & Cached `/watch` Bytes (`pkg/psy_net/http.blood`, `pkg/psy_mcp/http_server.blood`, `app/psycursis/main.blood`):** Replaced per-connection teardown with an OS-native `epoll`/`kqueue`/`WSAPoll` keep-alive loop (`MAX_KEEPALIVE_REQS = 128`, 25 ms idle timeout, zero sleep penalty) and pre-encoded `/watch` HTML bytes once at startup. `GET /watch` improved `4,128 → 4,941 req/s` (`0.224 → 0.149 ms`), `POST /mcp` improved `2,901 → 3,529 req/s` per-req (`0.338 → 0.208 ms`) and **`3,813 req/s`** on persistent keep-alive.
- **Flat `SweepRect` Sort (`pkg/psy_vision/physics.blood`):** Replaced indirect index-closure sorting in `find_overlaps` with a flat `@derive(Copy)` struct sort and simplified y-overlap test, cutting `psy_vision.bench_psy_sweep_line_500` from `83.74 µs → 50.43 µs` (**1.66× faster**).
- **Conditional Overlay Toggle (`pkg/psy_net/cdp.blood`):** Tracked `overlay_injected` so `capture_screenshot_png` skips unnecessary overlay hide/show CDP round-trips when no overlay has been injected.
- Added keep-alive pipelining & playbook-count cache tests (`129/129` passing).

## v9.2.0 — Total Backlog, 4-OS Releases & Live Windows CI

- **Live-Frame Smoothness & Real Viewport Scaling (#10):** `GET /stream/<cursor>?after=<n>&unchanged=204`, `X-Psycursis-Viewport`, off-thread `createImageBitmap` decoding, single active frame loop, dynamic letterboxed click/cursor mapping, and updated docs (`126/126`).
- **Opt-In Runtime Wiring for 4 Math Kernels (#10, `mcp_tool_count == 75`):** `swarm_fork(split_lease=true)` (`MitosisShard`), `swarm_physics_plan(mode="nematic")` + `swarm_step(coherence_dispersion=true)`, `topology_embeddings` (`nystrom_diag0_embed`) in `swarm_matrix`, and `cursor_trajectory_plan(style="beltrami")`.
- **4-OS Releases, Blocking Windows CI & Cross-OS Hardening (#9):** Added `.github/workflows/release.yml` (SHA256-pinned `linux-x86_64`, `linux-arm64`, `macos-arm64`, `windows-x86_64.exe`), blocking `windows-gates` CI job + `scripts/verify_windows_uia_smoke.ps1`, Windows/macOS Chrome/Edge browser discovery (`launcher.blood`), and UTF-8 BOM stripping on MCP stdio (`stdio_server.blood`).
- **Upstream TLS / `std.crypto` Seam (#8, #10):** Added structured `tls_crypto_readiness` block in `--doctor`.

## v9.1.0 — Depth Pass

### Critical Bug Fixes
- **`Fetch.requestPaused` interception (`pkg/psy_net/cdp.blood`):** Added pure `decide_fetch_action` / `url_matches_pattern` helpers, mock & fault rule matching on `CdpSession`, bounded delay clamping, and automatic `Fetch.fulfillRequest` (base64 body + headers), `Fetch.failRequest`, and `Fetch.continueRequest` dispatch so paused requests never hang.
- **PBKDF2 default iterations (`pkg/psy_coord/coord.blood`):** Raised `Coordinator.new` `AuthProfileStore` iteration count from `10_000` to `psy_storage.DEFAULT_PBKDF2_ITERS` (`120_000`).
- **Optical-flow patch arguments (`pkg/psy_coord/coord_swarm.blood`):** `tool_vision_predict_intercept` now parses and forwards `patch_x`, `patch_y`, and `patch_size` (default `24`, clamped `>= 4`).
- **`WindowsDesktopUiaAdapter` (`pkg/psy_backends/windows_desktop_uia.blood`):** `arrange` persists `$SavedBounds` to `<state_dir>/desktop/windows_bounds.json`, `restore` reads saved bounds when no explicit `tiles` are passed, `read` prefers `ValuePattern.Current.Value` before falling back to `Current.Name`, and missing elements emit explicit `ok: false, error: 'element_not_found'` entries.
- **`/watch` frame element & silent `try` cleanup:** Added hidden `<img id="frame">` with a 1×1 transparent GIF data URI in `pkg/psy_domain/overlay_watch.blood` (restored on `clearLiveFrame`) and replaced all 4 production `let _ = try` sites (`pkg/psy_mcp/http_server.blood`, `pkg/psy_net/ws.blood`, `pkg/psy_net/cdp.blood`) with explicit error handling/recording.

### L2 → L4 Wiring & Live CDP Parity
- **RAMP `ActionCache.get_qualified()` (`pkg/psy_storage/stores.blood`, `pkg/psy_coord/coord_cdp.blood`):** Added `put_qualified()` populating `dom_sig` and `policy_version`, and routed `tool_cdp_locate_healed` through `get_qualified()` using deterministic FNV-1a DOM and policy signatures so stale entries auto-invalidate.
- **Rolling conformal residuals & persistent `InterventionBudget` (`pkg/psy_coord/coord.blood`, `pkg/psy_coord/coord_swarm.blood`):** Replaced hardcoded conformal calibration vector and per-call budgets with bounded rolling `conformal_residuals`, persistent `intervention_budget`, real `(observation_ts_ms, decision_ts_ms)` timestamps, and rolling `step_latencies_ms` exposed in `status_json`.
- **Download wait timeout (`pkg/psy_coord/coord_cdp.blood`):** Removed the `0.5 s` cap in `tool_cdp_wait_download`, honoring caller `timeout_s` up to `300 s` via `clamp_download_wait_ns`.
- **AX tree & shadow-root piercing (`pkg/psy_net/cdp.blood`):** `snapshot_ax_compact` now parses and merges actual `Accessibility.getFullAXTree` nodes before `psy_domain.format_ax_snapshot`; `snapshot_dom` recursively pierces open `shadowRoot` trees.
- **Hybrid parallel drag fallback (`pkg/psy_coord/coord_pool_actions.blood`):** In `touch` and `hybrid` modes, `tool_cursor_parallel_drag` attempts `parallel_drag_touch` first and falls back to `parallel_drag_pointer` on error while reporting the actual executed sub-mode.
- **Live overlay injection (`pkg/psy_net/cdp.blood`, `pkg/psy_coord/coord_cdp.blood`):** Added zero-unsafe-sink `INJECTABLE_OVERLAY_JS`, wired `inject_overlay` into live `tool_cdp_navigate`, and reused `set_overlay_visible` during `capture_screenshot_png`.

### Ratchet Hardening & Versioning
- **`pawl.toml`:** Extended `overlay_unsafe_dom_sinks` to scan `render_watch_html()` and extended `swarmsight_forbidden_ui_labels` to scan `assets/overlay/*.js`.
- **Version bump:** Synchronized `VERSION`, `package.blood` manifests, `psy_types.VERSION`, tests, CLI verification, and docs to `9.1.0`.
