"""Atomic ticket purchasing for COMP 642 Phase 1.

Public contract (approved by both teammates):
    purchase_tickets(user_id, event_id, items) -> dict

Each item is {"ticketTypeId": int, "quantity": int}.
Prices/inventory are authoritative in PostgreSQL, never Redis.
"""

from __future__ import annotations

import os
from collections import Counter
from decimal import Decimal
from pathlib import Path

import psycopg
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]


class PurchaseError(Exception):
    """Expected purchase failure. The stable `code` is for future API mapping."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _items_by_ticket_type(items: list[dict]) -> dict[int, int]:
    if not isinstance(items, list) or not items:
        raise PurchaseError("invalid_items", "Supply at least one ticket item.")

    quantities: Counter[int] = Counter()
    for item in items:
        if not isinstance(item, dict):
            raise PurchaseError("invalid_items", "Each item must be an object.")
        ticket_type_id = item.get("ticketTypeId")
        quantity = item.get("quantity")
        if type(ticket_type_id) is not int or ticket_type_id <= 0:
            raise PurchaseError("invalid_items", "ticketTypeId must be a positive integer.")
        if type(quantity) is not int or quantity <= 0:
            raise PurchaseError("invalid_items", "quantity must be a positive integer.")
        quantities[ticket_type_id] += quantity
    return dict(quantities)


def _record_payment(cursor, order_id: int, amount: Decimal) -> int:
    """Separate helper allows a controlled failure-injection rollback test."""
    cursor.execute(
        """INSERT INTO payments (order_id, amount, status, paid_at)
           VALUES (%s, %s, 'succeeded', NOW()) RETURNING payment_id""",
        (order_id, amount),
    )
    return int(cursor.fetchone()[0])


def purchase_tickets(user_id: int, event_id: int, items: list[dict]) -> dict:
    """Purchase one or more ticket types for ONE event in one SQL transaction.

    Raises PurchaseError with code:
        invalid_user, invalid_event, invalid_items, invalid_ticket_type,
        insufficient_inventory, or database_error.

    Concurrent buyers lock ticket-type rows, then conditionally update stock.
    The connection context commits only after *all* writes succeed; any
    raised error rolls back order, items, stock updates, and payment together.
    """
    if type(user_id) is not int or user_id <= 0:
        raise PurchaseError("invalid_user", "user_id must be a positive integer.")
    if type(event_id) is not int or event_id <= 0:
        raise PurchaseError("invalid_event", "event_id must be a positive integer.")
    quantities = _items_by_ticket_type(items)

    load_dotenv(ROOT / ".env", override=False)
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise PurchaseError("database_error", "DATABASE_URL is missing.")

    try:
        # psycopg's connection context begins a transaction on first statement.
        # It commits on normal exit and rolls back on any exception.
        with psycopg.connect(dsn, connect_timeout=5) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,))
                if cursor.fetchone() is None:
                    raise PurchaseError("invalid_user", "User does not exist.")

                cursor.execute(
                    "SELECT status FROM events WHERE event_id = %s", (event_id,)
                )
                row = cursor.fetchone()
                if row is None or row[0] != "published":
                    raise PurchaseError(
                        "invalid_event", "Event does not exist or is not published."
                    )

                ids = sorted(quantities)
                cursor.execute(
                    """SELECT ticket_type_id, price, capacity, sold_count
                       FROM ticket_types
                       WHERE event_id = %s AND ticket_type_id = ANY(%s)
                       ORDER BY ticket_type_id
                       FOR UPDATE""",
                    (event_id, ids),
                )
                locked = {int(r[0]): r for r in cursor.fetchall()}
                if set(locked) != set(ids):
                    raise PurchaseError(
                        "invalid_ticket_type", "A ticket type is not part of this event."
                    )

                total = Decimal("0.00")
                for ticket_id in ids:
                    _, price, capacity, sold_count = locked[ticket_id]
                    quantity = quantities[ticket_id]
                    if sold_count + quantity > capacity:
                        raise PurchaseError(
                            "insufficient_inventory",
                            f"Not enough remaining tickets for ticket type {ticket_id}.",
                        )
                    total += price * quantity
                total = total.quantize(Decimal("0.01"))

                cursor.execute(
                    """INSERT INTO orders (user_id, event_id, total_amount, status)
                       VALUES (%s, %s, %s, 'pending') RETURNING order_id""",
                    (user_id, event_id, total),
                )
                order_id = int(cursor.fetchone()[0])

                for ticket_id in ids:
                    price = locked[ticket_id][1]
                    quantity = quantities[ticket_id]
                    cursor.execute(
                        """INSERT INTO order_items
                           (order_id, event_id, ticket_type_id, quantity, unit_price)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (order_id, event_id, ticket_id, quantity, price),
                    )
                    cursor.execute(
                        """UPDATE ticket_types
                           SET sold_count = sold_count + %s
                           WHERE ticket_type_id = %s
                             AND sold_count + %s <= capacity""",
                        (quantity, ticket_id, quantity),
                    )
                    if cursor.rowcount != 1:
                        raise PurchaseError(
                            "insufficient_inventory", "Inventory changed during purchase."
                        )

                payment_id = _record_payment(cursor, order_id, total)
                cursor.execute(
                    "UPDATE orders SET status = 'paid' WHERE order_id = %s",
                    (order_id,),
                )

        # At this point the connection context has COMMITTED successfully.
        return {
            "orderId": order_id,
            "paymentId": payment_id,
            "eventId": event_id,
            "totalAmount": format(total, ".2f"),
            "status": "paid",
        }
    except PurchaseError:
        raise
    except Exception as exc:
        raise PurchaseError(
            "database_error", "Purchase failed; PostgreSQL transaction was rolled back."
        ) from exc