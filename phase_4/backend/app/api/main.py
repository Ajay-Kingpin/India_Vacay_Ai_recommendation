from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import json
import asyncio
import os

from ..llm.llm_service import LLMService
from ..models.travel_models import (
    DestinationRecommendationRequest,
    DestinationRecommendationResponse,
    ItineraryRecommendationRequest,
    ItineraryRecommendationResponse,
    SafetyRecommendationRequest,
    SafetyRecommendationResponse,
    BudgetRecommendationRequest,
    BudgetRecommendationResponse,
    ComprehensiveRecommendationRequest,
    ComprehensiveRecommendationResponse,
    HealthCheckResponse
)


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Wandering Wheels India - OpenRouter LLM API",
    description="OpenRouter API powered travel recommendations",
    version="4.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LLM service
llm_service = LLMService()


@app.on_event("startup")
async def startup_event():
    """Initialize LLM service"""
    logger.info("Starting Wandering Wheels India LLM API...")
    
    # Initialize LLM service
    await llm_service.initialize()
    
    logger.info("LLM API startup complete")


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Wandering Wheels India OpenRouter LLM API",
        "version": "4.0.0",
        "features": [
            "OpenRouter API Integration",
            "Destination Recommendations",
            "Itinerary Planning",
            "Safety Recommendations",
            "Budget Planning",
            "Comprehensive Travel Planning"
        ]
    }


@app.get("/health", response_model=Dict[str, Any])
async def health_check():
    """Comprehensive health check"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {}
        }
        
        # Check LLM service
        llm_health = await llm_service.health_check()
        health_status["services"]["llm_service"] = llm_health
        
        # Overall status based on LLM service
        if llm_health.get("status") != "healthy":
            health_status["status"] = "degraded"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@app.get("/api/llm/health", response_model=HealthCheckResponse)
async def llm_health_check():
    """Check LLM service health"""
    try:
        result = await llm_service.health_check()
        return HealthCheckResponse(**result)
        
    except Exception as e:
        logger.error(f"LLM health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/destinations/recommend", response_model=DestinationRecommendationResponse)
async def get_destination_recommendations(request: DestinationRecommendationRequest):
    """Get AI-powered destination recommendations"""
    try:
        result = await llm_service.get_destination_recommendations(
            preferences=request.preferences,
            budget=request.budget,
            duration=request.duration,
            group_size=request.group_size
        )
        return DestinationRecommendationResponse(**result)
        
    except Exception as e:
        logger.error(f"Destination recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/itinerary/recommend", response_model=ItineraryRecommendationResponse)
async def get_itinerary_recommendations(request: ItineraryRecommendationRequest):
    """Get AI-powered itinerary recommendations"""
    try:
        result = await llm_service.get_itinerary_recommendations(
            destination=request.destination,
            duration=request.duration,
            preferences=request.preferences,
            budget=request.budget
        )
        return ItineraryRecommendationResponse(**result)
        
    except Exception as e:
        logger.error(f"Itinerary recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/safety/recommend", response_model=SafetyRecommendationResponse)
async def get_safety_recommendations(request: SafetyRecommendationRequest):
    """Get AI-powered safety recommendations"""
    try:
        result = await llm_service.get_safety_recommendations(
            destination=request.destination,
            travel_type=request.travel_type,
            duration=request.duration
        )
        return SafetyRecommendationResponse(**result)
        
    except Exception as e:
        logger.error(f"Safety recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/budget/recommend", response_model=BudgetRecommendationResponse)
async def get_budget_recommendations(request: BudgetRecommendationRequest):
    """Get AI-powered budget recommendations"""
    try:
        result = await llm_service.get_budget_recommendations(
            destination=request.destination,
            duration=request.duration,
            travel_style=request.travel_style,
            group_size=request.group_size
        )
        return BudgetRecommendationResponse(**result)
        
    except Exception as e:
        logger.error(f"Budget recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/comprehensive-recommendations", response_model=ComprehensiveRecommendationResponse)
async def get_comprehensive_recommendations(request: ComprehensiveRecommendationRequest):
    """Get comprehensive AI recommendations for a trip"""
    try:
        # Get all recommendations in parallel
        tasks = [
            llm_service.get_destination_recommendations(
                request.preferences, request.budget, request.duration, request.group_size
            ),
            llm_service.get_itinerary_recommendations(
                request.destination, request.duration, request.preferences, request.budget
            ),
            llm_service.get_safety_recommendations(
                request.destination, request.travel_type, request.duration
            ),
            llm_service.get_budget_recommendations(
                request.destination, request.duration, request.travel_style, request.group_size
            )
        ]
        
        destination_rec, itinerary_rec, safety_rec, budget_rec = await asyncio.gather(*tasks)
        
        return ComprehensiveRecommendationResponse(
            success=True,
            destination=request.destination,
            duration=request.duration,
            comprehensive_recommendations={
                "destinations": destination_rec,
                "itinerary": itinerary_rec,
                "safety": safety_rec,
                "budget": budget_rec
            },
            preferences=request.preferences,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Comprehensive recommendations failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/llm/test")
async def test_llm_integration():
    """Test LLM integration with a simple query"""
    try:
        # Test with a simple destination recommendation
        test_preferences = {
            "interests": "heritage",
            "climate": "winter",
            "activities": "sightseeing"
        }
        
        result = await llm_service.get_destination_recommendations(
            preferences=test_preferences,
            budget=10000,
            duration=5,
            group_size=2
        )
        
        return {
            "success": True,
            "test_result": result,
            "message": "LLM integration test successful",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"LLM integration test failed: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "LLM integration test failed",
            "timestamp": datetime.now().isoformat()
        }


@app.get("/api/llm/models")
async def get_available_models():
    """Get information about available LLM models"""
    try:
        return {
            "success": True,
            "current_model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku"),
            "provider": "OpenRouter",
            "api_key_configured": bool(os.getenv("OPENROUTER_API_KEY")),
            "base_url": os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            "supported_features": [
                "Destination Recommendations",
                "Itinerary Planning",
                "Safety Recommendations",
                "Budget Planning",
                "Comprehensive Travel Planning"
            ],
            "generation_config": {
                "temperature": 0.7,
                "top_p": 0.8,
                "max_tokens": 2048
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get model information: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/llm/stats")
async def get_llm_stats():
    """Get LLM service statistics"""
    try:
        # This would typically track usage metrics
        return {
            "success": True,
            "stats": {
                "total_requests": 0,  # Would be tracked in production
                "successful_requests": 0,
                "failed_requests": 0,
                "average_response_time": 0.0,
                "model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku"),
                "provider": "OpenRouter",
                "uptime": datetime.now().isoformat()
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get LLM stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
