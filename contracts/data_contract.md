# COMP 642 Shared Data and API Contract — Approved

**Source of requirements:** Professor's *Project Start*, plus team *Project Execution Plan*. Values below are **team decisions**, not professor-mandated field names except `event_content`.

## Ownership and source of truth

| Component | Owner | Authoritative information |
|---|---|---|
| PostgreSQL | Phone | Users, events (catalog, title, category, venue, status), ticket types/prices/inventory, orders, payments |
| MongoDB | Brandon | Optional event description, tags, speakers, schedule, performers, genres, and reviews |
| Redis | Phone | Expiring assembled-event cache and cumulative (since reset) trending scores, NOT purchases/inventory |
| FastAPI | Brandon | HTTP routes/orchestration; calls purchase and Redis helper modules |

No actual payment gateway is used. The payment is simulated.

## Canonical naming and types

- PostgreSQL DB: `ticketing`, table PK: `events.event_id` (positive integer).
- MongoDB DB: `ticketing`, collection `event_content`; `eventId` is a **numeric integer** matching an actual `events.event_id`.
- Redis cache key: `cache:event:{id}:detail` (JSON string; default TTL `120` seconds).
- Redis popularity sorted set key: `trending:events` (member = event ID as a decimal string; score = valid views).
- API: `GET /events/{id}` (other routes developed in Phase 4).
- Times persisted in UTC; ISO 8601 UTC strings in API response, e.g. `2026-12-05T18:00:00Z`.
- SQL money: `NUMERIC(10,2)`; API money: strings with 2 decimals, e.g. `"50.00"`.
- Categories: `conference`, `concert`, `sporting_event`, `university_event`, `workshop`, `community_event`.
- Event status: `draft`, `published`, `cancelled`, `completed`.
- Order status: `pending`, `paid`, `cancelled`.
- Payment status: `pending`, `succeeded`, `failed`, `refunded`.
- SQL event IDs and categories are fixed by `seed_event_ids.json`; actual title/venue/time are written in Phase 1 seed data.

## Suggested event detail response (schema shape, illustrative synthetic values)

```json
{
  "eventId": 101,
  "title": "Example Conference",
  "category": "conference",
  "status": "published",
  "startTime": "2026-12-05T18:00:00Z",
  "venue": {"venueId": 1, "name": "Example Hall"},
  "ticketTypes": [
    {"ticketTypeId": 11, "name": "General Admission", "price": "50.00", "available": 80}
  ],
  "content": {"description": "Example only", "tags": ["AI"], "speakers": [], "schedule": [], "reviews": []}
}
```

The shape is a **team proposal**, not an implemented result. MongoDB may have event-type-specific fields (`performers`, `genres`, `ageRestriction`). Retain them inside `content` when present. On cache hit and miss, return equivalent bodies. Trending score is accessed through `/trending`, rather than embedding a rapidly changing score inside the cached body.

## Proposed service boundaries (implement/test in later phases)

Purchase module (Phone; `purchase/service.py`):

```python
def purchase_tickets(user_id: int, event_id: int, items: list[dict]) -> dict:
    """Each item: {ticketTypeId: int, quantity: int}. Returns
    {orderId: int, paymentId: int, eventId: int, totalAmount: str, status: 'paid'}.
    Raises a documented domain exception on invalid input, unavailable stock or DB error.
    SQL transaction must commit all order/items/inventory/payment writes or roll back.
    """
```

Redis helpers (Phone; `redis_services/` **renamed to avoid collision with pip package `redis`**):

```python
def get_cached_event(event_id: int) -> dict | None: ...
def set_cached_event(event_id: int, event_payload: dict, ttl_seconds: int = 120) -> None: ...
def invalidate_event_cache(event_id: int) -> None: ...
def increment_event_view(event_id: int) -> float: ...
def top_trending(limit: int = 10) -> list[dict]: ...
```

These are interface **specifications**, not implemented functions. The module implementation must decide and document how clients/connections are provided (for example, dependency injection or a configured client). Brandon must import the actual implemented public functions, not duplicate purchase logic.

## Invariants and integration rules

1. PostgreSQL `events.event_id` is the source of truth; MongoDB `eventId` MUST match.
2. Cache never authorizes purchases, checks inventory, or determines prices.
3. Successful SQL purchase → commit → invalidate affected event cache.
4. Successful MongoDB review write or event edit → invalidate affected event cache.
5. Every valid viewed event increments trending, on both cache hits and misses; unknown IDs do not count.
6. Cold cache `GET /events/{id}` must query PostgreSQL + MongoDB and populate Redis; hot cache reuses cached combined content.
7. Tests must verify both normal cases and at least one rollback / invalid inventory case in Phase 1.
8. Cross-database updates are **not** one ACID transaction across all three databases. Describe possible stale-cache/inconsistency windows and mitigation.
9. README records the exact verified image tags/digests, Python runtime, and dependency versions after both team members test.

## Handoff acceptance

Both members explicitly agree on names, categories/statuses, ID manifest, response schema, and service signatures, and record any changes here before Phase 1/2 proceeds.


## Team Contract Approval

Status: Approved for Phase 1 and Phase 2 development.

Phone:
- Role: PostgreSQL, purchasing, Redis, performance
- Approval: Approved as project foundation owner

Brandon:
- Role: MongoDB and FastAPI integration
- Approval: Confirmed through team chat
- Evidence: "The files in contracts/ look good to me."
- Date: November 23, 2026

### Agreed integration rules

- PostgreSQL is authoritative for event IDs.
- MongoDB eventId values must match PostgreSQL event IDs.
- Both databases use the agreed six event categories.
- The 15 seed IDs are 101 through 115.
- PostgreSQL owns ticket inventory and transactions.
- MongoDB owns flexible event content and reviews.
- Redis provides caching and trending functionality.
- FastAPI integrates the three databases.
- The purchasing and Redis interfaces follow this contract.

These are agreed design specifications, not yet implemented application features.

Changes to these shared interfaces require approval from both Phone and Brandon.