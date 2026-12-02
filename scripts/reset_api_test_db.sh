#!/usr/bin/env bash

# Rebuild only the isolated API test databases.
# Uses the MongoDB container's mongosh.
# Never resets the main ticketing databases.

set -euo pipefail

cd "$(dirname "$0")/.."

TEST_DB=ticketing_api_test
MONGO_DIR=/tmp/comp642_api_test/mongo

# PostgreSQL: recreate the isolated API test database.

docker compose exec -T postgres \
    dropdb --if-exists -U ticketapp "$TEST_DB"

docker compose exec -T postgres \
    createdb -U ticketapp "$TEST_DB"

docker compose exec -T postgres \
    psql -X -q -U ticketapp -d "$TEST_DB" \
    -v ON_ERROR_STOP=1 -1 -f - \
    < sql/schema.sql > /dev/null

docker compose exec -T postgres \
    psql -X -q -U ticketapp -d "$TEST_DB" \
    -v ON_ERROR_STOP=1 -1 -f - \
    < sql/seed.sql > /dev/null

# MongoDB: copy the existing seed scripts into the container.

docker compose exec -T mongodb \
    mkdir -p "$MONGO_DIR"

docker compose cp ./mongo/. \
    "mongodb:$MONGO_DIR/"

# Drop only the isolated API test collection.

docker compose exec -T mongodb \
    mongosh \
    "mongodb://127.0.0.1:27017/$TEST_DB" \
    --quiet \
    --eval 'db.event_content.drop()' \
    > /dev/null

# Load the existing synthetic event documents.

docker compose exec -T \
    -e MONGO_DB="$TEST_DB" \
    -w "$MONGO_DIR" \
    mongodb mongosh \
    "mongodb://127.0.0.1:27017/$TEST_DB" \
    --quiet setup.js \
    > /dev/null

echo "Test databases '$TEST_DB' ready (PostgreSQL + MongoDB)."