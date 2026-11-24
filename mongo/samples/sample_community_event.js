const communityEvent = {
  "eventId": 106,
  "eventType": "community_event",
  "description": "A neighborhood park cleanup and recycling day.",
  "tags": [
    "Community",
    "Environment",
    "Volunteering"
  ],
  "organizer": "Neighborhood Volunteer Group",
  "activities": [
    "Litter collection",
    "Recycling sorting"
  ],
  "volunteerRoles": [
    "Cleanup volunteer",
    "Supply coordinator"
  ],
  "suppliesProvided": [
    "Gloves",
    "Trash bags"
  ],
  "minimumAge": 12,
  "reviews": []
};

db.event_content.updateOne(
  { eventId: communityEvent.eventId},
  { $setOnInsert: communityEvent},
  { upsert: true}
);
