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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: concert3Reviews, ...concert3Content} = concert3;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: concert3.eventId},
  {
    $set: concert3Content,
    $setOnInsert: { reviews: concert3Reviews}
  },
  { upsert: true}
);
