const communityEvent2 = {
  "eventId": 112,
  "eventType": "community_event",
  "description": "A community food drive supporting a local pantry.",
  "tags": [
    "Community",
    "Food Drive",
    "Volunteering"
  ],
  "organizer": "Community Outreach Collective",
  "beneficiary": "Neighborhood Food Pantry",
  "acceptedDonations": [
    "Canned vegetables",
    "Rice",
    "Pasta"
  ],
  "volunteerRoles": [
    "Donation intake",
    "Sorting",
    "Packing"
  ],
  "dropOffInstructions": "Bring unopened, shelf-stable food to the collection tables.",
  "reviews": []
};

// Separate reviews so existing reviews are kept when sample content is corrected
const { reviews: communityEvent2Reviews, ...communityEvent2Content} = communityEvent2;

// Always apply the latest sample content, but only seed reviews on first insert
db.event_content.updateOne(
  { eventId: communityEvent2.eventId},
  {
    $set: communityEvent2Content,
    $setOnInsert: { reviews: communityEvent2Reviews}
  },
  { upsert: true}
);
