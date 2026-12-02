# COMP 642 — Online Event and Ticketing System

**Team:** Phone and Brandon

**Status:** Technical implementation complete. PostgreSQL, MongoDB, Redis, FastAPI integration, and the caching performance experiment have been implemented and verified.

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

## Initialize the application databases

These instructions are for a new installation with an empty `ticketing` PostgreSQL database.

Do not rerun the PostgreSQL schema and seed scripts against an existing initialized database.

From the repository root, with Docker Desktop running:

```bash
docker compose up -d
docker compose ps
source .venv/bin/activate
```

### PostgreSQL

Apply the relational schema and synthetic seed data to the empty application database:

```bash
docker compose exec -T postgres psql \
  -X -U ticketapp -d ticketing \
  -v ON_ERROR_STOP=1 -1 -f - < sql/schema.sql

docker compose exec -T postgres psql \
  -X -U ticketapp -d ticketing \
  -v ON_ERROR_STOP=1 -1 -f - < sql/seed.sql
```

Verify the initialized database:

```bash
docker compose exec -T postgres psql \
  -X -U ticketapp -d ticketing \
  -v ON_ERROR_STOP=1 -f - < sql/verify.sql
```

Run the eight required SQL queries:

```bash
docker compose exec -T postgres psql \
  -X -U ticketapp -d ticketing \
  -v ON_ERROR_STOP=1 -f - < sql/queries.sql
```

### MongoDB

Use the existing sample documents and setup scripts inside the MongoDB container:

```bash
docker compose exec -T mongodb mkdir -p \
  /tmp/comp642_setup/mongo \
  /tmp/comp642_setup/contracts

docker compose cp ./mongo/. \
  mongodb:/tmp/comp642_setup/mongo/

docker compose cp ./contracts/seed_event_ids.json \
  mongodb:/tmp/comp642_setup/contracts/

docker compose exec -T \
  -e MONGO_DB=ticketing \
  -w /tmp/comp642_setup/mongo \
  mongodb mongosh \
  "mongodb://127.0.0.1:27017/ticketing" \
  --quiet setup.js
```

Additional MongoDB queries, CRUD demonstration, and verification instructions are documented in `mongo/run_mongo.md`.

### Redis

Redis cache entries and trending scores are populated through application activity. No initial event-cache seed is required.

### Verify integration

```bash
python scripts/check_connections.py
python scripts/verify_phase12_integration.py
```

### Start the application

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` in a web browser to access the interactive FastAPI documentation.

## Port configuration

The verified Docker Compose host ports are:

| Database | Host port | Container port |
|---|---:|---:|
| PostgreSQL | 5432 | 5432 |
| MongoDB | 27018 | 27017 |
| Redis | 16379 | 6379 |

MongoDB and Redis use remapped host ports to avoid conflicts with existing local services.

Application connection settings must match `.env.example` and `compose.yaml`.

If a port is already occupied, inspect the conflicting service before making changes. Do not delete existing database data or stop unrelated services blindly.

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

**Phase 4 — FastAPI integration: COMPLETE**

All eight user-facing endpoints and seven administrator endpoints are implemented, in addition to the application health-check endpoint. PR #3 and PR #5 have been merged into main.

All 46 API tests passed on both team members' development environments.

Run the API:

```bash
uvicorn app.main:app --reload    # then open http://127.0.0.1:8000/docs
```

- REST API connecting all three databases; `GET /events/{id}` uses Redis + PostgreSQL + MongoDB
- Cache invalidation after purchases and reviews; top-10 `GET /trending`
- Redis outage fallback

Evidence: `docs/phase4_verification.md`, `results/evidence/api/`

**Phase 5 — Redis Performance Experiment and Visualization: COMPLETE**

The caching performance experiment compares retrieval of the same event with and without Redis event-detail caching.

- Event ID: 101 — AI and Data Futures Conference.
- Measurement layer: Python service layer.
- Ten measured trials per condition.
- Both conditions include one Redis trending-score increment.
- Every measured cached retrieval is a cache HIT.
- Minimum, maximum, average, and median latency are reported in milliseconds.
- A separate cold-cache MISS is recorded.
- The configured cache TTL remains 120 seconds.
- Raw measurements, statistics, and visualization have been independently validated.

### Recorded performance results

Event 101; ten measured trials per condition; Python service-layer retrieval latency.

| Metric | Without caching (ms) | With Redis caching (ms) |
|---|---:|---:|
| Minimum | 4.708372 | 0.194337 |
| Maximum | 4.980071 | 0.321933 |
| Average | 4.877151 | 0.236585 |
| Median | 4.895926 | 0.226759 |

Separate cold-cache MISS: 4.968480 ms.

![Event detail retrieval performance](results/benchmark/cache_comparison.png)

These results describe a sequential local benchmark of one synthetic event, not production-scale or complete HTTP response performance.

Run the benchmark from the repository root:

```bash
source .venv/bin/activate
docker compose up -d
python scripts/check_connections.py
python -m scripts.benchmark_cache
```

The PostgreSQL and MongoDB databases must contain the project sample data. The benchmark uses Redis logical database 12, which must be unused, and does not modify the normal application's Redis cache or trending scores.

Running the benchmark regenerates the timing CSV, statistics CSV, and comparison PNG.

Results:

- `results/benchmark/cache_timings.csv`
- `results/benchmark/cache_statistics.csv`
- `results/benchmark/cache_comparison.png`
- `results/benchmark/methodology.md`

Verification:

- `docs/phase5_verification.md`
- `results/evidence/performance/`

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

### Reproduce Redis verification

From the repository root with Docker running and the Python virtual environment activated:

```bash
python -m redis_services.redis_demo
python -m pytest -v redis_services/tests
```

The standalone Redis demonstration uses logical database 14. Redis integration tests use logical database 15. These databases must be unused before their respective runs.

### Reproduce FastAPI integration verification

```bash
bash scripts/reset_api_test_db.sh
python -m pytest -v tests
```

The reset script recreates only the isolated PostgreSQL and MongoDB API test databases named `ticketing_api_test`.

API integration tests use Redis logical database 13.

Recreate the API test databases before each complete API test run. Run purchase, Redis, and API test suites separately because they use different test fixtures and isolated database environments.

The main application databases are not reset by these test procedures.

## Repository structure and ownership

- `sql/` and `purchase/`: PostgreSQL database and transactional purchasing — Phone.
- `mongo/`: MongoDB documents, queries and CRUD operations — Brandon.
- `redis_services/`: Redis cache and trending implementation — Phone.
- `app/`: FastAPI cross-database application integration — Brandon.
- `scripts/`: setup verification, integration verification, demonstrations and benchmarking.
- `tests/`: automated application integration tests.
- `contracts/`: shared data and API contracts.
- `docs/`: technical design and verification documentation.
- `docs/diagrams/`: editable architecture and data-model diagrams.
- `results/benchmark/`: recorded performance measurements, statistics, visualization and methodology.
- `results/evidence/`: recorded database and application verification evidence.

## Known limitations

- All sample data is synthetic.
- Payments are simulated; no real payment gateway is integrated.
- The application is a local classroom prototype, without production authentication or role-based access control.
- PostgreSQL, MongoDB and Redis do not participate in one distributed ACID transaction.
- Cached information may temporarily become stale. The application uses write-triggered invalidation and a 120-second TTL.
- Trending scores count cumulative event views since the Redis data was reset.
- Newly created events may initially have no MongoDB content document.
- The performance experiment measures sequential service-layer retrieval latency for one synthetic event in a local environment.
- Production-scale throughput, high availability, and optimal TTL selection were not evaluated.

## Starting and stopping the development environment

```bash
docker compose up -d      # start containers
docker compose ps         # check status
docker compose stop       # stop containers, retain data
```

`docker compose down -v` **deletes the project database volumes**. Do not run it unless you intentionally want a destructive reset and have preserved what you need. 
