// Remove event content for festival 206
// Print document before delection, the deletion results, and the lookup to confirm deletion


db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

print("\nDELETE: Remove festival 107");

print("\nBefore deletion:");
printjson(db.event_content.findOne({ eventId: 107}));

const deleteResult = db.event_content.deleteOne({
  eventId: 107
});

print("\nDeletion result:");
printjson(deleteResult);

print("\nAfter deletion:");
printjson(db.event_content.findOne({ eventId: 107}));