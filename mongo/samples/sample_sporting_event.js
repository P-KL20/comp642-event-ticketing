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

db.event_content.updateOne(
  { eventId: sportingEvent.eventId},
  { $setOnInsert: sportingEvent},
  { upsert: true}
);