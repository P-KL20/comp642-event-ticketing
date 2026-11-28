const conference3 = {
  "eventId": 114,
  "eventType": "conference",
  "description": "A conference on sustainable engineering and clean energy.",
  "tags": [
    "Sustainability",
    "Engineering",
    "Clean Energy"
  ],
  "speakers": [
    {
      "name": "Avery Morgan",
      "organization": "Example Energy Institute",
      "topics": [
        "Solar energy",
        "Energy storage"
      ]
    }
  ],
  "schedule": [
    {
      "time": "09:30",
      "session": "Clean Energy Systems",
      "room": "Main Hall"
    }
  ],
  "posterTopics": [
    "Renewable energy",
    "Sustainable materials"
  ],
  "reviews": []
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: conference3Reviews, ...conference3Content} = conference3;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: conference3.eventId},
  {
    $set: conference3Content,
    $setOnInsert: { reviews: conference3Reviews}
  },
  { upsert: true}
);
