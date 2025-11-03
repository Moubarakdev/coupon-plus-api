from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class Team(BaseModel):
    """Team information."""
    id: int
    name: str
    short_code: Optional[str] = None
    image_path: Optional[str] = None


class MatchStatistics(BaseModel):
    """Match statistics from SportMonks."""
    possession_home: Optional[float] = None
    possession_away: Optional[float] = None
    shots_on_target_home: Optional[int] = None
    shots_on_target_away: Optional[int] = None
    corners_home: Optional[int] = None
    corners_away: Optional[int] = None


class Match(BaseModel):
    """Match information from SportMonks."""
    id: int
    league_id: int
    season_id: int
    stage_id: int
    home_team: Team
    away_team: Team
    starting_at: datetime
    state: str  # "NS" (Not Started), "LIVE", "FT" (Full Time), etc.
    score: Optional[str] = None
    statistics: Optional[MatchStatistics] = None


class League(BaseModel):
    """League information from SportMonks."""
    id: int
    name: str
    short_code: Optional[str] = None
    image_path: Optional[str] = None
    country: Optional[str] = None
    is_cup: bool = False
