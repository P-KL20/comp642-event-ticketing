// Verify ticketing.event_content after setup and the CRUD demo
// Run from the mongo dir after setup.js and main.js

process.env.MONGO_DB = "ticketing";
db = db.getSiblingDB("ticketing");

// PostgreSQL seed users 1-12
const VALID_USER_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];

const results = [];

function check(label, passed) {
  results.push((passed ? "PASS  " : "FAIL  ") + label);
}

const events = db.event_content.find().toArray();

//// Document count and duplicates

check("ticketing.event_content has 15 documents", events.length === 15);

const eventIds = events.map(e => e.eventId);
check("No duplicate eventIds", new Set(eventIds).size === eventIds.length);

//// Manifest match

const manifest = JSON.parse(fs.readFileSync("../contracts/seed_event_ids.json", "utf8")).events;

const matchesManifest = manifest.length === events.length && manifest.every(m =>
  events.some(e => e.eventId === m.eventId && e.eventType === m.category)
);
check("All eventIds and eventTypes match seed_event_ids.json", matchesManifest);

//// Unique index

const hasUniqueIndex = db.event_content.getIndexes().some(i =>
  i.key.eventId === 1 && i.unique === true
);
check("Unique index on eventId exists", hasUniqueIndex);

//// Queries

print("Running queries.js:");
load("./queries.js");

const queryResults = [
  taggedEvents, speakerEvents, ratingFourEvents, indieConcerts,
  pythonAIInterests, homeGames, familyFriendlyConcerts, userFavorites
];
check("All 8 queries return results", queryResults.every(r => r.length > 0));

//// Review user IDs

const reviewUserIds = events.flatMap(e => (e.reviews || []).map(r => r.userId));
check("All review userIds are valid", reviewUserIds.every(id => VALID_USER_IDS.includes(id)));

//// CRUD demo did not touch ticketing

const event101 = db.event_content.findOne({ eventId: 101});
const demoUntouched =
  db.event_content.findOne({ eventId: 999}) === null &&
  !event101.reviews.some(r => r.userId === 4) &&
  !event101.description.includes("upcoming applications");
check("CRUD demo changes are not in ticketing", demoUntouched);

//// Summary

print("\nVerification results:");
results.forEach(r => print(r));
