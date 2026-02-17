#!/usr/bin/env python3
"""
Pydantic models for Phase 5 chat interface
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., description="User message")
    preferences: Optional[Dict[str, Any]] = Field(default={}, description="User preferences")
    use_llm: bool = Field(default=True, description="Whether to use LLM enhancement")
    session_id: Optional[str] = Field(default=None, description="Session identifier")

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="Chatbot response")
    sources: List[str] = Field(default=[], description="Source documents used")
    confidence: float = Field(default=0.8, description="Response confidence score")
    processing_time: float = Field(default=0.0, description="Processing time in seconds")
    timestamp: str = Field(..., description="Response timestamp")

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Overall health status")
    components: Dict[str, bool] = Field(..., description="Component health status")
    timestamp: str = Field(..., description="Health check timestamp")

class MetricsResponse(BaseModel):
    """System metrics response model"""
    metrics: Dict[str, Any] = Field(..., description="System metrics")
    timestamp: str = Field(..., description="Metrics timestamp")

class TestResult(BaseModel):
    """Test result model"""
    test_name: str = Field(..., description="Test name")
    status: str = Field(..., description="Test status (passed/failed/partial)")
    details: Dict[str, Any] = Field(default={}, description="Test details")
    timestamp: str = Field(..., description="Test timestamp")

class IntegrationTestResponse(BaseModel):
    """Integration test response model"""
    test_results: Dict[str, Any] = Field(..., description="All test results")
    overall_status: str = Field(..., description="Overall test status")
    timestamp: str = Field(..., description="Test completion timestamp")

class DataStatusResponse(BaseModel):
    """Data status response model"""
    phase_1_data: Dict[str, bool] = Field(..., description="Phase 1 data files status")
    phase_2_backend: bool = Field(..., description="Phase 2 backend availability")
    phase_3_backend: bool = Field(..., description="Phase 3 backend availability")
    phase_4_backend: bool = Field(..., description="Phase 4 backend availability")
    rag_vectors: bool = Field(..., description="RAG vector database availability")
    timestamp: str = Field(..., description="Status check timestamp")

class TestScenario(BaseModel):
    """Test scenario model"""
    id: str = Field(..., description="Scenario ID")
    name: str = Field(..., description="Scenario name")
    query: str = Field(..., description="Test query")
    expected_type: str = Field(..., description="Expected response type")
    description: Optional[str] = Field(default="", description="Scenario description")

class TestScenariosResponse(BaseModel):
    """Test scenarios response model"""
    scenarios: List[TestScenario] = Field(..., description="Available test scenarios")
