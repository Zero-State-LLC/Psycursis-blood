# Architecture — Psycursis Blood Edition (v9.0.0)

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

## Honest 4-Tier Execution Model

1. **Tier 4 — CDP (`cdp_browser`):** Live Chrome/Chromium/Edge/Electron automation over RFC 6455 WebSocket (`pointer`, `touch`, or `hybrid` mode). Clean screenshots hide `#__psycursis_overlay`.
2. **Tier 2 — Linux X11 MPX (`linux_mpx`):** `xinput` master-pointer management when `DISPLAY` + `xinput` are present.
3. **Tier 3 — OS Multi-Touch (`linux_uinput_touch`):** Opt-in `/dev/uinput` MT Protocol B 24-byte `input_event` frame encoder.
4. **Serialized Fallback (`serialized_fallback`):** Honest fallback with explicit `warning` field whenever no true simultaneous drag backend is active.

## Security Model

- **Header-only Bearer Auth:** HTTP routes (except public `GET /health`) require `Authorization: Bearer <token>` using constant-time comparison; URL query tokens (`?token=`) return `401`.
- **Origin Allowlist & Non-Loopback Guard:** Disallowed `Origin` headers return `403`. Non-loopback HTTP binds refuse to start without `--auth-token` unless explicitly overridden.
- **SSRF, URL & Path Traversal Guards:** `is_url_allowed`, `FleetMesh`, and `AgUiVisualBridge` reject `file:`, `javascript:`, `data:`, and `vbscript:` schemes, embedded `@` credentials, and `\` authority confusion (before any truncation), plus plaintext remote HTTP with Bearer tokens. Static deck serving rejects `..`, `%2e%2e`, `\`, null bytes, and absolute paths. `tool_fleet_manage(register_node)` forwards `auth_token`/`token`, `weight`, `max_browsers`, and `tags` to `mesh_dispatch`.
- **Zero Unsafe DOM Sinks & Profile Guards:** `assets/overlay/*.js`, `assets/decks/*`, `WEBMCP_BOOTSTRAP_JS`, and Hallmark v2.0.0 Wayfind `/watch` HTML/JS (`sloplint`: `0 FAIL, 0 WARN`, zero external CDNs) contain zero `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, or `new Function`. `/control/{act,bubble,command,approve-esc,playbook,webmcp}` enforce `--tool-profile` (`403`), and forged/unknown `Mcp-Session-Id` returns `404`.
- **Secret Redaction & Pre-Alpha Crypto Notice:** `TraceRecorder`, `SessionVault`, `SwarmBlackboard`, and `cdp_extract` redact tokens/keys/passwords. Blood's `std.crypto` is pre-alpha/unaudited per upstream docs; `AuthProfileStore` documents this explicitly.

## Browser-Side Assets & `/watch` Mission Control

- `pkg/psy_domain/overlay_watch.blood` — Self-contained **Hallmark v2.0.0 Wayfind** (`platform` colourway, `app` scope) `/watch` Mission Control UI: daylight cool grey paper, blue-black ink, cobalt live/primary control, amber departure-board numerals, `Viewport` (`640×360` contain projection + per-cursor RGB PNG markers via `parse_hex_rgb`), `2D Map`, `3D Strata`, Smart-Act (`cursor_id` + `intent`, honest `"ok":false` handling), WebMCP (`tool_name`), and continuous `/events/recent` polling.
- `assets/overlay/*.js` — 9 modular WebGL2/Canvas2D closed-ShadowRoot overlay modules (compacted by `psy_domain.compact_js_module`, 0 unsafe sinks).
- `assets/decks/*` — Interactive showcase decks (`obstacle_course.html`, `swarm_playground.html`, `trace_cinema.html`, shared CSS/JS) served via `--serve-decks` (0 unsafe DOM sinks).

## Companion Reference

Maintains parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) (`v8.6.0` + [PR #39](https://github.com/Zero-State-LLC/Psycursis/pull/39)).

## Current Platform Limits

- Zero-dep `std.sys.Net` does not link TLS: `https://` and `wss://` parse cleanly but return `PsyError.unsupported` on direct socket connect.
- Live hardware Win32 `PT_TOUCH` and macOS Quartz native adapters require platform hosts; on headless Linux they honestly report unavailable and fall back to CDP or mock.
