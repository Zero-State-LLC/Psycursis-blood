# Coding Standards — Psycursis (Native Edition)

Authoritative engineering standards for `Psycursis-blood`. Read `GLOSSARY.md` for domain vocabulary and `docs/adr/` for architectural decisions.

## Core Design Discipline

- **Deep modules at clean seams:** Keep a small **interface** hiding substantial **implementation**. Introduce a **seam** only when at least two **adapters** exist (production + deterministic in-memory test adapter).
- **Zero external dependencies:** Use only `std`, `cli`, and `bind`.
- **Compile-time capability isolation:** Keep `caps: []` on `pkg/psy_types`, `pkg/psy_vision`, and `pkg/psy_domain`. Put filesystem, network, clock, random, and process effects strictly inside `pkg/psy_storage`, `pkg/psy_net`, `pkg/psy_backends`, `pkg/psy_coord`, and `pkg/psy_mcp`.
- **Linear resource hygiene:** Consume or close every `linear struct` (`WsClient`, `CdpSession`, `Coordinator`, `ParcelSeal`, `MitosisShard`) explicitly on exit, error, and overwrite paths.
- **Exact MCP surface & protected files:** Preserve `pkg/psy_mcp/catalog.blood` (75 annotated tools, 14 resources, 5 prompts), `pkg/psy_domain/parcel_sightlines.blood`, `pawl.toml`, `.github/workflows/ci.yml`, and `scripts/gates/*.sh`. Add new behavior via additive `action=`/`mode=` dispatch and HTTP routes.
- **Single version source:** Keep `VERSION` authoritative and synced with `package.blood` manifests and `pkg/psy_types/version.blood`.
- **Safe UI & Bearer auth:** Maintain zero unsafe DOM sinks (`innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `new Function`), zero external CDNs, and zero forbidden UI labels (`Mission Control`, `Blood`) in `pkg/psy_domain/overlay_watch.blood`, `assets/overlay/*.js`, and `assets/decks/*`. Accept auth tokens via `Authorization: Bearer` headers only.
- **Crypto caveat:** Document that `std.crypto` is pre-alpha/unaudited wherever `AuthProfileStore` or encrypted storage is referenced.

## Testing & TDD Loop

- **Red → Green vertical slices:** Write one failing test at a public **seam** first, confirm it fails, then implement the minimal code to pass.
- **Deterministic pure tests:** Test `caps: []` modules with literal expected values and explicit seeds — zero I/O or ambient randomness.

## Tight Feedback Commands

```bash
export PATH="$HOME/.blood/bin:$HOME/.local/bin:$PATH"
blood check
blood test pkg/psy_domain
blood test --release
sh scripts/gates/g1_workspace.sh
sh scripts/gates/g3_domain.sh
```

Optional native pre-commit hook (zero external deps):

```bash
git config core.hooksPath .githooks
```

## Review Smell Baseline

During `code-review`, flag these Fowler heuristics as judgement calls (repo standards override): Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest.
