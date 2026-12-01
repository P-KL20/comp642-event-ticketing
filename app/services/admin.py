# PostgreSQL admin operations: events, ticket types, inventory, sales, analytics

import psycopg

from app.db import pg
from app.services.events import get_event

import redis
from app.services import trending as trending_service


class NotFoundError(Exception):
    """The event, venue or ticket type does not exist."""


class ConflictError(Exception):
    """The change conflicts with existing data (duplicate ID or name, capacity below sold)."""


def create_event(event_id: int, venue_id: int, title: str, category: str,
                 start_time, status: str) -> dict:
    try:
        with pg() as conn:
            conn.execute(
                """
                INSERT INTO events (event_id, venue_id, title, category, start_time, status)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (event_id, venue_id, title, category, start_time, status),
            )
            ###
    except psycopg.errors.UniqueViolation:
        raise ConflictError(f"Event {event_id} already exists.")
    except psycopg.errors.ForeignKeyViolation:
        raise NotFoundError(f"Venue {venue_id} does not exist.")
    return get_event(event_id)


def update_event(event_id: int, changes: dict) -> dict:
    """Update only the fields in `changes` (title, venueId, startTime, status)."""
    params = {"title": None, "venueId": None, "startTime": None, "status": None,
              **changes, "eventId": event_id}
    try:
        with pg() as conn:
            row = conn.execute(
                """
                UPDATE events
                SET title      = COALESCE(%(title)s, title),
                    venue_id   = COALESCE(%(venueId)s, venue_id),
                    start_time = COALESCE(%(startTime)s, start_time),
                    status     = COALESCE(%(status)s, status)
                WHERE event_id = %(eventId)s
                RETURNING event_id
                """,
                params,
            ).fetchone()
            
    except psycopg.errors.ForeignKeyViolation:
        raise NotFoundError(f"Venue {changes.get('venueId')} does not exist.")
    if row is None:
        raise NotFoundError(f"Event {event_id} does not exist.")
    return get_event(event_id)

def _ticket(row) -> dict:
    """Shape a ticket_types row for the API."""
    return {
        "ticketTypeId": row["ticket_type_id"],
        "eventId": row["event_id"],
        "name": row["name"],
        "price": format(row["price"], ".2f"),
        "capacity": row["capacity"],
        "sold": row["sold_count"],
        "available": row["capacity"] - row["sold_count"],
    }


def create_ticket_type(event_id: int, name: str, price, capacity: int) -> dict:
    try:
        with pg() as conn:
            row = conn.execute(
                """
                INSERT INTO ticket_types (event_id, name, price, capacity, sold_count)
                VALUES (%s, %s, %s, %s, 0)
                RETURNING ticket_type_id, event_id, name, price, capacity, sold_count
                """,
                (event_id, name, price, capacity),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise ConflictError(f"Event {event_id} already has a ticket type named '{name}'.")
    except psycopg.errors.ForeignKeyViolation:
        raise NotFoundError(f"Event {event_id} does not exist.")
    return _ticket(row)


def update_ticket_type(ticket_type_id: int, changes: dict) -> dict:
    """Update only the fields in `changes` (name, price, capacity)."""
    params = {"name": None, "price": None, "capacity": None,
              **changes, "ticketTypeId": ticket_type_id}
    try:
        with pg() as conn:
            row = conn.execute(
                """
                UPDATE ticket_types
                SET name     = COALESCE(%(name)s, name),
                    price    = COALESCE(%(price)s, price),
                    capacity = COALESCE(%(capacity)s, capacity)
                WHERE ticket_type_id = %(ticketTypeId)s
                RETURNING ticket_type_id, event_id, name, price, capacity, sold_count
                """,
                params,
            ).fetchone()
    except psycopg.errors.CheckViolation:
        raise ConflictError("Capacity cannot be lower than the number of tickets already sold.")
    except psycopg.errors.UniqueViolation:
        raise ConflictError(f"This event already has a ticket type named '{changes.get('name')}'.")
    if row is None:
        raise NotFoundError(f"Ticket type {ticket_type_id} does not exist.")
    return _ticket(row)

def get_inventory(event_id: int) -> dict:
    """Remaining inventory per ticket type (SQL Query 4)."""
    with pg() as conn:
        event = conn.execute(
            "SELECT event_id, title, status FROM events WHERE event_id = %s", (event_id,)
        ).fetchone()
        if event is None:
            raise NotFoundError(f"Event {event_id} does not exist.")
        rows = conn.execute(
            """
            SELECT ticket_type_id, event_id, name, price, capacity, sold_count
            FROM ticket_types
            WHERE event_id = %s
            ORDER BY ticket_type_id
            """,
            (event_id,),
        ).fetchall()

    tickets = [_ticket(row) for row in rows]
    capacity = sum(t["capacity"] for t in tickets)
    sold = sum(t["sold"] for t in tickets)
    return {
        "eventId": event["event_id"],
        "title": event["title"],
        "status": event["status"],
        "ticketTypes": tickets,
        "totals": {
            "capacity": capacity,
            "sold": sold,
            "available": capacity - sold,
            "percentSold": round(100 * sold / capacity, 1) if capacity else 0.0,
        },
    }


def get_sales(min_revenue=None) -> dict:
    """Tickets sold (Query 3) and revenue (Query 5) per event; optional threshold (Query 7)."""
    sql = """
        WITH paid_orders AS (
            SELECT o.order_id, o.event_id, p.amount
            FROM orders o
            JOIN payments p ON p.order_id = o.order_id AND p.status = 'succeeded'
            WHERE o.status = 'paid'
        ),
        tickets AS (
            SELECT po.event_id, SUM(oi.quantity) AS tickets_sold
            FROM paid_orders po
            JOIN order_items oi ON oi.order_id = po.order_id
            GROUP BY po.event_id
        ),
        revenue AS (
            SELECT event_id, COUNT(*) AS paid_orders, SUM(amount) AS revenue
            FROM paid_orders
            GROUP BY event_id
        )
        SELECT e.event_id, e.title, e.category,
               COALESCE(r.paid_orders, 0)  AS paid_orders,
               COALESCE(t.tickets_sold, 0) AS tickets_sold,
               COALESCE(r.revenue, 0)::numeric(14,2) AS revenue
        FROM events e
        LEFT JOIN tickets t ON t.event_id = e.event_id
        LEFT JOIN revenue r ON r.event_id = e.event_id
        WHERE %(min_revenue)s::numeric IS NULL OR COALESCE(r.revenue, 0) > %(min_revenue)s
        ORDER BY revenue DESC, e.event_id
    """
    with pg() as conn:
        rows = conn.execute(sql, {"min_revenue": min_revenue}).fetchall()

    events = [
        {
            "eventId": row["event_id"],
            "title": row["title"],
            "category": row["category"],
            "paidOrders": row["paid_orders"],
            "ticketsSold": row["tickets_sold"],
            "revenue": format(row["revenue"], ".2f"),
        }
        for row in rows
    ]
    return {
        "events": events,
        "totals": {
            "paidOrders": sum(row["paid_orders"] for row in rows),
            "ticketsSold": sum(row["tickets_sold"] for row in rows),
            "revenue": format(sum(row["revenue"] for row in rows), ".2f"),
        },
    }


def get_analytics() -> dict:
    """Monthly revenue (Query 8), top customers (Query 6), most viewed events (Redis)."""
    with pg() as conn:
        months = conn.execute(
            """
            SELECT date_trunc('month', p.paid_at AT TIME ZONE 'UTC')::date AS month,
                   COUNT(*) AS payments,
                   SUM(p.amount)::numeric(14,2) AS revenue
            FROM payments p
            JOIN orders o ON o.order_id = p.order_id
            WHERE p.status = 'succeeded' AND o.status = 'paid'
            GROUP BY 1
            ORDER BY 1
            """
        ).fetchall()
        customers = conn.execute(
            """
            SELECT u.user_id, u.name, SUM(oi.quantity) AS tickets_purchased
            FROM users u
            JOIN orders o       ON o.user_id = u.user_id AND o.status = 'paid'
            JOIN payments p     ON p.order_id = o.order_id AND p.status = 'succeeded'
            JOIN order_items oi ON oi.order_id = o.order_id
            GROUP BY u.user_id, u.name
            ORDER BY tickets_purchased DESC, u.user_id
            LIMIT 5
            """
        ).fetchall()

    try:
        most_viewed = trending_service.get_trending(5) # Redis+PostgreSQL titles
    except redis.RedisError:
        most_viewed = None # Redis down; SQL analytics still work

    return {
        "monthlyRevenue": [
            {"month": m["month"].strftime("%Y-%m"), "payments": m["payments"],
             "revenue": format(m["revenue"], ".2f")}
            for m in months
        ],
        "topCustomers": [
            {"userId": c["user_id"], "name": c["name"], "ticketsPurchased": c["tickets_purchased"]}
            for c in customers
        ],
        "mostViewedEvents": most_viewed,
    }
    
    