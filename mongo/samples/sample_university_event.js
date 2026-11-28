const universityEvent = {
  "eventId": 104,
  "eventType": "university_event",
  "description": "A campus showcase of student research projects.",
  "tags": [
    "University",
    "Research",
    "Student Projects"
  ],
  "department": "Graduate Studies",
  "audience": [
    "Students",
    "Faculty",
    "Community"
  ],
  "activities": [
    "Poster presentations",
    "Research demonstrations"
  ],
  "registrationRequired": false,
  "reviews": []
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: universityEventReviews, ...universityEventContent} = universityEvent;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: universityEvent.eventId},
  {
    $set: universityEventContent,
    $setOnInsert: { reviews: universityEventReviews}
  },
  { upsert: true}
);
