 const workshop = {
  eventId: 105,
  eventType: "workshop",
  description: "An introductory workshop on using Python to create math educational tools",
  tags: ["Python", "K12 Education", "Math"],

  instructor: {
    name: "Alex Rivera",
    organization: "Community College Computing Lab"
  },

  materials: ["Laptop", "Python installation"],
  prerequisites: ["Basic programming knowledge"],

  reviews: []
};

db.event_content.updateOne(
  { eventId: workshop.eventId},
  { $setOnInsert: workshop},
  { upsert: true}
);