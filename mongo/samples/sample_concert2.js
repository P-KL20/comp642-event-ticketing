const concert2 = {
  eventId: 107,
  eventType: "concert",
  description: "An daytime festival of alternative pop and dance music.",
  tags: ["Live Music", "Festival", "Pop", "Dance", "Alternative"],

  performers: ["Artist A", "Artist B", "Band C", "Band D", "DJ E"],
  genres: ["Pop", "Dance", "Alternative"],
  ageRestriction: 5,

  reviews: [
    {
      userId: 204,
      rating: 5,
      comment: "Amazing vibe and people! Great sound and viewing areas."
    }
  ]
};

db.event_content.updateOne(
  { eventId: concert2.eventId},
  { $setOnInsert: concert2},
  { upsert: true}
);