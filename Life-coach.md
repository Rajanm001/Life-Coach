# Zoe AI Life Coach - Complete End-to-End Architecture

## System Overview

Zoe AI is built as an agentic AI system using **LangGraph** for workflow orchestration and **Model Context Protocol (MCP)** for seamless tool integration. The architecture supports multi-platform messaging (WhatsApp/Telegram) with intelligent coaching capabilities.

## Core Architecture Components

### 1. LangGraph Workflow Engine

```mermaid
graph TD
    A[User Input] --> B[Intent Classification Node]
    B --> C{Intent Type}
    C -->|Goal Setting| D[Goal Planning Agent]
    C -->|Progress Check| E[Accountability Agent]
    C -->|Motivation| F[Coaching Agent]
    C -->|Schedule| G[Reminder Agent]
    
    D --> H[Plan Generation]
    E --> I[Progress Analysis]
    F --> J[Motivational Response]
    G --> K[Reminder Scheduling]
    
    H --> L[MCP Context Update]
    I --> L
    J --> L
    K --> L
    
    L --> M[Response Generation]
    M --> N[Message Delivery]
```

### 2. Model Context Protocol (MCP) Integration

**MCP Servers Architecture:**
- **User Context Server**: Manages user profiles, preferences, and history
- **Goal Management Server**: Handles goal creation, tracking, and updates
- **Progress Tracking Server**: Monitors completion rates and analytics
- **Notification Server**: Manages scheduling and delivery of reminders
- **External Integration Server**: Connects to WhatsApp/Telegram APIs

## Technical Stack & Resources Required

### Infrastructure Requirements

#### Cloud Infrastructure (AWS Recommended)
```yaml
Compute Resources:
  - EC2 Instances: 3x t3.large (API servers)
  - ECS Fargate: Auto-scaling containers for agents
  - Lambda Functions: Event-driven processing
  - Application Load Balancer: Traffic distribution

Database Layer:
  - RDS PostgreSQL: User data, goals, progress (db.t3.medium)
  - ElastiCache Redis: Session management and caching
  - DynamoDB: Message queuing and real-time data
  - S3: File storage and backups

AI/ML Services:
  - SageMaker: Model hosting and inference
  - Bedrock: Access to Claude/GPT models
  - EventBridge: Event-driven architecture
```

#### Monthly Cost Estimate: $800-1200 USD

### Development Stack

#### Backend Architecture
```python
# Core Technologies
LangGraph: 0.2.x          # Workflow orchestration
MCP SDK: Latest            # Context protocol implementation
FastAPI: 0.104.x          # API framework
Pydantic: 2.x             # Data validation
SQLAlchemy: 2.x           # Database ORM
Celery: 5.x               # Task queue
Redis: 7.x                # Caching and message broker

# AI/ML Stack
OpenAI/Anthropic SDK      # LLM integration
Sentence Transformers     # Embeddings
ChromaDB                  # Vector database
Pandas/NumPy              # Data processing
```

#### Messaging Platform Integration
```python
# WhatsApp Business API
whatsapp-business-python  # Official SDK
Flask-Webhook            # Webhook handling

# Telegram Bot API
python-telegram-bot      # Bot framework
asyncio                  # Async processing
```

## System Components Detail

### 1. LangGraph Agent Architecture

```python
# agents/coaching_workflow.py
from langgraph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator

class CoachingState(TypedDict):
    user_id: str
    message: str
    intent: str
    context: dict
    response: str
    actions: Annotated[list, operator.add]

def create_coaching_workflow():
    workflow = StateGraph(CoachingState)
    
    # Add nodes
    workflow.add_node("classify_intent", classify_user_intent)
    workflow.add_node("goal_planning", goal_planning_agent)
    workflow.add_node("accountability", accountability_agent)
    workflow.add_node("motivation", motivation_agent)
    workflow.add_node("reminder_setup", reminder_agent)
    workflow.add_node("generate_response", response_generator)
    
    # Add edges with conditional routing
    workflow.add_edge(START, "classify_intent")
    workflow.add_conditional_edges(
        "classify_intent",
        route_to_agent,
        {
            "goal_setting": "goal_planning",
            "progress_check": "accountability", 
            "motivation": "motivation",
            "reminder": "reminder_setup"
        }
    )
    
    # All agents route to response generation
    for agent in ["goal_planning", "accountability", "motivation", "reminder_setup"]:
        workflow.add_edge(agent, "generate_response")
    
    workflow.add_edge("generate_response", END)
    
    return workflow.compile()
```

### 2. MCP Server Implementation

```python
# mcp_servers/user_context_server.py
import asyncio
from mcp import create_server, ServerOptions
from mcp.server.models import InitializeResult
from mcp.types import Resource, Tool

class UserContextServer:
    def __init__(self):
        self.server = create_server("user-context")
        self.setup_tools()
    
    def setup_tools(self):
        @self.server.tool()
        async def get_user_profile(user_id: str) -> dict:
            """Retrieve user profile and preferences"""
            # Database query logic
            return await self.db.fetch_user_profile(user_id)
        
        @self.server.tool()
        async def update_user_context(user_id: str, context: dict) -> bool:
            """Update user context and preferences"""
            return await self.db.update_context(user_id, context)
        
        @self.server.tool()
        async def get_conversation_history(user_id: str, limit: int = 10) -> list:
            """Get recent conversation history"""
            return await self.db.fetch_history(user_id, limit)

# mcp_servers/goal_management_server.py
class GoalManagementServer:
    def __init__(self):
        self.server = create_server("goal-management")
        self.setup_tools()
    
    def setup_tools(self):
        @self.server.tool()
        async def create_goal_plan(user_id: str, goals: list, preferences: dict) -> dict:
            """Generate personalized goal plan"""
            plan = await self.ai_planner.create_plan(goals, preferences)
            await self.db.save_plan(user_id, plan)
            return plan
        
        @self.server.tool()
        async def track_progress(user_id: str, completed_tasks: list) -> dict:
            """Update progress and calculate metrics"""
            return await self.progress_tracker.update(user_id, completed_tasks)
```

### 3. Database Schema

```sql
-- PostgreSQL Schema
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100),
    lifestyle VARCHAR(50),
    timezone VARCHAR(50),
    preferences JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    category VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    target_date DATE,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE daily_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    goal_id UUID REFERENCES goals(id),
    plan_date DATE NOT NULL,
    tasks JSONB NOT NULL,
    completed_tasks JSONB DEFAULT '[]',
    completion_rate FLOAT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    message TEXT NOT NULL,
    sender VARCHAR(10) NOT NULL, -- 'user' or 'zoe'
    intent VARCHAR(50),
    context JSONB,
    platform VARCHAR(20), -- 'whatsapp' or 'telegram'
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE reminders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    goal_id UUID REFERENCES goals(id),
    reminder_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    scheduled_time TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_users_phone ON users(phone_number);
CREATE INDEX idx_goals_user ON goals(user_id);
CREATE INDEX idx_daily_plans_user_date ON daily_plans(user_id, plan_date);
CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_reminders_scheduled ON reminders(scheduled_time, status);
```

## Implementation Phases

### Phase 1: Core System (Weeks 1-4)
**Deliverables:**
- LangGraph workflow engine
- MCP server architecture
- PostgreSQL database setup
- Basic FastAPI backend
- User registration and goal setting

**Resources Needed:**
- 2 Backend Developers
- 1 DevOps Engineer
- 1 AI/ML Engineer

### Phase 2: Messaging Integration (Weeks 5-8)
**Deliverables:**
- WhatsApp Business API integration
- Telegram Bot implementation
- Webhook processing
- Message routing and delivery
- Real-time notifications

**Resources Needed:**
- 1 Integration Specialist
- 1 Frontend Developer (for web dashboard)
- Continued backend support

### Phase 3: AI Enhancement (Weeks 9-12)
**Deliverables:**
- Advanced coaching algorithms
- Personalization engine
- Progress analytics
- A/B testing framework
- Performance optimization

**Resources Needed:**
- 1 Data Scientist
- 1 ML Engineer
- 1 Product Manager

## Deployment Architecture

### Production Environment
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  api-gateway:
    image: nginx:alpine
    ports: ["80:80", "443:443"]
    volumes: ["./nginx.conf:/etc/nginx/nginx.conf"]
  
  coaching-api:
    build: ./backend
    replicas: 3
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    
  mcp-servers:
    build: ./mcp_servers
    replicas: 2
    
  worker:
    build: ./backend
    command: celery worker -A app.celery_app
    
  scheduler:
    build: ./backend
    command: celery beat -A app.celery_app
    
  redis:
    image: redis:7-alpine
    volumes: ["redis_data:/data"]
    
volumes:
  redis_data:
```

### CI/CD Pipeline
```yaml
# .github/workflows/deploy.yml
name: Deploy Zoe AI
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Tests
        run: |
          python -m pytest tests/
          python -m pytest --cov=app tests/
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to AWS ECS
        uses: aws-actions/amazon-ecs-deploy-task-definition@v1
```

## Security & Compliance

### Data Protection
- End-to-end encryption for messages
- GDPR compliance for EU users
- HIPAA considerations for health data
- PCI DSS for any payment processing

### Authentication & Authorization
```python
# security/auth.py
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import JWTAuthentication

# JWT-based authentication
jwt_authentication = JWTAuthentication(
    secret=settings.JWT_SECRET,
    lifetime_seconds=3600,
    tokenUrl="auth/jwt/login"
)

# Phone number verification
async def verify_phone_number(phone: str, code: str) -> bool:
    return await sms_service.verify_code(phone, code)
```

## Monitoring & Analytics

### Application Monitoring
```python
# monitoring/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Business Metrics
user_registrations = Counter('zoe_user_registrations_total')
messages_processed = Counter('zoe_messages_processed_total', ['platform', 'intent'])
goal_completions = Counter('zoe_goal_completions_total', ['category'])
response_time = Histogram('zoe_response_time_seconds')
active_users = Gauge('zoe_active_users')

# Technical Metrics
database_connections = Gauge('zoe_db_connections')
redis_memory_usage = Gauge('zoe_redis_memory_bytes')
mcp_server_health = Gauge('zoe_mcp_server_up', ['server_name'])
```

### Analytics Dashboard
- User engagement metrics
- Goal completion rates
- Platform usage statistics
- AI model performance
- System health monitoring

## Cost Analysis

### Monthly Operational Costs
```
Infrastructure (AWS):
- EC2/ECS: $400
- RDS PostgreSQL: $150
- ElastiCache Redis: $100
- S3 Storage: $50
- Load Balancer: $25
- Data Transfer: $75
Total Infrastructure: $800

Third-party Services:
- WhatsApp Business API: $200-500 (usage-based)
- OpenAI/Anthropic API: $300-800 (usage-based)
- SMS Verification: $50
- Monitoring Tools: $100
Total Services: $650-1450

Total Monthly Cost: $1450-2250
```

### Scaling Projections
- 1K users: $1,500/month
- 10K users: $3,000/month
- 50K users: $8,000/month
- 100K users: $15,000/month

## Development Timeline

### 12-Week Implementation Plan

**Weeks 1-2: Foundation**
- Set up development environment
- Implement core LangGraph workflows
- Create MCP server architecture
- Database design and setup

**Weeks 3-4: Core Features**
- User registration and authentication
- Goal setting and plan generation
- Basic coaching logic
- API endpoints

**Weeks 5-6: Messaging Integration**
- WhatsApp Business API setup
- Telegram bot implementation
- Webhook processing
- Message routing

**Weeks 7-8: AI Enhancement**
- Advanced coaching algorithms
- Personalization features
- Progress tracking
- Reminder system

**Weeks 9-10: Testing & Optimization**
- Load testing
- Security auditing
- Performance optimization
- Bug fixes

**Weeks 11-12: Deployment & Launch**
- Production deployment
- Monitoring setup
- User acceptance testing
- Soft launch

## Team Requirements

### Core Team (7 people)
- **Technical Lead** (LangGraph/AI expertise)
- **Backend Developer** (Python/FastAPI)
- **MCP Integration Specialist**
- **DevOps Engineer** (AWS/Docker)
- **Frontend Developer** (React/Dashboard)
- **QA Engineer**
- **Product Manager**

### Extended Team (for scaling)
- **Data Scientist**
- **Mobile Developer**
- **UI/UX Designer**
- **Customer Success Manager**

This architecture provides a robust, scalable foundation for your Zoe AI Life Coach system using modern AI orchestration tools and protocols.