# Tests for admin endpoints: PostgreSQL writes + cache invalidation, and reports

import random
from decimal import Decimal

import redis

from app.services import trending as trending_service


def new_event(client, **overrides) -> dict:
    body = {
        "eventId": random.randint(100_000, 999_999),
        "venueId": 1,
        "title": "Admin Test Event",
        "category": "workshop",
        "startTime": "2027-02-01T18:00:00Z",
        **overrides,
    }
    response = client.post("/admin/events", json=body)
    assert response.status_code == 201
    return response.json()


def new_ticket_type(client, event_id: int, name: str = "General Admission") -> dict:
    response = client.post(f"/admin/events/{event_id}/ticket-types",
                           json={"name": name, "price": "30.00", "capacity": 50})
    assert response.status_code == 201
    return response.json()


def redis_down(*args, **kwargs):
    raise redis.ConnectionError("simulated Redis outage")


#### POST admin/events

def test_create_event_defaults_to_draft_without_mongo_content(client):
    event = new_event(client)
    assert event["status"] == "draft"
    assert event["ticketTypes"] == []
    detail = client.get(f"/events/{event['eventId']}").json()
    assert detail["content"] is None  # no MongoDB document for a new event


def test_create_event_duplicate_id(client):
    event = new_event(client)
    again = client.post("/admin/events", json={
        "eventId": event["eventId"], "venueId": 1, "title": "Dup",
        "category": "workshop", "startTime": "2027-02-01T18:00:00Z",
    })
    assert again.status_code == 409


def test_create_event_unknown_venue(client):
    response = client.post("/admin/events", json={
        "eventId": random.randint(100_000, 999_999), "venueId": 99, "title": "x",
        "category": "workshop", "startTime": "2027-02-01T18:00:00Z",
    })
    assert response.status_code == 404


def test_create_event_requires_timezone(client):
    response = client.post("/admin/events", json={
        "eventId": random.randint(100_000, 999_999), "venueId": 1, "title": "x",
        "category": "workshop", "startTime": "2027-02-01T18:00:00",
    })
    assert response.status_code == 422


#### PATCH  /admin/events/{id}

def test_publish_event_appears_in_listing(client):
    event = new_event(client)
    response = client.patch(f"/admin/events/{event['eventId']}", json={"status": "published"})
    assert response.status_code == 200
    listed = {e["eventId"] for e in client.get("/events").json()}
    assert event["eventId"] in listed


def test_update_event_invalidates_cache(client):
    event_id = new_event(client)["eventId"]
    client.get(f"/events/{event_id}")
    assert client.get(f"/events/{event_id}").headers["X-Cache"] == "HIT"
    client.patch(f"/admin/events/{event_id}", json={"title": "Renamed"})
    response = client.get(f"/events/{event_id}")
    assert response.headers["X-Cache"] == "MISS"
    assert response.json()["title"] == "Renamed"


def test_update_event_rejections(client):
    event_id = new_event(client)["eventId"]
    assert client.patch(f"/admin/events/{event_id}", json={"category": "concert"}).status_code == 422
    assert client.patch(f"/admin/events/{event_id}", json={}).status_code == 422
    assert client.patch("/admin/events/999", json={"title": "x"}).status_code == 404


#### TIcket Types

def test_create_ticket_type_invalidates_cache(client):
    event_id = new_event(client)["eventId"]
    client.get(f"/events/{event_id}")
    ticket = new_ticket_type(client, event_id)
    assert (ticket["sold"], ticket["available"]) == (0, 50)
    response = client.get(f"/events/{event_id}")
    assert response.headers["X-Cache"] == "MISS"
    assert [t["ticketTypeId"] for t in response.json()["ticketTypes"]] == [ticket["ticketTypeId"]]


def test_create_ticket_type_rejections(client):
    event_id = new_event(client)["eventId"]
    new_ticket_type(client, event_id)
    duplicate = {"name": "General Admission", "price": "30.00", "capacity": 50}
    negative = {"name": "Bad", "price": "-5.00", "capacity": 10}
    assert client.post(f"/admin/events/{event_id}/ticket-types", json=duplicate).status_code == 409
    assert client.post(f"/admin/events/{event_id}/ticket-types", json=negative).status_code == 422
    assert client.post("/admin/events/999/ticket-types", json=duplicate).status_code == 404


def test_update_ticket_type_invalidates_cache(client):
    event_id = new_event(client)["eventId"]
    ticket = new_ticket_type(client, event_id)
    client.get(f"/events/{event_id}")
    response = client.patch(f"/admin/ticket-types/{ticket['ticketTypeId']}",
                            json={"price": "35.00", "capacity": 60})
    assert response.status_code == 200
    assert (response.json()["price"], response.json()["capacity"]) == ("35.00", 60)
    detail = client.get(f"/events/{event_id}")
    assert detail.headers["X-Cache"] == "MISS"
    assert detail.json()["ticketTypes"][0]["price"] == "35.00"


def test_update_ticket_type_rejections(client):
    assert client.patch("/admin/ticket-types/1021", json={"capacity": 5}).status_code == 409   # 9 sold
    assert client.patch("/admin/ticket-types/1021", json={"sold_count": 0}).status_code == 422
    assert client.patch("/admin/ticket-types/999999", json={"price": "1.00"}).status_code == 404


#### Reports

def test_inventory(client):
    body = client.get("/admin/events/102/inventory").json()
    assert {t["ticketTypeId"] for t in body["ticketTypes"]} == {1021, 1022}
    totals = body["totals"]
    assert totals["sold"] + totals["available"] == totals["capacity"]
    assert client.get("/admin/events/999/inventory").status_code == 404


def test_sales_totals_and_threshold(client):
    sales = client.get("/admin/sales").json()
    assert len(sales["events"]) >= 15
    assert sales["totals"]["revenue"] == f"{sum(Decimal(e['revenue']) for e in sales['events']):.2f}"
    filtered = client.get("/admin/sales", params={"minRevenue": 300}).json()["events"]
    assert filtered and all(Decimal(e["revenue"]) > 300 for e in filtered)
    assert client.get("/admin/sales", params={"minRevenue": -1}).status_code == 422


def test_analytics_consistent_with_sales(client):
    analytics = client.get("/admin/analytics").json()
    sales = client.get("/admin/sales").json()
    monthly_total = sum(Decimal(m["revenue"]) for m in analytics["monthlyRevenue"])
    assert f"{monthly_total:.2f}" == sales["totals"]["revenue"]
    assert len(analytics["topCustomers"]) == 5
    assert analytics["mostViewedEvents"] == [] # Redis test DB is cleared before each test


def test_analytics_without_redis(client, monkeypatch):
    monkeypatch.setattr(trending_service, "top_trending", redis_down)
    analytics = client.get("/admin/analytics").json()
    assert analytics["mostViewedEvents"] is None
    assert analytics["monthlyRevenue"] # SQL parts still work