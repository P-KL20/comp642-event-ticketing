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
      userId: 7,
      rating: 5,
      comment: "Amazing vibe and people! Great sound and viewing areas."
    }
  ]
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: concert2Reviews, ...concert2Content} = concert2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: concert2.eventId},
  {
    $set: concert2Content,
    $setOnInsert: { reviews: concert2Reviews}
  },
  { upsert: true}
);