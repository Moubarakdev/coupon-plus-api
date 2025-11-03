# Coupon Plus API

AI-powered sports betting coupon generator using **SportMonks Football API** and **OpenAI GPT-4/GPT-4o**.

## 🎯 Features

- 🏆 **Automated Daily Coupons**: Generates betting coupons every night at midnight
- 🤖 **AI-Powered Analysis**: Uses GPT-4o to analyze matches and generate predictions
- 📊 **Risk-Based Strategies**: Three risk levels (Safe, Balanced, Risky)
- 📸 **OCR Coupon Analysis**: Upload betting slips for AI analysis and recommendations
- 🔐 **JWT Authentication**: Secure user authentication
- 🐳 **Docker Ready**: Full containerization with Docker Compose
- ⏰ **Celery Scheduler**: Automated task execution with Celery Beat

## 🏗️ Architecture

```
app/
├── models/          # Pydantic models and schemas
├── services/        # Business logic (SportMonks, OpenAI, Auth)
├── routers/         # FastAPI route handlers
├── main.py          # FastAPI application entry point
├── tasks.py         # Celery tasks and scheduler
└── config.py        # Application configuration
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- SportMonks API key
- OpenAI API key

### 1. Clone and Setup

```bash
git clone <repository-url>
cd coupon-plus-api
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` with your API keys:

```env
SPORTMONKS_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
JWT_SECRET_KEY=your_secret_here
```

### 3. Run with Docker Compose

```bash
docker-compose up -d
```

This starts:
- **FastAPI** on `http://localhost:8000`
- **PostgreSQL** on port 5432
- **Redis** on port 6379
- **Celery Worker** for async tasks
- **Celery Beat** for scheduled tasks

### 4. Access API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📡 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/token` - Login and get JWT token
- `GET /auth/me` - Get current user info

### Leagues & Matches
- `GET /leagues/` - Get all leagues
- `GET /leagues/{league_id}/matches` - Get matches for a league
- `GET /matches/today` - Get today's matches

### Coupons
- `POST /coupons/analyze` - Generate AI-powered coupon
- `GET /coupons/{date}` - Get coupons by date
- `GET /coupons/{coupon_id}/details` - Get coupon details

### Coupon Analysis
- `POST /coupon/analyze` - Upload and analyze betting slip (OCR + AI)

## 🔧 Development

### Local Development (without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Run FastAPI
python -m app.main

# Run Celery worker
celery -A app.tasks worker --loglevel=info

# Run Celery beat
celery -A app.tasks beat --loglevel=info
```

### Run Tests

```bash
pytest tests/ -v --cov=app
```

## 🐳 Docker Commands

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop all services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Run migrations
docker-compose exec api alembic upgrade head
```

## ⏰ Scheduled Tasks

Celery Beat automatically runs:

- **Midnight (00:00)**: Generate daily coupons for all risk levels
- Configurable via `SCHEDULE_HOUR` and `SCHEDULE_MINUTE` in `.env`

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_services.py -v
```

## 🚢 Deployment

### GitHub Actions CI/CD

The project includes a complete CI/CD pipeline:

1. **Test**: Runs on every push/PR
2. **Build**: Builds Docker image on `main` branch
3. **Deploy**: Deploys to VPS automatically

Configure secrets in GitHub:
- `SPORTMONKS_API_KEY`
- `OPENAI_API_KEY`
- `DOCKER_USERNAME`
- `DOCKER_PASSWORD`
- `VPS_HOST`
- `VPS_USERNAME`
- `VPS_SSH_KEY`

### Manual VPS Deployment

```bash
# On VPS
git clone <repository-url>
cd coupon-plus-api
cp .env.example .env
# Edit .env with production values
docker-compose up -d
```

## 📝 Project Structure Details

### Services (All Static Async Methods)

- **SportMonksService**: Fetches leagues, matches, and statistics
- **OpenAIService**: AI analysis, OCR, and coupon generation
- **AuthService**: JWT authentication and user management

### Models

- **Coupon**: Betting coupon with selections and risk level
- **Match**: Match data from SportMonks
- **League**: League information
- **User**: User authentication model

## 🔐 Security

- JWT token authentication
- Password hashing with bcrypt
- Environment-based configuration
- CORS middleware configured

## 📊 Monitoring

Logs are stored in `logs/` directory with daily rotation:
- Application logs: `logs/app_YYYY-MM-DD.log`
- 30-day retention policy

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## 📄 License

MIT License

## 🆘 Support

For issues and questions, please open a GitHub issue.
