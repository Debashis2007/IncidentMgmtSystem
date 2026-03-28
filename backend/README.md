# Autonomous Incident Management System - Backend

## Overview

FastAPI-based backend for the Autonomous Incident Management System with LLM integration for intelligent incident analysis and autonomous response.

## Project Structure

```
backend/
├── src/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── config/
│   │   └── settings.py      # Application settings
│   ├── models/
│   │   └── database.py      # SQLAlchemy database models
│   ├── services/
│   │   └── core.py          # Business logic services
│   ├── api/
│   │   └── routes.py        # API route handlers
│   ├── llm/
│   │   └── client.py        # LLM clients (OpenAI, Anthropic)
│   └── notifications/
│       └── service.py       # Notification service
├── tests/                    # Test suite
├── config/                   # Configuration files
├── requirements.txt          # Python dependencies
├── .env.template            # Environment variables template
├── Dockerfile               # Docker container
├── docker-compose.yml       # Docker Compose setup
└── README.md               # This file
```

## Setup Instructions

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- Redis 6+
- Docker & Docker Compose (optional)

### Local Development Setup

1. **Clone and navigate to backend:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.template .env
# Edit .env with your configuration
```

5. **Initialize database:**
```bash
python -c "from src.database import init_db; init_db()"
```

6. **Run development server:**
```bash
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Server will be available at `http://localhost:8000`

API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Docker Setup

1. **Build and run with Docker Compose:**
```bash
docker-compose up --build
```

2. **Access services:**
- Backend API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## API Endpoints

### Health & Status
- `GET /api/v1/health` - Health check
- `GET /api/v1/stats` - System statistics

### Alerts
- `POST /api/v1/alerts` - Create alert
- `GET /api/v1/alerts` - List alerts
- `GET /api/v1/alerts/{id}` - Get alert
- `PUT /api/v1/alerts/{id}` - Update alert

### Incidents
- `POST /api/v1/incidents` - Create incident
- `GET /api/v1/incidents` - List incidents
- `GET /api/v1/incidents/{id}` - Get incident details
- `PUT /api/v1/incidents/{id}` - Update incident
- `POST /api/v1/incidents/{id}/acknowledge` - Acknowledge incident
- `POST /api/v1/incidents/{id}/resolve` - Resolve incident
- `GET /api/v1/incidents/{id}/timeline` - Get incident timeline
- `POST /api/v1/incidents/{id}/comments` - Add comment

### Analysis
- `POST /api/v1/incidents/{id}/analyze` - Trigger analysis
- `GET /api/v1/incidents/{id}/recommendations` - Get recommendations
- `POST /api/v1/alerts/correlate` - Correlate alerts
- `POST /api/v1/alerts/normalize` - Normalize alert

## Configuration

Key environment variables in `.env`:

```
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/aims

# LLM
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4

# Notifications
SLACK_BOT_TOKEN=your-token
EMAIL_SMTP_SERVER=smtp.gmail.com

# Security
SECRET_KEY=your-secret
JWT_ENABLED=true
```

See `.env.template` for complete list.

## Key Features

### 1. Alert Ingestion & Normalization
- Accept alerts from multiple sources (REST API, webhooks, etc.)
- Normalize to standard format using LLM
- Deduplicate based on fingerprint

### 2. Alert Correlation
- Correlate related alerts using LLM analysis
- Temporal, service, and pattern-based correlation
- Automatic incident creation

### 3. Incident Analysis
- Classification using LLM
- Root cause analysis
- Resolution recommendations

### 4. Autonomous Response
- Generate remediation recommendations
- Suggest automated actions with safeguards
- Escalation paths for critical incidents

### 5. Notifications
- Multi-channel support (Email, Slack, Webhook, PagerDuty)
- Template-based message formatting
- Delivery tracking

### 6. LLM Integration
- Support for OpenAI and Anthropic APIs
- Prompt management from `/prompts` directory
- Caching and fallback mechanisms

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_services.py
```

### Code Quality

```bash
# Format code
black src/

# Lint code
flake8 src/

# Type checking
mypy src/
```

### Adding New Prompts

1. Create new file in `/prompts/new_prompt.md`
2. Structure with prompt template in code blocks
3. Use in LLM client:
```python
template = prompt_manager.get_prompt_template("new_prompt")
response = await llm_client.chat([{"role": "user", "content": template}])
```

## Architecture Notes

### Service Layer
- **AlertService**: Alert CRUD and management
- **IncidentService**: Incident lifecycle management
- **AnalysisService**: LLM-based analysis operations
- **CorrelationService**: Alert correlation logic
- **NotificationService**: Multi-channel notifications
- **MetricsService**: System statistics

### LLM Integration
- **PromptManager**: Loads and caches prompts from `/prompts`
- **LLMClient**: Abstract base for LLM providers
- **OpenAIClient**: OpenAI GPT-4 integration
- **AnthropicClient**: Anthropic Claude integration
- **LLMFactory**: Factory for creating clients

### Data Flow

```
Alert → Normalization → Deduplication → Correlation → 
Incident Creation → Analysis → Recommendations → Notifications
```

## Performance Considerations

- Alert ingestion latency: < 100ms (p95)
- Incident correlation: < 5 seconds (p95)
- API response time: < 200ms (p95)
- LLM analysis: < 30 seconds

## Security

- JWT authentication for API endpoints
- Role-based access control (RBAC)
- Input validation and sanitization
- CORS protection
- Rate limiting (to be implemented)
- Audit logging (to be implemented)

## Troubleshooting

### Database Connection Issues
```bash
# Test PostgreSQL connection
psql postgresql://user:password@localhost:5432/aims
```

### Redis Connection Issues
```bash
# Test Redis connection
redis-cli ping
```

### LLM API Errors
- Verify API keys in `.env`
- Check API rate limits
- Review LLM error logs

### Port Already in Use
```bash
# Change port in command
uvicorn src.main:app --port 8001
```

## Next Steps

1. **Complete Service Implementation**
   - Implement actual database operations
   - Add error handling and validation
   - Integrate with LLM clients

2. **Add Authentication**
   - JWT token generation and validation
   - User management
   - RBAC implementation

3. **Testing**
   - Unit tests for services
   - Integration tests for API
   - End-to-end tests

4. **Monitoring**
   - Prometheus metrics
   - Structured logging
   - Error tracking

5. **Deployment**
   - Docker image optimization
   - Kubernetes manifests
   - CI/CD pipeline

## Contributing

1. Follow PEP 8 style guidelines
2. Add tests for new features
3. Update documentation
4. Use conventional commits

## License

[Your License Here]

## Support

For issues and questions, please refer to the main project documentation or contact the team.
