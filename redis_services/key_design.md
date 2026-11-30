# Phase 3 — Redis key design and trade-offs

## Provenance
- **Professor requirement:** expiring event cache, misses/population/hits, sorted-set popularity ranking, top 10.
- **Approved team contract:** `cache:event:{id}:detail`, `trending:events`, default 120 s TTL, public helper signatures.
- **Implementation choice:** JSON string cache-aside; sorted set with atomic +1 updates and no expiration.

## Keys
| Pattern | Redis type | Value | TTL |
|---|---|---|---|
| `cache:event:{id}:detail` | String | API-ready assembled JSON | 120 s default, set atomically with `SET EX` |
| `trending:events` | Sorted set | event ID string → integer-valued views | None |

Cache fields use `eventId` to match PostgreSQL IDs. PostgreSQL is authoritative for inventory, orders, payments and prices; MongoDB for flexible event content. Redis is a disposable derived read cache and an in-memory view count, not a substitute for SQL transactions.

## API contracts
- `get_cached_event(event_id) -> dict | None`: null means cache miss.
- `set_cached_event(event_id, event_payload, ttl_seconds=120) -> None`: `eventId` must match and body must be JSON-serializable.
- `invalidate_event_cache(event_id) -> None`: delete only one event's cache key.
- `increment_event_view(event_id) -> float`: atomic score +1; **caller must first validate the event exists**.
- `top_trending(limit=10) -> list[dict]`: `[{'eventId': 103, 'views': 3}, ...]`, highest first. Equal-score items use Redis's reverse lexicographic member order.

The package loads `REDIS_URL` lazily from `.env`, without overriding an already defined environment value. `CACHE_TTL_SECONDS=120` in `.env` documents the default; the Phase 4 caller must pass a nondefault TTL explicitly if that setting changes. The helper default is 120 per approved contract.

## Integration handoff to Brandon (Phase 4)
1. For `GET /events/{id}`, try the cache. If absent, read PostgreSQL + MongoDB, construct the agreed response, store it, and return it. After a successful valid view on EITHER path, increment the trending score exactly once. Never increment unknown IDs or failed event responses.
2. For `GET /trending`, fetch `top_trending(10)` and enrich names/titles from PostgreSQL. This gives **cumulative since reset** views, not recent-window trending.
3. After a **committed** purchase, a successful review update, or any event/ticket detail change, invalidate the affected key.
4. Never use cached price or inventory to authorize purchases. SQL transaction logic remains in `purchase/service.py`.
5. Test Redis failures: a cache outage is not supposed to corrupt a committed PostgreSQL order. If source-only fallback is implemented, test it before claiming availability.
6. Because Redis/PostgreSQL/MongoDB do not share one ACID transaction, a small stale-cache window may occur if invalidation fails or races with concurrent cache population. TTL bounds the stale lifespan, but does not guarantee instant consistency.

## Known limitations
- Single Redis instance; no high-availability or persistence guarantees shown here.
- Expiring cache may be stale until invalidated or TTL expires.
- Sorted-set counters can reset on data loss/restart because persistence isn't configured in the provided Compose file; no windowing, unique-user counting, or time-based decay.
- `ZINCRBY` is atomic for a single Redis operation, but is not an exactly-once event-view mechanism; API retries can legitimately increment again.
- Phase 3 standalone demo uses a **fixture**, not live source retrieval. Actual database retrieval and integrated invalidation are Phase 4 responsibilities.

## Safe testing
- Demo uses Redis logical DB 14, tests use DB 15. They abort if those databases are not empty.
- Neither script calls `FLUSHDB`, `FLUSHALL`, or wipes the project databases.
- Demo and tests remove only their own named keys on cleanup.