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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: sportingEvent2Reviews, ...sportingEvent2Content} = sportingEvent2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: sportingEvent2.eventId},
  {
    $set: sportingEvent2Content,
    $setOnInsert: { reviews: sportingEvent2Reviews}
  },
  { upsert: true}
);
