"""COMP 642 Phase 5: Redis event-detail caching benchmark.

Run from the repository root:
    python -m scripts.benchmark_cache

Both conditions measure the Python service layer and include
one Redis trending-score increment per event retrieval.

The benchmark uses Redis logical database 12 to preserve
the main application's cache and trending data.
"""

from __future__ import annotations

import csv
import math
import os
import statistics
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict


# ---------------------------------------------------------
# Experiment configuration
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "results" / "benchmark"

EVENT_ID = 101
TRIALS = 10
WARMUP_TRIALS = 3
BENCHMARK_REDIS_DB = 12

CACHE_KEY = f"cache:event:{EVENT_ID}:detail"
TRENDING_KEY = "trending:events"

MODES = ("database", "redis")


def require(condition: bool, message: str) -> None:
    """Stop the experiment if a validation condition fails."""
    if not condition:
        raise RuntimeError(message)


# ---------------------------------------------------------
# Isolate Redis benchmark data before importing the services
# ---------------------------------------------------------

load_dotenv(ROOT / ".env", override=False)

redis_url = os.environ.get("REDIS_URL")

require(
    bool(redis_url),
    "REDIS_URL is missing."
)

redis_parts = urlsplit(redis_url)

require(
    not redis_parts.query,
    "Unexpected Redis URL query parameters. Inspect configuration."
)

os.environ["REDIS_URL"] = urlunsplit(
    redis_parts._replace(
        path=f"/{BENCHMARK_REDIS_DB}"
    )
)


# Import the existing application services after configuring
# the isolated benchmark Redis database.

from app import config
from app.services.event_detail import (
    build_event_detail,
    get_event_detail_cached,
)

from redis_services import (
    increment_event_view,
    invalidate_event_cache,
)

from redis_services.client import get_redis_client


# ---------------------------------------------------------
# Benchmark operations
# ---------------------------------------------------------

def retrieve_without_cache(event_id: int) -> dict:
    """Experiment A: PostgreSQL + MongoDB + trending."""

    detail = build_event_detail(event_id)

    if detail is None:
        raise RuntimeError(
            f"Event {event_id} was not found."
        )

    increment_event_view(event_id)

    return detail


def retrieve_with_cache(
    event_id: int,
) -> tuple[dict | None, str]:
    """Experiment B: existing integrated cache-aside service."""

    return get_event_detail_cached(event_id)


def measure(
    mode: str,
    expected_detail: dict,
    expected_status: str | None = None,
) -> float:
    """Measure one retrieval and validate it outside the timer."""

    client = get_redis_client()

    # Validation instrumentation is outside the timed scope.
    score_before = client.zscore(
        TRENDING_KEY,
        str(EVENT_ID),
    ) or 0

    if mode == "database":
        start = time.perf_counter_ns()

        detail = retrieve_without_cache(EVENT_ID)

        elapsed_ns = time.perf_counter_ns() - start
        cache_status = None

    elif mode == "redis":
        start = time.perf_counter_ns()

        detail, cache_status = retrieve_with_cache(EVENT_ID)

        elapsed_ns = time.perf_counter_ns() - start

    else:
        raise ValueError(f"Unknown mode: {mode}")

    # Convert nanoseconds into milliseconds.
    latency_ms = elapsed_ns / 1_000_000

    # Validate equivalent response content.
    require(
        detail == expected_detail,
        f"{mode}: event detail differs from the source data."
    )

    # Validate the expected cache state.
    if expected_status is not None:
        require(
            cache_status == expected_status,
            f"Expected {expected_status}, received {cache_status}."
        )

    # Uncached retrieval must not populate the event cache.
    if mode == "database":
        require(
            client.exists(CACHE_KEY) == 0,
            "Database-only retrieval unexpectedly populated the cache."
        )

    # Cached retrieval must have a valid expiring cache entry.
    if mode == "redis":
        ttl = client.ttl(CACHE_KEY)

        require(
            0 <= ttl <= config.CACHE_TTL_SECONDS,
            f"Unexpected cache TTL: {ttl}"
        )

    # Both conditions must increment popularity exactly once.
    score_after = client.zscore(
        TRENDING_KEY,
        str(EVENT_ID),
    ) or 0

    require(
        score_after == score_before + 1,
        f"{mode}: expected exactly one trending-score increment."
    )

    require(
        math.isfinite(latency_ms) and latency_ms > 0,
        "Invalid latency measurement."
    )

    return latency_ms


# ---------------------------------------------------------
# Save raw measurements
# ---------------------------------------------------------

def save_timings(rows: list[dict]) -> Path:
    """Write the 20 measured trials to CSV."""

    path = OUTPUT_DIR / "cache_timings.csv"

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "trial",
                "mode",
                "latency_ms",
            ],
        )

        writer.writeheader()
        writer.writerows(rows)

    return path


# ---------------------------------------------------------
# Calculate statistics from the saved raw CSV
# ---------------------------------------------------------

def calculate_statistics(
    timings_path: Path,
) -> dict[str, dict]:

    values = {
        mode: []
        for mode in MODES
    }

    with timings_path.open(
        encoding="utf-8",
        newline="",
    ) as file:

        for row in csv.DictReader(file):
            values[row["mode"]].append(
                float(row["latency_ms"])
            )

    summaries = {}

    for mode in MODES:

        timings = values[mode]

        require(
            len(timings) == TRIALS,
            f"{mode}: incorrect number of measured trials."
        )

        summaries[mode] = {
            "minimum_ms": min(timings),
            "maximum_ms": max(timings),
            "average_ms": statistics.mean(timings),
            "median_ms": statistics.median(timings),
        }

    return summaries


def save_statistics(
    summaries: dict[str, dict],
) -> Path:

    path = OUTPUT_DIR / "cache_statistics.csv"

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "metric",
            "database_ms",
            "redis_ms",
        ])

        for metric in (
            "minimum_ms",
            "maximum_ms",
            "average_ms",
            "median_ms",
        ):
            writer.writerow([
                metric,
                f"{summaries['database'][metric]:.6f}",
                f"{summaries['redis'][metric]:.6f}",
            ])

    return path


# ---------------------------------------------------------
# Generate visualization
# ---------------------------------------------------------

def create_chart(
    summaries: dict[str, dict],
) -> Path:

    # Non-interactive backend allows chart generation in WSL.
    import matplotlib

    matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    labels = [
        "Without Redis caching",
        "With Redis caching",
    ]

    averages = [
        summaries["database"]["average_ms"],
        summaries["redis"]["average_ms"],
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(
        labels,
        averages,
        width=0.55,
        color=["#64748B", "#C44E52"],
    )

    ax.set_title(
        "Event Detail Retrieval Performance",
        fontsize=15,
        fontweight="bold",
        pad=15,
    )

    ax.set_ylabel("Average latency (ms)")

    # A zero baseline preserves the actual differences.
    ax.set_ylim(
        0,
        max(averages) * 1.25,
    )

    ax.bar_label(
        bars,
        labels=[
            f"{value:.3f} ms"
            for value in averages
        ],
        padding=5,
        fontsize=11,
    )

    ax.set_axisbelow(True)

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.25,
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.5,
        0.025,
        (
            f"Event {EVENT_ID} | "
            f"{TRIALS} measured trials per condition | "
            "Python service layer"
        ),
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(
        rect=(0, 0.06, 1, 1)
    )

    path = OUTPUT_DIR / "cache_comparison.png"

    fig.savefig(
        path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    return path


# ---------------------------------------------------------
# Main experiment
# ---------------------------------------------------------

def main() -> None:

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Ensure the source databases are the intended databases.
    require(
        conninfo_to_dict(config.DATABASE_URL).get("dbname")
        == "ticketing",
        "Expected PostgreSQL database 'ticketing'."
    )

    require(
        config.MONGO_DB == "ticketing",
        "Expected MongoDB database 'ticketing'."
    )

    require(
        config.CACHE_TTL_SECONDS == 120,
        "Expected the project's approved 120-second TTL."
    )

    client = get_redis_client()

    require(
        client.connection_pool.connection_kwargs["db"]
        == BENCHMARK_REDIS_DB,
        "Benchmark Redis isolation failed."
    )

    require(
        client.ping(),
        "Redis connection failed."
    )

    require(
        client.dbsize() == 0,
        "Benchmark Redis database is not empty. Inspect it first."
    )

    rows = []

    print("COMP 642 - Phase 5 Performance Experiment")
    print("=" * 55)
    print(f"Event ID: {EVENT_ID}")
    print(f"Measured trials per condition: {TRIALS}")
    print(f"Warm-up trials per condition: {WARMUP_TRIALS}")
    print("Measurement layer: Python service layer")
    print(f"Redis logical database: {BENCHMARK_REDIS_DB}")
    print(f"Cache TTL: {config.CACHE_TTL_SECONDS} seconds")
    print("Both modes include one trending increment.")

    try:

        # Step 1: Retrieve the expected source data.
        expected_detail = build_event_detail(EVENT_ID)

        require(
            expected_detail is not None,
            "Selected event does not exist."
        )

        require(
            expected_detail["eventId"] == EVENT_ID,
            "Incorrect event ID."
        )

        require(
            expected_detail["content"] is not None,
            "MongoDB event content is missing."
        )

        require(
            bool(expected_detail["ticketTypes"]),
            "Selected event has no ticket types."
        )

        print(f"Event title: {expected_detail['title']}")
        print("PASS: Valid combined event detail.")

        # Step 2: Warm up the direct database path.
        print("\nWarming up database retrieval...")

        for _ in range(WARMUP_TRIALS):
            measure(
                "database",
                expected_detail,
            )

        # Step 3: Populate and warm up the Redis path.
        print("Warming up Redis retrieval...")

        measure(
            "redis",
            expected_detail,
            expected_status="MISS",
        )

        for _ in range(WARMUP_TRIALS):
            measure(
                "redis",
                expected_detail,
                expected_status="HIT",
            )

        # Clear only this benchmark event's cache.
        invalidate_event_cache(EVENT_ID)

        require(
            client.exists(CACHE_KEY) == 0,
            "Could not clear benchmark cache."
        )

        print("PASS: Both paths warmed up.")

        # Step 4: Experiment A - without event-detail caching.
        print("\nExperiment A - Without Redis caching")

        for trial in range(1, TRIALS + 1):

            latency = measure(
                "database",
                expected_detail,
            )

            rows.append({
                "trial": trial,
                "mode": "database",
                "latency_ms": f"{latency:.6f}",
            })

            print(
                f"Trial {trial:02d}: "
                f"{latency:.6f} ms"
            )

        # Step 5: Measure one cold-cache request separately.
        print("\nSeparate cold-cache measurement")

        require(
            client.exists(CACHE_KEY) == 0,
            "Cold-cache request requires an absent key."
        )

        cold_latency = measure(
            "redis",
            expected_detail,
            expected_status="MISS",
        )

        print(f"Cold-cache MISS: {cold_latency:.6f} ms")
        print(f"Populated cache TTL: {client.ttl(CACHE_KEY)} s")
        print("Cold-cache latency is excluded from the main statistics.")

        # Step 6: Experiment B - warm Redis cache hits.
        print("\nExperiment B - With Redis caching")

        for trial in range(1, TRIALS + 1):

            latency = measure(
                "redis",
                expected_detail,
                expected_status="HIT",
            )

            rows.append({
                "trial": trial,
                "mode": "redis",
                "latency_ms": f"{latency:.6f}",
            })

            print(
                f"Trial {trial:02d}: "
                f"{latency:.6f} ms | HIT"
            )

        # Step 7: Verify source data remained unchanged.
        require(
            build_event_detail(EVENT_ID) == expected_detail,
            "Source event changed during the experiment."
        )

        require(
            len(rows) == TRIALS * 2,
            "Unexpected number of measured rows."
        )

        # 6 warm-ups + 1 initial population +
        # 20 measured trials + 1 separate cold request.
        expected_views = (
            WARMUP_TRIALS * 2
            + 1
            + TRIALS * 2
            + 1
        )

        actual_views = client.zscore(
            TRENDING_KEY,
            str(EVENT_ID),
        )

        require(
            actual_views == expected_views,
            "Unexpected total trending-score increments."
        )

        print("\nPASS: Equivalent event response content.")
        print("PASS: Experiment A bypassed event-detail caching.")
        print("PASS: All Experiment B trials were cache HITs.")
        print("PASS: Source event remained unchanged.")
        print(f"PASS: {expected_views} valid trending increments.")

        # Step 8: Save the measurements and calculate statistics.
        timings_path = save_timings(rows)

        summaries = calculate_statistics(timings_path)

        statistics_path = save_statistics(summaries)

        chart_path = create_chart(summaries)

        # Step 9: Display the required statistics.
        print("\nPerformance statistics (ms)")
        print("-" * 55)

        print(
            f"{'Metric':<15}"
            f"{'Database':>18}"
            f"{'Redis':>18}"
        )

        for metric in (
            "minimum_ms",
            "maximum_ms",
            "average_ms",
            "median_ms",
        ):
            print(
                f"{metric:<15}"
                f"{summaries['database'][metric]:>18.6f}"
                f"{summaries['redis'][metric]:>18.6f}"
            )

        print("\nGenerated files:")

        for path in (
            timings_path,
            statistics_path,
            chart_path,
        ):
            print(f"  {path.relative_to(ROOT)}")

        print("\nPASS: Benchmark measurements and outputs generated.")

    finally:

        # Delete only the keys owned by this benchmark.
        invalidate_event_cache(EVENT_ID)

        client.zrem(
            TRENDING_KEY,
            str(EVENT_ID),
        )

        print("Benchmark Redis keys cleaned up.")


if __name__ == "__main__":
    main()