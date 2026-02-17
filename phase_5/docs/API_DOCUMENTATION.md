# Phase 5 API Documentation

## Overview

Phase 5 provides a comprehensive RAG (Retrieval-Augmented Generation) chatbot testing interface that integrates all previous phases of the Wandering Wheels India project.

## Base URL

```
http://localhost:8080
```

## Authentication

No authentication required for Phase 5 testing interface.

## Endpoints

### 1. Root Endpoint

**GET** `/`

Returns the main testing interface HTML page.

**Response:** HTML content

---

### 2. Chat Endpoint

**POST** `/chat`

Main chat endpoint for processing user queries through the RAG system.

**Request Body:**
```json
{
  "message": "string (required)",
  "preferences": {
    "interests": "string",
    "budget": "number",
    "duration": "number",
    "group_size": "number"
  },
  "use_llm": "boolean (default: true)",
  "session_id": "string (optional)"
}
```

**Response:**
```json
{
  "response": "string",
  "sources": [
    {
      "type": "destination|itinerary|safety|budget",
      "name": "string",
      "source": "string"
    }
  ],
  "confidence": "number (0-1)",
  "processing_time": "number (seconds)",
  "timestamp": "string (ISO 8601)"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8080/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the best destinations in India for heritage tourism?",
    "preferences": {
      "interests": "heritage, culture",
      "budget": 10000,
      "duration": 5
    },
    "use_llm": true
  }'
```

---

### 3. Health Check

**GET** `/health`

Check the health status of all system components.

**Response:**
```json
{
  "status": "healthy|unhealthy",
  "components": {
    "rag_pipeline": "boolean",
    "orchestrator": "boolean",
    "llm_service": "boolean",
    "data_integration": "boolean"
  },
  "timestamp": "string (ISO 8601)"
}
```

---

### 4. System Metrics

**GET** `/metrics`

Get system performance metrics.

**Response:**
```json
{
  "metrics": {
    "total_queries": "number",
    "avg_response_time": "number (seconds)",
    "success_rate": "number (0-1)",
    "active_connections": "number",
    "memory_usage": "string",
    "cpu_usage": "string"
  },
  "timestamp": "string (ISO 8601)"
}
```

---

### 5. Data Status

**GET** `/data/status`

Check the availability of data from all phases.

**Response:**
```json
{
  "phase_1_data": {
    "destinations": "boolean",
    "itineraries": "boolean",
    "safety": "boolean",
    "budget": "boolean"
  },
  "phase_2_backend": "boolean",
  "phase_3_backend": "boolean",
  "phase_4_backend": "boolean",
  "rag_vectors": "boolean",
  "timestamp": "string (ISO 8601)"
}
```

---

### 6. Integration Test

**POST** `/test/integration`

Run comprehensive integration tests across all components.

**Response:**
```json
{
  "test_results": {
    "rag_pipeline": {
      "status": "passed|failed|partial",
      "response_length": "number",
      "sources_count": "number"
    },
    "llm_service": {
      "status": "passed|failed|not_available",
      "response_length": "number"
    },
    "data_integration": {
      "status": "passed|partial",
      "files": {
        "destinations/incredible_india_destinations.json": "boolean",
        "itineraries/sample_itineraries.json": "boolean",
        "safety/safety_guidelines.json": "boolean",
        "budget/budget_guides.json": "boolean"
      }
    }
  },
  "overall_status": "passed|partial",
  "timestamp": "string (ISO 8601)"
}
```

---

### 7. Test Scenarios

**GET** `/test/scenarios`

Get predefined test scenarios for testing the chatbot.

**Response:**
```json
{
  "scenarios": [
    {
      "id": "string",
      "name": "string",
      "query": "string",
      "expected_type": "string",
      "description": "string"
    }
  ]
}
```

**Example Scenarios:**
- Destination recommendations
- Itinerary planning
- Safety guidelines
- Budget planning
- General travel information

---

## Error Responses

All endpoints may return error responses with the following format:

```json
{
  "detail": "Error description"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `400` - Bad Request
- `422` - Validation Error
- `500` - Internal Server Error

---

## Data Models

### ChatRequest
- `message` (string, required): User query
- `preferences` (object, optional): User preferences
- `use_llm` (boolean, optional): Whether to use LLM enhancement
- `session_id` (string, optional): Session identifier

### ChatResponse
- `response` (string): Chatbot response
- `sources` (array): Source documents used
- `confidence` (number): Response confidence score (0-1)
- `processing_time` (number): Processing time in seconds
- `timestamp` (string): Response timestamp

### HealthResponse
- `status` (string): Overall health status
- `components` (object): Component health status
- `timestamp` (string): Health check timestamp

---

## Usage Examples

### Basic Chat
```javascript
const response = await fetch('http://localhost:8080/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: 'What are the best destinations in India?',
    use_llm: true
  })
});

const data = await response.json();
console.log(data.response);
```

### Health Check
```javascript
const response = await fetch('http://localhost:8080/health');
const health = await response.json();

if (health.status === 'healthy') {
  console.log('All systems operational');
} else {
  console.log('Some components are down:', health.components);
}
```

### Integration Test
```javascript
const response = await fetch('http://localhost:8080/test/integration', {
  method: 'POST'
});

const results = await response.json();
console.log('Test Results:', results.test_results);
console.log('Overall Status:', results.overall_status);
```

---

## Integration with Previous Phases

### Phase 1 Data Integration
- Destinations: `phase_1/data/destinations/incredible_india_destinations.json`
- Itineraries: `phase_1/data/itineraries/sample_itineraries.json`
- Safety: `phase_1/data/safety/safety_guidelines.json`
- Budget: `phase_1/data/budget/budget_guides.json`

### Phase 2 Multi-Agent System
- Orchestrator agent for coordinating responses
- Specialized agents for different query types
- Intent classification and routing

### Phase 3 Advanced Features
- NLP processing capabilities
- Speech recognition (if available)
- Multi-language support
- Real-time data streaming

### Phase 4 OpenRouter LLM
- Claude 3 Haiku model integration
- Enhanced response generation
- Context-aware recommendations

---

## Performance Considerations

- **Response Time**: Typical response time is 1-3 seconds
- **Concurrent Requests**: Supports up to 10 concurrent requests
- **Memory Usage**: Depends on vector database size
- **Rate Limiting**: No rate limiting in testing mode

---

## Troubleshooting

### Common Issues

1. **RAG Pipeline Not Available**
   - Check if Phase 1 data is accessible
   - Verify vector database initialization
   - Check logs for embedding model errors

2. **LLM Service Not Available**
   - Verify OpenRouter API key configuration
   - Check network connectivity to OpenRouter
   - Verify model availability

3. **Data Integration Issues**
   - Check file permissions for Phase 1 data
   - Verify JSON file format and structure
   - Check path configurations

### Debug Mode

Set environment variable `LOG_LEVEL=DEBUG` for detailed logging.

---

## Development

### Running Tests
```bash
cd phase_5/backend
python -m pytest tests/ -v
```

### Starting Development Server
```bash
cd phase_5/backend
python app/main.py
```

### Frontend Development
```bash
cd phase_5/frontend
python -m http.server 8080
```

---

## API Versioning

Current version: `5.0.0`

Version history:
- `5.0.0` - Initial Phase 5 release with RAG integration
- Future versions will maintain backward compatibility
