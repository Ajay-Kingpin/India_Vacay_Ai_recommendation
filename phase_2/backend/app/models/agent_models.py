from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum


class AgentType(str, Enum):
    DESTINATION = "destination"
    ITINERARY = "itinerary"
    SAFETY = "safety"
    BUDGET = "budget"
    ORCHESTRATOR = "orchestrator"
    INTENT_CLASSIFIER = "intent_classifier"


class IntentType(str, Enum):
    DESTINATION_QUERY = "destinationQuery"
    DESTINATION_RECOMMENDATION = "destinationRecommendation"
    DESTINATION_INFO = "destinationInfo"
    ITINERARY_REQUEST = "itineraryRequest"
    ITINERARY_PLANNING = "itineraryPlanning"
    ITINERARY_INFO = "itineraryInfo"
    SAFETY_INQUIRY = "safetyInquiry"
    EMERGENCY_INFO = "emergencyInfo"
    HEALTH_SAFETY = "healthSafety"
    BUDGET_QUESTION = "budgetQuestion"
    COST_INQUIRY = "costInquiry"
    MONEY_SAVING_TIPS = "moneySavingTips"
    GENERAL_INQUIRY = "generalInquiry"
    UNKNOWN = "unknown"


class AgentQuery(BaseModel):
    """Model for agent queries"""
    id: str = Field(..., description="Unique query identifier")
    query: str = Field(..., description="The user query")
    intent: str = Field(..., description="Classified intent")
    context: Dict[str, Any] = Field(default_factory=dict, description="Query context")
    timestamp: str = Field(..., description="Query timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentResponse(BaseModel):
    """Model for agent responses"""
    id: str = Field(..., description="Unique response identifier")
    agentName: str = Field(..., description="Name of the agent")
    intent: str = Field(..., description="Intent that was processed")
    response: str = Field(..., description="The agent's response")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Response metadata")
    sources: List[str] = Field(default_factory=list, description="Information sources")
    timestamp: str = Field(..., description="Response timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class OrchestratedResponse(BaseModel):
    """Model for orchestrated responses from multiple agents"""
    queryId: str = Field(..., description="Original query ID")
    primaryResponse: str = Field(..., description="Primary response text")
    agentResponses: List[AgentResponse] = Field(..., description="All agent responses")
    aggregatedMetadata: Dict[str, Any] = Field(..., description="Aggregated metadata")
    overallConfidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence")
    timestamp: str = Field(..., description="Response timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class IntentClassification(BaseModel):
    """Model for intent classification results"""
    intent: str = Field(..., description="Primary intent")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    allIntents: Dict[str, float] = Field(..., description="All intent scores")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentHealth(BaseModel):
    """Model for agent health status"""
    agent: str = Field(..., description="Agent name")
    type: str = Field(..., description="Agent type")
    status: str = Field(..., description="Health status")
    timestamp: str = Field(..., description="Health check timestamp")


class AgentContext(BaseModel):
    """Model for agent processing context"""
    query: str = Field(..., description="User query")
    intent: str = Field(..., description="Classified intent")
    userPreferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    locationContext: Optional[Dict[str, Any]] = Field(None, description="Location context")
    previousInteractions: Optional[List[Dict[str, Any]]] = Field(None, description="Previous interactions")


class QueryRequest(BaseModel):
    """Model for API query requests"""
    query: str = Field(..., description="User query")
    userPreferences: Optional[Dict[str, Any]] = Field(None, description="User preferences")
    locationContext: Optional[Dict[str, Any]] = Field(None, description="Location context")


class QueryResponse(BaseModel):
    """Model for API query responses"""
    success: bool = Field(..., description="Request success status")
    response: OrchestratedResponse = Field(..., description="Orchestrated response")
    processingTime: Optional[float] = Field(None, description="Processing time in seconds")


class IntentRequest(BaseModel):
    """Model for intent classification requests"""
    query: str = Field(..., description="User query")


class IntentResponse(BaseModel):
    """Model for intent classification responses"""
    success: bool = Field(..., description="Request success status")
    classification: IntentClassification = Field(..., description="Intent classification")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class HealthResponse(BaseModel):
    """Model for health check responses"""
    status: str = Field(..., description="Overall system status")
    timestamp: str = Field(..., description="Health check timestamp")
    orchestrator: Dict[str, Any] = Field(..., description="Orchestrator health")
    agents: Dict[str, Any] = Field(..., description="Agent health status")


class TestQueryResponse(BaseModel):
    """Model for test query responses"""
    success: bool = Field(..., description="Request success status")
    query: str = Field(..., description="Original query")
    classification: IntentClassification = Field(..., description="Intent classification")
    entities: Dict[str, List[str]] = Field(..., description="Extracted entities")
    context: Dict[str, Any] = Field(..., description="Query context")
    isTravelQuery: bool = Field(..., description="Whether this is a travel query")
    complexity: str = Field(..., description="Query complexity")
    timestamp: str = Field(..., description="Response timestamp")
