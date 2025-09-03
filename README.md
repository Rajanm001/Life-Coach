# Zoe AI Life Coach

An agentic AI system for personalized life coaching using LangGraph and Model Context Protocol (MCP).

## Features

- 🤖 **AI-Powered Coaching**: Intelligent conversation flow using LangGraph with real LLM integration (GPT-4)
- 🎯 **Goal Management**: Set, track, and achieve personal goals with SMART methodology
- 📊 **Progress Tracking**: Monitor completion rates, streaks, and achievements
- 💬 **Telegram Bot**: Fully functional Telegram bot with real-time AI responses
- 🔔 **Smart Reminders**: Automated motivational reminders and goal tracking notifications
- 🔧 **MCP Architecture**: Modular context servers for extensibility
- 🚀 **FastAPI Backend**: Modern, async API with automatic documentation
- 📱 **Multi-Platform Ready**: Extensible architecture for WhatsApp and other platforms

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL database
- Redis (for background tasks and caching)
- OpenAI API key
- Telegram Bot Token (optional, for Telegram integration)

### Installation

1. **Clone and setup:**
   ```bash
   git clone <repository-url>
   cd life-coach
   uv install
   ```

2. **Environment setup:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration:
   # - OPENAI_API_KEY: Your OpenAI API key
   # - TELEGRAM_BOT_TOKEN: Your Telegram bot token
   # - DATABASE_URL: PostgreSQL connection string
   # - REDIS_URL: Redis connection string
   ```

3. **Database setup:**
   ```bash
   # Create PostgreSQL database
   createdb zoe_life_coach

   # Run database migrations
   uv run alembic upgrade head
   ```

4. **Run the application:**
   ```bash
   # Start the FastAPI server
   uv run python -m life_coach.main

   # In another terminal, start the Telegram bot (optional)
   uv run python run_telegram_bot.py
   ```

The API will be available at `http://localhost:8000` with documentation at `http://localhost:8000/docs`.

## Architecture

### Core Components

- **LangGraph Workflow Engine**: Orchestrates AI agents for different coaching scenarios
- **MCP Servers**: Context management servers for users, goals, and progress
- **FastAPI Backend**: REST API with async support
- **PostgreSQL Database**: User data, goals, and conversation history

### API Endpoints

- `GET /` - Root endpoint
- `GET /api/v1/health/` - Health check
- `POST /api/v1/users/` - Create user
- `GET /api/v1/users/{user_id}` - Get user
- `POST /api/v1/goals/` - Create goal
- `GET /api/v1/goals/` - List user goals
- `POST /api/v1/chat/` - Chat with Zoe AI

## Development

### Project Structure

```
life_coach/
├── api/
│   └── routes/          # API endpoint definitions
├── agents/              # LangGraph workflow agents
│   ├── coaching_workflow.py    # Main AI coaching workflow
│   ├── reminder_agent.py       # Smart reminder system
│   ├── progress_tracker.py     # Progress analytics
│   └── enhanced_goal_planner.py # Advanced goal planning
├── config/              # Application configuration
├── core/                # Core application logic
├── database/            # Database models and connections
├── messaging/           # Communication platforms
│   └── telegram_bot.py  # Telegram bot implementation
├── mcp_servers/         # Model Context Protocol servers
├── models/              # SQLAlchemy database models
├── services/            # Business logic services
│   ├── notification_service.py # Multi-platform notifications
│   └── telegram_service.py     # Telegram integration
└── tasks.py             # Celery background tasks
```

### Key Technologies

- **LangGraph**: Workflow orchestration for AI agents
- **FastAPI**: Modern async web framework
- **SQLAlchemy**: Async database ORM
- **Pydantic**: Data validation and serialization
- **OpenAI GPT-4**: Real LLM integration for coaching responses
- **Telegram Bot API**: Real-time messaging integration
- **Celery + Redis**: Background task processing
- **PostgreSQL**: Robust data persistence

## Configuration

### Environment Variables

See `.env.example` for all available configuration options.

### Database Schema

The system uses PostgreSQL with the following main tables:

- `users` - User profiles and preferences
- `goals` - User goals and objectives
- `daily_plans` - Daily task plans
- `conversations` - Chat history
- `reminders` - Scheduled reminders and notifications
- `notifications` - Sent notification tracking

## API Usage Examples

### Create a User

```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890",
    "name": "John Doe",
    "lifestyle": "active",
    "timezone": "America/New_York"
  }'
```

### Chat with Zoe

```bash
curl -X POST "http://localhost:8000/api/v1/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to start exercising regularly",
    "context": {"user_id": "user-uuid-here"}
  }'
```

### Create a Goal

```bash
curl -X POST "http://localhost:8000/api/v1/goals/" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "health",
    "title": "Exercise 3x per week",
    "description": "Build a consistent exercise routine",
    "target_date": "2024-12-31"
  }'
```

### Create a Reminder

```bash
curl -X POST "http://localhost:8000/api/v1/reminders/create" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Daily Japanese Practice",
    "message": "Time to practice Japanese!",
    "reminder_type": "motivational",
    "frequency": "daily",
    "platform": "telegram"
  }'
```

## Testing

### Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest tests/test_telegram_bot_real_llm.py -v  # Telegram bot tests
uv run pytest tests/agents/ -v                        # Agent tests
uv run pytest tests/api/ -v                          # API tests

# Run with coverage
uv run pytest --cov=life_coach --cov-report=html
```

### Test Categories

- **Real LLM Tests**: Verify actual AI responses (no mocks)
- **Integration Tests**: End-to-end functionality testing
- **Unit Tests**: Individual component testing
- **API Tests**: REST endpoint validation

## Telegram Bot Usage

### Setting up the Bot

1. Create a bot with [@BotFather](https://t.me/botfather) on Telegram
2. Get your bot token
3. Add `TELEGRAM_BOT_TOKEN=your_token_here` to your `.env` file
4. Start the bot: `uv run python run_telegram_bot.py`

### Available Commands

- `/start` - Initialize your coaching journey
- `/help` - Show available commands and features

### Bot Features

- **Real-time AI Responses**: Powered by GPT-4
- **Smart Reminders**: Automated motivational messages
- **Goal Tracking**: Set and monitor personal goals
- **Progress Analytics**: Track your achievements and streaks

## Reminder System

The Zoe system includes a comprehensive reminder system that automatically sends motivational messages:

### Reminder Types

- **Daily Check-ins**: Morning motivation and goal review
- **Streak Maintenance**: Keep your momentum going
- **Progress Celebrations**: Achievement notifications
- **Goal Deadlines**: Upcoming target reminders
- **Motivational Boosts**: When you need encouragement

### Smart Features

- **AI-Generated Content**: Personalized messages using real LLM
- **Adaptive Scheduling**: Based on your timezone and habits
- **Progress-Based**: Triggers based on your goal completion
- **Multi-Platform**: Telegram, WhatsApp, and email support

## Current Status

### ✅ Implemented Features

- **Real LLM Integration**: GPT-4 powered responses (no mocks)
- **Telegram Bot**: Fully functional with real-time messaging
- **Smart Reminder System**: Automated motivational notifications
- **Goal Management**: Create, track, and achieve goals
- **Progress Analytics**: Track streaks, completion rates, and achievements
- **FastAPI Backend**: Modern async API with comprehensive endpoints
- **Database Integration**: PostgreSQL with SQLAlchemy ORM
- **Background Tasks**: Celery + Redis for scheduled processing

### 🚧 In Development

- WhatsApp Business API integration
- Advanced analytics dashboard
- Mobile companion app
- Multi-language support

## Deployment

### Production Setup

1. **Environment Variables**:

   ```bash
   # Required
   OPENAI_API_KEY=your_openai_key
   TELEGRAM_BOT_TOKEN=your_telegram_token
   DATABASE_URL=postgresql://user:pass@host:5432/db

   # Optional
   REDIS_URL=redis://localhost:6379
   DEBUG=false
   ```

2. **Database Migration**:

   ```bash
   uv run alembic upgrade head
   ```

3. **Start Services**:

   **Option A: Development Mode (with auto-reload)**

   ```bash
   # Terminal 1: Start FastAPI server with auto-reload
   uv run python -m life_coach.main

   # Terminal 2: Start Celery worker for background tasks
   uv run celery -A life_coach.celery_app worker --loglevel=info

   # Terminal 3: Start Telegram bot (optional)
   uv run python run_telegram_bot.py
   ```

   **Option B: Production Mode (background services)**

   ```bash
   # Start FastAPI server in background
   uv run python -m life_coach.main &

   # Start Celery worker in background
   uv run celery -A life_coach.celery_app worker --loglevel=info --detach

   # Start Telegram bot in background (optional)
   nohup uv run python run_telegram_bot.py &
   ```

   **Option C: Using process manager (recommended for production)**

   ```bash
   # Using PM2 (install with: npm install -g pm2)
   pm2 start "uv run python -m life_coach.main" --name "zoe-api"
   pm2 start "uv run celery -A life_coach.celery_app worker --loglevel=info" --name "zoe-worker"
   pm2 start "uv run python run_telegram_bot.py" --name "zoe-bot"

   # Check status
   pm2 status
   pm2 logs
   ```

### Service Verification

After starting the services, verify they're running:

```bash
# Check FastAPI server (should show API docs)
curl http://localhost:8000/docs

# Check API health
curl http://localhost:8000/api/v1/health/

# Check Celery worker
uv run celery -A life_coach.celery_app inspect active

# Check Redis connection
redis-cli ping
```

### Troubleshooting

**FastAPI Server Issues:**

```bash
# Check if port 8000 is available
lsof -i :8000

# Kill process using port 8000
kill -9 $(lsof -t -i:8000)

# Start with different port
uv run uvicorn life_coach.main:app --host 0.0.0.0 --port 8001
```

**Celery Worker Issues:**

```bash
# Check Redis connection
redis-cli -h localhost -p 6379 ping

# Start worker with debug logging
uv run celery -A life_coach.celery_app worker --loglevel=debug

# Check worker status
uv run celery -A life_coach.celery_app status
```

**Telegram Bot Issues:**

```bash
# Check bot token
echo $TELEGRAM_BOT_TOKEN

# Test bot manually
uv run python -c "
from life_coach.messaging.telegram_bot import telegram_bot
print('Bot initialized:', telegram_bot.application is not None)
"
```

### Docker Support

Docker configuration coming soon for easy deployment.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Roadmap

- [x] Telegram bot implementation
- [x] Real LLM integration (GPT-4)
- [x] Smart reminder system
- [x] Progress tracking and analytics
- [ ] WhatsApp Business API integration
- [ ] Advanced AI coaching algorithms
- [ ] Progress analytics dashboard
- [ ] Mobile app companion
- [ ] Multi-language support
