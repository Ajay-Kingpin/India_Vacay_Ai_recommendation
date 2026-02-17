from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

from ..agents.orchestrator import OrchestratorAgent
from ..agents.intent_classifier import IntentClassifier
from ..models.agent_models import IntentClassification, OrchestratedResponse


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Wandering Wheels India API",
    description="Multi-agent travel assistant API for Indian travelers",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
orchestrator = OrchestratorAgent()
intent_classifier = IntentClassifier()


class QueryRequest(BaseModel):
    query: str
    user_preferences: Optional[Dict[str, Any]] = None
    location_context: Optional[Dict[str, Any]] = None


class QueryResponse(BaseModel):
    success: bool
    response: OrchestratedResponse
    processing_time: Optional[float] = None


class IntentRequest(BaseModel):
    query: str


class IntentResponse(BaseModel):
    success: bool
    classification: IntentClassification
    context: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    orchestrator: Dict[str, Any]
    agents: Dict[str, Any]


@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    logger.info("Starting Wandering Wheels India API...")
    await orchestrator.initialize()
    logger.info("API startup complete")


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Wandering Wheels India API",
        "version": "2.0.0",
        "status": "running"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        health_status = await orchestrator.health_check()
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now().isoformat(),
            orchestrator=health_status["orchestrator"],
            agents=health_status["agents"]
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@app.post("/api/intent/classify", response_model=IntentResponse)
async def classify_intent(request: IntentRequest):
    """Classify the intent of a user query"""
    try:
        start_time = datetime.now()
        
        # Classify intent
        classification = intent_classifier.classify_intent(request.query)
        
        # Get additional context
        context = intent_classifier.get_contextual_info(request.query)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Intent classified: {classification.intent} (confidence: {classification.confidence:.2f})")
        
        return IntentResponse(
            success=True,
            classification=classification,
            context=context
        )
        
    except Exception as e:
        logger.error(f"Intent classification failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/orchestrator/process", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query through the multi-agent system"""
    try:
        start_time = datetime.now()
        
        # Classify intent first
        classification = intent_classifier.classify_intent(request.query)
        
        # Process through orchestrator
        response = await orchestrator.process_query(
            query=request.query,
            intent_classification=classification,
            user_preferences=request.user_preferences,
            location_context=request.location_context
        )
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Query processed: {request.query[:50]}... (confidence: {response.overallConfidence:.2f})")
        
        return QueryResponse(
            success=True,
            response=response,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat", response_model=QueryResponse)
async def chat_endpoint(request: QueryRequest):
    """Simple chat endpoint (alias for orchestrator/process)"""
    return await process_query(request)


@app.get("/api/agents/status")
async def get_agents_status():
    """Get status of all agents"""
    try:
        health_status = await orchestrator.health_check()
        return {
            "success": True,
            "status": health_status
        }
    except Exception as e:
        logger.error(f"Failed to get agent status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/agents/{agent_name}/health")
async def get_agent_health(agent_name: str):
    """Get health status of a specific agent"""
    try:
        if agent_name not in orchestrator.agents:
            raise HTTPException(status_code=404, detail=f"Agent {agent_name} not found")
        
        agent = orchestrator.agents[agent_name]
        health = await agent.health_check()
        
        return {
            "success": True,
            "agent": agent_name,
            "health": health
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get agent health for {agent_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/intents")
async def get_supported_intents():
    """Get list of supported intents"""
    return {
        "success": True,
        "intents": list(intent_classifier.intent_patterns.keys()),
        "patterns": intent_classifier.intent_patterns
    }


@app.post("/api/test/query")
async def test_query(request: QueryRequest):
    """Test endpoint for debugging query processing"""
    try:
        # Classify intent
        classification = intent_classifier.classify_intent(request.query)
        
        # Extract entities
        entities = intent_classifier.extract_entities(request.query)
        
        # Get context
        context = intent_classifier.get_contextual_info(request.query)
        
        # Check if it's a travel query
        is_travel = intent_classifier.is_travel_query(request.query)
        
        # Get complexity
        complexity = intent_classifier.get_query_complexity(request.query)
        
        return {
            "success": True,
            "query": request.query,
            "classification": classification,
            "entities": entities,
            "context": context,
            "is_travel_query": is_travel,
            "complexity": complexity,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Test query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
