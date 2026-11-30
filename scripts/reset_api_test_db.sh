#!/usr/bin/env bash
# Rebuild the API test databases (PostgreSQL + MongoDB)
#Never touches 'ticketing'


set -euo pipefail
cd "$(dirname "$0")/.."

TEST_DB=ticketing_api_test

# PostgreSQL: fresh database from schema + seed
docker compose exec -T postgres dropdb --if-exists -U ticketapp "$TEST_DB"
docker compose exec -T postgres createdb -U ticketapp "$TEST_DB"
docker compose exec -T postgres psql -X -q -U ticketapp -d "$TEST_DB" -v ON_ERROR_STOP=1 -1 -f - < sql/schema.sql > /dev/null
docker compose exec -T postgres psql -X -q -U ticketapp -d "$TEST_DB" -v ON_ERROR_STOP=1 -1 -f - < sql/seed.sql > /dev/null

# MongoDB: fresh collection from the sample documents
mongosh "mongodb://127.0.0.1:27018/$TEST_DB" --quiet --eval 'db.event_content.drop()' > /dev/null
(cd mongo && MONGO_DB="$TEST_DB" mongosh "mongodb://127.0.0.1:27018/$TEST_DB" --quiet setup.js > /dev/null)

echo "Test databases '$TEST_DB' ready (PostgreSQL + MongoDB)."