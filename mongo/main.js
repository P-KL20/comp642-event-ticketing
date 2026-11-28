// Rebuilds service_demo.event_content and runs entire Mongo pipeline

process.env.MONGO_DB = "service_demo";
db = db.getSiblingDB(process.env.MONGO_DB);

print("\nPreparing database: " + db.getName());
printjson(db.event_content.drop());
printjson(db.createCollection("event_content"));

print("\nLoading sample events");
load("./load_docs.js");
printjson(db.event_content.find().sort({ eventId: 1 }).toArray());

print("\nCreating indexes");
load("./index.js");

print("\nRunning queries");
load("./queries.js");

print("\nUpdating an event");
load("./update.js");

print("\nInserting and deleting a temporary event");
load("./insert_delete.js"); // mod from separate operations

print("\nFinal documents");
printjson(db.event_content.find().sort({ eventId: 1 }).toArray());

print("\nVerifying ticketing.event_content was not modified");
const count = db.getSiblingDB("ticketing").event_content.countDocuments();
print("ticketing.event_content document count: " + count); // should be 15 documents