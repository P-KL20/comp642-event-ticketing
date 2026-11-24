const workshop2 = {
  "eventId": 109,
  "eventType": "workshop",
  "description": "A hands-on introduction to digital music production.",
  "tags": [
    "Music",
    "Audio",
    "Production"
  ],
  "instructor": {
    "name": "Taylor Brooks",
    "organization": "Community Music Studio"
  },
  "materials": [
    "Laptop",
    "Headphones"
  ],
  "prerequisites": [
    "Basic computer skills"
  ],
  "learningOutcomes": [
    "Arrange a short track",
    "Apply basic audio effects"
  ],
  "reviews": []
};

db.event_content.updateOne(
  { eventId: workshop2.eventId},
  { $setOnInsert: workshop2},
  { upsert: true}
);
