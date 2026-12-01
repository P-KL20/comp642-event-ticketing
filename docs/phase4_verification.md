# Phase 4 — FastAPI Integration Verification

**Project:** COMP 642 Online Event and Ticketing System
**Owner:** Brandon
**Verification date:** Nov. 30, 2026
**Environment:** macOS, Docker Compose, Python 3.12.16. Exact versions: `results/evidence/api/server.txt`s
**Branch / PR:** `api_integration`, PR #3
**Status:** Integration implemented and locally verified on macOS;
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

Interactive documentation: `http://127.0.0.1:8000/docs`.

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

**Result: 31 passed.** Evidence: `results/evidence/api/pytest.txt`

Isolation: PostgreSQL and MongoDB `ticketing_api_test`; Redis logical DB 13 (Phone's tests use 14/15), cleared before each test. Main `ticketing` data is never touched.

- `tests/test_api.py` (17): all endpoints, validation, purchase success, rollback on insufficient inventory, reviews.
- `tests/test_cache_trending.py` (14): miss --> hit with identical body, TTL, unknown IDs not cached/counted, views counted on hit and miss, ranking/top-10/limit, invalidation after purchase and review, failed purchase keeps cache, simulated Redis outage for event detail, purchase and trending.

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
- No authentication: `userId` is supplied by the client. Admin endpoints are not implemented
- Reviews do not require a prior purchase; a user may review an event more than once


## 8. Next steps for performance portion

- **Experiment A (no cache):** `app.services.event_detail.build_event_detail(event_id)`
- **Experiment B (cache):** `get_event_detail_cached(event_id)` or `GET /events/{id}`. Warm cache first so timed runs are then hits

