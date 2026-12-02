
# COMP 642 — Phase 0 Verification and Handoff

## Project

Online Event and Ticketing System

Team: Phone and Brandon

Phase: 0 — Project Foundation and Setup

Local verification date: November 22, 2026

## Verification Results

| Check | Phone | Brandon |
|---|---|---|
| Ubuntu WSL 2 | PASS — Ubuntu WSL 2 | Not separately verified |
| Git | PASS — Git 2.43.0 | PASS |
| Docker Engine | PASS — hello-world executed | PASS |
| Docker Compose | PASS — config exit code 0 | PASS |
| PostgreSQL | PASS — SELECT 1 returned 1 | PASS — Python SELECT 1 |
| MongoDB | PASS — ping returned ok: 1 | PASS — Python ping |
| Redis | PASS — PING returned PONG | PASS — Python PING |
| Docker container health | PASS — all three healthy | PASS |
| Python virtual environment | PASS — Python 3.12.3 | Not separately verified |
| Python imports | PASS — required imports | PASS |
| pip check | PASS — no broken requirements | PASS |
| Python DB connections | PASS — three databases | PASS — all three connections |
| requirements.txt installation | PASS — pinned packages installed; pip check passed | PASS |
| Event ID manifest | PASS — 15 unique IDs | Approved — reviewed contract files |
| Event categories | PASS — all six represented | Approved — reviewed contract files |
| Architecture diagram | PASS — original displays | PASS |
| Data/API contract approval | PASS | PASS — confirmed |
| GitHub access | Clone successful | PASS |
| GitHub privacy verification | PASS | PASS |
| GitHub foundation push | PASS | PASS |

## Database Versions

- PostgreSQL: 17.12
- MongoDB: 8.3.17
- Redis: 7.4.12

## Development Versions

- Ubuntu: WSL 2
- Python: 3.12.3
- Git: 2.43.0
- Docker Engine: 29.9.3
- Docker Compose: v5.7.0
- pip: 26.3, based on installation log

## Verified Docker Image IDs

- PostgreSQL: 223efeb19632
- MongoDB: 747773029b84
- Redis: 2e3eb11462c4

These are recorded image IDs, not full image digests.
Compose currently uses major-version image tags.

## Local Ports

| Service | Host | Container |
|---|---:|---:|
| PostgreSQL | 5432 | 5432 |
| MongoDB | 27018 | 27017 |
| Redis | 16379 | 6379 |

Port changes avoid conflicts with local Windows
MongoDB and Redis services.

## Shared Design

- PostgreSQL: authoritative structured records and ticket-purchase transactions.
- MongoDB: flexible event content and reviews.
- Redis: expiring event cache and trending scores.
- Application: Python/FastAPI.
- Event identifiers: approved IDs 101–115.
- MongoDB collection: event_content.
- Cache TTL: 120 seconds.
- Purchase module: purchase/service.py.
- Redis module: redis_services/.

## Known Issues and Resolutions

1. Existing Windows services used the default MongoDB and Redis ports.
   Resolution: Docker host-port remapping.

2. Initial inline Python test encountered a python-dotenv path discovery error.
   Resolution: use scripts/check_connections.py with an explicit .env path.

3. Original architecture did not appear using the initial opening procedure.
   Resolution: imported the existing diagram through diagrams.net's Import From menu.

## Security

- .env is excluded from Git tracking.
- .env.example contains placeholder credentials.
- Local PostgreSQL password rotation: PASS - application connection reverified.

## Team Approval

### Phone

Status: Approved

Role: PostgreSQL, purchasing, Redis, performance experiment, Phase 0 setup.

Evidence: Created and verified the local foundation and shared contracts.

### Brandon

Status: Approved

Date: November 23, 2026

Evidence: Confirmed through team chat that the contracts/ files look good.

Independent database connection checks:
- PostgreSQL: PASS
- MongoDB: PASS
- Redis: PASS

Brandon's output: "All three application-level connection checks passed."

## GitHub Handoff

Repository:
https://github.com/P-KL20/comp642-event-ticketing

Repository visibility: Private
Latest foundation commit: da781b6
Foundation push: PASS — pushed to origin/main
Brandon collaborator access: PASS
Brandon environment reproduction: PASS

## Phase 0 Acceptance

Status: COMPLETE

Completion date: 2026-11-24

### Verified foundation

- Phone's development environment is configured.
- PostgreSQL, MongoDB, and Redis are operational.
- Python database connections passed.
- The shared Python dependencies are documented.
- Brandon independently passed all three application-level database connection tests.
- Phone and Brandon approved the shared contracts.
- All 15 event IDs and six categories are agreed.
- The initial architecture diagram is available.
- The private GitHub repository is shared.
- The Phase 0 foundation and contract approval changes were committed and pushed.

### Approved team ownership

Phone:
- Phase 1: PostgreSQL and purchasing
- Phase 3: Redis
- Phase 5: Performance experiment

Brandon:
- Phase 2: MongoDB
- Phase 4: FastAPI integration

Both:
- Cross-database integration verification
- Technical testing and validation
- Shared implementation documentation

### Handoff

The shared development environment and data contracts were established and approved by both team members.

All application components were developed using the approved foundation and shared integration rules.

Changes to identifiers, schemas, or service interfaces that affect integration require team agreement.

### Implementation boundary

This document records the original development environment and project foundation verification.

The completed database implementations, application integration, and performance experiment are documented in the corresponding component verification files.