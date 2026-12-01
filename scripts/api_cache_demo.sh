#!/usr/bin/env bash

# Phase 4 demonstration of func: GET /events/{id} cache miss -> population -> hit, trending, /trending
# Requires: docker running and uvicorn running on port 8000

set -euo pipefail
cd "$(dirname "$0")/.."


API=http://127.0.0.1:8000
ID=${1:-104}
rcli() { docker compose exec -T redis redis-cli "$@"; }
x_cache() { curl -s -o /dev/null -D - "$API/events/$ID" | grep -i '^x-cache' | tr -d '\r'; }

echo "== Setup: delete cached copy of event $ID (trending scores untouched)"
rcli DEL "cache:event:$ID:detail" > /dev/null
echo "cache key exists: $(rcli EXISTS cache:event:$ID:detail)"
echo "views before: $(rcli ZSCORE trending:events $ID)"

echo; echo "== Request 1: expect MISS (PostgreSQL + MongoDB, then stored in Redis)"
x_cache
echo "cache key exists: $(rcli EXISTS cache:event:$ID:detail), TTL: $(rcli TTL cache:event:$ID:detail)s"

echo; echo "== Request 2: expect HIT (served from Redis)"
x_cache
echo "views after 2 requests: $(rcli ZSCORE trending:events $ID)"

echo; echo "== Unknown event 999: expect 404, not cached, not counted"
curl -s -o /dev/null -w "HTTP %{http_code}\n" "$API/events/999"
echo "cache key exists: $(rcli EXISTS cache:event:999:detail), views: $(rcli ZSCORE trending:events 999)"

echo; echo "== GET /trending?limit=5"
curl -s "$API/trending?limit=5" | python3 -m json.tool
