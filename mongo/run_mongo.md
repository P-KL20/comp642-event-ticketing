### 1. Start MongoDB (from repo root)

```bash
docker compose up -d
cd mongo
```

### 2. Load the sample events into `ticketing`

```bash
MONGO_DB=ticketing mongosh "mongodb://127.0.0.1:27018/ticketing" --quiet setup.js
```

This creates the unique `eventId` index and loads all 15 events. Safe to rerun: no duplicates, and existing reviews are kept.

To start completely fresh, drop the collection first:

```bash
mongosh "mongodb://127.0.0.1:27018/ticketing" --quiet --eval 'db.event_content.drop()'
```

### 3. Run the CRUD demo

```bash
mongosh "mongodb://127.0.0.1:27018/service_demo" --quiet main.js
```

This runs entirely in a separate `service_demo` database, so `ticketing` isn't touched. It:
- rebuilds `service_demo.event_content` from the samples
- creates the index
- runs the 8 queries
- updates event 101 (`$set` description, `$push` a review)
- inserts a temp event (999) with `insertOne()`, then deletes it
- prints the `ticketing` document count (should be 15)

### 4. Verify

```bash
mongosh "mongodb://127.0.0.1:27018/ticketing" --quiet verify.js
```

You should get 7 `PASS` lines:
- 15 documents
- no duplicate `eventId`s
- IDs and types match `contracts/seed_event_ids.json`
- unique index exists
- all 8 queries return results
- review user IDs are valid (1-12)
- CRUD demo changes aren't in `ticketing`

### Applying sample-file corrections

Edit the sample file and rerun step 2. Changed fields get updated, and existing reviews are left alone. Exception: if you changed a review itself (like a `userId`), drop and reseed, since the loader never overwrites reviews.

### Files

| File | Purpose |
|---|---|
| `setup.js` | Creates the index and loads the samples into `ticketing` |
| `load_docs.js` | Loads all 15 sample files |
| `samples/*.js` | One event document each, upserted by `eventId` |
| `index.js` | Unique index on `eventId` |
| `queries.js` | The 8 demo queries |
| `update.js` | `$set` and `$push` demo (`service_demo` only) |
| `insert_delete.js` | `insertOne` / `deleteOne` demo with a temp doc (`service_demo` only) |
| `main.js` | Runs the full CRUD demo in `service_demo` |
| `verify.js` | Checks `ticketing` and prints PASS/FAIL |

## Alternative: Run mongosh inside Docker

For a machine without mongosh installed on the host, start Docker Desktop and run these commands from the repository root.

```bash
docker compose up -d

docker compose exec -T mongodb mkdir -p \
  /tmp/comp642_phase12/mongo \
  /tmp/comp642_phase12/contracts

docker compose cp ./mongo/. \
  mongodb:/tmp/comp642_phase12/mongo/

docker compose cp ./contracts/seed_event_ids.json \
  mongodb:/tmp/comp642_phase12/contracts/seed_event_ids.json
```

Run setup:

```bash
docker compose exec -T \
  -w /tmp/comp642_phase12/mongo \
  mongodb mongosh --quiet \
  mongodb://127.0.0.1:27017/ticketing setup.js
```

Run the isolated CRUD demonstration:

```bash
docker compose exec -T \
  -w /tmp/comp642_phase12/mongo \
  mongodb mongosh --quiet \
  mongodb://127.0.0.1:27017/service_demo main.js
```

Run MongoDB verification:

```bash
docker compose exec -T \
  -w /tmp/comp642_phase12/mongo \
  mongodb mongosh --quiet \
  mongodb://127.0.0.1:27017/ticketing verify.js
```

Expected baseline: 15 event documents, 7 PASS results, no FAIL results. Inspect the output because verify.js prints failures rather than exiting nonzero for every failed assertion.

The port is 27017 inside Docker. Port 27018 is the configured host mapping.

The CRUD demo rebuilds service_demo.event_content, not the main ticketing.event_content collection.

Temporary copied files must be recreated if the MongoDB container is replaced.