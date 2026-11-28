// Update conference 101 and show before and after of event information

db = db.getSiblingDB("service_demo");

print("Update: Modify conference 101's description");

print("\nBefore:");
printjson(db.event_content.findOne({ eventId: 101}));


//// Update operator for description of event 101

const updateResult = db.event_content.updateOne(
  { eventId: 101},
  {
    $set: {
      description: "A conference exploring AI and data science, and upcoming applications in industry."
    }
  }
);

print("\nUpdate result:");
printjson(updateResult);

print("\nAfter:");
printjson(db.event_content.findOne({ eventId: 101}));
////


//// Appemnd a new review to event 101 with a push

print("\nUPDATE: Append a review to conference 101 with $push");

print("\nReviews before:");
printjson(db.event_content.findOne({ eventId: 101 }, { _id: 0, eventId: 1, reviews: 1})); // proj to print only event id and reviews

const pushResult = db.event_content.updateOne(
  { eventId: 101},
  {
    $push: {
      reviews: {
        userId: 4,
        rating: 5,
        comment: "Excellent speakers and well-organized sessions"
      }
    }
  }
);

print("\nPush result:");
printjson(pushResult);

print("\nReviews after:");
printjson(db.event_content.findOne({ eventId: 101 }, { _id: 0, eventId: 1, reviews: 1})); // proj to print only event id and reviews
////