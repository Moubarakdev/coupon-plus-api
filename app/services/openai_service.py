import json
from typing import Optional
from openai import AsyncOpenAI
from loguru import logger

from app.config import get_settings
from app.models import Coupon, MatchSelection, Match


class OpenAIService:
    """Service for interacting with OpenAI GPT-4/GPT-4o.
    
    All methods are static and async.
    """
    
    @staticmethod
    async def _get_client() -> AsyncOpenAI:
        """Get async OpenAI client."""
        settings = get_settings()
        return AsyncOpenAI(api_key=settings.openai_api_key)
    
    @staticmethod
    async def analyze_matches(matches: list[Match], risk_level: str = "Balanced") -> Coupon:
        """Analyze matches and generate a coupon with AI.
        
        Args:
            matches: List of matches to analyze
            risk_level: "Safe", "Balanced", or "Risky"
        """
        logger.info(f"Analyzing {len(matches)} matches with risk level: {risk_level}")
        
        client = await OpenAIService._get_client()
        
        # Prepare match data for GPT
        match_info = []
        for match in matches:
            match_info.append({
                "id": match.id,
                "home_team": match.home_team.name,
                "away_team": match.away_team.name,
                "date": match.starting_at.isoformat(),
                "league_id": match.league_id
            })
        
        prompt = f"""
Tu es un expert en analyse de paris sportifs. Analyse les matchs suivants et génère un coupon de paris avec un niveau de risque "{risk_level}".

Matchs disponibles:
{json.dumps(match_info, indent=2, ensure_ascii=False)}

Instructions:
1. Sélectionne 3-8 matchs pertinents selon le niveau de risque
2. Pour un niveau "Safe": privilégie les favoris clairs, cotes entre 1.20-1.80
3. Pour un niveau "Balanced": mélange favoris et outsiders, cotes 1.50-3.00
4. Pour un niveau "Risky": inclus des surprises et cotes élevées, cotes 2.00-5.00
5. Calcule les cotes totales (produit de toutes les cotes)
6. Estime la probabilité de réussite (0-100%)

Réponds UNIQUEMENT en JSON avec cette structure:
{{
    "risk_level": "{risk_level}",
    "total_odds": 0.0,
    "estimated_probability": 0.0,
    "selections": [
        {{
            "match_id": 0,
            "match_label": "Équipe A vs Équipe B",
            "bet_type": "1X2",
            "selection": "1",
            "odds": 0.0,
            "reasoning": "Explication courte"
        }}
    ]
}}
"""
        
        try:
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "Tu es un expert en analyse de paris sportifs qui répond toujours en JSON valide."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            logger.info(f"AI analysis completed: {len(result.get('selections', []))} selections")
            
            # Convert to Coupon model
            from datetime import datetime
            
            selections = []
            for sel in result.get("selections", []):
                # Find match data
                match = next((m for m in matches if m.id == sel["match_id"]), None)
                if match:
                    selections.append(MatchSelection(
                        match_id=sel["match_id"],
                        match_label=sel["match_label"],
                        match_date=match.starting_at,
                        home_team_name=match.home_team.name,
                        away_team_name=match.away_team.name,
                        home_team_flag=match.home_team.image_path,
                        away_team_flag=match.away_team.image_path,
                        bet_type=sel["bet_type"],
                        selection=sel["selection"],
                        odds=sel["odds"]
                    ))
            
            coupon_id = f"CPN_{risk_level.upper()}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            coupon = Coupon(
                id=coupon_id,
                risk_level=risk_level,
                created_at=datetime.now(),
                total_odds=result["total_odds"],
                estimated_probability=result["estimated_probability"],
                selections=selections
            )
            
            return coupon
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            raise
    
    @staticmethod
    async def extract_text_from_image(image_data: bytes) -> str:
        """Extract text from coupon image using GPT-4o OCR.
        
        Args:
            image_data: Image bytes
        """
        import base64
        
        logger.info("Extracting text from image with GPT-4o OCR")
        client = await OpenAIService._get_client()
        
        # Encode image to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        try:
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Tu es un assistant OCR spécialisé dans la lecture de coupons de paris sportifs. Extrais tout le texte visible."
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Lis et extrais tout le texte de ce coupon de pari:"},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000
            )
            
            text = response.choices[0].message.content
            logger.info(f"OCR completed: extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"Error in OCR: {e}")
            raise
    
    @staticmethod
    async def analyze_coupon(raw_text: str, matches: Optional[list[Match]] = None) -> dict:
        """Analyze an uploaded coupon and provide recommendations.
        
        Args:
            raw_text: OCR text from coupon
            matches: Optional list of current matches for comparison
        """
        logger.info("Analyzing uploaded coupon")
        client = await OpenAIService._get_client()
        
        prompt = f"""
Tu es un expert en analyse de paris sportifs. Voici le texte d'un coupon:

{raw_text}

Tâches:
1. Parse et identifie tous les matchs et paris
2. Évalue le niveau de risque global (score 0-100)
3. Donne des suggestions d'amélioration
4. Propose 3 alternatives: Safe, Balanced, Risky

Réponds en JSON:
{{
    "parsed_selections": [
        {{
            "match_label": "Équipe A vs Équipe B",
            "bet_type": "1X2",
            "selection": "1",
            "odds": 0.0
        }}
    ],
    "risk_analysis": "Description du risque",
    "risk_score": 0,
    "improvements": {{
        "strengths": ["Point fort 1"],
        "weaknesses": ["Point faible 1"],
        "recommendations": ["Conseil 1"]
    }},
    "alternatives": {{
        "safe": [{{...}}],
        "balanced": [{{...}}],
        "risky": [{{...}}]
    }}
}}
"""
        
        try:
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "Tu es un expert en analyse de paris sportifs qui répond toujours en JSON valide."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            logger.info("Coupon analysis completed")
            return result
            
        except Exception as e:
            logger.error(f"Error in coupon analysis: {e}")
            raise
