"""Read-only baseline audit for COMP 642 Phases 1 and 2.

Run from the repository root on the merged project baseline:
    python scripts/verify_phase12_integration.py

Uses .env locally. Does not write to PostgreSQL or MongoDB.
Expected MongoDB query IDs are valid for the original 15-document sample dataset.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')


def check(condition: bool, description: str) -> None:
    if not condition:
        raise AssertionError(f'FAIL: {description}')
    print(f'PASS: {description}')


def ids(collection, query: dict) -> set[int]:
    return {doc['eventId'] for doc in collection.find(query, {'_id': 0, 'eventId': 1})}


def main() -> None:
    manifest = json.loads((ROOT / 'contracts/seed_event_ids.json').read_text())['events']
    expected = {item['eventId']: item['category'] for item in manifest}
    check(len(manifest) == len(expected) == 15, 'Manifest has 15 unique event IDs')

    with psycopg.connect(os.environ['DATABASE_URL'], connect_timeout=5) as con:
        with con.cursor() as cur:
            cur.execute('SELECT event_id, category FROM events')
            sql_events = dict(cur.fetchall())
            cur.execute('SELECT user_id FROM users')
            user_ids = {row[0] for row in cur.fetchall()}

    check(sql_events == expected, 'PostgreSQL event IDs/categories match manifest')

    with MongoClient(os.environ['MONGO_URL'], serverSelectionTimeoutMS=5000) as client:
        mongo = client[os.getenv('MONGO_DB', 'ticketing')]
        collection = mongo.event_content
        docs = list(collection.find({}, {'_id': 0}))
        check(len(docs) == 15, 'MongoDB has 15 event_content documents')
        check(all(type(d.get('eventId')) is int for d in docs), 'MongoDB event IDs are integers')
        mongo_events = {d['eventId']: d.get('eventType') for d in docs}
        check(len(mongo_events) == 15 and mongo_events == expected,
              'MongoDB event IDs/types match PostgreSQL and manifest')

        check(all(
            isinstance(d.get('description'), str)
            and isinstance(d.get('tags'), list)
            and isinstance(d.get('reviews'), list)
            and ('ageRestriction' not in d or type(d['ageRestriction']) is int)
            for d in docs
        ), 'Core MongoDB fields and age restriction types are valid')

        for d in docs:
            for r in d['reviews']:
                check_condition = (
                    type(r.get('userId')) is int and r['userId'] in user_ids
                    and type(r.get('rating')) is int and 1 <= r['rating'] <= 5
                    and isinstance(r.get('comment'), str)
                )
                if not check_condition:
                    raise AssertionError(f"FAIL: Invalid review in event {d['eventId']}: {r!r}")
        print('PASS: All MongoDB reviews refer to existing PostgreSQL users, with valid ratings')

        indexes = collection.index_information().values()
        check(any(info.get('unique') is True and info.get('key') == [('eventId', 1)]
                  for info in indexes), 'Unique eventId index exists')

        query_checks = [
            ('M01: AI tag', {'tags': 'AI'}, {101}),
            ('M02: Maria Chen speaker', {'speakers.name': 'Maria Chen'}, {101}),
            ('M03: rating at least 4', {'reviews.rating': {'$gte': 4}}, {101, 102, 107}),
            ('M04: Indie concerts', {'eventType': 'concert', 'genres': 'Indie'}, {102}),
            ('M05: AI or Python tag', {'$or': [{'tags': 'AI'}, {'tags': 'Python'}]},
             {101, 105, 115}),
            ('M06: Matadors home basketball', {
                'eventType': 'sporting_event', 'sport': 'Basketball',
                'teams': {'$elemMatch': {'name': 'Northridge Matadors', 'role': 'home'}}
            }, {103}),
            ('M07: concerts with age restriction <= 13', {
                'eventType': 'concert', 'ageRestriction': {'$lte': 13}
            }, {107, 113}),
            ('M08: user 7 rating at least 4', {
                'reviews': {'$elemMatch': {'userId': 7, 'rating': {'$gte': 4}}}
            }, {101, 107}),
        ]
        for name, query, wanted in query_checks:
            actual = ids(collection, query)
            check(actual == wanted,
                  f'{name} returns expected IDs {sorted(wanted)} (actual {sorted(actual)})')

        event101 = collection.find_one({'eventId': 101})
        check(collection.find_one({'eventId': 999}) is None
              and event101 is not None
              and 'upcoming applications' not in event101.get('description', '')
              and not any(r.get('userId') == 4 for r in event101.get('reviews', [])),
              'service_demo CRUD changes did not affect ticketing')

    print('\nPASS: COMP 642 Phase 1/2 cross-database baseline audit')
    print('NOTE: FastAPI, Redis behavior and eventual cross-database writes are Phase 3/4 checks.')


if __name__ == '__main__':
    main()
