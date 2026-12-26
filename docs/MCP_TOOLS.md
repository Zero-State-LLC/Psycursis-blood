# MCP Tools, Resources & Prompts (v9.2.3)

Exact bidirectional surface parity with [Zero-State-LLC/Psycursis](https://github.com/Zero-State-LLC/Psycursis) **v9.2.3**, generated from the single-source registry `pkg/psy_mcp/catalog.blood`:

- **75 annotated tools** (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`)
- **4 profiles:** `core` (**15**), `browser` (**35**), `qa` (**47**), `full` (**75**)
- **14 live resources** (`psycursis://*`)
- **5 workflow prompts**
- **Protocol versions:** `2024-11-05`, `2025-03-26`, `2025-06-18`, `2025-11-25`

## Profile Counts

| Profile | Count | Scope |
|---|---:|---|
| `core` | **15** | Pool lifecycle, moves/clicks/drags/scrolls/typing, batch, parallel drag, leases, trajectory plan, window state |
| `browser` | **35** | `core` + multi-tab/window CDP, snapshot (`default`/`ax_compact`/`webmcp`), navigate, extract, screenshot, forms, contexts, vault, uploads/downloads, mocks, self-healing |
| `qa` | **47** | `browser` + race/chaos QA, WCAG A11y, layout overlap, `cdp_perf_audit`, fault proxy, checkpoints, auth profiles, traces, SSIM matrix |
| `full` | **75** | Default. Adds wormholes, FleetMesh, local fleets, Jev loops, DAG planner, memory, Boids/vision, watchers, playbooks, whiteboard, native overlay |

## 14 MCP Resources

| URI | MIME Type |
|---|---|
| `psycursis://status` | `application/json` |
| `psycursis://capabilities` | `application/json` |
| `psycursis://tuning` | `application/json` |
| `psycursis://trace/latest` | `application/json` |
| `psycursis://blackboard` | `application/json` |
| `psycursis://reflexes` | `application/json` |
| `psycursis://mesh` | `application/json` |
| `psycursis://sketch` | `application/json` |
| `psycursis://playbooks` | `application/json` |
| `psycursis://heatmap` | `application/json` |
| `psycursis://native` | `application/json` |
| `psycursis://memory` | `application/json` |
| `psycursis://dag` | `application/json` |
| `psycursis://watchers` | `application/json` |

## Control, CLI Daemon & Batch Notes

- `cursor_batch` supports a pipelined single-roundtrip fast path for move-only batches (`move_batch_xy`) plus `desktop_sort` (`scan`/`plan`/`apply`/`undo`/`clear` on local folders via `std.sys.Fs` with crash-safe journals) and `desktop_windows` (16-window lane DAG validator/planner returning honest `background_unavailable` for Windows UI Automation on Linux).
- HTTP `POST /control/view` synchronizes `ViewLayerConfig` (`aperture` `0..3`, `finish`, `polarity`), and `GET /stream/<cursor_id>?after=<seq>` serves pushed `Page.startScreencast` JPEGs with `X-Frame: <seq>` (returning `503` on closed tabs).
- **Persistent CLI daemon (`psycursis do`):** `serve`, `status`, `snap`, `click`, `fill`, `annotate`, `extract`, `diff`, `webmcp`, `act`, `stop`.
- **Harness config generator (`--print-config`):** Generates ready-to-paste MCP client configs for 9 harnesses (`claude`, `codex`, `cursor`, `hermes`, etc.).
- **Built-in overlay vs. WebGL2 decks:** Live CDP tabs receive the lightweight `#__psycursis_overlay` DOM layer; the full WebGL2 optical effects live in the 7 showcase deck assets served via `--serve-decks`.

## 5 Workflow Prompts

- `psycursis_quickstart` (`goal?`)
- `parallel_form_fill` (`url`, `fields_hint?`)
- `chaos_qa_audit` (`url`)
- `dag_orchestration` (`objective`)
- `vision_intercept` (`target_hint?`)

## Tool Dispatch Groups

- **Pool & Actions (`pkg/psy_coord/coord_pool_actions.blood`, 15 tools):** `pool_init`, `pool_status`, `pool_capabilities`, `pool_close`, `cursor_move`, `cursor_click`, `cursor_drag`, `cursor_scroll`, `cursor_type`, `cursor_batch`, `cursor_parallel_drag`, `window_state`, `cursor_lease`, `cursor_release`, `cursor_trajectory_plan`.
- **Browser / CDP (`pkg/psy_coord/coord_cdp.blood`, 26 tools):** `cdp_list_tabs`, `cdp_new_tab`, `cdp_close_tab`, `cdp_attach_tabs`, `cdp_navigate`, `cdp_snapshot`, `cdp_press_key`, `cdp_select_option`, `cdp_wait_for`, `cdp_extract`, `cdp_screenshot`, `fill_form_parallel`, `cdp_context_manage`, `cdp_session_vault`, `cdp_upload_files`, `cdp_wait_download`, `cdp_network_capture`, `cdp_network_mock`, `cdp_network_fault`, `cdp_locate_healed`, `cdp_state_checkpoint`, `cdp_hotfix_preview`, `cdp_a11y_audit`, `cdp_layout_audit`, `cdp_perf_audit`, `cdp_windows`.
- **Swarm, QA, Vision, Fleet & Native (`pkg/psy_coord/coord_swarm.blood`, 34 tools):** `host_bridge_status`, `swarm_step`, `swarm_run`, `tuning_set`, `course_benchmark`, `policy_set`, `swarm_resume`, `trace_control`, `swarm_fork`, `swarm_relay`, `qa_race_test`, `qa_chaos_swarm`, `coop_set_human_bubble`, `reflex_manage`, `swarm_command`, `portal_teleport`, `ghost_compare`, `mesh_dispatch`, `fleet_manage`, `blackboard_sketch`, `swarm_matrix`, `playbook_manage`, `mission_control_status`, `native_engine_status`, `swarm_physics_plan`, `vision_diff_hotspots`, `vision_locate_template`, `vision_predict_intercept`, `vision_ssim_diff`, `vision_watch`, `swarm_plan_dag`, `memory_manage`, `overlay_render_frame`, `trace_compile_playbook`.

## v9.2.x Opt-In Math & Runtime Additions (Same 75 Tools)

All four `v9.2.0` math kernels are wired opt-in through existing tool parameters (`mcp_tool_count == 75`):

- **`swarm_fork(split_lease=true, mitosis_bounds={...})`:** Splits the parent `ParcelSeal` into two `MitosisShard` sub-parcels, emits `parcel.release` on collapse, and returns `mitosis_shards` + `merged_seal`.
- **`swarm_physics_plan(mode="nematic", target_spread=..., gamma_n=..., steps=...)` & `swarm_step(coherence_dispersion=true)`:** Runs convex nematic dispersion to break collinear collapse (`PR < 1.25`), returning `dispersion_applied` and `energy`.
- **`swarm_matrix`:** Emits additive `topology_embeddings` (`coords` computed via regularized `diag=0` `nystrom_diag0_embed`).
- **`cursor_trajectory_plan(style="beltrami")`:** Perturbs interior minimum-jerk waypoints with divergence-free 3D ABC flow (`beltrami_abc_3d`) while preserving exact endpoints.
- **Diagnostics & HTTP Parity:** `--doctor` emits `tls_crypto_readiness` (tracking upstream `std.sys.Net` TLS & audited `std.crypto` issue [#8](https://github.com/Zero-State-LLC/Psycursis-blood/issues/8)); `GET /stream/<cursor_id>?after=N&unchanged=204` returns `204 No Content` with `X-Psycursis-Viewport` and `X-Psycursis-Frame-Seq`.

## `v9.2.2` CDP & Docs Fixes

- **`cursor_batch`:** Move-only batches pipeline through `CdpSession.move_batch_xy` in a single WebSocket roundtrip.
- **`cdp_windows(action="spawn")`:** Creates real windows (with optional isolated `Target.createBrowserContext`) and binds `c1..cN` slots, falling back to planned bounds when offline.
- **`vision_predict_intercept`:** Parses nested `roi: {x, y, w, h}`, clamps safely inside image dimensions, and emits `intercept: {x, y}` alongside flat `pred_x`/`pred_y`.
- **`cdp_locate_healed`:** Refreshes live DOM when `elements` is omitted on a live CDP session and accepts `selector`/`text` anchor aliases alongside `css_path`/`label`.

## 2027 CUA Platform & `--guest-agent` Additions (`#15`, `#16`, Same 75 Tools)

All new capabilities attach additively without modifying `pkg/psy_mcp/catalog.blood` (`mcp_tool_count == 75`):

- **`fleet_manage`:** `seat_provision`, `seat_snapshot`, `seat_fork`, `seat_collapse`, `seat_retire`, `seat_list`, `colleague_create`, `colleague_list`, `colleague_assign`, `colleague_inbox`, `colleague_call`.
- **`trace_control`:** `receipts`, `verify_receipts`, `export_proof` (atomic file write when `path` provided), `shadow_start`, `shadow_event` (gated on `shadow_recording`, default `0.985` SSIM), `shadow_stop`, `shadow_distill`, `dagger_record`, `export_dagger`.
- **`policy_set`:** Additive `capability_manifest`, `taint_enforcement` (scopes taint checks only — denied origins, allowlists, and rate/fanout limits stay enforced).
- **`cursor_batch` / `window_state` / `cdp_snapshot` / `swarm_fork` / `swarm_step` / `swarm_command` / `coop_set_human_bubble`:** Additive `mode="tx"`, `on_fail`, `spatial=true`, `vision="foveated"`, `seat_id` + `fork_seats=true`, `cascade_mode`, and `human_id` / `room_id` / `display_name`.
- **Bearer-only HTTP routes (`pkg/psy_mcp/http_server.blood`, `?token=` → `401`):** `GET/POST /rooms`, `POST /rooms/<id>/{presence,thread,takeover,approve}` (`404` on unknown rooms, registered-role anti-spoofing, 5s default takeover TTL), `GET /control/receipts`, `GET/POST /control/colleagues`, `GET/POST /control/seats`, and `--guest-agent` (`GET /guest/delta`, `POST /guest/act`).

Exact parameter schemas for all 75 tools live in `pkg/psy_mcp/catalog.blood` and are emitted directly by `tools/list`.
