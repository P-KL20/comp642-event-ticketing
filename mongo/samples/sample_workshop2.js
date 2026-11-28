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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: workshop2Reviews, ...workshop2Content} = workshop2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: workshop2.eventId},
  {
    $set: workshop2Content,
    $setOnInsert: { reviews: workshop2Reviews}
  },
  { upsert: true}
);
