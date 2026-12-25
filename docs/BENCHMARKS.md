# Benchmarks — Psycursis Blood Edition (v9.2.1)

All `v9.2.1` numbers below were measured on Linux x86-64 (`AMD RYZEN AI MAX+ 395`, `16C/32T`, `35 GiB` RAM, WSL2; Anomaly Blood `0.0.22`, `--opt 3`).

## `blood bench` (`-O3`, Native Kernel Suite)

| Benchmark | `v9.2.0` Median | **`v9.2.1` Median** | `v9.2.1` p95 | Peak RSS | Change |
|---|---:|---:|---:|---:|---|
| `bench_psy_boids_64c` | `3.99 µs` | **`3.88 µs`** (`3,884 ns`) | `4.08 µs` | `1.8 MiB` | `-2.8%` |
| `bench_psy_min_jerk_32` | — | **`0.277 µs`** (`277 ns`) | `0.309 µs` | `1.8 MiB` | — |
| `bench_psy_sweep_line_500` | `83.74 µs` | **`50.43 µs`** (`50,426 ns`) | `61.49 µs` | `1.8 MiB` | **`1.66× faster`** *(flat `SweepRect`)* |
| `bench_psy_frame_diff_320x180` | `117.7 µs` | **`123.8 µs`** (`123,795 ns`) | `138.4 µs` | `2.5 MiB` | — |
| `bench_psy_ssim_dhash_320x180` | `224.0 µs` | **`198.0 µs`** (`197,955 ns`) | `230.6 µs` | `2.0 MiB` | **`-11.6%`** |
| `bench_psy_png_roundtrip` (64×64 RGB) | — | **`72.76 µs`** (`72,759 ns`) | `91.97 µs` | `2.5 MiB` | — |

## `v9.2.0` → `v9.2.1` Before/After (Blood Runtime)

| Metric | `v9.2.0` | **`v9.2.1`** | Change |
|---|---:|---:|---|
| MCP stdio throughput (500 calls) | `7,653 ops/s` | **`9,986 ops/s`** | **`+30.5%`** |
| `mission_control_status` (MCP) | `0.240 ms` | **`0.085 ms`** | **`2.82× faster`** *(cached playbooks/coherence)* |
| `GET /health` (per-req) | `4,923 req/s` (`0.192 ms`) | `4,906 req/s` (**`0.137 ms`**) | **`-28.6%` median latency** |
| `GET /watch` (121.8 KB, per-req) | `4,128 req/s` (`0.224 ms`) | **`4,941 req/s` (`0.149 ms`)** | **`+19.7%` req/s, `-33.5%` latency** |
| `GET /stream?unchanged=204` | `4,429 req/s` (`0.210 ms`) | **`4,463 req/s` (`0.169 ms`)** | **`-19.5%` latency** |
| `POST /mcp` (per-req) | `2,901 req/s` (`0.338 ms`) | **`3,529 req/s` (`0.208 ms`)** | **`+21.7%` req/s, `-38.5%` latency** |
| `POST /mcp` (HTTP/1.1 keep-alive, 300 reqs) | *n/a (closed per req)* | **`3,813 req/s`** (`0.158 ms` min, `0.238 ms` med) | **`+31.4%` vs `v9.2.0`** (`std.sys.Poll`) |
| HTTP RSS after load | `4,608 KB` | **`4,352 KB`** | **`-5.6%`** |

## Head-to-Head `v9.2.1` vs `Psycursis` (Python+Rust)

| Metric | `Psycursis-blood` v9.2.1 | `Psycursis` v9.2.1 (Python+Rust) |
|---|---:|---:|
| Cold `--version` / RSS | **`2.2 ms`** (`2.8 MB`) | `119.3 ms` (`24.1 MB`) |
| Cold `--doctor` | **`27.8 ms`** (`4.1 MB`) | `190.9 ms` (`34.9 MB`) |
| `boids_64c` | **`3.88 µs`** *(native)* | `44.9 µs` *(ctypes FFI)* |
| `min_jerk_32` | **`0.277 µs`** *(native)* | `20.7 µs` *(ctypes FFI)* |
| `sweep_line_500` | **`50.43 µs`** *(native)* | `193.1 µs` *(ctypes FFI)* |
| `ssim_dhash_320x180` | **`198.0 µs`** *(native)* | `204.6 µs` *(ctypes FFI)* |
| MCP stdio (500 calls) | **`9,986 ops/s`** (`0` errors) | `1,400 ops/s` (`0` errors) |
| `GET /watch` (122–127 KB) | **`4,941 req/s`** (`0.149 ms`) | `2,878 req/s` (`0.323 ms`) |
| `POST /mcp` (per-req / keep-alive) | **`3,529` / `3,813 req/s`** | `2,570 req/s` |

## Prebuilt `v9.2.1` Release Binaries (GitHub Releases, 0 Runtime Deps)

| Target | Asset | Size |
|---|---|---:|
| Linux x86-64 | `psycursis-blood-linux-x86_64` | `3,306,168 B` (`3.31 MB`) |
| Linux ARM64 | `psycursis-blood-linux-arm64` | `2,907,776 B` (`2.91 MB`) |
| macOS ARM64 | `psycursis-blood-macos-arm64` | `3,086,952 B` (`3.09 MB`) |
| Windows x86-64 | `psycursis-blood-windows-x86_64.exe` | `3,556,352 B` (`3.56 MB`) |
| Checksums | `SHA256SUMS.txt` | `384 B` |

## End-to-End Gate Timings

| Gate | Duration | Scope |
|---|---:|---|
| `G6-mcp-75-parity` | **0.7 s** | Build + stdio profiles (15/35/47/75) + execution + HTTP/Bearer/Mcp-Session-Id |
| `G7-live-chromium-e2e` | **3.4 s** | Build + Playwright Chromium 159 launch + 13 live CDP tool calls (`expect` verified) |
| `G8-cli-daemon-harness` | **0.7 s** | Build + `--version`, `--doctor`, capabilities, 9 configs, `bench`, `overlay-probe`, `do serve/status/stop` |

*Note: Replacing the initial 1 ms nonblocking sleep poll with OS-native `std.sys.Poll` (`epoll`/`kqueue`/`WSAPoll`) eliminated idle polling delay on both persistent keep-alive and single-request HTTP/1.1 clients.*
