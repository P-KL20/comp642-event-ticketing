const conference = {
  eventId: 101,
  eventType: "conference",
  description: "A conference about AI and data science.",
  tags: ["AI", "Data Science"],

  speakers: [
    {
      name: "Maria Chen",
      organization: "TechAI",
      topics: ["Generative AI", "RAG", "Agents"]
    }
  ],

  schedule: [
    {
      time: "09:00",
      session: "Opening Keynote",
      room: "Grand Ballroom"
    }
  ],

  reviews: [
    {
      userId: 7,
      rating: 5,
      comment: "Excellent presentations. I learned alot of new information."
    }
  ]
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: conferenceReviews, ...conferenceContent} = conference;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: conference.eventId},
  {
    $set: conferenceContent,
    $setOnInsert: { reviews: conferenceReviews}
  },
  { upsert: true}
);