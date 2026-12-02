# Redis Performance Experiment

## 1. Objective

Evaluate the effect of Redis event-detail caching on retrieval latency in the integrated COMP 642 Online Event and Ticketing System.

The experiment retrieves the same event with and without Redis caching, performs ten measurements under each condition, reports minimum, maximum, average, and median latency, and visualizes the comparison.

## 2. Experimental environment

- Experiment date: December 1, 2026
- Operating environment: Windows with Ubuntu 24.04.5 LTS, WSL 2
- Processor: Intel Core i9-13900KF
- Logical processors visible to WSL: 32
- Memory visible to WSL: 7.7 GiB
- Python: 3.12.3
- PostgreSQL: 17.12
- MongoDB: 8.3.17
- Redis: 7.4.12
- Docker Engine: 29.10.1
- Docker Compose: v5.8.1
- Matplotlib: 3.11.2
- Application baseline: `138d1759a9c245ff8673bbebe5ee74f2d61df68c`
- Benchmark implementation: `scripts/benchmark_cache.py`

The application baseline identifies the existing application implementation before the benchmark files were committed.

The recorded environment is available in `results/evidence/performance/environment.txt`.

## 3. Experimental design

The experiment uses event ID 101, AI and Data Futures Conference, from the project's synthetic event dataset.

Both conditions measure Python service-layer latency, return equivalent event-detail content, and include one Redis trending-score increment per valid retrieval.

### Experiment A — Without Redis caching

The benchmark calls `build_event_detail(event_id)` to retrieve structured event information from PostgreSQL and flexible event content from MongoDB.

The combined event detail is returned, and the Redis trending score is incremented once.

Redis event-detail cache retrieval and population are bypassed.

### Experiment B — With Redis caching

The benchmark calls `get_event_detail_cached(event_id)` after populating the event-detail cache.

All ten measured retrievals returned Redis cache HITs and incremented the trending score once per retrieval.

PostgreSQL and MongoDB are not queried during a successful warm-cache hit.

## 4. Measurement procedure

1. Verify the three database connections and the selected event.
2. Use Redis logical database 12 to isolate benchmark data from normal application cache and trending data.
3. Retrieve the expected combined event detail.
4. Perform three database-path warm-up retrievals.
5. Populate the Redis cache and perform three Redis-path warm-up retrievals.
6. Invalidate the selected benchmark cache entry.
7. Perform ten measured retrievals without event-detail caching.
8. Record one separate cold-cache MISS and populate the cache.
9. Perform ten measured warm-cache HIT retrievals.
10. Verify equivalent response content, cache states, TTL, and trending-score increments.
11. Verify that the source event details remain unchanged.
12. Save raw measurements, calculate statistics, and generate the comparison chart.
13. Remove the benchmark's isolated Redis keys.
14. Independently recalculate the required statistics and inspect the visualization.

Elapsed time is measured using Python's `time.perf_counter_ns()` and converted to milliseconds.

Warm-up retrievals and the separately recorded cold-cache request are excluded from the main comparison.

The timed scope includes the retrieval operation and trending-score increment. HTTP networking, HTTP response serialization, validation instrumentation, and chart generation are excluded.

## 5. Results

Each experimental condition contains ten measured trials.

| Metric | Without Redis caching (ms) | With Redis caching (ms) |
|---|---:|---:|
| Minimum | 4.708372 | 0.194337 |
| Maximum | 4.980071 | 0.321933 |
| Average | 4.877151 | 0.236585 |
| Median | 4.895926 | 0.226759 |

Separate cold-cache MISS latency: 4.968480 ms.

The cold-cache request includes source-database retrieval, cache population, and the trending-score increment. It is excluded from the warm-cache statistics.

![Event detail retrieval performance](cache_comparison.png)

Figure: Average event-detail retrieval latency with and without Redis caching, using ten measured trials per condition.

## 6. Discussion

### Why does performance differ?

The measured average retrieval latency was 4.877151 ms without event-detail caching and 0.236585 ms using a warm Redis cache.

All ten measured cached retrievals had lower latency than all ten measured uncached retrievals.

The uncached retrieval path establishes a PostgreSQL connection, queries event and ticket information, retrieves MongoDB content, and assembles the combined result.

A successful warm-cache hit retrieves and decodes the previously assembled event-detail JSON from Redis without repeating the PostgreSQL and MongoDB queries.

Both conditions include one trending-score increment, preserving the application's popularity-counting functionality.

The observed performance difference therefore reflects the reduction in retrieval and response-assembly work in this application's existing service implementation, rather than a direct comparison of the raw storage speeds of the database engines.

### When is caching useful?

Caching is useful when the same event details are frequently requested and constructing the response requires multiple database operations.

Frequently viewed events can benefit from reusing assembled event information while reducing repeated queries to PostgreSQL and MongoDB.

### When can caching create problems?

Caching can return stale information when event metadata, ticket availability, prices, or reviews change.

The integrated application invalidates affected event-cache entries after relevant successful database writes. However, failed invalidation or concurrent cache population may still introduce temporary inconsistency.

PostgreSQL remains authoritative for ticket prices, inventory, orders, and payments. Cached availability is never used to authorize a purchase.

Caching also introduces additional memory usage and application coordination.

### What TTL was selected and why?

The project uses a 120-second TTL as a design compromise between cache reuse and data freshness.

A shorter TTL can reduce stale-data exposure but require more frequent source-database retrieval. A longer TTL can increase cache reuse but allow an outdated entry to remain available longer if invalidation fails.

The 120-second TTL complements write-triggered invalidation and ensures that cached event details eventually expire.

It is a project design decision, not an experimentally optimized value.

## 7. Visualization justification

A bar chart compares quantitative average latency across two discrete experimental conditions.

The chart uses milliseconds, a zero baseline, clearly identified categories, and actual average-latency labels of 4.877 ms and 0.237 ms.

The bar heights represent the measured average values. The minimum, maximum, and median are reported separately in the results table.

This follows the course visualization principles of accurate quantitative encoding and avoiding misleading numerical scales.

## 8. Validation

The successful benchmark and independent validation established:

- Ten valid measured trials in each experimental condition.
- Equivalent returned event-detail content.
- Event-detail cache bypass during Experiment A.
- Ten cache HITs during Experiment B.
- An observed cache TTL of 120 seconds after population.
- One trending-score increment per simulated event view.
- Twenty-eight total trending increments, including warm-up and cold-cache retrievals.
- Unchanged source event details between the initial and final verification reads.
- Correct minimum, maximum, average, and median statistics.
- A readable visualization whose labels match the measured averages.
- Cleanup of the benchmark's isolated Redis keys.

Redis logical database 12 contained zero keys following the benchmark.

Evidence is stored under `results/evidence/performance/`.

## 9. Limitations

The experiment uses one synthetic event, ten sequential measurements per condition, and a local Windows/WSL/Docker development environment.

It measures Python service-layer retrieval latency rather than complete HTTP response time.

The warm-cache comparison excludes initial cache population. The separate cold-cache measurement illustrates the additional work required on a cache miss.

The experiment does not establish concurrent-user performance, production-scale throughput, or an optimal TTL.

The numerical results apply to the tested implementation, environment, and workload.

## 10. Conclusion

The experiment demonstrated a reduction in event-detail retrieval latency from an average of 4.877151 ms without event-detail caching to 0.236585 ms using the warm Redis cache.

The measured improvement supports the use of Redis for frequently requested event details in the tested ticketing application, where successful cache hits avoid repeated source-database retrieval and response assembly.

## 11. Reproduction

From the repository root in Ubuntu WSL:

```bash
source .venv/bin/activate
docker compose up -d
python scripts/check_connections.py
python -m scripts.benchmark_cache
```

The source databases must contain the project's sample event data. Redis logical database 12 must be unused.

Running the benchmark regenerates the timing CSV, statistics CSV, and chart. Preserve the original recorded results before conducting additional runs.

## 12. Evidence and course basis

Benchmark outputs:

- `results/benchmark/cache_timings.csv`
- `results/benchmark/cache_statistics.csv`
- `results/benchmark/cache_comparison.png`

Execution and validation evidence:

- `results/evidence/performance/environment.txt`
- `results/evidence/performance/benchmark_phone.txt`
- `results/evidence/performance/validation_phone.txt`

Course basis:

- COMP 642 Course Project — Performance Experiment.
- COMP 642 Redis lecture.
- COMP 642 Data Visualization, Parts 1 and 2.