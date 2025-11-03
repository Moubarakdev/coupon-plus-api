# Copilot Instructions for Coupon Plus API

## Project Overview

This is an **async-first FastAPI application** that generates AI-powered sports betting coupons by combining **SportMonks Football API v3** data with **OpenAI GPT-4/GPT-4o** analysis. The system runs automated nightly tasks via **Celery Beat** to generate daily betting recommendations.

## Architectural Principles

### 1. All Classes Use Static Async Methods
**Critical**: All service classes (`SportMonksService`, `OpenAIService`, `AuthService`) use **static methods only**. No instance state, no `__init__`, no `self`.

```python
# ✅ Correct pattern
class SportMonksService:
    @staticmethod
    async def get_leagues() -> list[League]:
        settings = get_settings()  # Get config each time
        # ...

# ❌ Wrong pattern
class SportMonksService:
    def __init__(self):
        self.settings = get_settings()
    
    async def get_leagues(self):  # Missing @staticmethod
        # ...
```

### 2. Everything is Async
- All service methods are `async def`
- Use `httpx.AsyncClient` for HTTP requests (never `requests`)
- Use `AsyncOpenAI` client (never synchronous `OpenAI`)
- Database operations should use `asyncpg` with SQLAlchemy async session
- Router handlers are `async def`

### 3. Configuration Management
- Use `get_settings()` function to retrieve cached settings
- Never instantiate `Settings()` directly in services
- All environment variables in `.env` file
- Settings are cached with `@lru_cache()`

## Project Structure

```
app/
├── models/          # Pydantic schemas (coupon.py, sportmonks.py, user.py)
├── services/        # Business logic with static async methods
│   ├── sportmonks.py      # SportMonks API client
│   ├── openai_service.py  # OpenAI GPT integration
│   └── auth.py            # JWT authentication
├── routers/         # FastAPI endpoints
│   ├── auth.py            # /auth/* - JWT login/register
│   ├── leagues.py         # /leagues/* - League data
│   ├── matches.py         # /matches/* - Match data
│   ├── coupons.py         # /coupons/* - Generate coupons
│   └── coupon_upload.py   # /coupon/analyze - OCR analysis
├── main.py          # FastAPI app initialization
├── tasks.py         # Celery tasks (scheduled midnight runs)
└── config.py        # Settings with pydantic-settings
```

## Key Workflows

### 1. AI Coupon Generation Flow
`POST /coupons/analyze` → `SportMonksService.get_matches_by_league()` → `OpenAIService.analyze_matches()` → Returns `Coupon` with risk level

**Important**: The OpenAI prompt in `openai_service.py:analyze_matches()` expects JSON response with specific structure. Use `response_format={"type": "json_object"}` and temperature 0.7.

### 2. OCR Coupon Analysis Flow
`POST /coupon/analyze` (upload image) → `OpenAIService.extract_text_from_image()` (GPT-4o-mini OCR) → `OpenAIService.analyze_coupon()` (GPT-4o analysis) → Returns `CouponAnalysisResponse`

**OCR specifics**: Images must be base64-encoded, sent to `gpt-4o-mini` with `image_url` content type.

### 3. Scheduled Tasks (Celery)
Every midnight (configurable): `celery_app.beat_schedule` triggers `generate_daily_coupons()` task which:
1. Fetches all today's matches via `SportMonksService.get_today_matches()`
2. Generates 3 coupons (Safe, Balanced, Risky) via `OpenAIService.analyze_matches()`
3. Stores coupons in database (TODO: not yet implemented)

## Development Commands

### Local Development
```powershell
# Install dependencies
pip install -r requirements.txt

# Run API (auto-reload enabled)
python -m app.main

# Run Celery worker
celery -A app.tasks worker --loglevel=info

# Run Celery beat scheduler
celery -A app.tasks beat --loglevel=info
```

### Docker Development
```powershell
# Start all services (API, PostgreSQL, Redis, Celery)
docker-compose up -d

# View API logs
docker-compose logs -f api

# View Celery worker logs
docker-compose logs -f celery_worker

# Rebuild after code changes
docker-compose up -d --build

# Stop everything
docker-compose down
```

## API Integration Patterns

### SportMonks API v3
- Base URL: `https://api.sportmonks.com/v3/football`
- Auth: `api_token` query parameter
- Include enrichments: `?include=participants;statistics;odds`
- All requests through `SportMonksService._make_request()` helper
- Match state values: `"NS"` (Not Started), `"LIVE"`, `"FT"` (Full Time)

### OpenAI API
- Use `AsyncOpenAI` client from `openai` package
- Models: `gpt-4o` for analysis, `gpt-4o-mini` for OCR
- Always use `response_format={"type": "json_object"}` for structured responses
- Temperature 0.7 for coupon generation (balance creativity and consistency)

## Authentication Pattern

JWT tokens with OAuth2 password flow:
1. `POST /auth/token` with username/password → Returns JWT
2. Protected routes use `Depends(get_current_user)` dependency
3. Token verification in `AuthService.verify_token()` using `python-jose`
4. Password hashing with `passlib[bcrypt]`

**Note**: User database operations are TODO stubs. Implement with async SQLAlchemy sessions.

## Testing Strategy

When implementing tests:
- Use `pytest` with `pytest-asyncio` for async tests
- Mock external APIs (SportMonks, OpenAI) with `httpx.MockTransport`
- Test services independently with static method pattern
- Use `TestClient` from `fastapi.testclient` for router tests

## Common Patterns

### Making HTTP Requests
```python
async with httpx.AsyncClient(timeout=30.0) as client:
    response = await client.get(url, params=params)
    response.raise_for_status()
    return response.json()
```

### Logging
Use `loguru` logger (already configured in `main.py`):
```python
from loguru import logger

logger.info(f"Processing {len(items)} items")
logger.error(f"Failed to fetch data: {error}")
```

### Error Handling in Routers
```python
try:
    result = await SomeService.do_something()
    return result
except HTTPException:
    raise  # Re-raise FastAPI exceptions
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise HTTPException(status_code=500, detail="Internal error")
```

## Known TODOs

These areas need implementation:
1. **Database layer**: All database operations are stubs (marked with `# TODO`)
2. **User persistence**: `AuthService.authenticate_user()` and `create_user()` need real DB
3. **Coupon storage**: Generated coupons need to be saved to PostgreSQL
4. **Result updates**: `update_coupon_results()` task needs implementation for match outcomes
5. **Single match endpoint**: `GET /matches/{match_id}` returns 501

## Risk Levels Explained

- **Safe**: Odds 1.20-1.80, high confidence favorites, 3-5 selections
- **Balanced**: Odds 1.50-3.00, mix of favorites and value bets, 5-7 selections
- **Risky**: Odds 2.00-5.00, includes upsets and high-value picks, 6-8 selections

The AI uses these guidelines when generating coupons in `OpenAIService.analyze_matches()`.

## Environment Variables

Required in `.env`:
- `SPORTMONKS_API_KEY` - SportMonks Football API v3 key
- `OPENAI_API_KEY` - OpenAI API key (needs GPT-4o access)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection for Celery
- `JWT_SECRET_KEY` - Secret for JWT signing

## Deployment Notes

- GitHub Actions CI/CD pipeline in `.github/workflows/ci-cd.yml`
- Runs tests on every push, deploys to VPS on `main` branch
- Docker image tagged with `latest` and commit SHA
- Health check endpoint: `GET /health`
- API docs auto-generated at `/docs` (Swagger UI)
