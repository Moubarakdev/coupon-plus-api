from fastapi import APIRouter, HTTPException, UploadFile, File
from loguru import logger

from app.models import CouponAnalysisResponse
from app.services import OpenAIService, SportMonksService

router = APIRouter(prefix="/coupon", tags=["coupon-analysis"])


@router.post("/analyze", response_model=CouponAnalysisResponse)
async def analyze_uploaded_coupon(file: UploadFile = File(...)):
    """Analyze an uploaded coupon image/PDF using OCR and AI.
    
    Upload a coupon image to get:
    - OCR text extraction
    - Risk analysis
    - Improvement suggestions
    - Alternative coupon recommendations
    """
    try:
        logger.info(f"Analyzing uploaded coupon: {file.filename}")
        
        # Validate file type
        if not file.content_type or not file.content_type.startswith(("image/", "application/pdf")):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only images and PDFs are supported."
            )
        
        # Read file content
        content = await file.read()
        
        # Extract text with OCR
        raw_text = await OpenAIService.extract_text_from_image(content)
        
        # Get current matches for comparison
        matches = await SportMonksService.get_today_matches()
        
        # Analyze coupon
        analysis = await OpenAIService.analyze_coupon(raw_text, matches)
        
        # Build response
        from app.models import MatchSelection
        
        parsed_selections = []
        for sel in analysis.get("parsed_selections", []):
            parsed_selections.append(MatchSelection(
                match_id=0,  # Unknown from uploaded coupon
                match_label=sel.get("match_label", "Unknown"),
                match_date=sel.get("match_date", "2025-01-01T00:00:00"),
                home_team_name=sel.get("home_team", "Unknown"),
                away_team_name=sel.get("away_team", "Unknown"),
                bet_type=sel.get("bet_type", "Unknown"),
                selection=sel.get("selection", "Unknown"),
                odds=sel.get("odds", 0.0)
            ))
        
        # Build alternative coupons
        alternatives = {}
        for level in ["safe", "balanced", "risky"]:
            alt_selections = []
            for sel in analysis.get("alternatives", {}).get(level, []):
                alt_selections.append(MatchSelection(
                    match_id=0,
                    match_label=sel.get("match_label", "Unknown"),
                    match_date=sel.get("match_date", "2025-01-01T00:00:00"),
                    home_team_name=sel.get("home_team", "Unknown"),
                    away_team_name=sel.get("away_team", "Unknown"),
                    bet_type=sel.get("bet_type", "Unknown"),
                    selection=sel.get("selection", "Unknown"),
                    odds=sel.get("odds", 0.0)
                ))
            alternatives[level] = alt_selections
        
        response = CouponAnalysisResponse(
            status="success",
            raw_text=raw_text,
            parsed_coupon=parsed_selections,
            risk_analysis=analysis.get("risk_analysis", ""),
            risk_score=analysis.get("risk_score", 0.0),
            improvements=analysis.get("improvements", {}),
            alternative_coupons=alternatives
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing coupon: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze coupon: {str(e)}")
