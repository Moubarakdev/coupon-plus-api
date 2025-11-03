from fastapi import APIRouter, HTTPException
from loguru import logger

from app.models import Match
from app.services import SportMonksService

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("/today", response_model=list[Match])
async def get_today_matches():
    """Get all matches scheduled for today."""
    try:
        matches = await SportMonksService.get_today_matches()
        return matches
    except Exception as e:
        logger.error(f"Error fetching today's matches: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch today's matches")


@router.get("/{match_id}", response_model=Match)
async def get_match(match_id: int):
    """Get details for a specific match.
    
    Args:
        match_id: Match ID from SportMonks
    """
    try:
        # TODO: Implement single match retrieval
        raise HTTPException(status_code=501, detail="Not implemented yet")
    except Exception as e:
        logger.error(f"Error fetching match {match_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch match")
