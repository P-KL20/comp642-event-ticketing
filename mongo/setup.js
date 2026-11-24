// Load project's initial mongo docs and create indexes

db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

print("Preparing database: " + db.getName());

load("./index.js");
load("./load_docs.js");

print("Event documents:");
printjson(db.event_content.find().sort({ eventId: 1 }).toArray());