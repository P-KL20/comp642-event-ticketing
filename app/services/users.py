# PostgreSQL reads/writes for users

import psycopg

from app.db import pg
from app.services.events import iso_utc


class EmailTakenError(Exception):
    """Raised when an account with this email already exists."""


def create_user(name: str, email: str) -> dict:
    """Insert a new user and return it."""
    sql = """
        INSERT INTO users (name, email)
        VALUES (%(name)s, %(email)s)
        RETURNING user_id, name, email, created_at
    """
    try:
        with pg() as conn:
            row = conn.execute(sql, {"name": name, "email": email.lower()}).fetchone()
    except psycopg.errors.UniqueViolation:
        raise EmailTakenError(email)

    return {
        "userId": row["user_id"],
        "name": row["name"],
        "email": row["email"],
        "createdAt": iso_utc(row["created_at"]),
    }

def user_exists(user_id: int) -> bool:
    with pg() as conn:
        row = conn.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,)).fetchone()
    return row is not None