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
      userId: 2,
      rating: 4,
      comment: "Great performances and venue organization"
    }
  ]
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: concertReviews, ...concertContent} = concert;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: concert.eventId},
  {
    $set: concertContent,
    $setOnInsert: { reviews: concertReviews}
  },
  { upsert: true}
);