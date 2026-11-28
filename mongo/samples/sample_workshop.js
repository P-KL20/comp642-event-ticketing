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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: workshopReviews, ...workshopContent} = workshop;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: workshop.eventId},
  {
    $set: workshopContent,
    $setOnInsert: { reviews: workshopReviews}
  },
  { upsert: true}
);