# Benchmarks — Psycursis Blood Edition (v9.0.0)

All Blood numbers below were measured directly on this Linux x86-64 host (Blood `0.0.22`, LLVM/Clang `23.1.8`, `--opt 3`). Historical Psycursis v8.6.0 Rust `abi=800` numbers are quoted verbatim from the prior baseline for reference (v9.0.0 Rust preserves `abi=800` with additive Kerr/Beltrami/coherence exports).

## `blood bench pkg/psy_vision -k psy_ --samples 10 --warmup-ms 25 --min-ms 40` (`-O3`)

| Benchmark | Blood v9.0.0 Median | Blood p95 | Peak RSS | v8.6.0 Rust `abi=800` Ref |
|---|---:|---:|---:|---:|
| `bench_psy_boids_64c` | **3.34 µs** (`3,342.2 ns`) | 3.62 µs | 1.8 MiB | 7.02 µs (`psy_plan_swarm_step`) |
| `bench_psy_min_jerk_32` | **0.109 µs** (`108.5 ns`) | 0.121 µs | 1.8 MiB | 26.63 µs (includes Python `ctypes` call) |
| `bench_psy_sweep_line_500` | **49.33 µs** (`49,333 ns`) | 68.78 µs | 1.8 MiB | 12.76 µs |
| `bench_psy_frame_diff_320x180` | **122.47 µs** (`122,472 ns`) | 144.52 µs | 2.3 MiB | 83.81 µs |
| `bench_psy_ssim_dhash_320x180` | **200.19 µs** (`200,192 ns`) | 215.90 µs | 2.0 MiB | 196.55 µs |
| `bench_psy_png_roundtrip` (64×64 RGB) | **75.13 µs** (`75,126 ns`) | 83.43 µs | 2.5 MiB | — |

## Release Binary (`psycursis --opt 3`)

- Binary path: `/tmp/psycursis-release`
- Binary size: **2.63 MiB** (`2,756,480` bytes / `2.76 MB`, single self-contained executable; 0 runtime deps)
- `psycursis bench` JSON output:
  ```json
  {"version":"9.0.0","abi":900,"benchmarks":{"boids_64c_us":4,"sweep_line_500_us":77,"frame_diff_320x180_us":256,"ssim_dhash_320x180_us":294,"ssim_score":0.9806578949414099,"min_jerk_32_us":0,"png_roundtrip_64x64_us":98,"png_bytes":135}}
  ```

## End-to-End Gate Timings

| Gate | Duration | Scope |
|---|---:|---|
| `G6-mcp-75-parity` | **0.7 s** | Build + stdio profiles (15/35/47/75) + execution + HTTP/Bearer/Mcp-Session-Id |
| `G7-live-chromium-e2e` | **3.4 s** | Build + Playwright Chromium 159 launch + 13 live CDP tool calls (`expect` verified) |
| `G8-cli-daemon-harness` | **0.7 s** | Build + `--version`, `--doctor`, capabilities, 9 configs, `bench`, `overlay-probe`, `do serve/status/stop` |

*Notes: `blood bench` measures pure Blood kernel calls without Python/ctypes overhead, which accounts for most of the `min_jerk_32` difference. `sweep_line_500` and `frame_diff_320x180` are good future optimization candidates using `@derive(std.SoA)` or `std.simd`.*
