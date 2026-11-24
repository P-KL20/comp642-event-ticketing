const sportingEvent2 = {
  "eventId": 110,
  "eventType": "sporting_event",
  "description": "A university volleyball match.",
  "tags": [
    "Sports",
    "Volleyball",
    "University"
  ],
  "sport": "Volleyball",
  "teams": [
    {
      "name": "Northridge Matadors",
      "role": "home"
    },
    {
      "name": "Coastal Waves",
      "role": "away"
    }
  ],
  "competition": {
    "name": "University Volleyball Invitational",
    "stage": "Group Stage"
  },
  "reviews": []
};

db.event_content.updateOne(
  { eventId: sportingEvent2.eventId},
  { $setOnInsert: sportingEvent2},
  { upsert: true}
);
