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

db.event_content.updateOne(
  { eventId: communityEvent2.eventId},
  { $setOnInsert: communityEvent2},
  { upsert: true}
);
