from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class MatchSelection(BaseModel):
    """Individual match selection within a coupon."""
    match_id: int
    match_label: str
    match_date: datetime
    home_team_name: str
    away_team_name: str
    home_team_flag: Optional[str] = None
    away_team_flag: Optional[str] = None
    final_score: Optional[str] = None
    bet_type: str  # "1X2", "Over/Under", "BTTS", etc.
    selection: str  # "1", "X", "2", "Over 2.5", etc.
    odds: float
    result: Optional[str] = None  # "won", "lost", "pending"


class Coupon(BaseModel):
    """Complete betting coupon with multiple selections."""
    id: str = Field(..., description="Unique coupon identifier (e.g., CPN_SAFE_001)")
    risk_level: str = Field(..., description="Safe, Balanced, or Risky")
    created_at: datetime
    settlement_date: Optional[datetime] = None
    total_odds: float
    estimated_probability: float = Field(..., ge=0, le=100)
    status: str = "pending"  # "pending", "won", "lost", "partially_won"
    selections: list[MatchSelection]


class CouponCreate(BaseModel):
    """Request model for creating a coupon."""
    league_ids: list[int]
    risk_level: str = "Balanced"
    date: Optional[datetime] = None


class CouponAnalysisRequest(BaseModel):
    """Request for analyzing uploaded coupon."""
    file_name: str
    file_content: bytes


class CouponAnalysisResponse(BaseModel):
    """Response from coupon analysis."""
    status: str
    raw_text: str
    parsed_coupon: list[MatchSelection]
    risk_analysis: str
    risk_score: float = Field(..., ge=0, le=100)
    improvements: dict
    alternative_coupons: dict[str, list[MatchSelection]]
