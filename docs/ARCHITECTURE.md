# Architecture — Psycursis Blood Edition (v9.2.3)

Psycursis-blood is a complete rewrite of Psycursis v8.6.0 (previously ~34.3K LOC Python + ~4.6K LOC Rust) into a single **9-member capability-isolated Blood workspace** compiling to one **2.63 MiB (2.76 MB)** native executable with zero external runtime dependencies.

## Capability-Isolated Dependency DAG

```text
psy_types (caps: [])
  ├── psy_vision (caps: [])        ── replaces rust/psycursis-core & rust/psycursis-overlay
  └── psy_domain (caps: [])        ── pure policy, SSRF, DAG, WebMCP, SmartAct, AG-UI, Pawl, /watch UI
        └── psy_storage            caps: [.Fs, .Env, .Random, .Clock]
              └── psy_net          caps: [.Net, .Clock, .Random, .Fs, .Env, .Process, .Scheduler]
                    └── psy_backends   caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]
                          └── psy_coord    caps: [.Net, .Fs, .Process, .Env, .Clock, .Random, .Scheduler]
                                └── psy_mcp    caps: [.Net, .Fs, .Process, .Env, .Stdio, .Clock, .Random, .Scheduler]
                                      └── app/psycursis (entry: psycursis.main)
```

Pure packages (`psy_types`, `psy_vision`, `psy_domain`) declare `caps: []` in `package.blood` — enforced at compile time by Blood and checked by `G1-workspace-and-types`.

## Ownership & Linearity

- **`WsClient` (`pkg/psy_net/ws.blood`)**, **`CdpSession` (`pkg/psy_net/cdp.blood`)**, and **`Coordinator` (`pkg/psy_coord/coord.blood`)** are `linear struct`s.
- Sockets cannot be silently leaked: `Coordinator.close(move c)` explicitly closes any active `CdpSession` and `WsClient`.
- In-place CDP session calls temporarily extract `Option<CdpSession>` via `std.mem.replace`, execute, and restore via `put_cdp_session`.
- **Pure Linear Parcel Ownership (`pkg/psy_domain/parcel_sightlines.blood`, `caps: []`):**
  - `ParcelSeal` and `MitosisShard` are pure `linear struct`s enforcing compile-time exclusive zone ownership.
  - `split_mitosis` consumes a parent `ParcelSeal` into left/right `MitosisShard`s preserving `epoch`; `merge_mitosis` consumes two shards into their bounding union advancing `epoch`; `release_parcel` consumes a seal to emit a redacted `parcel.release` JSON payload.
  - `TrueingFailure` (`Occluded`, `Drifted`, `PolicyDenied`, `RatchetTripped`, `LeaseExpired`) maps exhaustively via `directive_for_failure` to `OverlayDirective` (`FocusLensPeel`, `TrueingArc`, `SightlineDenied`, `EngagePawlCatch`, `YieldAndDim`, tagged by `directive_tag`).
  - `score_sightlines_seeded` deterministically scores `SightlineCandidate` entries into `SightlineBranch` records (`"selected"`, `"suboptimal"`, or `"denied"`) using a pure `xorshift64` PRNG (no `std.sys.Random` capability).
  - `ViewLayerConfig` + `normalize_view_layer` clamp `aperture` to `0..=3`, normalize `finish` to `"line" | "glass" | "optic"` (default `"glass"`), and normalize `polarity` to `"light" | "dark" | "auto"` (default `"auto"`).
- **Pure Coherence & Spectral Geometry (`pkg/psy_vision/coherence.blood`, `caps: []`):**
  - Implements Coherence Ascent, Participation Ratio (`PR`), convex Nematic Dispersion, paired bootstrap confidence intervals, and `diag=0` Diffusion Nyström spectral projection with zero I/O or ambient capabilities.
- **Pure Conformal Observability & Causal Gating (`pkg/psy_domain/conformal_observability.blood`, `caps: []`):**
  - Split-conformal `Sightlines` prediction sets, Loghub-3.0 outcome-split `ActionReceipt` records, RAMP applicability-qualified cache validation, AnchorOpt causal intervention gating, 3-way transfer failure and 4-mode race interference taxonomies, and neutral-tap ripple probe modeling.
- **Pure Desktop Operations (`pkg/psy_domain/desktop_ops.blood`, `caps: []`):**
  - Deterministic, OS-independent folder sort planning (`plan_desktop_sort`, `verify_sort_plan`, `reverse_sort_journal`, `free_collision_name`, `check_desktop_folder_name`) and multi-window lane DAG validation/planning (`plan_desktop_window_lanes`, `validate_desktop_lane_step`, single-pass `interpolate_lane_text`, max `16` lanes). Wired inside `cursor_batch` (`desktop_sort` and `desktop_windows` actions) so `mcp_tool_count` stays exact at `75`.

## Applicability-Qualified Storage & Additive Telemetry

- **`ActionCache.get_qualified` (`pkg/psy_storage/stores.blood`):** Extends `ActionCache` with applicability-qualified lookups alongside `ActionCache.get` so cached selectors are reused only when their applicability conditions hold.
- **Additive Telemetry Fields:** `/control/telemetry` and event payloads may include optional `coherence` (with `pr`, `collapsed`, and `free_capital`), `conformal_action`, `interference_mode`, `transfer_status`, and `bootstrap_ci` fields without breaking existing consumers.

## Honest 4-Tier Execution Model

1. **Tier 4 — CDP (`cdp_browser`):** Live Chrome/Chromium/Edge/Electron automation over RFC 6455 WebSocket (`pointer`, `touch`, or `hybrid` mode). Clean screenshots hide `#__psycursis_overlay`.
2. **Tier 2 — Linux X11 MPX (`linux_mpx`):** `xinput` master-pointer management when `DISPLAY` + `xinput` are present.
3. **Tier 3 — OS Multi-Touch (`linux_uinput_touch`):** Opt-in `/dev/uinput` MT Protocol B 24-byte `input_event` frame encoder.
4. **Serialized Fallback (`serialized_fallback`):** Honest fallback with explicit `warning` field whenever no true simultaneous drag backend is active.

## Security Model

- **Header-only Bearer Auth:** HTTP routes (except public `GET /health`) require `Authorization: Bearer <token>` using constant-time comparison; URL query tokens (`?token=`) return `401`.
- **Origin Allowlist & Non-Loopback Guard:** Disallowed `Origin` headers return `403`. Non-loopback HTTP binds refuse to start without `--auth-token` unless explicitly overridden.
- **SSRF, URL & Path Traversal Guards:** `is_url_allowed`, `FleetMesh`, and `AgUiVisualBridge` reject `file:`, `javascript:`, `data:`, and `vbscript:` schemes, embedded `@` credentials, and `\` authority confusion (before any truncation), plus plaintext remote HTTP with Bearer tokens. Static deck serving rejects `..`, `%2e%2e`, `\`, null bytes, and absolute paths. `tool_fleet_manage(register_node)` forwards `auth_token`/`token`, `weight`, `max_browsers`, and `tags` to `mesh_dispatch`.
- **Zero Unsafe DOM Sinks & Profile Guards:** `assets/overlay/*.js`, `assets/decks/*`, `WEBMCP_BOOTSTRAP_JS`, and Hallmark v2.0.0 Wayfind **Swarmsight** `/watch` HTML/JS (`sloplint`: `0 FAIL, 0 REFLEX, 0 REJECTED`, zero external CDNs) contain zero `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, or `new Function`. `/control/{act,bubble,command,approve-esc,playbook,webmcp}` enforce `--tool-profile` (`403`), and forged/unknown `Mcp-Session-Id` returns `404`.
- **Secret Redaction & Pre-Alpha Crypto Notice:** `TraceRecorder`, `SessionVault`, `SwarmBlackboard`, and `cdp_extract` redact tokens/keys/passwords. Blood's `std.crypto` is pre-alpha/unaudited per upstream docs; `AuthProfileStore` documents this explicitly.

## Browser-Side Assets & Swarmsight (`/watch`)

- `pkg/psy_domain/overlay_watch.blood` — Self-contained **Hallmark v2.0.0 Wayfind** dual-polarity **Swarmsight** (`/watch`) console (`scope: app`, zero CDNs, zero unsafe DOM sinks, `sloplint`: `0 FAIL, 0 REFLEX, 0 REJECTED`, `--font-outlier: var(--font-mono)`, `:root` `--dark-*` colour aliases, valid 3-field `waive 64`; `<img id="frame">` is present, while the 5 Python-only `/watch` DOM IDs `orb-canvas`, `panel-*`, `psy-boot-data` are intentionally omitted on Blood):
  - **Dual-polarity theme:** Daylight (`#ECEFF3`, `#0D1520`, `#1B5CFF`, `#D97706`) and Obsidian Night (`#0B1018`, `#E8EEF7`, `#1D4ED8` cobalt fill / `#7AA2FF` cobalt text, `#F59E0B`), plus `Auto` luminance adaptation and invariant crimson/emerald **Pawl Catch** / **Ratchet 12** accents.
  - **Independent controls (`Aperture × Finish × Polarity`):** `Aperture` (`0 Quiet` · `1 Working` · `2 Forecast` · `3 Full`), `Finish` (`Line` · `Glass` · `Optic`), and `Polarity` (`Day` · `Night` · `Auto`).
  - **Three live views:** `Viewport` (dynamic `getViewportTransform()` contain projection with `clampMarker()` so cursors outside `640×360` stay inside the frame, per-cursor RGB PNG markers via `parse_hex_rgb`, and Shift+click **Yield Field**), `2D Map`, and `3D Strata`.
  - **Live operational & event wiring:** Smart-Act / Direct bar (`cursor_id` + `intent`, honest `"ok":false` handling), WebMCP (`tool_name`), live `/control/view` endpoint (for `ViewLayerConfig` synchronization), Ledger **Coherence / PR** cell (`id="pr-cell"`, `id="stat-pr"`, amber alert class when `coherence.collapsed === true`, free capital tooltip), updated evidence tier classification (`EXACT`: `receipt`, `parcel`, `pawl`, `webmcp`, `expect`, `control`; `MODEL`: `conformal`, `sightlines`, `view_layer`, `swarm_step`, `trueing`; `OPEN`: `not_computable` and fallback), and continuous `/events/recent` polling carrying `parcel.acquire`, `parcel.release`, `sightlines`, `view_layer`, and `trueing` events.
- `assets/overlay/*.js` — 9 modular WebGL2/Canvas2D closed-ShadowRoot overlay modules (compacted by `psy_domain.compact_js_module`, 0 unsafe sinks).
- `assets/decks/*` — **Byte-identical** parity (`7/7` assets) with `Psycursis/examples/` Hallmark-polished dual-polarity showcase decks (**Trace Loom** `trace_cinema.html`, **Swarm Playground** `swarm_playground.html`, and **Obstacle Course** `obstacle_course.html`, plus `psycursis_chrome.css`, `psycursis_fx.js`, `psycursis_webgl.js`, `swarm_blackboard.js`), served via `--serve-decks` (0 unsafe DOM sinks, 32 inline SVGs, `0px` overflow across `375–1920px`).

## Automated Ratchet & CI (`pawl-blood`)

- **`pawl.toml`:** `Zero-State-LLC/pawl-blood` (`v0.4.0` / Pawl `0.6.1` schema) configuration defining `[preflight].commands` (`blood check`, `blood test --release`), `[guard].extra_protected` (including `.github/workflows/ci.yml`, `scripts/gates/*.sh`, `pkg/psy_domain/parcel_sightlines.blood`, `pkg/psy_mcp/catalog.blood`, and `pawl.toml`), and five ratchet metrics:
  - `overlay_unsafe_dom_sinks` (`down`, tolerance `0`)
  - `swarmsight_forbidden_ui_labels` (`down`, tolerance `0` — scans both `render_watch_html()` in `pkg/psy_domain/overlay_watch.blood` and every `assets/decks/*.html` deck for `"Mission Control"` and `"Blood"`)
  - `pure_caps_packages` (`up`, tolerance `0`)
  - `mcp_tool_count` (`up`, tolerance `0`)
  - `overlay_bundle_bytes` (`down`, tolerance `16384`)
- **`PAWL_DEBT.md`:** Append-only baseline change log reviewed whenever a ratchet entry is loosened.
- **`scripts/gates/g10_pawl_blood.sh`:** Runs `pawl-blood check --json` (writing `.pawl/last-report.json`) and, off `main`, `pawl-blood guard --base main --replay --json` (writing `.pawl/last-guard.json`). Falls back cleanly to `tomllib` validation with `SKIP` when `pawl-blood` is unavailable locally.
- **`.github/workflows/ci.yml`:** Three blocking jobs triggered on `push` to `main` and `pull_request` (`types: [opened, synchronize, reopened, labeled, unlabeled]` so `pawl-approved` emits a fresh guard event):
  - `blood-gates` — runs `g1_workspace.sh` through `g6_mcp_parity.sh`, `g8_cli_daemon.sh`, and `g9_quality.sh` (`157/157` release tests).
  - `windows-gates` — blocking `windows-latest` build, smoke checks, and `scripts/verify_windows_uia_smoke.ps1`.
  - `pawl-blood-ratchet` — mirrors upstream `Zero-State-LLC/pawl-blood` CI (`llvm-18` / `clang-18` / `lld-18` + pinned `jkindrix/blood` commit `3ceccbd2d0a57d43bf6d45a197fdc90d553eddf2` with SHA-256 verification), builds and unit-tests `pawl-blood`, runs `g10_pawl_blood.sh`, and uploads `.pawl/last-report.json` / `.pawl/last-guard.json` as an artifact.
- **`.github/workflows/release.yml`:** Tag-driven 4-OS release pipeline building SHA256-pinned binaries for `linux-x86_64`, `linux-arm64`, `macos-arm64`, and `windows-x86_64.exe` plus `SHA256SUMS.txt`.

## 2027 CUA Platform & `--guest-agent` Additions (`#15`, `#16`)

- **Pure `caps: []` Domain Modules (`pkg/psy_domain/`):** `spatial_graph.blood` (`@w:e` refs, Foveated Tile planner, settle step, tx batch validator), `seat_fabric.blood` (CoW snapshot/fork/collapse + `/guest/delta` builder), `taint_firewall.blood` (provenance taint, empty-origin allowlist fail-closed, `CapabilityManifest`, pure SHA-256 `ReceiptChain`), `shadow_cascade.blood` (exclusions/redaction, reflex distillation, DAgger SFT/DPO with `chosen != rejected`, 3-tier Cognitive Cascade), and `rooms_colleagues.blood` (`RoomHumanBubble`, multi-bubble deflection, 5s takeover RBAC, `K-of-N` multi-sig, Colleagues, honest `av_pipe_unavailable`).
- **Coordinator & HTTP Wiring (`pkg/psy_coord/coord_platform.blood`, `pkg/psy_mcp/http_server.blood`, `app/psycursis/main.blood`):** `PlatformState` tracks 60s sliding-window rate/fanout counters, `shadow_recording` (`0.985` default SSIM), atomic `export_proof` via `psy_storage`, `dagger_record`, and `swarm_fork(fork_seats=true, seat_id=...)`. Bearer-only routes serve `/rooms/*` (`404` on unknown rooms, registered-role anti-spoofing), `/control/{receipts,colleagues,seats}`, and `--guest-agent` (`/guest/{delta,act}`).
- **Swarmsight Chrome (`pkg/psy_domain/overlay_watch.blood`):** Adds `#rooms-bar`, `#receipt-badge`, spatial thread panel, and 5s takeover/hand-back controls gated on successful connect (`0` unsafe DOM sinks, `0` forbidden UI labels).

See [`GLOSSARY.md`](../GLOSSARY.md), [`CODING_STANDARDS.md`](../CODING_STANDARDS.md), [`docs/adr/`](./adr/), and [`docs/specs/`](./specs/).

## `v9.2.1` Runtime Performance Additions

- **`std.sys.Poll`-backed HTTP/1.1 keep-alive & cached `/watch` HTML (`pkg/psy_net/http.blood`, `pkg/psy_mcp/http_server.blood`, `app/psycursis/main.blood`):** Single server-owned `std.sys.Poller` (`epoll`/`kqueue`/`WSAPoll`) driving `read_http_request_polled` (`MAX_KEEPALIVE_REQS = 128`, 25 ms idle timeout, pipelining-safe, zero sleep delay) plus pre-encoded `watch_html_bytes` built once before the accept loop.
- **Cached playbook count & coherence (`pkg/psy_coord/coord.blood`, `pkg/psy_coord/coord_swarm.blood`):** Eliminates per-call filesystem directory scans and repeated coherence recomputation inside `tool_mission_control_status` (invalidated on `save`, `delete`, and `trace_compile_playbook`).
- **Flat `SweepRect` overlap radar (`pkg/psy_vision/physics.blood`):** Pure `caps: []` `@derive(Copy)` struct sort and simplified y-overlap check cutting `bench_psy_sweep_line_500` from `83.74 µs → 50.43 µs`.
- **Conditional overlay toggle (`pkg/psy_net/cdp.blood`):** `CdpSession.overlay_injected` skips unnecessary `set_overlay_visible(false/true)` CDP round-trips in `capture_screenshot_png` when no overlay has been injected.

## Companion Reference

Maintains bidirectional **v9.2.1** parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) ([PR #42](https://github.com/Zero-State-LLC/Psycursis/pull/42), [PR #47](https://github.com/Zero-State-LLC/Psycursis/pull/47), [PR #48](https://github.com/Zero-State-LLC/Psycursis/pull/48), [PR #52](https://github.com/Zero-State-LLC/Psycursis/pull/52), [PR #53](https://github.com/Zero-State-LLC/Psycursis/pull/53), [PR #54](https://github.com/Zero-State-LLC/Psycursis/pull/54), [PR #55](https://github.com/Zero-State-LLC/Psycursis/pull/55), [PR #39](https://github.com/Zero-State-LLC/Psycursis/pull/39), PR #40 pure desktop sort/lanes planning, PR #41 closed CDP tab fail-fast, and LiveFrames pushed screencast `?after=`/`X-Frame`/`unchanged=204`; paired with [PR #1](https://github.com/Zero-State-LLC/Psycursis-blood/pull/1), [PR #3](https://github.com/Zero-State-LLC/Psycursis-blood/pull/3), [PR #4](https://github.com/Zero-State-LLC/Psycursis-blood/pull/4), [PR #9](https://github.com/Zero-State-LLC/Psycursis-blood/pull/9), [PR #10](https://github.com/Zero-State-LLC/Psycursis-blood/pull/10), [PR #11](https://github.com/Zero-State-LLC/Psycursis-blood/pull/11), and [PR #12](https://github.com/Zero-State-LLC/Psycursis-blood/pull/12)).

## Current Platform Limits

- Zero-dep `std.sys.Net` does not link TLS: `https://` and `wss://` parse cleanly but return `PsyError.unsupported` on direct socket connect.
- Live hardware Win32 `PT_TOUCH` and macOS Quartz native adapters require platform hosts; on headless Linux they honestly report unavailable and fall back to CDP or mock.
- **Windows COM / UI Automation / WGL Boundary (`WindowsDesktopUiaAdapter`):** `pkg/psy_backends/windows_desktop_uia.blood` provides the optional Windows native COM/UIA/DWM adapter wired into `handle_desktop_windows_action` (inside `cursor_batch`, preserving exact `75` MCP tools and `caps: []` purity on `psy_types`, `psy_vision`, and `psy_domain`):
  - **6 modes:** `run` (validated lane DAG via `psy_domain.plan_desktop_window_lanes`), `watch` (read-only polling), `read` (control value extraction with `IsPassword` redaction), `wall` (DWM `DwmGetWindowAttribute` extended-frame bounds layout), `arrange` (`SetWindowPos` + saved prior bounds), and `restore` (`ShowWindow(SW_RESTORE)` + `SetWindowPos`).
  - **PowerShell escaping & injection defense:** `ps_escape_single_quoted` wraps values in single quotes, doubles `'`, neutralizes Unicode single-quote delimiters (`U+2018..U+201B`), encodes `CR`/`LF`/`TAB` as `' + [char]N + '` to keep scripts single-line, and strips NUL / other ASCII control characters.
  - **Safety guards:** `check_uia_element_safety` and `check_uia_step_safety` enforce password (`password_field_blocked`), disabled (`element_disabled`), modal blocker (`modal_blocked`), and destructive (`destructive_blocked`) guards before acting on UIA elements or lane steps.
  - **Live PowerShell dispatch & cross-platform honesty:** On Windows hosts with discoverable PowerShell (`pwsh` / `powershell.exe` / `powershell`), `WindowsDesktopUiaAdapter.execute()` dispatches the escaped script via `std.sys.Process.run_status` with captured `stdout`/`stderr` and timeout, parsed through `parse_powershell_uia_output()` (valid JSON under `"data"` on exit `0`; clean redacted `windows_uia_exec_failed` envelope on non-zero exit, empty stdout, or malformed JSON). On Linux/macOS (non-Windows hosts or when PowerShell/UIA is unavailable), it returns structured `background_unavailable` (`"Windows UI Automation is unavailable on this host"`) and never fakes success.
  - `desktop_sort` (`scan`/`plan`/`apply`/`undo`/`clear`) runs directly on local folders via `std.sys.Fs` with crash-safe journals under `~/.psycursis/desktop/journal`.
- **Closed CDP Tab Fail-Fast & LiveFrames:** `CdpSession` tracks `closed`/`close_reason`, marks itself closed on `Inspector.detached` (`target_closed`) or WebSocket EOF/Close frames, clears cached DOM refs, and fails fast with `"The browser tab was closed"` instead of hanging or routing input to another tab/desktop. `GET /stream/<cid>?after=<seq>` serves pushed `Page.startScreencast` JPEGs with `X-Frame: <seq>` and `Cache-Control: no-store` (using non-blocking `WsClient.recv_text_timeout`), falling back cleanly to screenshots when idle and returning `503` JSON (`no_live_cdp_tab`) when closed.
