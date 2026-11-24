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

db.event_content.updateOne(
  { eventId: universityEvent.eventId},
  { $setOnInsert: universityEvent},
  { upsert: true}
);
