# API tests for the endpoints

import uuid


def new_user(client) -> dict:
    email = f"test-{uuid.uuid4().hex[:8]}@example.test"
    response = client.post("/users", json={"name": "Test User", "email": email})
    assert response.status_code == 201
    return response.json()


def available(client, event_id: int, ticket_type_id: int) -> int:
    tickets = client.get(f"/events/{event_id}").json()["ticketTypes"]
    return next(t["available"] for t in tickets if t["ticketTypeId"] == ticket_type_id)


#### GET /events 

SEED_EVENTS = set(range(101, 116)) # 15 seed events from contracts/

def test_list_events(client):
    response = client.get("/events")
    assert response.status_code == 200
    ids = {e["eventId"] for e in response.json()}
    assert SEED_EVENTS <= ids # all seed events listed


def test_filter_events_by_venue(client):
    events = client.get("/events", params={"venueId": 1}).json()
    assert all(e["venue"]["venueId"] == 1 for e in events)
    assert {e["eventId"] for e in events} & SEED_EVENTS == {101, 106, 111}

def test_filter_events_by_category(client):
    events = client.get("/events", params={"category": "concert"}).json()
    assert all(e["category"] == "concert" for e in events)
    assert {e["eventId"] for e in events} & SEED_EVENTS == {102, 107, 113}

def test_invalid_category_rejected(client):
    assert client.get("/events", params={"category": "banana"}).status_code == 422


#### GET /events/{id}/content

def test_content_shape_differs_by_event_type(client):
    conference = client.get("/events/101/content").json()
    concert = client.get("/events/102/content").json()
    assert "speakers" in conference and "performers" not in conference
    assert "performers" in concert and "speakers" not in concert


def test_content_not_found(client):
    assert client.get("/events/999/content").status_code == 404


####  GET /events/{id} (uncached) 

def test_event_detail_combines_postgres_and_mongo(client):
    response = client.get("/events/101")
    assert response.status_code == 200
    body = response.json()
    # PostgreSQL parts
    assert body["eventId"] == 101
    assert body["venue"]["venueId"] == 1
    assert body["startTime"].endswith("Z")
    assert body["ticketTypes"] and isinstance(body["ticketTypes"][0]["price"], str)
    # MongoDB parts
    assert body["content"]["speakers"][0]["name"] == "Maria Chen"
    assert "eventId" not in body["content"]


def test_event_detail_not_found(client):
    assert client.get("/events/999").status_code == 404


#### POST /users 

def test_create_user_and_reject_duplicate_email(client):
    user = new_user(client)
    duplicate = client.post("/users", json={"name": "Other", "email": user["email"].upper()})
    assert duplicate.status_code == 409


def test_create_user_validation(client):
    assert client.post("/users", json={"name": "", "email": "x@y.com"}).status_code == 422
    assert client.post("/users", json={"name": "Bob", "email": "nope"}).status_code == 422


#### GET /users/{id}/orders

def test_user_orders(client):
    orders = client.get("/users/3/orders").json()
    assert len(orders) >= 4
    assert all(order["items"] for order in orders)


def test_user_orders_unknown_user(client):
    assert client.get("/users/999/orders").status_code == 404


#### POST /orders

def test_purchase_succeeds_and_updates_inventory(client):
    user = new_user(client)
    before = available(client, 101, 1011)

    response = client.post("/orders", json={
        "userId": user["userId"], "eventId": 101,
        "items": [{"ticketTypeId": 1011, "quantity": 2}],
    })

    assert response.status_code == 201
    assert response.json()["totalAmount"] == "80.00"
    assert available(client, 101, 1011) == before - 2
    orders = client.get(f"/users/{user['userId']}/orders").json()
    assert [o["orderId"] for o in orders] == [response.json()["orderId"]]


def test_purchase_insufficient_inventory_rolls_back(client):
    before = available(client, 102, 1021)  # 1 left
    response = client.post("/orders", json={
        "userId": 1, "eventId": 102,
        "items": [{"ticketTypeId": 1021, "quantity": 2}],
    })
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "insufficient_inventory"
    assert available(client, 102, 1021) == before


def test_purchase_errors(client):
    wrong_ticket = {"userId": 1, "eventId": 101, "items": [{"ticketTypeId": 1021, "quantity": 1}]}
    unknown_user = {"userId": 999, "eventId": 101, "items": [{"ticketTypeId": 1011, "quantity": 1}]}
    no_items = {"userId": 1, "eventId": 101, "items": []}
    assert client.post("/orders", json=wrong_ticket).status_code == 422
    assert client.post("/orders", json=unknown_user).status_code == 404
    assert client.post("/orders", json=no_items).status_code == 422


#### POST /events/{id}/reviews

def test_review_saved_to_mongo(client):
    response = client.post("/events/105/reviews",
                           json={"userId": 1, "rating": 4, "comment": "Test review"})
    assert response.status_code == 201
    reviews = client.get("/events/105/content").json()["reviews"]
    assert reviews[-1]["comment"] == "Test review"


def test_review_validation(client):
    assert client.post("/events/101/reviews",
                       json={"userId": 1, "rating": 6, "comment": "x"}).status_code == 422
    assert client.post("/events/101/reviews",
                       json={"userId": 999, "rating": 4, "comment": "x"}).status_code == 404
    assert client.post("/events/999/reviews",
                       json={"userId": 1, "rating": 4, "comment": "x"}).status_code == 404