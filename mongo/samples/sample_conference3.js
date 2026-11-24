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

db.event_content.updateOne(
  { eventId: conference3.eventId},
  { $setOnInsert: conference3},
  { upsert: true}
);
