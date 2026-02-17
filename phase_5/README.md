# Phase 5: RAG Chatbot Testing Interface

## Overview
Phase 5 provides a comprehensive testing interface for the entire RAG (Retrieval-Augmented Generation) chatbot system built across Phases 1-4. This phase includes both a web frontend and backend API to test all components of the Wandering Wheels India travel recommendation system.

## Features
- **Web UI**: Simple, intuitive interface for testing the chatbot
- **Backend API**: Integrated RAG system with all previous phases
- **Real-time Testing**: Live interaction with OpenRouter API
- **Comprehensive Dashboard**: System health and performance metrics
- **Data Integration**: Access to all travel data from Phase 1
- **Multi-agent Testing**: Test orchestrator and specialized agents
- **LLM Integration**: Full OpenRouter API with Claude 3 Haiku

## Architecture
```
phase_5/
├── frontend/          # Web UI for testing
│   ├── index.html     # Main testing interface
│   ├── style.css      # Styling
│   ├── script.js      # Frontend logic
│   └── assets/        # Images and resources
├── backend/           # Integrated RAG backend
│   ├── app/           # FastAPI application
│   │   ├── main.py    # Main API server
│   │   ├── rag/       # RAG pipeline
│   │   ├── agents/    # Multi-agent system
│   │   └── models/    # Data models
│   ├── requirements.txt
│   └── config/        # Configuration files
├── tests/             # Integration tests
├── docs/              # Documentation
└── README.md
```

## Quick Start

### Backend Setup
```bash
cd phase_5/backend
pip install -r requirements.txt
python app/main.py
```

### Frontend Setup
```bash
cd phase_5/frontend
# Open index.html in a web browser
# Or use a simple HTTP server:
python -m http.server 8080
```

### Testing
1. Open the web interface at `http://localhost:8080`
2. Start chatting with the travel assistant
3. Test different recommendation types
4. Monitor system performance in the dashboard

## API Endpoints
- `POST /chat` - Main chat endpoint
- `GET /health` - System health check
- `GET /metrics` - Performance metrics
- `GET /data/status` - Data integration status
- `POST /test/integration` - Run integration tests

## Testing Scenarios
- Destination recommendations
- Itinerary planning
- Safety guidelines
- Budget planning
- Multi-language support
- Real-time data streaming

## Integration with Previous Phases
- **Phase 1**: Travel data and knowledge base
- **Phase 2**: Multi-agent orchestration
- **Phase 3**: Advanced NLP and features
- **Phase 4**: OpenRouter LLM integration

## Environment Variables
See `backend/.env.example` for configuration options.

## Documentation
See `docs/` folder for detailed documentation and API reference.
