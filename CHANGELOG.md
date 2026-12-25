# Changelog

All notable changes to `Psycursis-blood` are documented in this file.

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
