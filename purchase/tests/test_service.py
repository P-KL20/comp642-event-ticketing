"""Phase 1 integration tests. Never run against the main 'ticketing' database.

The test DB 'ticketing_phase1_test' must first be created and freshly seeded.
Run from repository root: python -m pytest -v purchase/tests
"""

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import psycopg
import pytest
from dotenv import dotenv_values
from psycopg.conninfo import make_conninfo

from purchase.service import PurchaseError, purchase_tickets

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session", autouse=True)
def use_isolated_database():
    base_url = dotenv_values(ROOT / ".env").get("DATABASE_URL")
    if not base_url:
        pytest.fail("Configure .env with DATABASE_URL before running tests.")
    test_url = make_conninfo(base_url, dbname="ticketing_phase1_test")
    with psycopg.connect(test_url, connect_timeout=5) as connection:
        assert connection.info.dbname == "ticketing_phase1_test"
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM events")
            if cursor.fetchone()[0] != 15:
                pytest.fail("Test DB is not seeded. Rerun schema.sql + seed.sql there.")
    original_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = test_url
    yield
    if original_url is None:
        os.environ.pop("DATABASE_URL", None)
    else:
        os.environ["DATABASE_URL"] = original_url


def scalar(sql: str, params=()):
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()[0]


def snapshot(ticket_id: int):
    return (
        scalar("SELECT COUNT(*) FROM orders"),
        scalar("SELECT COUNT(*) FROM order_items"),
        scalar("SELECT COUNT(*) FROM payments"),
        scalar("SELECT sold_count FROM ticket_types WHERE ticket_type_id = %s", (ticket_id,)),
    )


def test_successful_purchase_commits_everything():
    before = snapshot(1011)
    response = purchase_tickets(1, 101, [{"ticketTypeId": 1011, "quantity": 2}])
    after = snapshot(1011)
    assert response["status"] == "paid"
    assert response["eventId"] == 101
    assert response["totalAmount"] == "80.00"  # SQL seed: 101 General Admission is $40
    assert (after[0] - before[0], after[1] - before[1],
            after[2] - before[2], after[3] - before[3]) == (1, 1, 1, 2)
    assert scalar(
        "SELECT COUNT(*) FROM payments WHERE payment_id = %s AND status = 'succeeded'",
        (response["paymentId"],),
    ) == 1


def test_insufficient_inventory_rolls_back():
    # 1021: 10 capacity and 9 already sold; request 2 must fail.
    before = snapshot(1021)
    with pytest.raises(PurchaseError) as error:
        purchase_tickets(1, 102, [{"ticketTypeId": 1021, "quantity": 2}])
    assert error.value.code == "insufficient_inventory"
    assert snapshot(1021) == before


def test_invalid_user_does_not_write():
    before = snapshot(1051)
    with pytest.raises(PurchaseError) as error:
        purchase_tickets(999999, 105, [{"ticketTypeId": 1051, "quantity": 1}])
    assert error.value.code == "invalid_user"
    assert snapshot(1051) == before


def test_invalid_event_does_not_write():
    before = snapshot(1051)
    with pytest.raises(PurchaseError) as error:
        purchase_tickets(1, 999999, [{"ticketTypeId": 1051, "quantity": 1}])
    assert error.value.code == "invalid_event"
    assert snapshot(1051) == before


def test_wrong_event_ticket_type_rolls_back():
    before = snapshot(1011)
    with pytest.raises(PurchaseError) as error:
        purchase_tickets(1, 101, [{"ticketTypeId": 1021, "quantity": 1}])
    assert error.value.code == "invalid_ticket_type"
    assert snapshot(1011) == before


def test_failure_before_payment_rolls_back_every_write():
    before = snapshot(1041)
    with patch("purchase.service._record_payment", side_effect=RuntimeError("test fault")):
        with pytest.raises(PurchaseError) as error:
            purchase_tickets(1, 104, [{"ticketTypeId": 1041, "quantity": 1}])
    assert error.value.code == "database_error"
    assert snapshot(1041) == before


def test_two_concurrent_buyers_do_not_oversell():
    # Event 103 VIP: capacity 4, seeded sold_count 3 => exactly one left.
    def buyer(user_id):
        try:
            return purchase_tickets(
                user_id, 103, [{"ticketTypeId": 1032, "quantity": 1}]
            )["status"]
        except PurchaseError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(buyer, [1, 2]))
    assert sorted(results) == ["insufficient_inventory", "paid"]
    assert scalar(
        "SELECT sold_count FROM ticket_types WHERE ticket_type_id = 1032"
    ) == 4


def test_invalid_quantities_rejected_without_write():
    before = snapshot(1051)
    for invalid in [0, -1, True, "two"]:
        with pytest.raises(PurchaseError) as error:
            purchase_tickets(1, 105, [{"ticketTypeId": 1051, "quantity": invalid}])
        assert error.value.code == "invalid_items"
    assert snapshot(1051) == before


def test_approved_event_id_and_category_manifest_matches_sql():
    import json

    manifest = json.loads((ROOT / "contracts/seed_event_ids.json").read_text())
    expected = {(e["eventId"], e["category"]) for e in manifest["events"]}
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT event_id, category FROM events")
            actual = set(cursor.fetchall())
    assert len(expected) == 15
    assert actual == expected


def test_database_prevents_cross_event_order_item():
    # Order 1001 belongs to event 101, but ticket type 1021 belongs to event 102.
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO order_items
                       (order_id, event_id, ticket_type_id, quantity, unit_price)
                       VALUES (1001, 101, 1021, 1, 50.00)"""
                )
