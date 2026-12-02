# COMP 642 — Phase 5 Verification

## 1. Phase information

- Project: Online Event and Ticketing System
- Component: Redis Performance Experiment and Visualization
- Owner: Phone
- Benchmark execution date: December 1, 2026
- Application baseline: `138d1759a9c245ff8673bbebe5ee74f2d61df68c`
- Benchmark event: 101 — AI and Data Futures Conference
- Measurement layer: Python service layer

## 2. Requirements

The professor requires retrieving the same event without Redis caching and using Redis caching, running each condition at least ten times, reporting minimum, maximum, average, and median latency, creating a simple visualization, and explaining caching performance, appropriate use cases, potential problems, and the selected TTL.

## 3. Implementation

The benchmark is implemented in `scripts/benchmark_cache.py`.

Experiment A retrieves combined PostgreSQL and MongoDB event details using `build_event_detail()` and increments the Redis trending score once.

Experiment B retrieves event details through `get_event_detail_cached()` and verifies that every measured retrieval is a cache HIT.

Both conditions use the same event, equivalent response content, the same timing mechanism, and one trending-score increment per valid retrieval.

The benchmark uses Redis logical database 12 to preserve the application's normal cache and trending data.

The configured cache TTL remains 120 seconds.

## 4. Verification results

| Verification item | Status |
|---|---|
| PostgreSQL connection | PASS |
| MongoDB connection | PASS |
| Redis connection | PASS |
| Selected event exists in PostgreSQL | PASS |
| Selected event content exists in MongoDB | PASS |
| Redis benchmark isolation | PASS |
| Python syntax compilation | PASS |
| Database-path warm-up | PASS |
| Redis-path warm-up | PASS |
| Ten valid uncached measurements | PASS |
| Separate cold-cache MISS recorded | PASS |
| Ten valid warm-cache measurements | PASS |
| Every measured Redis retrieval was a HIT | PASS |
| Equivalent event-detail responses | PASS |
| Correct trending-score increments | PASS |
| Source event details unchanged | PASS |
| Raw CSV contains 20 measurements | PASS |
| Minimum latency independently verified | PASS |
| Maximum latency independently verified | PASS |
| Average latency independently verified | PASS |
| Median latency independently verified | PASS |
| Chart matches raw-data calculations | PASS |
| Chart readability and zero baseline | PASS |
| Benchmark Redis keys cleaned up | PASS |
| Methodology and required explanations documented | PASS |

## 5. Measured results

| Metric | Without Redis caching (ms) | With Redis caching (ms) |
|---|---:|---:|
| Minimum | 4.708372 | 0.194337 |
| Maximum | 4.980071 | 0.321933 |
| Average | 4.877151 | 0.236585 |
| Median | 4.895926 | 0.226759 |

Separate cold-cache MISS latency: 4.968480 ms.

The benchmark verified 28 total trending-score increments, equivalent event-detail content, and an observed TTL of 120 seconds after cache population.

The isolated benchmark Redis database contained zero keys after execution.

## 6. Evidence

Implementation:

- `scripts/benchmark_cache.py`

Benchmark outputs:

- `results/benchmark/cache_timings.csv`
- `results/benchmark/cache_statistics.csv`
- `results/benchmark/cache_comparison.png`
- `results/benchmark/methodology.md`

Verification evidence:

- `results/evidence/performance/environment.txt`
- `results/evidence/performance/benchmark_phone.txt`
- `results/evidence/performance/validation_phone.txt`

## 7. Limitations

The experiment is limited to one synthetic event, ten sequential measured trials per condition, a local development environment, and Python service-layer latency.

The results do not establish production-scale performance, throughput, concurrent-user behavior, or the optimal TTL.

## 8. Technical acceptance

**Status: PASS — Performance experiment implemented, executed, and verified.**

Both experimental conditions were successfully executed. All required statistics were independently verified against the raw measurements, the visualization was inspected, and the methodology documents the observed results and limitations.

The recorded benchmark outputs and verification evidence form part of the project's reproducible technical documentation.