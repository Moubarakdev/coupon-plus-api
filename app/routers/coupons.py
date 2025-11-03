from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.models import Coupon, CouponCreate
from app.services import SportMonksService, OpenAIService

router = APIRouter(prefix="/coupons", tags=["coupons"])


@router.post("/analyze", response_model=Coupon)
async def analyze_and_create_coupon(
    request: CouponCreate
):
    """Analyze matches and generate a betting coupon with AI.
    
    Args:
        request: Coupon creation request with league IDs and risk level
    """
    try:
        logger.info(f"Creating coupon for leagues: {request.league_ids}, risk: {request.risk_level}")
        
        # Fetch matches for specified leagues
        all_matches = []
        for league_id in request.league_ids:
            matches = await SportMonksService.get_matches_by_league(
                league_id,
                request.date.strftime("%Y-%m-%d") if request.date else None
            )
            all_matches.extend(matches)
        
        if not all_matches:
            raise HTTPException(status_code=404, detail="No matches found for the specified leagues")
        
        # Analyze with AI
        coupon = await OpenAIService.analyze_matches(all_matches, request.risk_level)
        
        # TODO: Save coupon to database
        
        return coupon
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating coupon: {e}")
        raise HTTPException(status_code=500, detail="Failed to create coupon")


@router.get("/{date}", response_model=list[Coupon])
async def get_coupons_by_date(date: str):
    """Get all coupons generated for a specific date.
    
    Args:
        date: Date in YYYY-MM-DD format
    """
    try:
        # TODO: Implement database query
        logger.warning("Database query not implemented - returning empty list")
        return []
        
    except Exception as e:
        logger.error(f"Error fetching coupons for date {date}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch coupons")


@router.get("/{coupon_id}/details", response_model=Coupon)
async def get_coupon(coupon_id: str):
    """Get details for a specific coupon.
    
    Args:
        coupon_id: Unique coupon identifier
    """
    try:
        # TODO: Implement database query
        raise HTTPException(status_code=404, detail="Coupon not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching coupon {coupon_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch coupon")
