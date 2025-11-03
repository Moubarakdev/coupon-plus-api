from fastapi import APIRouter, HTTPException
from loguru import logger

from app.models import League, Match
from app.services import SportMonksService

router = APIRouter(prefix="/leagues", tags=["leagues"])


@router.get("/", response_model=list[League])
async def get_leagues():
    """Get all available leagues from SportMonks."""
    try:
        leagues = await SportMonksService.get_leagues()
        return leagues
    except Exception as e:
        logger.error(f"Error fetching leagues: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch leagues")


@router.get("/{league_id}/matches", response_model=list[Match])
async def get_league_matches(league_id: int, date: str = None):
    """Get matches for a specific league.
    
    Args:
        league_id: League ID from SportMonks
        date: Optional date filter (YYYY-MM-DD format)
    """
    try:
        matches = await SportMonksService.get_matches_by_league(league_id, date)
        return matches
    except Exception as e:
        logger.error(f"Error fetching matches for league {league_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch matches")
