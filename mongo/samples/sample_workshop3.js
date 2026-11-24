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

db.event_content.updateOne(
  { eventId: workshop3.eventId},
  { $setOnInsert: workshop3},
  { upsert: true}
);
