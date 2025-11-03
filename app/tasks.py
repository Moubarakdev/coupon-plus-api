from celery import Celery
from celery.schedules import crontab
from loguru import logger

from app.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "coupon_plus",
    broker=settings.redis_url,
    backend=settings.redis_url
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
)

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    "generate-daily-coupons": {
        "task": "app.tasks.generate_daily_coupons",
        "schedule": crontab(hour=settings.schedule_hour, minute=settings.schedule_minute),
        "args": (),
    },
}


@celery_app.task(name="app.tasks.generate_daily_coupons")
def generate_daily_coupons():
    """Generate daily betting coupons at midnight.
    
    This task:
    1. Fetches today's matches from SportMonks
    2. Analyzes matches with OpenAI
    3. Generates coupons for each risk level (Safe, Balanced, Risky)
    4. Stores coupons in database
    """
    import asyncio
    from datetime import datetime
    
    logger.info("Starting daily coupon generation task")
    
    async def _generate():
        from app.services import SportMonksService, OpenAIService
        
        try:
            # Fetch today's matches
            matches = await SportMonksService.get_today_matches()
            logger.info(f"Fetched {len(matches)} matches for today")
            
            if not matches:
                logger.warning("No matches found for today")
                return
            
            # Generate coupons for each risk level
            risk_levels = ["Safe", "Balanced", "Risky"]
            generated_coupons = []
            
            for risk_level in risk_levels:
                logger.info(f"Generating {risk_level} coupon")
                coupon = await OpenAIService.analyze_matches(matches, risk_level)
                generated_coupons.append(coupon)
                
                # TODO: Save coupon to database
                logger.info(f"Generated {risk_level} coupon: {coupon.id}")
            
            logger.info(f"Successfully generated {len(generated_coupons)} coupons")
            return generated_coupons
            
        except Exception as e:
            logger.error(f"Error in coupon generation: {e}")
            raise
    
    # Run async function
    return asyncio.run(_generate())


@celery_app.task(name="app.tasks.update_coupon_results")
def update_coupon_results():
    """Update coupon results based on match outcomes.
    
    This task should run after matches are finished to update:
    - Selection results (won/lost)
    - Coupon status (won/lost/partially_won)
    - Final scores
    """
    import asyncio
    
    logger.info("Starting coupon results update task")
    
    async def _update():
        # TODO: Implement result updates
        logger.warning("Coupon result updates not implemented yet")
        pass
    
    return asyncio.run(_update())


if __name__ == "__main__":
    logger.info("Starting Celery worker")
    celery_app.start()
