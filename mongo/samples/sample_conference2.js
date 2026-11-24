const conference2 = {
  "eventId": 108,
  "eventType": "conference",
  "description": "A conference on cybersecurity and data privacy.",
  "tags": [
    "Cybersecurity",
    "Privacy"
  ],
  "speakers": [
    {
      "name": "Jordan Patel",
      "organization": "Example Security Lab",
      "topics": [
        "Data privacy",
        "Secure systems"
      ]
    }
  ],
  "schedule": [
    {
      "time": "10:00",
      "session": "Privacy in Connected Systems",
      "room": "Room A"
    }
  ],
  "tracks": [
    "Security",
    "Privacy"
  ],
  "reviews": []
};

db.event_content.updateOne(
  { eventId: conference2.eventId},
  { $setOnInsert: conference2},
  { upsert: true}
);
