
# COMP 642 — Phase 0 Verification and Handoff

## Project

Online Event and Ticketing System

Team: Two developers

Phase: 0 — Project Foundation and Setup

Local verification date: November 22, 2026

## Verification Results

| Check | Phone | Brandon |
|---|---|---|
| Ubuntu WSL 2 | PASS — Ubuntu WSL 2 | Pending |
| Git | PASS — Git 2.43.0 | Pending |
| Docker Engine | PASS — hello-world executed | Pending |
| Docker Compose | PASS — config exit code 0 | Pending |
| PostgreSQL | PASS — SELECT 1 returned 1 | Pending |
| MongoDB | PASS — ping returned ok: 1 | Pending |
| Redis | PASS — PING returned PONG | Pending |
| Docker container health | PASS — all three healthy | Pending |
| Python virtual environment | PASS — Python 3.12.3 | Pending |
| Python imports | PASS — required imports | Pending |
| pip check | PASS — no broken requirements | Pending |
| Python DB connections | PASS — three databases | Pending |
| requirements.txt installation | PASS — pinned packages installed; pip check passed | Pending |
| Event ID manifest | PASS — 15 unique IDs | Pending review |
| Event categories | PASS — all six represented | Pending review |
| Architecture diagram | PASS — original displays | Pending |
| Data/API contract approval | Pending | Pending |
| GitHub access | Clone successful | Pending |
| GitHub privacy verification | Pending | Pending |
| GitHub foundation push | Pending | Pending |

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

- PostgreSQL: authoritative structured records
  and ticket-purchase transactions.
- MongoDB: flexible event content and reviews.
- Redis: expiring event cache and trending scores.
- Application: Python/FastAPI.
- Event identifiers: proposed IDs 101–115.
- MongoDB collection: event_content.
- Cache TTL: 120 seconds.
- Purchase module: purchase/service.py.
- Redis module: redis_services/.

## Known Issues and Resolutions

1. Existing Windows services used the default
   MongoDB and Redis ports.
   Resolution: Docker host-port remapping.

2. Initial inline Python test encountered a
   python-dotenv path discovery error.
   Resolution: use scripts/check_connections.py
   with an explicit .env path.

3. Original architecture did not appear using
   the initial opening procedure.
   Resolution: imported the existing diagram
   through diagrams.net's Import From menu.

## Security

- .env is excluded from Git tracking.
- .env.example contains placeholder credentials.
- Local PostgreSQL password rotation:
  Pending confirmation after attachment exposure.

## Team Approval

Phone:
Status: Pending explicit approval
Date:

Brandon:
Status: Pending explicit approval
Date:

## GitHub Handoff

Repository:
https://github.com/P-KL20/comp642-event-ticketing

Repository visibility: Pending confirmation
Latest foundation commit: Pending
Brandon collaborator access: Pending
Brandon environment reproduction: Pending

## Phase 0 Acceptance

Status: IN PROGRESS

Complete only when both developers have confirmed their environments, approved the shared contracts, and recorded verification.

The functioning local database environment does not by itself complete the team handoff.