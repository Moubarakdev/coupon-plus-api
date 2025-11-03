"""Models package."""
from app.models.coupon import Coupon, CouponCreate, MatchSelection, CouponAnalysisRequest, CouponAnalysisResponse
from app.models.sportmonks import Match, League, Team, MatchStatistics
from app.models.user import User, UserCreate, UserLogin, Token, TokenData

__all__ = [
    "Coupon",
    "CouponCreate",
    "MatchSelection",
    "CouponAnalysisRequest",
    "CouponAnalysisResponse",
    "Match",
    "League",
    "Team",
    "MatchStatistics",
    "User",
    "UserCreate",
    "UserLogin",
    "Token",
    "TokenData",
]
