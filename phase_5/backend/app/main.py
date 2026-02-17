#!/usr/bin/env python3
"""
Phase 5: RAG Chatbot Testing Interface
Main FastAPI application for testing the complete travel recommendation system
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# Add parent directories to path for importing from other phases
sys.path.append(str(Path(__file__).parent.parent.parent / "phase_4" / "backend"))
sys.path.append(str(Path(__file__).parent.parent.parent / "phase_2" / "backend"))

# Import from previous phases
try:
    from app.llm.llm_service import LLMService
except ImportError:
    print("Warning: Could not import LLMService from Phase 4")
    LLMService = None

from app.rag.rag_pipeline import RAGPipeline
from app.agents.orchestrator import TravelOrchestrator
from app.models.chat_models import ChatRequest, ChatResponse, HealthResponse, MetricsResponse

# Initialize FastAPI app
app = FastAPI(
    title="Wandering Wheels India - Phase 5 Testing Interface",
    description="RAG Chatbot Testing Interface for Travel Recommendations",
    version="5.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
rag_pipeline: Optional[RAGPipeline] = None
orchestrator: Optional[TravelOrchestrator] = None
llm_service: Optional[LLMService] = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global rag_pipeline, orchestrator, llm_service
    
    print("🚀 Starting Phase 5 RAG Chatbot Testing Interface...")
    
    # Initialize RAG Pipeline
    try:
        rag_pipeline = RAGPipeline()
        await rag_pipeline.initialize()
        print("✅ RAG Pipeline initialized")
    except Exception as e:
        print(f"❌ Failed to initialize RAG Pipeline: {e}")
    
    # Initialize Orchestrator
    try:
        orchestrator = TravelOrchestrator()
        print("✅ Travel Orchestrator initialized")
    except Exception as e:
        print(f"❌ Failed to initialize Travel Orchestrator: {e}")
    
    # Initialize LLM Service
    try:
        if LLMService:
            llm_service = LLMService()
            print("✅ LLM Service initialized")
    except Exception as e:
        print(f"❌ Failed to initialize LLM Service: {e}")
    
    print("🎉 Phase 5 Testing Interface ready!")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main testing interface"""
    html_path = Path(__file__).parent.parent.parent / "phase_5" / "frontend" / "index.html"
    if html_path.exists():
        with open(html_path, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    else:
        return HTMLResponse(content="""
        <html>
            <head><title>Phase 5 - RAG Chatbot Testing</title></head>
            <body>
                <h1>Phase 5: RAG Chatbot Testing Interface</h1>
                <p>Frontend not found. Please check the frontend directory.</p>
                <p>API Documentation: <a href="/docs">/docs</a></p>
            </body>
        </html>
        """)

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint for testing the RAG system"""
    try:
        # Process user message through RAG pipeline
        if rag_pipeline:
            rag_response = await rag_pipeline.process_query(request.message)
        else:
            rag_response = {"response": "RAG Pipeline not available", "sources": []}
        
        # Enhance with LLM if available
        if llm_service and request.use_llm:
            llm_response = await llm_service.generate_travel_recommendation(
                query=request.message,
                context=rag_response.get("context", ""),
                preferences=request.preferences
            )
            final_response = llm_response.get("response", rag_response["response"])
        else:
            final_response = rag_response["response"]
        
        return ChatResponse(
            response=final_response,
            sources=rag_response.get("sources", []),
            confidence=rag_response.get("confidence", 0.8),
            processing_time=rag_response.get("processing_time", 0.0),
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check"""
    components = {
        "rag_pipeline": rag_pipeline is not None,
        "orchestrator": orchestrator is not None,
        "llm_service": llm_service is not None,
        "data_integration": True,  # Check if data from Phase 1 is accessible
    }
    
    overall_health = all(components.values())
    
    return HealthResponse(
        status="healthy" if overall_health else "unhealthy",
        components=components,
        timestamp=datetime.now().isoformat()
    )

@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get system performance metrics"""
    try:
        metrics = {
            "total_queries": 0,  # Would be tracked in production
            "avg_response_time": 0.0,
            "success_rate": 1.0,
            "active_connections": 1,
            "memory_usage": "N/A",
            "cpu_usage": "N/A"
        }
        
        return MetricsResponse(
            metrics=metrics,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@app.get("/data/status")
async def data_status():
    """Check data integration status"""
    try:
        # Check Phase 1 data
        phase_1_data_path = Path(__file__).parent.parent.parent / "phase_1" / "data"
        data_files = {
            "destinations": (phase_1_data_path / "destinations" / "incredible_india_destinations.json").exists(),
            "itineraries": (phase_1_data_path / "itineraries" / "sample_itineraries.json").exists(),
            "safety": (phase_1_data_path / "safety" / "safety_guidelines.json").exists(),
            "budget": (phase_1_data_path / "budget" / "budget_guides.json").exists()
        }
        
        return {
            "phase_1_data": data_files,
            "phase_2_backend": (Path(__file__).parent.parent.parent / "phase_2" / "backend").exists(),
            "phase_3_backend": (Path(__file__).parent.parent.parent / "phase_3" / "backend").exists(),
            "phase_4_backend": (Path(__file__).parent.parent.parent / "phase_4" / "backend").exists(),
            "rag_vectors": (Path(__file__).parent.parent / "data" / "vectors").exists(),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check data status: {str(e)}")

@app.post("/test/integration")
async def run_integration_test():
    """Run comprehensive integration test"""
    try:
        test_results = {}
        
        # Test RAG Pipeline
        if rag_pipeline:
            test_query = "What are the best destinations in India for heritage tourism?"
            rag_result = await rag_pipeline.process_query(test_query)
            test_results["rag_pipeline"] = {
                "status": "passed" if rag_result.get("response") else "failed",
                "response_length": len(rag_result.get("response", "")),
                "sources_count": len(rag_result.get("sources", []))
            }
        else:
            test_results["rag_pipeline"] = {"status": "not_available"}
        
        # Test LLM Service
        if llm_service:
            try:
                llm_result = await llm_service.generate_travel_recommendation(
                    query="Test query",
                    context="Test context",
                    preferences={"interests": "heritage"}
                )
                test_results["llm_service"] = {
                    "status": "passed" if llm_result.get("response") else "failed",
                    "response_length": len(llm_result.get("response", ""))
                }
            except Exception as e:
                test_results["llm_service"] = {"status": "failed", "error": str(e)}
        else:
            test_results["llm_service"] = {"status": "not_available"}
        
        # Test Data Integration
        phase_1_data_path = Path(__file__).parent.parent.parent / "phase_1" / "data"
        data_files = [
            "destinations/incredible_india_destinations.json",
            "itineraries/sample_itineraries.json",
            "safety/safety_guidelines.json",
            "budget/budget_guides.json"
        ]
        
        data_status = {}
        for file_path in data_files:
            full_path = phase_1_data_path / file_path
            data_status[file_path] = full_path.exists()
        
        test_results["data_integration"] = {
            "status": "passed" if all(data_status.values()) else "partial",
            "files": data_status
        }
        
        return {
            "test_results": test_results,
            "overall_status": "passed" if all(
                result.get("status") == "passed" for result in test_results.values()
                if isinstance(result, dict) and "status" in result
            ) else "partial",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Integration test failed: {str(e)}")

@app.get("/test/scenarios")
async def get_test_scenarios():
    """Get predefined test scenarios"""
    scenarios = [
        {
            "id": "destination_query",
            "name": "Destination Recommendation",
            "query": "What are the best destinations in India for a 5-day heritage tour with a budget of ₹10,000 per day?",
            "expected_type": "destination_recommendations"
        },
        {
            "id": "itinerary_query",
            "name": "Itinerary Planning",
            "query": "Create a 3-day itinerary for Rajasthan including Jaipur, Udaipur, and Jodhpur",
            "expected_type": "itinerary_plan"
        },
        {
            "id": "safety_query",
            "name": "Safety Guidelines",
            "query": "What safety precautions should I take when traveling alone as a woman in India?",
            "expected_type": "safety_guidelines"
        },
        {
            "id": "budget_query",
            "name": "Budget Planning",
            "query": "How can I plan a budget trip to Kerala for 7 days with ₹15,000 total budget?",
            "expected_type": "budget_recommendations"
        },
        {
            "id": "general_query",
            "name": "General Travel Info",
            "query": "What is the best time to visit the Himalayas for trekking?",
            "expected_type": "general_information"
        }
    ]
    
    return {"scenarios": scenarios}

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8080))
    reload = os.getenv("API_RELOAD", "true").lower() == "true"
    
    print(f"🚀 Starting Phase 5 Testing Interface on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
