# AGENTS.md — Psycursis (Native Edition)

Rules and commands for AI agents working in `Psycursis-blood`. `VERSION` is the single source of truth for the release number.

## Hard Invariants

1. **Zero external runtime dependencies:** Only Blood `std` + `cli` + `bind`. No third-party runtime packages.
2. **Capability isolation:** Keep `caps: []` on `pkg/psy_types`, `pkg/psy_vision`, and `pkg/psy_domain`. Never add I/O or `std.os.Libc` to pure packages.
3. **Exact MCP parity:** Keep exactly **75 annotated tools** (`core: 15`, `browser: 35`, `qa: 47`, `full: 75`), **14 resources**, and **5 prompts** matching `pkg/psy_mcp/catalog.blood`.
4. **Zero unsafe DOM sinks, Swarmsight `/watch`, & Bearer-only auth:** Keep `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, and `new Function` at `0` in `assets/overlay/*.js`, `assets/decks/*`, `WEBMCP_BOOTSTRAP_JS`, and `render_watch_html()` (dual-polarity **Swarmsight**, zero `"Mission Control"` or `"Blood"` in rendered UI HTML/JS/CSS, zero external CDNs). Never accept auth tokens in URL query strings.
5. **Clean stdio framing & strict CLI:** Only NDJSON JSON-RPC 2.0 goes to stdout in stdio mode; diagnostics go to stderr. Unknown CLI flags must exit `2` rather than swallowing subsequent flags.
6. **Single version source:** Keep `VERSION`, every `package.blood`, and `psy_types.VERSION` synchronized with `VERSION`.
7. **Linear resource hygiene:** `CdpSession`, `WsClient`, `Coordinator`, `ParcelSeal`, and `MitosisShard` are `linear struct`s — always consume/close explicitly on exit/overwrite.
8. **Security caveat:** Blood's `std.crypto` is pre-alpha/unaudited per upstream docs; keep that caveat documented whenever referencing `AuthProfileStore`.

## Verification Commands

```bash
export PATH="$HOME/.blood/bin:$HOME/.local/bin:$PATH"
blood check
blood test --release
blood lint
blood build psycursis.main --opt 3 -o /tmp/psycursis-release

# Looper & pawl-blood gates
node ~/.gemini/config/plugins/looper/skills/looper/scripts/looper.mjs status
sh scripts/gates/g1_workspace.sh
sh scripts/gates/g2_vision.sh
sh scripts/gates/g3_domain.sh
sh scripts/gates/g4_storage.sh
sh scripts/gates/g5_net.sh
sh scripts/gates/g6_mcp_parity.sh
sh scripts/gates/g7_live_chromium.sh
sh scripts/gates/g8_cli_daemon.sh
sh scripts/gates/g9_quality.sh
sh scripts/gates/g10_pawl_blood.sh
```

## Context Pointers

- **Domain vocabulary (read when naming or reviewing concepts):** [`GLOSSARY.md`](./GLOSSARY.md)
- **Engineering standards & tight feedback loop:** [`CODING_STANDARDS.md`](./CODING_STANDARDS.md)
- **Architectural decisions:** [`docs/adr/`](./docs/adr/)
- **Feature specifications:** [`docs/specs/`](./docs/specs/)
