// Create indexes for event_content collection
// Prevent duplicate IDs

db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

print("Create a unique index on eventId:");

printjson(
  db.event_content.createIndex(
    { eventId: 1},
    { unique: true}
  )
);

print("\nIndexes on event_content:");

printjson(db.event_content.getIndexes());