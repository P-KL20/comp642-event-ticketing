# MongoDB document-model diagram
![MongoDB model](diagrams/mongodb_document-model_diagram.png)
 

# MongoDB Setup 

The setup instructions for the MongoDB implementation are located in: [mongo/run_mongo.md](../mongo/run_mongo.md)

# MongoDB Implementation: Structure of Sample Documents

Below, there is one example of each event type in `event_content`. Each document shares the same default fields of (`eventId`, `eventType`, `description`, `tags`, `reviews`) and then each document type has its own fields added on. 


## Conference (101)

```js
{
  eventId: 101,
  eventType: "conference",
  description: "A conference about AI and data science.",
  tags: ["AI", "Data Science"],

  speakers: [
    { name: "Maria Chen", organization: "TechAI", topics: ["Generative AI", "RAG", "Agents"]}
  ],

  schedule: [
    { time: "09:00", session: "Opening Keynote", room: "Grand Ballroom"}
  ],

  reviews: [
    { userId: 7, rating: 5, comment: "Excellent presentations. I learned alot of new information."}
  ]
}
```

- `speakers`: array of objects, each with its own `topics` array. Query 2 finds events by speaker name.
- `schedule`: sessions with time and room. Onkly conferences use this.
- `reviews`: user 7 purchased tickets to 101 in the SQL seed.

## Concert (102)

```js
{
  eventId: 102,
  eventType: "concert",
  description: "An evening of live rock and alternative music.",
  tags: ["Live Music", "Rock", "Indie"],

  performers: ["Artist A", "Artist B", "Band C"],
  genres: ["Rock", "Alternative", "Indie"],
  ageRestriction: 18,

  reviews: [
    { userId: 2, rating: 4, comment: "Great performances and venue organization"}
  ]
}
```

- `performers`, `genres`: The person/band/artist playing and associated genres. Query 4 uses `genres` to find Indie concerts.
- `ageRestriction`: only used by concerts. Query 7 uses it to find family-friendly shows.
- `reviews`: user 2 bought tickets to 102 in the SQL seed.

## Sporting event (103)

```js
{
  eventId: 103,
  eventType: "sporting_event",
  description: "A university basketball game.",
  tags: ["Sports", "Basketball", "University"],

  sport: "Basketball",
  teams: [
    { name: "Northridge Matadors", role: "home"},
    { name: "Fresno Bulldogs", role: "away"}
  ],
  competition: { name: "University Basketball League", stage: "Regular Season"},

  reviews: []
}
```

- `sport`: The type of sport. Kept separate from `tags` for quick filter availability.
- `teams`: each team has a `role`. Query 6 uses that to find Matador home games.
- `competition`: a nested object (league and stage) instead of separate columns.
- `reviews: []`: no reviews yet. The array is still there so `$push` can work in the future to append reviews.

## University event (104)

```js
{
  eventId: 104,
  eventType: "university_event",
  description: "A campus showcase of student research projects.",
  tags: ["University", "Research", "Student Projects"],

  department: "Graduate Studies",
  audience: ["Students", "Faculty", "Community"],
  activities: ["Poster presentations", "Research demonstrations"],
  registrationRequired: false,

  reviews: []
}
```

- `department`: Which department is hosting the event.
- `audience`: The intended audience. An array since campus events are often open to more than one group.
- `activities`: The activites taking place at the given event.
- `registrationRequired`: true/false to denote event requirement. Other university events (like the career fair, 111) swap these for fields like `employers` and `resumeRecommended`, which shows that even documents of the same type can differ.

## Workshop (105)

```js
{
  eventId: 105,
  eventType: "workshop",
  description: "An introductory workshop on using Python to create math educational tools",
  tags: ["Python", "K12 Education", "Math"],

  instructor: { name: "Alex Rivera", organization: "Community College Computing Lab"},
  materials: ["Laptop", "Python installation"],
  prerequisites: ["Basic programming knowledge"],

  reviews: []
}
```

- `instructor`: Who is leading the event. It is a nested object, since a workshop usually has one lead person with a name and organization.
- `materials`: Any materials that the attendees should bring with them.
- `prerequisites`: KNowledge that attendees should know before the even. Only workshops need these. Query 5 can match it by its `Python` tag.

## Community event (106)

```js
{
  eventId: 106,
  eventType: "community_event",
  description: "A neighborhood park cleanup and recycling day.",
  tags: ["Community", "Environment", "Volunteering"],

  organizer: "Neighborhood Volunteer Group",
  activities: ["Litter collection", "Recycling sorting"],
  volunteerRoles: ["Cleanup volunteer", "Supply coordinator"],
  suppliesProvided: ["Gloves", "Trash bags"],
  minimumAge: 12,

  reviews: []
}
```

- `organizer`: The group running the event.
- `activities`, `volunteerRoles`: What the attendees will be doing and which roles they can sign up for.
- `suppliesProvided`: Materials and supplies provided, so volunteers know what not to bring.
- `minimumAge`: Is similar to a concert's `ageRestriction`, but named for this type. The other community event (food drive, 112) uses different fields instead, like `beneficiary` and `acceptedDonations`.

# MongoDB Design Decisions


## Varying event fields for event types

Each event type needs different information. A concert needs performers and an age restriction, a conference needs speakers and a schedule, and a sporting event needs teams.
In PostgreSQL, this would require either one table with many columns that are NULL for most rows, or a separate table for each event type that must be joined.
In MongoDB, each document stores only the fields that apply to its event type, and all event types are kept in the same collection.
The `eventType` field identifies the type of event, so the application knows which fields the document contains.

## Embedding reviews and nested data

Reviews, speakers, schedules, and teams are always displayed together with their event, and they are not used without the event.
Because this data is embedded in the event document, a single read returns all of an event's information without any joins.
This matches the event-detail endpoint (`GET /events/{id}`), which needs the full event in one request.
Adding a new review requires only one `$push` update on the event document.

## Indexing

The `event_content` collection has a unique index on `eventId`.
- **Fast lookups:** When an event is found by its ID, MongoDB uses the index instead of scanning every document in the collection.
The API performs this lookup on every event-detail request.
- **No duplicates:** MongoDB rejects any new document that has the same `eventId` as an existing document.
Together with the upsert in the sample loader, this means running the setup script again does not create duplicate events.

## Limitations

- **No cross-database validation:** MongoDB cannot check whether an `eventId` or `userId` exists in PostgreSQL.
The application is responsible for keeping the two databases consistent, and `verify.js` checks that every review `userId` matches a user in the PostgreSQL seed data (IDs 1-12).
- **Document size limit:** A MongoDB document cannot be larger than 16 MB.
This is not a problem for the project's sample data, but an event with a very large number of reviews could reach this limit, and the reviews would then need to be moved to a separate collection.
- **No schema validation:** MongoDB does not reject documents with misspelled or missing fields.
Schema validation with `$jsonSchema` could be added to enforce required fields and data types.
- **Single index:** Only `eventId` is indexed, so queries on other fields, such as `tags`, `genres`, or `reviews`, scan the entire collection.
This is acceptable for 15 documents, but larger collections would need additional indexes on the fields used in queries.
- **Removed fields are not deleted:** Running the setup script again updates fields that were changed in a sample file, but it does not remove fields that were deleted from the sample file.
To remove a field, the collection must be dropped and the sample data loaded again.
- An additional read-only cross-database audit was executed after merging both components. The audit confirmed that the 15 MongoDB event documents match PostgreSQL and the approved event manifest, validated review-user references against live PostgreSQL users, and checked the exact results of all eight MongoDB queries. Evidence is stored in results/evidence/mongo/cross_db_after_merge.txt.
