
With Docker desktop running, run the following commands from root, to run the MongoDB pipeline:

```bash
docker compose up -d
```

Then, load the project's MongoDB samples and create indices:

```bash
cd mongo
MONGO_DB=ticketing mongosh "mongodb://127.0.0.1:27018/ticketing" --quiet setup.js
```

To run the CRUD demonstration from the mongo dir:

```bash
mongosh "mongodb://127.0.0.1:27018/service_demo" --quiet main.js
```

The demo will rebuild service_demo.event_content, run queries, update a document, and delete a document. It does not modify ticketing. 