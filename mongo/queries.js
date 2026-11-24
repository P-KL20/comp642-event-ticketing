db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

////

print("Query 1: Find events tagged AI");

const taggedEvents = db.event_content.find({
  tags: "AI"
}).toArray();

printjson(taggedEvents);

////

print("\nQuery 2: Find events with Maria Chen");

const speakerEvents = db.event_content.find(
    { "speakers.name": "Maria Chen"},
    { _id: 0, eventId: 1, eventType: 1, speakers: 1} // projection to hide _id and return only event id, type, and speakers
).toArray();

printjson(speakerEvents);

////

print("\nQuery 3: Find events with review of 4 or higher");

const ratingFourEvents = db.event_content.find(
    { "reviews.rating": { $gte: 4 }}, // review rating greater than or equal to 4
    { _id: 0, eventId: 1, eventType: 1, reviews: 1}
).toArray();

printjson(ratingFourEvents);

////

print("\nQuery 4: Find Indie concerts:");

const indieConcerts = db.event_content.find(
    { eventType: "concert", genres: "Indie"},
    { _id: 0, eventId: 1, performers: 1, genres: 1}
).toArray();

printjson(indieConcerts);

////

print("\nQuery 5: Find events tagged AI or Python");

const pythonAIInterests = db.event_content.find(
  {
    $or: [
      { tags: "AI"},
      { tags: "Python"}
    ]
  },
  { _id: 0, eventId: 1, eventType: 1, tags: 1}
).toArray();

printjson(pythonAIInterests);

////

print("Query 6: Find Matadors home basketball games");

const homeGames = db.event_content.find(
  {
    eventType: "sporting_event",
    sport: "Basketball",
    teams: {
      $elemMatch: {
        name: "Northridge Matadors",
        role: "home"
      }
    }
  },
  { _id: 0, eventId: 1, sport: 1, teams: 1}
).toArray();

printjson(homeGames);

////

print("\nQuery 7: Find concerts with a minimum age of 13 or below");

const familyFriendlyConcerts = db.event_content.find(
  {
    $and: [
      { eventType: "concert" },
      { ageRestriction: { $lte: 13}}
    ]
  },
  { _id: 0, eventId: 1, performers: 1, ageRestriction: 1 }
).toArray();

printjson(familyFriendlyConcerts);

////

 print("\nQuery 8: Find events user 204 rated 4 or higher");

const userFavorites = db.event_content.find(
  {
    reviews: {
      $elemMatch: {
        userId: 204,
        rating: { $gte: 4}
      }
    }
  },
  { _id: 0, eventId: 1, eventType: 1, reviews: 1}
).toArray();

printjson(userFavorites);