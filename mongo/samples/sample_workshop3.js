const workshop3 = {
  "eventId": 115,
  "eventType": "workshop",
  "description": "A beginner workshop on building web APIs with Python.",
  "tags": [
    "Python",
    "Web Development",
    "APIs"
  ],
  "instructor": {
    "name": "Sam Lee",
    "organization": "Community Developer Group"
  },
  "materials": [
    "Laptop",
    "Python installation",
    "Code editor"
  ],
  "prerequisites": [
    "Basic Python knowledge"
  ],
  "learningOutcomes": [
    "Create an API route",
    "Validate request data",
    "Test an endpoint"
  ],
  "reviews": []
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: workshop3Reviews, ...workshop3Content} = workshop3;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: workshop3.eventId},
  {
    $set: workshop3Content,
    $setOnInsert: { reviews: workshop3Reviews}
  },
  { upsert: true}
);
