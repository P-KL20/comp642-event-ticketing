const sportingEvent = {
  eventId: 103,
  eventType: "sporting_event",
  description: "A university basketball game.",
  tags: ["Sports", "Basketball", "University"],

  sport: "Basketball",

  teams: [
    {
      name: "Northridge Matadors",
      role: "home"
    },
    {
      name: "Fresno Bulldogs",
      role: "away"
    }
  ],

  competition: {
    name: "University Basketball League",
    stage: "Regular Season"
  },

  reviews: []
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: sportingEventReviews, ...sportingEventContent} = sportingEvent;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: sportingEvent.eventId},
  {
    $set: sportingEventContent,
    $setOnInsert: { reviews: sportingEventReviews}
  },
  { upsert: true}
);