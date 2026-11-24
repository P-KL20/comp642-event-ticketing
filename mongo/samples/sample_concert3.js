const concert3 = {
  "eventId": 113,
  "eventType": "concert",
  "description": "An evening of acoustic folk and jazz performances.",
  "tags": [
    "Live Music",
    "Acoustic",
    "Jazz"
  ],
  "performers": [
    "The Cedar Trio",
    "Maya Ellis"
  ],
  "genres": [
    "Folk",
    "Jazz"
  ],
  "ageRestriction": 0,
  "seatingStyle": "Seated",
  "reviews": []
};

db.event_content.updateOne(
  { eventId: concert3.eventId},
  { $setOnInsert: concert3},
  { upsert: true}
);
