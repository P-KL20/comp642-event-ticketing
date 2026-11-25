# COMP 642 — Online Event and Ticketing System

**Team:** Phone and Brandon

**Due:** December 4, 2026, 8:00 AM (verify Canvas timezone)

**Status:** Phase 0 complete. Phase 1 PostgreSQL implemented and locally verified. MongoDB, Redis, FastAPI integration, performance testing, and final deliverables remain in progress.

## Scope and architectural roles

- **PostgreSQL 17**: authoritative users, event catalog, tickets/inventory, orders, simulated payments and transactions.
- **MongoDB 8**: event-specific flexible content and reviews; `event_content` documents reference existing SQL event IDs.
- **Redis 7**: expiring event details (120 s default) and sorted-set trending view counts.
- **FastAPI**: application API and cross-database orchestration (to be implemented in Phase 4).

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

**Phase 1 — LOCALLY VERIFIED:** PostgreSQL contains seven relational tables, integrity constraints, indexes, the approved synthetic dataset, all eight required SQL queries, and the atomic ticket-purchase service. The purchase test suite passed all ten tests on a freshly seeded test database. The ER diagram and SQL evidence are stored in the repository.

**Phase 2 — MongoDB:** Owned by Brandon; implementation status is maintained separately.

**Phase 3 — Redis:** Not yet implemented.

**Phase 4 — FastAPI integration:** Not yet verified.

**Phase 5 — Performance experiment:** Not yet implemented.

**Phases 6–7 — Final report and presentation:** Pending.

See `docs/phase1_verification.md` for the PostgreSQL implementation details, recorded results, reproduction procedure, and limitations.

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

The PostgreSQL Phase 1 implementation is available in `sql/` and `purchase/`. Remaining application work includes MongoDB, Redis, FastAPI integration, the caching performance experiment, the final report, and the presentation.

Payments are simulated. Cross-database integration and Redis cache invalidation are handled in later phases.

## Starting and stopping the development environment

```bash
docker compose up -d      # start containers
docker compose ps         # check status
docker compose stop       # stop containers, retain data
```

`docker compose down -v` **deletes the project database volumes**. Do not run it unless you intentionally want a destructive reset and have preserved what you need.