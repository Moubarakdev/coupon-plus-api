from typing import Optional
import httpx
from loguru import logger

from app.config import get_settings
from app.models import League, Match


class SportMonksService:
    """Service for interacting with SportMonks Football API v3.
    
    All methods are static and async to avoid state management.
    """
    
    @staticmethod
    async def _make_request(endpoint: str, params: Optional[dict] = None) -> dict:
        """Make an async HTTP request to SportMonks API."""
        settings = get_settings()
        url = f"{settings.sportmonks_base_url}/{endpoint}"
        
        default_params = {
            "api_token": settings.sportmonks_api_key,
            "include": "participants;statistics;odds"
        }
        
        if params:
            default_params.update(params)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(url, params=default_params)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"SportMonks API error: {e}")
                raise
    
    @staticmethod
    async def get_leagues() -> list[League]:
        """Fetch all active leagues."""
        logger.info("Fetching leagues from SportMonks")
        data = await SportMonksService._make_request("leagues")
        
        leagues = []
        for league_data in data.get("data", []):
            leagues.append(League(
                id=league_data["id"],
                name=league_data["name"],
                short_code=league_data.get("short_code"),
                image_path=league_data.get("image_path"),
                country=league_data.get("country", {}).get("name"),
                is_cup=league_data.get("is_cup", False)
            ))
        
        logger.info(f"Fetched {len(leagues)} leagues")
        return leagues
    
    @staticmethod
    async def get_matches_by_league(league_id: int, date: Optional[str] = None) -> list[Match]:
        """Fetch matches for a specific league.
        
        Args:
            league_id: The league ID
            date: Optional date in format YYYY-MM-DD
        """
        logger.info(f"Fetching matches for league {league_id}")
        
        params = {}
        if date:
            params["filters"] = f"fixtureDate:{date}"
        
        endpoint = f"fixtures/multi/{league_id}"
        data = await SportMonksService._make_request(endpoint, params)
        
        matches = []
        for match_data in data.get("data", []):
            # Parse teams
            participants = match_data.get("participants", [])
            home_team = next((p for p in participants if p.get("meta", {}).get("location") == "home"), {})
            away_team = next((p for p in participants if p.get("meta", {}).get("location") == "away"), {})
            
            matches.append(Match(
                id=match_data["id"],
                league_id=match_data["league_id"],
                season_id=match_data["season_id"],
                stage_id=match_data["stage_id"],
                home_team={
                    "id": home_team.get("id", 0),
                    "name": home_team.get("name", "Unknown"),
                    "short_code": home_team.get("short_code"),
                    "image_path": home_team.get("image_path")
                },
                away_team={
                    "id": away_team.get("id", 0),
                    "name": away_team.get("name", "Unknown"),
                    "short_code": away_team.get("short_code"),
                    "image_path": away_team.get("image_path")
                },
                starting_at=match_data["starting_at"],
                state=match_data.get("state", {}).get("state", "NS"),
                score=match_data.get("scores", {}).get("ft_score")
            ))
        
        logger.info(f"Fetched {len(matches)} matches for league {league_id}")
        return matches
    
    @staticmethod
    async def get_today_matches() -> list[Match]:
        """Fetch all matches scheduled for today across all leagues."""
        from datetime import datetime
        
        logger.info("Fetching all matches for today")
        today = datetime.now().strftime("%Y-%m-%d")
        
        endpoint = "fixtures/date/" + today
        data = await SportMonksService._make_request(endpoint)
        
        matches = []
        for match_data in data.get("data", []):
            participants = match_data.get("participants", [])
            home_team = next((p for p in participants if p.get("meta", {}).get("location") == "home"), {})
            away_team = next((p for p in participants if p.get("meta", {}).get("location") == "away"), {})
            
            matches.append(Match(
                id=match_data["id"],
                league_id=match_data["league_id"],
                season_id=match_data["season_id"],
                stage_id=match_data["stage_id"],
                home_team={
                    "id": home_team.get("id", 0),
                    "name": home_team.get("name", "Unknown"),
                    "short_code": home_team.get("short_code"),
                    "image_path": home_team.get("image_path")
                },
                away_team={
                    "id": away_team.get("id", 0),
                    "name": away_team.get("name", "Unknown"),
                    "short_code": away_team.get("short_code"),
                    "image_path": away_team.get("image_path")
                },
                starting_at=match_data["starting_at"],
                state=match_data.get("state", {}).get("state", "NS"),
                score=match_data.get("scores", {}).get("ft_score")
            ))
        
        logger.info(f"Fetched {len(matches)} matches for today")
        return matches
