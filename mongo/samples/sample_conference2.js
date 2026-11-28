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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: conference2Reviews, ...conference2Content} = conference2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: conference2.eventId},
  {
    $set: conference2Content,
    $setOnInsert: { reviews: conference2Reviews}
  },
  { upsert: true}
);
