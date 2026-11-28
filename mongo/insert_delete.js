
db = db.getSiblingDB("service_demo");

const TEMP_EVENT_ID = 999;

const tempEvent = {
  eventId: TEMP_EVENT_ID,
  eventType: "workshop",
  description: "Temporary event to demonstrate insertOne() and deleteOne()",
  tags: ["Demo", "Temporary"],
  reviews: []
};


//// insertOne() to create temp doc

print("\nINSERT: Add temporary event" + TEMP_EVENT_ID + "with insertOne()");

const insertResult = db.event_content.insertOne(tempEvent);

print("\nInsert result:");
printjson(insertResult);

print("\nInserted document:");
printjson(db.event_content.findOne({ _id: insertResult.insertedId}));

print("\nDocument count with temp event: " + db.event_content.countDocuments());
////


//// deleteOne() to remove temp doc as above

print("\nDELETE: Remove temporary event " + TEMP_EVENT_ID);

const deleteResult = db.event_content.deleteOne({ _id: insertResult.insertedId});

print("\nDeletion result:");
printjson(deleteResult);

print("\nAfter deletion (should be null):");
printjson(db.event_content.findOne({ eventId: TEMP_EVENT_ID}));

print("\nDocument count after deletion: " + db.event_content.countDocuments());
////