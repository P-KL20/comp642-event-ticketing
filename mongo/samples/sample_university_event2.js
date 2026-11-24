const universityEvent2 = {
  "eventId": 111,
  "eventType": "university_event",
  "description": "A campus career fair connecting students with local employers.",
  "tags": [
    "University",
    "Careers",
    "Networking"
  ],
  "department": "Career Center",
  "audience": [
    "Students",
    "Recent graduates"
  ],
  "employers": [
    {
      "name": "Example Software Studio",
      "industries": [
        "Software"
      ]
    },
    {
      "name": "Example Analytics Group",
      "industries": [
        "Data Analytics"
      ]
    }
  ],
  "resumeRecommended": true,
  "reviews": []
};

db.event_content.updateOne(
  { eventId: universityEvent2.eventId},
  { $setOnInsert: universityEvent2},
  { upsert: true}
);
