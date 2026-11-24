// Update conference 105 and show before and after of event information

db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

print("Update: Modify conference 101's description");

print("\nBefore:");
printjson(db.event_content.findOne({ eventId: 101}));

////

const updateResult = db.event_content.updateOne(
  { eventId: 101},
  {
    $set: {
      description: "A conference exploring AI and data science, and upcoming applications in industry."
    }
  }
);


print("\nAfter:");
printjson(db.event_content.findOne({ eventId: 101}));
