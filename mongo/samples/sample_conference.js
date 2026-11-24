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
      userId: 204,
      rating: 5,
      comment: "Excellent presentations. I learned alot of new information."
    }
  ]
};

db.event_content.updateOne(
  { eventId: conference.eventId},
  { $setOnInsert: conference},
  { upsert: true}
);