# Main application

from fastapi import FastAPI
from app.db import pg, mongo_db
from app.routers import events, orders, users, trending
from app.routers import admin, events, orders, users, trending


app = FastAPI(title="Event Ticketing API") # create app obj
app.include_router(events.router) # register the /events routes
app.include_router(users.router) # register /users routes
app.include_router(orders.router) # register /orders routes
app.include_router(trending.router) # register /trending route
app.include_router(admin.router) # register /admin routes


@app.get("/health") # test route; run fn below when a GET request sent to /health
def health():
    with pg() as conn:
        conn.execute("SELECT 1")

    mongo_db().command("ping")
    return {"postgres": "ok", "mongodb": "ok"} # return JSON response

