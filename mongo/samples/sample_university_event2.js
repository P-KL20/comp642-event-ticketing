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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: universityEvent2Reviews, ...universityEvent2Content} = universityEvent2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: universityEvent2.eventId},
  {
    $set: universityEvent2Content,
    $setOnInsert: { reviews: universityEvent2Reviews}
  },
  { upsert: true}
);
