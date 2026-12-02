# Phase 4 — FastAPI Integration Verification

**Project:** COMP 642 Online Event and Ticketing System
**Owner:** Brandon
**Verification date:** Nov. 30, 2026
**Environment:** macOS, Docker Compose, Python 3.12.16. Exact versions: `results/evidence/api/server.txt`s
**Branch / PR:** `api_integration` (PR #3 merged; admin endpoints in a follow-up PR)
**Status:** Integration implemented and locally verified on macOS (46/46 tests);
Independent rerun by on WSL could be helpful

## 1. Scope

Implements project "Application Integration" section: 
a REST API (FastAPI) connecting PostgreSQL, MongoDB and Redis, including the required operation that uses all three databases. 
Uses Phone's `purchase_tickets()` and `redis_services` directly; no logic is duplicated

## 2. Endpoints

| Method | Endpoint | Databases | Purpose |
|---|---|---|---|
| GET | `/events` (`?category=`, `?venueId=`) | PostgreSQL | Browse published events |
| GET | `/events/{id}` | **Redis + PostgreSQL + MongoDB** | Event detail (cached), counts a trending view |
| GET | `/events/{id}/content` | MongoDB | Flexible event content |
| POST | `/events/{id}/reviews` | PostgreSQL → MongoDB → Redis | Add review, invalidate cache |
| POST | `/users` | PostgreSQL | Create account |
| GET | `/users/{id}/orders` | PostgreSQL | Order history |
| POST | `/orders` | PostgreSQL → Redis | Purchase (SQL transaction), invalidate cache |
| GET | `/trending` (`?limit=`, max 10) | Redis + PostgreSQL | Top 10 trending events |
| POST | `/admin/events` | PostgreSQL | Create event (default status `draft`) |
| PATCH | `/admin/events/{id}` | PostgreSQL → Redis | Update title, venue, start time, status; invalidate cache |
| POST | `/admin/events/{id}/ticket-types` | PostgreSQL → Redis | Add ticket type (`sold_count` 0); invalidate cache |
| PATCH | `/admin/ticket-types/{id}` | PostgreSQL → Redis | Update name, price, capacity (never below sold); invalidate cache |
| GET | `/admin/events/{id}/inventory` | PostgreSQL | Remaining inventory per ticket type (SQL Query 4) |
| GET | `/admin/sales` (`?minRevenue=`) | PostgreSQL | Tickets sold and revenue per event (Queries 3, 5, 7) |
| GET | `/admin/analytics` | PostgreSQL + Redis | Monthly revenue (Q8), top customers (Q6), most viewed events |

Interactive documentation: `http://127.0.0.1:8000/docs`.

Admin endpoints implement the administrator capabilities in the Application Scenario. 
Event `category` is not editable because MongoDB `eventType` must match it, and `sold_count` is changed only by purchases.

## 3. Cross-database operation: `GET /events/{id}`

1. Check Redis `cache:event:{id}:detail`.
2. **Hit:** return the cached combined response.
3. **Miss:** read event, venue and ticket availability from PostgreSQL and flexible content from MongoDB (`build_event_detail`), combine them, and store the result with `SET EX` (TTL `CACHE_TTL_SECONDS`, default 120 s).
4. On both hit and miss, increment `trending:events` for the event.
5. Return the response with header `X-Cache: HIT | MISS | BYPASS`.

Hit and miss return identical bodies. The trending score is exposed through `/trending`, not embedded in the cached body

## 4. Consistency rules implemented

| Rule (contract) | Implementation |
|---|---|
| Invalidate after committed purchase | `POST /orders` invalidates only after `purchase_tickets()` returns (SQL COMMIT done) |
| Invalidate after review write | `POST /events/{id}/reviews` invalidates after the MongoDB `$push` succeeds |
| Invalidate after event/ticket-type change | Admin PATCH/POST invalidate only after the PostgreSQL statement commits (contract invariant 4) |
| Unknown IDs never cached or counted | 404 returned before any cache write or trending increment |
| Cache never authorizes purchases | Purchases read prices/inventory from PostgreSQL with row locks |

**Redis outage behavior**

| Operation | Behavior |
|---|---|
| `GET /events/{id}` | Falls back to PostgreSQL + MongoDB, `X-Cache: BYPASS`, no view counted |
| `POST /orders`, reviews | Write succeeds; failed invalidation leaves a stale copy for at most one TTL |
| `GET /trending` | `503` (ranking only exists in Redis) |

**Purchase error mapping:** `invalid_user`, `invalid_event` --> 404; `invalid_items`, `invalid_ticket_type` → 422; `insufficient_inventory` --> 409; `database_error` --> 500.

## 5. Automated tests

```bash
bash scripts/reset_api_test_db.sh
python -m pytest -v tests
```

**Result: 46 passed.** Evidence: `results/evidence/api/pytest.txt`

Isolation: PostgreSQL and MongoDB `ticketing_api_test`; Redis logical DB 13 (Phone's tests use 14/15), cleared before each test. Main `ticketing` data is never touched.

- `tests/test_api.py` (17): all endpoints, validation, purchase success, rollback on insufficient inventory, reviews.
- `tests/test_cache_trending.py` (14): miss --> hit with identical body, TTL, unknown IDs not cached/counted, views counted on hit and miss, ranking/top-10/limit, invalidation after purchase and review, failed purchase keeps cache, simulated Redis outage for event detail, purchase and trending.
- `tests/test_admin.py` (15): event and ticket-type create/update, validation and conflicts (duplicate ID/name, unknown venue, capacity below sold, non-editable fields), cache invalidation after each admin write, new events with no MongoDB content (`content: null`), inventory, sales threshold, analytics consistency with sales, analytics when Redis is unavailable.


## 6. Demonstration

```bash
bash scripts/api_cache_demo.sh # requires uvicorn to be running
```

Shows cache miss --> database retrieval --> cache population (TTL) --> cache hit, trending increments, and a nonexistent event not cached or counted. 
Evidence: `results/evidence/api/cache_demo.txt`

## 7. Limitations

- PostgreSQL, MongoDB and Redis do not share one ACID transaction. Stale-cache windows: (a) Redis unavailable during invalidation; (b) a read that started before a purchase commits can re-cache pre-purchase data just after invalidation. Both are bounded by the TTL
- Displayed availability can be up to one TTL old; purchases are always validated in PostgreSQL.
- Trending is cumulative since Redis was reset, counts every request (no per-user deduplication), and is lost if Redis data is lost.
- No production authentication or role-based access control is implemented. Administrator endpoints are available for the local classroom demonstration.
- Newly created events can initially have no MongoDB content document. Their event details return `content: null`.
- Reviews do not require a prior purchase; a user may review an event more than once

## 8. Next steps for performance portion

Both experiments will measure the Python service layer using the same event and equivalent response content.

- Experiment A (without event-detail caching): Call `build_event_detail(event_id)` to retrieve PostgreSQL and MongoDB data, followed by `increment_event_view(event_id)`.

- Experiment B (with event-detail caching): Warm the Redis cache before measurement and call `get_event_detail_cached(event_id)`. Every measured request must be a cache HIT.

Both conditions include one trending-score increment per valid event retrieval.

Run each experiment at least 10 times and report minimum, maximum, average, and median latency in milliseconds. Create a visualization comparing the results.

## 9. Independent final verification on Windows / Ubuntu WSL

- Verification date: [actual date]
- Verified Git commit: [actual commit hash]
- Environment: Windows, Ubuntu WSL 2, Docker Compose, Python 3.12.3
- PostgreSQL, MongoDB and Redis connection checks: PASS
- Phase 1/2 baseline integration audit: PASS
- Automated API tests: 46 passed
- User-facing API tests: 17 passed
- Redis cache and trending tests: 14 passed
- Administrator API tests: 15 passed
- Live API verification: PASS
- Cache miss, population, TTL and hit demonstration: PASS
- Trending score increment: PASS
- Unknown event handling: PASS

### Test database preparation

The original API reset script requires host-installed mongosh. On Ubuntu WSL, the PostgreSQL and MongoDB API test databases were prepared using Docker commands instead. The main development databases were preserved.

### Evidence

- `results/evidence/api/pytest_phone_phase4_final.txt`
- `results/evidence/api/cache_demo_phone_phase4_final.txt`

### Phase 4 acceptance

The required user-facing and administrator capabilities are implemented. The application connects PostgreSQL, MongoDB and Redis, and the required cross-database event-detail operation has been demonstrated.

Phase 4 is complete for the course project scope. Phase 5 performance experimentation may proceed.