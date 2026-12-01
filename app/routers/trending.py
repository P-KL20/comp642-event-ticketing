# HTTP route for trending events

import redis
from fastapi import APIRouter, HTTPException, Query

from app.services import trending as trending_service

router = APIRouter(prefix="/trending", tags=["trending"])


@router.get("")
def trending(limit: int = Query(default=10, ge=1, le=10)):
    """Top trending events by view count (Redis sorted set)."""
    try:
        return trending_service.get_trending(limit)
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Trending is temporarily unavailable.")
    

