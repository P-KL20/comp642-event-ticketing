db = db.getSiblingDB(process.env.MONGO_DB || "ticketing");

load("samples/sample_conference.js");
load("samples/sample_concert.js");
load("samples/sample_sporting_event.js");
load("samples/sample_university_event.js");
load("samples/sample_workshop.js");
load("samples/sample_community_event.js");
load("samples/sample_concert2.js");
load("samples/sample_conference2.js");
load("samples/sample_workshop2.js");
load("samples/sample_sporting_event2.js");
load("samples/sample_university_event2.js");
load("samples/sample_community_event2.js");
load("samples/sample_concert3.js");
load("samples/sample_conference3.js");
load("samples/sample_workshop3.js");
