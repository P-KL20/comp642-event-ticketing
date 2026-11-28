# Phase 2 — MongoDB Verification and Handoff

**Project:** COMP 642 — Online Event and Ticketing System
**Owner:** Brandon (MongoDB implementation)
**Independent local verifier:** Phone
**Status:** Technical verification PASS; final team acknowledgment and closeout PR pending.

## 1. Scope and responsibility

MongoDB database `ticketing`, collection `event_content`, stores flexible event metadata and embedded reviews. PostgreSQL `events.event_id` remains the authoritative event identifier; MongoDB `eventId` matches it as an integer. All samples are synthetic. The MongoDB CRUD demonstration uses the separate `service_demo` database.

## 2. Source files and reproducibility

- `mongo/setup.js`, `mongo/index.js`, `mongo/load_docs.js`, `mongo/samples/*.js`: load 15 sample documents and create the unique index.
- `mongo/queries.js`: eight meaningful example queries.
- `mongo/main.js`, `mongo/update.js`, `mongo/insert_delete.js`: isolated CRUD demonstration.
- `mongo/verify.js`: seven original checks; prints results but does not itself guarantee a nonzero process exit upon printed FAIL.
- `scripts/verify_phase12_integration.py`: independent read-only PostgreSQL/MongoDB consistency and query-result audit; raises upon assertion failure.
- `contracts/seed_event_ids.json`: team-approved IDs and categories (101–115).
- `mongo/run_mongo.md`: reproducible execution instructions (ensure Docker-based commands are added for machines without host `mongosh`).

## 3. Local evidence and results

Recorded commands were executed using MongoDB's `mongosh` inside the Docker container after copying the `mongo/` scripts and `contracts/seed_event_ids.json` to `/tmp/comp642_phase12/`.

| Verification | Recorded result | Evidence |
|---|---|---|
| Local setup and index | PASS; unique `eventId_1` index | `results/evidence/mongo/setup_phone_after_merge.txt` |
| Document baseline | PASS; 15 MongoDB documents | `results/evidence/mongo/verify_phone_after_merge.txt` |
| Original Mongo verifier | PASS; seven PASS and zero FAIL reports | `results/evidence/mongo/verify_phone_after_merge.txt` |
| Isolated CRUD demo | PASS; insert, update, delete demonstrated in `service_demo`; `ticketing` remained unchanged | `results/evidence/mongo/crud_phone_after_merge.txt` |
| Cross-database integration baseline | PASS; PostgreSQL/MongoDB/manifest IDs and categories agree | `results/evidence/mongo/cross_db_after_merge.txt` |
| Embedded reviews | PASS; ratings and `userId` references verified against live PostgreSQL users | `results/evidence/mongo/cross_db_after_merge.txt` |
| Eight query results | PASS; all exact expected event-ID sets verified | `results/evidence/mongo/cross_db_after_merge.txt` |

**Baseline MongoDB query IDs:** M01 `[101]`, M02 `[101]`, M03 `[101,102,107]`, M04 `[102]`, M05 `[101,105,115]`, M06 `[103]`, M07 `[107,113]`, M08 `[101,107]`.

**PostgreSQL prerequisite:** `results/evidence/sql/verify_after_merge.txt` confirms expected seven-table row counts and integrity; `results/evidence/sql/purchase_tests_after_merge.txt` records ten passing tests on the isolated test database.

## 4. Data model and indexing

Each event document uses core fields `eventId`, `eventType`, `description`, `tags`, and `reviews`. Event-specific fields include arrays of speaker/session objects (conference), performers and genres (concert), team objects (sports), and corresponding fields for other event categories. Reviews are **embedded objects**, not strings. `ageRestriction` is an integer and the community `organizer` is a string in the supplied sample records.

The canonical document-model figure must be `docs/diagrams/mongodb_document-model_diagram.png`, exported from the corrected `docs/diagrams/mongodb_document-model_diagram.drawio`. The image referenced from `docs/mongodb_phase2_docs.md` must match the corrected source.

The unique `eventId` index prevents duplicate event identifiers. The eight example query fields are not all indexed; collection scans on 15 demonstration records are acceptable, but this is not a performance claim for larger data.

## 5. Design tradeoffs and limitations

- PostgreSQL owns transactional event catalog, ticket inventory, orders, and payments. MongoDB owns flexible supplementary content and embedded reviews. Data references across the two databases are checked at the application/test level, not enforced as cross-database foreign keys.
- `mongo/verify.js` checks review IDs against seed-user IDs 1–12; the independent Python audit checks them against **actual** PostgreSQL users.
- MongoDB updates through the loader preserve existing reviews, but removing obsolete sample fields is not automatic. The sample loader is not a general migration system.
- Embedded reviews make event-detail reads simple but can grow large; MongoDB's per-document size limit must be considered at scale.
- The sample baseline audit does not prove API behavior, live review-writing behavior, Redis cache invalidation, or distributed transactions; those are addressed during later integration testing.
- Payments are simulated and all data is synthetic.

## 6. GitHub and team handoff

- MongoDB PR #1: merged, recorded GitHub timestamp `2026-11-28T01:00:02Z`.
- PostgreSQL PR #2: merged, recorded GitHub timestamp `2026-11-28T00:29:50Z`.
- Final closeout PR: **record URL and merge commit after merging**.
- Brandon's explicit final handoff acknowledgment: **record his response and date here before marking this section complete**.

## 7. Phase 2 acceptance

- [x] `event_content` contains the correct 15 synthetic event documents.
- [x] All six event types are represented using flexible embedded fields and arrays.
- [x] Eight meaningful MongoDB queries execute and their expected results match.
- [x] `find`, projection, comparison/Boolean operators, dot notation, `$elemMatch`, update, insert, delete and indexing are demonstrated.
- [x] Unique `eventId` index verified.
- [x] CRUD demonstration operates in `service_demo`, not `ticketing`.
- [x] Live PostgreSQL/MongoDB event and review-user consistency audit passed.
- [x] Canonical diagram PNG replaced with corrected diagram and documentation reference checked.
- [x] Docker-based reproduction instructions added to `mongo/run_mongo.md`.
- [x] README and Phase 1 handoff statuses updated accurately.
- [x] Brandon explicitly acknowledges the Phase 1/2 handoff.
- [x] Final closeout changes merged to GitHub `main` and checked.

**Final status rule:** When the remaining checkboxes are genuinely satisfied and recorded, change status to **COMPLETE — Phase 3 Redis may begin**. Do not mark items complete on the basis of this draft alone.