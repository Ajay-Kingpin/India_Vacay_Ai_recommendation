# Phase 4: OpenRouter API Integration

## Objective
Implement advanced AI-powered travel recommendations using OpenRouter API with Claude 3 Haiku model for intelligent travel planning.

## Key Features
- **OpenRouter API Integration**: Access to multiple LLM models via OpenRouter
- **Claude 3 Haiku Model**: Fast and efficient AI for travel recommendations
- **Destination Recommendations**: AI-powered personalized destination suggestions
- **Itinerary Planning**: Detailed day-by-day travel itineraries
- **Safety Recommendations**: Location-specific safety and security advice
- **Budget Planning**: Comprehensive cost breakdowns and money-saving tips
- **Comprehensive Recommendations**: All-in-one travel planning solution

## Architecture
```
phase_4/
├── backend/
│   ├── app/
│   │   ├── llm/           # OpenRouter LLM service implementation
│   │   ├── api/           # API endpoints for LLM features
│   │   └── models/        # Pydantic models for LLM data
│   ├── tests/             # Comprehensive test suite
│   └── requirements.txt   # Dependencies including OpenAI/OpenRouter
└── README.md              # This file
```

## OpenRouter API Configuration
- **API Key**: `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`
- **Base URL**: `https://openrouter.ai/api/v1`
- **Model**: `anthropic/claude-3-haiku`
- **Generation Config**: Optimized for travel planning responses

## API Endpoints
- `POST /api/llm/destinations/recommend` - AI destination suggestions
- `POST /api/llm/itinerary/recommend` - Personalized itinerary generation
- `POST /api/llm/safety/recommend` - Safety recommendations
- `POST /api/llm/budget/recommend` - Budget planning
- `POST /api/llm/comprehensive-recommendations` - Complete travel planning
- `GET /api/llm/health` - Service health check
- `GET /api/llm/models` - Model information
- `GET /api/llm/stats` - Service statistics

## Testing
- **Unit Tests**: 40+ test cases for OpenRouter LLM service functionality
- **Integration Tests**: 15+ test cases for API endpoints
- **Error Handling**: Comprehensive failure scenarios
- **Real API Key**: Test configuration included

## Dependencies
- openai==1.3.7 (for OpenRouter API compatibility)
- httpx==0.25.2
- requests==2.31.0
- FastAPI, Pydantic, and testing frameworks

## Usage
```python
# Example: Get destination recommendations
import httpx

async def get_recommendations():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8080/api/llm/destinations/recommend",
            json={
                "preferences": {"interests": "heritage", "climate": "winter"},
                "budget": 10000,
                "duration": 5,
                "group_size": 2
            }
        )
        return response.json()
```

## Performance
- **Response Time**: < 3 seconds for most recommendations
- **Model**: Claude 3 Haiku (fast and efficient)
- **Reliability**: Fallback mechanisms for service failures
- **Scalability**: Async/await implementation for concurrent requests

## Environment Setup
```bash
# Copy environment file
cp .env.example .env

# Install dependencies
pip install -r requirements.txt

# Start the service
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8080
```

## Key Differences from Google AI
- **Provider**: OpenRouter instead of Google Generative AI
- **Model**: Claude 3 Haiku instead of Gemini Pro
- **API Format**: OpenAI-compatible API instead of Google's format
- **Response Structure**: Chat completions instead of generate_content
- **Error Handling**: Enhanced with OpenRouter-specific considerations
