# Phase 1 — PostgreSQL Verification and Handoff

**Project:** COMP 642 Online Event and Ticketing System
**Owner:** Phone
**Verification date:** November 26, 2026
**Environment:** Ubuntu WSL 2, Docker Compose, Python 3.12.3, PostgreSQL 17.12
**Initial Phase 1 commit:** `8df9282`
**Status:** COMPLETE — PostgreSQL implementation verified, PR #2 merged into main, and cross-database integration handoff completed.

## 1. Requirements and Sources

This phase implements Part A of the professor's Project Start instructions, following Phase 1 of the approved Project Execution Plan and the shared contracts in `contracts/`.

PostgreSQL is the authoritative database for structured event data, users, tickets, inventory, orders, and simulated payments.

## 2. Relational Database Design

Seven tables are implemented:

| Table | Purpose |
|---|---|
| users | User accounts |
| venues | Event locations |
| events | Event catalog and scheduling |
| ticket_types | Ticket categories, prices, and inventory |
| orders | Customer purchase records |
| order_items | Ticket types and quantities per order |
| payments | Simulated payment records |

The schema uses primary keys, foreign keys, NOT NULL constraints, UNIQUE constraints, CHECK constraints, and indexes.

The many-to-many relationship between orders and ticket types is resolved through `order_items`.

Composite foreign keys ensure that the ticket types referenced by an order item belong to the same event as its order.

The relational ER diagram is stored in:

- `docs/diagrams/relational_erd.mmd`
- `docs/diagrams/relational_erd.drawio`
- `docs/diagrams/relational_erd.png`

## 3. Sample Data Verification

A freshly seeded PostgreSQL database was created and checked.

| Entity | Verified records |
|---|---:|
| Users | 12 |
| Venues | 5 |
| Events | 15 |
| Ticket types | 30 |
| Orders | 45 |
| Order items | 60 |
| Payments | 45 |

Event IDs 101–115 follow the agreed seed manifest and represent all six approved categories.

The verification script reported:

`PASS: seed counts, event IDs, stock, totals, payments, integrity`

Evidence: `results/evidence/sql/verify.txt`

All sample records are synthetic.

### Event Catalog Alignment — November 26, 2026

The original shared contract established the 15 event IDs and six categories but did not specify individual event titles.

To resolve the integration mismatch, PostgreSQL event titles were revised to align with the event concepts in Brandon's uploaded MongoDB sample documents.

The revised titles are stored in `sql/seed.sql`.

Event 107's start time was updated to `2027-01-08 21:00:00+00`, corresponding to 1:00 PM Pacific on January 8, 2027.

For the existing local development database, `sql/align_event_catalog.sql` applies the corresponding updates without changing event IDs, categories, ticket types, inventory, users, orders, or payments.

The updated database contains all 15 approved events, and `sql/verify.sql` passed after the alignment.

The final MongoDB document integration and review-user references still require coordination with Brandon.

## 4. SQL Query Verification

Eight required queries were implemented in `sql/queries.sql`.

| Query | Purpose | Recorded result |
|---|---|---|
| SQL-01 | Events at a venue | 3 results for venue 1 |
| SQL-02 | Tickets purchased by a user | 4 order-item lines for user 1 |
| SQL-03 | Total tickets sold per event | 15 events |
| SQL-04 | Remaining inventory | 2 ticket types for event 101 |
| SQL-05 | Revenue per event | 15 events |
| SQL-06 | Customers ranked by ticket purchases | 12 customers |
| SQL-07 | Events above revenue threshold | 13 events above $300 |
| SQL-08 | Monthly ticket revenue | 4 months |

SQL-02, SQL-05, and SQL-07 demonstrate joins involving three or more tables.

SQL-07 interprets the specified sales threshold as monetary revenue, not ticket quantity.

Revenue calculations use successful simulated payments associated with paid orders.

Evidence: `results/evidence/sql/queries.txt`

## 5. Independent Numerical Checks

The initial seeded database produced:

- Total tickets sold: **105**
- Total simulated payment revenue: **$7,650.00**
- Event 103 simulated revenue: **$630.00**

Monthly simulated revenue:

| Month (UTC) | Revenue |
|---|---:|
| August 2026 | $2,055.00 |
| September 2026 | $1,865.00 |
| October 2026 | $1,890.00 |
| November 2026 | $1,840.00 |
| Total | $7,650.00 |

The monthly revenue sum matches the overall payment revenue.

For event 101, General Admission inventory was verified as:

120 capacity − 6 sold = **114 remaining**.

The November 26 event-catalog correction did not modify transaction amounts or inventory.

Independent checks against the freshly seeded test database confirmed:

- Total paid tickets sold: 105.
- Total successful simulated payment revenue: $7,650.00.
- Event 101 General Admission: capacity 120, sold 6, remaining 114.

After the automated purchase tests, the isolated test database contained 47 orders, 62 order items, and 47 payments.

The main development database remained at 45 orders, 60 order items, and 45 payments.

## 6. Transaction Implementation

The purchasing service is implemented in `purchase/service.py`.

The public function is:

`purchase_tickets(user_id: int, event_id: int, items: list[dict]) -> dict`

The service validates users, events, ticket types, quantities, and available inventory.

It uses PostgreSQL row-level locking through `SELECT ... FOR UPDATE` and conditional inventory updates.

The transaction performs:

1. Create order.
2. Create order items.
3. Update ticket inventory.
4. Create simulated payment.
5. Mark the order as paid.
6. Commit.

Any failure before successful commit rolls back the associated writes.

Prices and inventory are obtained directly from PostgreSQL, not Redis.

## 7. Automated Verification

Ten integration tests passed during the final recorded clean test run:

**10 passed in 0.44s**

The tests cover successful purchases, insufficient inventory, invalid users and events, incorrect ticket types, invalid quantities, failure-induced rollback, concurrent purchasing, event-ID contract consistency, and foreign-key protection.

Evidence: `results/evidence/sql/purchase_tests.txt`

### Database isolation

The dedicated test database is named `ticketing_phase1_test`.

After the successful test run, the test database contained:

| Entity | Records |
|---|---:|
| Orders | 47 |
| Order items | 62 |
| Payments | 47 |

The original main database still contained 45 orders.

### Concurrency result

The seed provided one remaining VIP ticket for event 103.

Two purchase requests competed for that ticket. The test verified that exactly one purchase succeeded and the other was rejected for insufficient inventory.

Final VIP inventory:

- Capacity: 4
- Sold: 4
- Remaining: 0

### Rollback verification

A simulated failure before payment creation was injected during a purchase.

The test verified that order counts, order-item counts, payment counts, and inventory were unchanged after rollback.

## 8. Test Repeatability Issue

The original test suite modified persistent test data.

The first run passed all ten tests. A subsequent run without resetting the test database failed the concurrent-purchase test because the final available VIP ticket had already been sold.

The test database was recreated, the SQL schema and seed were reapplied, and the complete suite passed.

For repeatable testing, recreate and seed only `ticketing_phase1_test` before each complete pytest run.

Do not reset the main `ticketing` database for testing.

The previous failure is preserved in:

`results/evidence/sql/purchase_tests_before_reset.txt`

## 9. Indexes and Performance Trade-offs

PostgreSQL primary-key and unique constraints automatically create supporting indexes.

Additional indexes support queries involving:

- Event venue and start time.
- Orders by user and creation time.
- Orders by event and status.
- Order creation time.
- Order items by ticket type.
- Successful payments by payment timestamp.

The schema also includes composite foreign-key constraints to protect order-item consistency.

The synthetic dataset is small. PostgreSQL may choose sequential scans for some queries. No index performance improvement is claimed without execution-plan measurements.

## 10. Architectural Justification

PostgreSQL was selected because the ticketing workload requires structured relationships, referential integrity, reliable transaction boundaries, and inventory consistency.

A relational model makes it practical to maintain relationships between users, orders, events, ticket types, and payments.

The purchase workflow requires atomicity: an order must not be recorded as paid unless its inventory updates, order items, and simulated payment are successfully committed.

MongoDB remains responsible for flexible event content. Redis is used for caching and event popularity rather than authoritative purchasing.

## 11. Limitations

- The sample dataset is synthetic.
- Payments are simulated.
- No real payment gateway is integrated.
- Refunds and ticket issuance are not implemented.
- Inventory counters are denormalized and depend on transactional maintenance.
- Tests require a freshly seeded isolated database.
- PostgreSQL, MongoDB, and Redis do not participate in one distributed ACID transaction.
- The standalone purchase service does not manage Redis. The integrated FastAPI purchase endpoint invalidates the affected event cache after the PostgreSQL transaction commits successfully.

## 12. Handoff to Brandon

The agreed PostgreSQL event IDs are 101–115.

The purchasing interface is:

`from purchase.service import purchase_tickets, PurchaseError`

Purchase items contain `ticketTypeId` and `quantity`.

A successful response contains `orderId`, `paymentId`, `eventId`, `totalAmount`, and `status`.

The purchase service commits PostgreSQL changes before returning success.

The integrated FastAPI purchase endpoint invalidates the affected event-detail cache after a successful purchase commit. This behavior is verified in docs/phase4_verification.md.

**GitHub pull request:** https://github.com/P-KL20/comp642-event-ticketing/pull/2

**Initial Phase 1 commit:** `8df9282`

**Event-alignment updates:** Locally reverified November 26, 2026. Updated source and verification evidence are included with the Phase 1 branch changes.

**GitHub PR #2:** MERGED

**Merge timestamp:** `2026-11-28T00:29:50Z`

**Verification:** Post-merge SQL integrity checks and all 10 purchase tests passed. Independent PostgreSQL/MongoDB event and review-user consistency checks passed.

**Brandon's explicit final handoff acknowledgment:** Complete.

## 13. Phase 1 Acceptance

### Local PostgreSQL acceptance

- [x] Seven relational tables implemented.
- [x] Required keys, constraints, relationships, and indexes verified.
- [x] Complete relational ER diagram created.
- [x] Approved event IDs and categories validated.
- [x] Event catalog revised to align with uploaded MongoDB concepts.
- [x] Revised sample data and integrity checks passed.
- [x] Eight SQL queries executed and archived.
- [x] Independent revenue and inventory checks passed.
- [x] Purchase commit, rollback, and concurrency tests passed.
- [x] Main database was isolated from purchase tests.
- [x] Main event catalog was updated and reverified.

### Documentation and team handoff

- [x] README updated with current verification status and reproduction steps.
- [x] Latest PostgreSQL changes committed and pushed to PR #2.
- [x] Brandon reviewed and approved the updated PR.
- [x] Final PostgreSQL and MongoDB user references confirmed.
- [x] Phase 1 PR merged into main.

**Status:** PostgreSQL locally reverified. Team review and integration handoff complete.
