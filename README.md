# COMP 642 — Online Event and Ticketing System

**Team:** Phone and Brandon

**Due:** December 4, 2026, 8:00 AM (verify Canvas timezone)

**Status:** Phase 0 foundation, Phase 1 PostgreSQL, and Phase 2 MongoDB are complete and locally verified. Phase 3 Redis standalone services are implemented and locally verified (8/8 tests passed); GitHub handoff is being finalized. 
; **Status:** Phases 0–3 complete and locally verified. Phase 4 FastAPI integration and admin operations implemented and verified (46/46 API tests);
 Phase 5 performance testing and Phases 6–7 final deliverables remain pending.

## Scope and architectural roles

- **PostgreSQL 17**: authoritative users, event catalog, tickets/inventory, orders, simulated payments and transactions.
- **MongoDB 8**: event-specific flexible content and reviews; `event_content` documents reference existing SQL event IDs.
- **Redis 7**: expiring event details (120 s default) and sorted-set trending view counts.
- **FastAPI**: application API and cross-database orchestration (Phase 4; see docs/phase4_verification.md).

The professor requires these three database roles and at least one operation using all three. Docker/WSL/GitHub are team setup choices.

## Setup (Ubuntu 24.04 via Windows WSL 2 / VS Code WSL)

1. Start Docker Desktop on Windows; select Linux containers, WSL 2 engine and **Settings > Resources > WSL Integration > Ubuntu > On**. Engine must be running.
2. Open Windows PowerShell; run `wsl -d Ubuntu`. In Ubuntu, navigate to the cloned repository: `cd ~/projects/comp642-event-ticketing`.
3. `cp .env.example .env` then edit `.env` with one local password in both `POSTGRES_PASSWORD` and `DATABASE_URL`. Never commit `.env`. Use only a simple development-only password, letters/digits/underscore.
4. `docker compose config --quiet`, then `docker compose up -d` and `docker compose ps`.
5. Verify each database **inside** its container:

```bash
docker compose exec -T postgres psql -U ticketapp -d ticketing -c 'SELECT 1;'
docker compose exec -T mongodb mongosh --quiet --eval 'db.runCommand({ping:1})'
docker compose exec -T redis redis-cli ping
```

Expected: SQL returns `1`, MongoDB shows `ok: 1`, Redis returns `PONG`. Running containers alone does **not** prove connections work.

6. For Python, create and activate a Python 3.12 virtual environment, then install the pinned project dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -c 'import fastapi, psycopg, pymongo, redis, dotenv, pytest, httpx, matplotlib; print("Python imports OK")'
python scripts/check_connections.py
```

If creating the virtual environment fails because `ensurepip` is missing, run:

```bash
sudo apt update
sudo apt install -y python3.12-venv
```

Then retry creating the virtual environment.

`requirements.txt` contains the version-pinned dependencies verified for this project. Both Phone and Brandon should use it for normal environment setup.

`requirements.in` lists the project's direct dependencies and is maintained when the team deliberately changes package requirements. Do not regenerate `requirements.txt` with `pip freeze` during normal setup.

Never commit `.venv` or `.env` to GitHub.

7. Record the actual versions, checks, and decisions in `docs/phase0_verification.md`. Never claim checks that have not run on each machine.

## Port conflicts

The plan uses host ports `5432`, `27017`, `6379`. If a port is already occupied by a local Windows PostgreSQL/MongoDB installation, do not delete data or blindly stop an unrelated service. Instead agree on a **team-wide** host-port remap in `compose.yaml` (for example, `15432:5432` and `27018:27017`), and update the local URL values in `.env` on both computers. Container-to-container ports remain the original internal ports. Document this decision.

## Verified local environment

Local setup tested on November 22, 2026.

- Operating environment: Ubuntu WSL 2
- Python: 3.12.3
- PostgreSQL server: 17.12
- MongoDB server: 8.3.17
- Redis server: 7.4.12
- Docker Engine: 29.9.3
- Docker Compose: v5.7.0

### Verified host ports

| Database | Host port | Container port |
|---|---:|---:|
| PostgreSQL | 5432 | 5432 |
| MongoDB | 27018 | 27017 |
| Redis | 16379 | 6379 |

MongoDB and Redis host ports were changed to avoid conflicts with existing Windows services.

### Application-level database verification

After starting Docker Compose and activating the Python virtual environment, run:

    python scripts/check_connections.py

Successful execution reports passing connections to PostgreSQL, MongoDB, and Redis.

### Dependency reproduction

Create a Python 3.12 virtual environment, activate it, and install the pinned dependencies:

    python -m pip install -r requirements.txt
    python -m pip check

Phone's Python environment, dependencies, and database connections have passed local verification.

Brandon's Python environment, dependencies, and database connections have passed local verification.

### Current implementation status

**Phase 0 — COMPLETE:** Development environment, database connections, dependencies, architecture, and shared contracts were established and verified.

**Phase 1 — PostgreSQL Relational Database: COMPLETE** Seven tables, eight SQL queries, integrity constraints, ERD, purchase transaction and all 10 tests passed after merge. PR #2 merged.

**Phase 2 — MongoDB: COMPLETE** Fifteen compatible MongoDB documents, eight verified queries, CRUD demonstration, unique index, seven original checks and independent cross-database audit passed. PR #1 merged.

**Phase 3 — Redis:** Standalone cache and trending services implemented and locally verified.

Verified functionality:
- JSON event cache with 120-second default TTL
- Cache miss, population, hit and expiration
- Per-event cache invalidation
- Redis sorted-set popularity counters
- Top-ten trending event retrieval
- Automated Redis integration tests

Evidence:
- docs/phase3_verification.md
- results/evidence/redis/

FastAPI integration, real PostgreSQL/MongoDB retrieval, and write-triggered invalidation were completed in Phase 4.

**Phase 4 — FastAPI integration:** Implemented and locally verified (46/46 tests), including admin operations. PR #3 merged; admin endpoints in a follow-up PR.

Run the API:

```bash
uvicorn app.main:app --reload    # then open http://127.0.0.1:8000/docs
```

- REST API connecting all three databases; `GET /events/{id}` uses Redis + PostgreSQL + MongoDB
- Cache invalidation after purchases and reviews; top-10 `GET /trending`
- Redis outage fallback

Evidence: `docs/phase4_verification.md`, `results/evidence/api/`

**Phase 5 — Performance experiment:** Not yet implemented.

**Phases 6–7 — Final report and presentation:** Pending.

See `docs/phase1_verification.md` for the PostgreSQL implementation details, recorded results, reproduction procedure, and limitations.

### Reproduce PostgreSQL Phase 1 verification

Run these commands from the project root in WSL Ubuntu with Docker Desktop running.

These commands recreate only `ticketing_phase1_test`. Do not reset the main `ticketing` database.

```bash
docker compose up -d

docker compose exec -T postgres dropdb --if-exists -U ticketapp ticketing_phase1_test
docker compose exec -T postgres createdb -U ticketapp ticketing_phase1_test

docker compose exec -T postgres psql -X -U ticketapp -d ticketing_phase1_test -v ON_ERROR_STOP=1 -1 -f - < sql/schema.sql

docker compose exec -T postgres psql -X -U ticketapp -d ticketing_phase1_test -v ON_ERROR_STOP=1 -1 -f - < sql/seed.sql

docker compose exec -T postgres psql -X -U ticketapp -d ticketing_phase1_test -v ON_ERROR_STOP=1 -f - < sql/verify.sql

docker compose exec -T postgres psql -X -U ticketapp -d ticketing_phase1_test -v ON_ERROR_STOP=1 -f - < sql/queries.sql

source .venv/bin/activate
python -m pytest -v purchase/tests
```

The purchase tests modify the isolated test database. Recreate and reseed it before repeating the full test suite.

The main `ticketing` database must not be reset for automated purchase testing.

Recorded evidence is available in `results/evidence/sql/`.

The file `sql/align_event_catalog.sql` updates an existing local development database and is not required for a fresh database created from `sql/seed.sql`.

## Repository conventions

- `sql/` and `purchase/`: Phone, Phase 1.
- `mongo/`: Brandon, Phase 2.
- `redis_services/`: Phone, Phase 3 (renamed from plan's `redis/` to avoid Python import conflict with third-party `redis` package).
- `app/`: Brandon, Phase 4.
- `scripts/benchmark_cache.py`, `results/benchmark/`: Phone, Phase 5.
- `docs/report/`: both, Phase 6. `docs/presentation/`: both, Phase 7.
- `contracts/data_contract.md` and `contracts/seed_event_ids.json`: **shared/frozen before independent development**.
- `docs/diagrams/architecture.drawio`: editable initial architecture, not yet the final report figure.

## Pending work and limits

The PostgreSQL Phase 1, MongoDB Phase 2, standalone Redis Phase 3, and Phase 4 implementations have passed their recorded local verification checks.

Remaining work includes FastAPI cross-database integration, write-triggered Redis Remaining work includes the caching performance experiment, the final report, and the presentation.


Payments are simulated. Integrated API behavior must be verified in Phase 4 before claiming that the full application is complete.

## Starting and stopping the development environment

```bash
docker compose up -d      # start containers
docker compose ps         # check status
docker compose stop       # stop containers, retain data
```

`docker compose down -v` **deletes the project database volumes**. Do not run it unless you intentionally want a destructive reset and have preserved what you need. 
