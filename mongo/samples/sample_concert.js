const concert = {
  eventId: 102,
  eventType: "concert",
  description: "An evening of live rock and alternative music.",
  tags: ["Live Music", "Rock", "Indie"],

  performers: ["Artist A", "Artist B", "Band C"],
  genres: ["Rock", "Alternative", "Indie"],
  ageRestriction: 18,

  reviews: [
    {
      userId: 204,
      rating: 4,
      comment: "Great performances and venue organization"
    }
  ]
};

db.event_content.updateOne(
  { eventId: concert.eventId},
  { $setOnInsert: concert},
  { upsert: true}
);