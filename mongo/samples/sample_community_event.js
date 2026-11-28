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

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: communityEventReviews, ...communityEventContent} = communityEvent;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: communityEvent.eventId},
  {
    $set: communityEventContent,
    $setOnInsert: { reviews: communityEventReviews}
  },
  { upsert: true}
);
