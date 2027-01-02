# Third-Party Notices

`Synorgy` is licensed under the Apache License 2.0 (see [LICENSE](./LICENSE) and [NOTICE](./NOTICE)).

## Pinned Blood Package Dependencies (`package.lock`)

| Package | Source | License | `caps` | Pinned `rev` | `package.lock` Hash |
|---|---|---|---|---|---|
| `inet` | [`adonm/blood-inet`](https://github.com/adonm/blood-inet) | Apache-2.0 | `[]` | `90bcd21bba2a2b78d6f15814ec408ef609c370a9` | `blake3:4f0624e7bfd6ddd14c8f23c2b058d87eb281dcd69bd1a07c84078b4eb851eb72` |
| `bm25` | [`adonm/blood-bm25`](https://github.com/adonm/blood-bm25) | Apache-2.0 | `[]` | `48d41c2d009e4bb7f59224abda11af0fd1e08025` | `blake3:66f85887ccd9da43d9ce7b7ef195646235276c103635dfa0e996f02245fbeea7` |
| `bitmap` | [`anomalyco/blood`](https://github.com/anomalyco/blood) (`pkg/bitmap`, transitive via `bm25`) | Apache-2.0 / MIT | `[]` | `c28f09053cb2fdabfd3bd6ee6aa8222ad3614309` (`v0.0.30`) | `blake3:8e82f79bd3e3570821c5c9a86123cf224414f2e9c7d373b2c42a34643903e0b9` |
| `hnsw` | [`adonm/blood-hnsw`](https://github.com/adonm/blood-hnsw) | Apache-2.0 | `[.Scheduler]` | `7bd304ba85d385d1e160ff39ef82299d65bdde99` | `blake3:c46462f73e5fe5ae6dba7095fee3bde5936a8044ea770775889b18a9be74e8ed` |
| `raft` | [`AnonJon/blood-raft`](https://github.com/AnonJon/blood-raft) (`core`) | MIT | `[]` | `3b460e93e25a41509f4935d1b3924e8d1c649d50` (`v0.2.0`) | `blake3:ac8a21a00917af205d516a18d18698393c5b76769aadbdd4e32ada3431c9aff9` |
| `yamux` | [`AnonJon/blood-yamux`](https://github.com/AnonJon/blood-yamux) (`core`) | MIT | `[]` | `341199ccc72225107a70cfd34cde9787ba595cb0` (`v0.1.0`) | `blake3:40137f696246cf18633f978968d8fefb58860383cfde5270ef68710469b2f4e9` |

## Integrated External Tools (Wave 0, Phase 2, Phase 3 & Phase 4 Adapters)

These projects are invoked as external processes/protocols or CI tooling and are **not** statically linked into the `Synorgy` core binary:

| Project | License | Pinned Ref / Role |
|---|---|---|
| [`context-dot-dev/blood-browser`](https://github.com/context-dot-dev/blood-browser) | MIT | Headless browser server (`serve --cdp --shared --enable-features=WebMCP`) |
| [`Thimorrow/bloodwright`](https://github.com/Thimorrow/bloodwright) | Apache-2.0 | Multi-engine browser automation via NDJSON stdio pipe |
| [`fahmiirsyadk/devour`](https://github.com/fahmiirsyadk/devour) | MIT | Local OTLP/Prometheus observability collector |
| [`Zero-State-LLC/pawl-blood`](https://github.com/Zero-State-LLC/pawl-blood) | Apache-2.0 | CI ratchet & protected-file tamper guard |
| [`0xkernveil/BloodDB`](https://github.com/0xkernveil/BloodDB) | MIT | `v0.8.0` (`341635f144fa0049bc76859ac5d7e3eca64678c3`) — optional branchable versioned DB CLI adapter (`memory_manage branch_*`) |
| [`ribelo/argos`](https://github.com/ribelo/argos) | MIT | `2e6b2188af0c9eba86fdf712c5d9409f7909e9ae` — optional headless Wayland WM & MCP adapter (`bwl` FFI kept external) |
| [`robzilla1738/blood-computer-use`](https://github.com/robzilla1738/blood-computer-use) | MIT | `235c3af9a2e2d3779826f78eca81b601e44259f5` — optional background macOS app control adapter (ObjC FFI kept external) |
| [`ryuzcorp/blade`](https://github.com/ryuzcorp/blade) | Apache-2.0 | `1f50511c74fcb0984b67ef1f69b906da46817cde` — optional durable actor runtime adapter (vendored TLS/HTTP kept external) |
| [`danieljvdm/dracula`](https://github.com/danieljvdm/dracula) | MIT | `8407c638d6681b59e8cb1a14a8643e01f18ed2ee` — optional resumable agent & SQLite checkpoint adapter |
| [`phil65/acp-blood`](https://github.com/phil65/acp-blood) | MIT | `2757dd3a3281d18a458d959872280fa92b3d3bf5` (ACP schema `507bb6e`) — protocol alignment for `session/load` & `session/set_mode` |
| [`jimmystridh/claude-agents-sdk-blood`](https://github.com/jimmystridh/claude-agents-sdk-blood) | MIT | `0b8a24e7a19c1977cd7c9a6e4dc25407e5712813` — `claude`/`claude-code` (`stream-json`) protocol alignment |
| [`jimmystridh/codex-sdk-blood`](https://github.com/jimmystridh/codex-sdk-blood) | Apache-2.0 | `c0bf2235c9e908eaef0aa436e62bb9875a0dd240` — `codex`/`openai-codex` (`app-server`) protocol alignment |
| [`AndreaGriffiths11/blood-mcp`](https://github.com/AndreaGriffiths11/blood-mcp) | MIT | `77536622ac77882fbf6761757a8309004bafe58b` (`v0.3.0`) — external compiler-in-the-loop MCP stdio adapter (`do blood-check`) |
| [`bikinmotion/bloodmotion`](https://github.com/bikinmotion/bloodmotion) | Apache-2.0 | `ab5c14a71664ca69dffcf3104826fb61415edcfa` — optional HTML-to-video proof reel renderer (`do reel`) |
| [`anomalyco/bloodshot`](https://github.com/anomalyco/bloodshot) | MIT | `476b3f0d080f270ed4ce777a562db379837eaa59` — optional code-first visual proof studio (`do reel`) |
| [`orhun/batatui`](https://github.com/orhun/batatui) | MIT | `148b86ce2f21cf4f38402358762f7bb8d625d682` — optional native terminal UI companion (`do tui`) |
| [`CapacityLove/blood-rtc`](https://github.com/CapacityLove/blood-rtc) | MIT | `aae69f6f1c0e54b8350743e010da30780a8ee319` — **opt-in experimental/unaudited** WebRTC adapter (`experimental_unaudited: true`) |
| [`robzilla1738/blood-transfusion`](https://github.com/robzilla1738/blood-transfusion) | MIT | `f24e7a22d3384f22dbf46c682a323a1b9dcabf01` — optional E2E encrypted P2P artifact transfer adapter |
| [`socialitehermit/blood-infer`](https://github.com/socialitehermit/blood-infer) | MIT | `0582b1ed9aab7fe3b2671209164a17766d2d2046` — optional pure-Blood GGUF local inference adapter |
| [`Traves-Theberge/llama.blood`](https://github.com/Traves-Theberge/llama.blood) | MIT | `006ea2e017a6eeb45e277791d14a5c522ef47c84` — optional local LLM inference adapter |
| [`betterleaks/bloodleaks`](https://github.com/betterleaks/bloodleaks) | MIT | `dc634df96746c6b66997cf881f884459c9980f8c` — optional secret scanner adapter (`do scan-secrets`) |
| [`everruns/bashkit`](https://github.com/everruns/bashkit) | MIT | `522ed8df051c12e4f14b4829985df0f543ddd41e` — optional VFS-contained virtual Bash sandbox (`do sandbox-exec`) |

## Clean-Room Protocol Boundary (No Source Copied)

| Project | License | Boundary |
|---|---|---|
| [`juliomatcom/xade-code`](https://github.com/juliomatcom/xade-code) | MITNC-1.0 | Zero source copied. Interoperates only via public ACP NDJSON JSON-RPC 2.0, CLI discovery, and markdown memory import. |
| [`ag-ui-protocol/ag-ui`](https://github.com/ag-ui-protocol/ag-ui) | MIT | Zero source copied. Clean-room AG-UI 1.0 SSE wire bridge implemented in `pkg/psy_domain/ag_ui_pawl.blood`. |

## Policy for Future `blood pkg add` Dependencies

1. Only **`MIT`** and **`Apache-2.0`** repositories are eligible. Repos with `NONE`, `NOASSERTION`, GPL, or non-commercial licenses (`MITNC-1.0`) must never be vendored or linked.
2. Every pinned dependency must specify a commit `rev`, lockfile hash in `package.lock`, and minimal explicit `caps`.
3. Add a row to this file in the same PR that adds the dependency.
