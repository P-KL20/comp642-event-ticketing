# PostgreSQL reads for orders

from app.db import pg
from app.services.events import iso_utc


class UserNotFoundError(Exception):
    """Raised when the requested user does not exist."""


def list_user_orders(user_id: int) -> list[dict]:
    """Return a user's orders, newest first, each with its ticket line items."""
    sql = """
        SELECT o.order_id, o.status, o.total_amount, o.created_at,
               e.event_id, e.title,
               oi.ticket_type_id, tt.name AS ticket_name, oi.quantity, oi.unit_price,
               p.payment_id, p.status AS payment_status
        FROM orders o
        JOIN events e        ON e.event_id = o.event_id
        JOIN order_items oi  ON oi.order_id = o.order_id
        JOIN ticket_types tt ON tt.ticket_type_id = oi.ticket_type_id
        LEFT JOIN payments p ON p.order_id = o.order_id
        WHERE o.user_id = %(user_id)s
        ORDER BY o.created_at DESC, o.order_id DESC, oi.ticket_type_id
    """
    with pg() as conn:
        user = conn.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,)).fetchone()
        if user is None:
            raise UserNotFoundError(user_id)
        rows = conn.execute(sql, {"user_id": user_id}).fetchall()

    # One row per ticket line -->  group rows into one dict per order
    orders: dict[int, dict] = {}
    for row in rows:
        order = orders.get(row["order_id"])
        if order is None:
            order = {
                "orderId": row["order_id"],
                "event": {"eventId": row["event_id"], "title": row["title"]},
                "status": row["status"],
                "totalAmount": format(row["total_amount"], ".2f"),
                "createdAt": iso_utc(row["created_at"]),
                "payment": None if row["payment_id"] is None else {
                    "paymentId": row["payment_id"],
                    "status": row["payment_status"],
                },
                "items": [],
            }
            orders[row["order_id"]] = order

        order["items"].append({
            "ticketTypeId": row["ticket_type_id"],
            "name": row["ticket_name"],
            "quantity": row["quantity"],
            "unitPrice": format(row["unit_price"], ".2f"),
        })

    return list(orders.values())