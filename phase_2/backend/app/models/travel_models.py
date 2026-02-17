from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime


class Coordinates(BaseModel):
    """Geographic coordinates"""
    latitude: float = Field(..., description="Latitude coordinate")
    longitude: float = Field(..., description="Longitude coordinate")


class CostRange(BaseModel):
    """Cost range information"""
    min: int = Field(..., description="Minimum cost")
    max: int = Field(..., description="Maximum cost")
    currency: str = Field(default="INR", description="Currency code")


class Duration(BaseModel):
    """Duration information"""
    hours: int = Field(..., description="Duration in hours")
    days: int = Field(..., description="Duration in days")


class GroupSize(BaseModel):
    """Group size information"""
    min: int = Field(..., description="Minimum group size")
    max: int = Field(..., description="Maximum group size")


class EmergencyContacts(BaseModel):
    """Emergency contact information"""
    police: str = Field(..., description="Police emergency number")
    ambulance: str = Field(..., description="Ambulance emergency number")
    touristPolice: str = Field(..., description="Tourist police number")


class DestinationMetadata(BaseModel):
    """Metadata for destinations"""
    state: str = Field(..., description="State name")
    region: str = Field(..., description="Region name")
    coordinates: Coordinates = Field(..., description="Geographic coordinates")
    bestTimeToVisit: List[str] = Field(..., description="Best months to visit")
    activities: List[str] = Field(..., description="Available activities")
    costRange: CostRange = Field(..., description="Cost range")
    duration: Duration = Field(..., description="Recommended duration")
    difficulty: str = Field(..., description="Difficulty level")
    accessibility: str = Field(..., description="Accessibility information")


class Destination(BaseModel):
    """Destination model"""
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Destination name")
    category: str = Field(..., description="Destination category")
    description: str = Field(..., description="Short description")
    metadata: DestinationMetadata = Field(..., description="Destination metadata")
    content: str = Field(..., description="Detailed content")
    source: str = Field(..., description="Data source")
    sourceUrl: str = Field(..., description="Source URL")
    lastUpdated: str = Field(..., description="Last update timestamp")


class ItineraryMetadata(BaseModel):
    """Metadata for itineraries"""
    durationDays: int = Field(..., description="Duration in days")
    difficulty: str = Field(..., description="Difficulty level")
    transportation: List[str] = Field(..., description="Transportation options")
    accommodationTypes: List[str] = Field(..., description="Accommodation types")
    totalCostEstimate: CostRange = Field(..., description="Total cost estimate")
    bestSeason: List[str] = Field(..., description="Best seasons")
    groupSize: GroupSize = Field(..., description="Group size range")


class Itinerary(BaseModel):
    """Itinerary model"""
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Itinerary name")
    category: str = Field(..., description="Itinerary category")
    description: str = Field(..., description="Short description")
    metadata: ItineraryMetadata = Field(..., description="Itinerary metadata")
    content: str = Field(..., description="Detailed content")
    source: str = Field(..., description="Data source")
    sourceUrl: str = Field(..., description="Source URL")
    lastUpdated: str = Field(..., description="Last update timestamp")


class SafetyMetadata(BaseModel):
    """Metadata for safety information"""
    applicableRegions: List[str] = Field(..., description="Applicable regions")
    riskLevel: str = Field(..., description="Risk level")
    emergencyContacts: EmergencyContacts = Field(..., description="Emergency contacts")
    travelInsuranceRequired: bool = Field(..., description="Whether travel insurance is required")
    vaccinationRecommendations: List[str] = Field(..., description="Recommended vaccinations")


class SafetyInfo(BaseModel):
    """Safety information model"""
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Safety guide name")
    category: str = Field(..., description="Safety category")
    description: str = Field(..., description="Short description")
    metadata: SafetyMetadata = Field(..., description="Safety metadata")
    content: str = Field(..., description="Detailed content")
    source: str = Field(..., description="Data source")
    sourceUrl: str = Field(..., description="Source URL")
    lastUpdated: str = Field(..., description="Last update timestamp")


class BudgetMetadata(BaseModel):
    """Metadata for budget guides"""
    dailyBudgetRanges: Dict[str, CostRange] = Field(..., description="Daily budget ranges by category")
    costBreakdown: Dict[str, int] = Field(..., description="Cost breakdown percentages")
    moneySavingTips: List[str] = Field(..., description="Money saving tips")


class BudgetGuide(BaseModel):
    """Budget guide model"""
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Budget guide name")
    category: str = Field(..., description="Budget category")
    description: str = Field(..., description="Short description")
    metadata: BudgetMetadata = Field(..., description="Budget metadata")
    content: str = Field(..., description="Detailed content")
    source: str = Field(..., description="Data source")
    sourceUrl: str = Field(..., description="Source URL")
    lastUpdated: str = Field(..., description="Last update timestamp")


class SearchRequest(BaseModel):
    """Model for search requests"""
    query: str = Field(..., description="Search query")
    category: Optional[str] = Field(None, description="Category filter")
    limit: Optional[int] = Field(10, description="Result limit")
    offset: Optional[int] = Field(0, description="Result offset")


class SearchResult(BaseModel):
    """Model for search results"""
    id: str = Field(..., description="Item ID")
    type: str = Field(..., description="Item type")
    name: str = Field(..., description="Item name")
    description: str = Field(..., description="Item description")
    score: float = Field(..., description="Relevance score")
    metadata: Dict[str, Any] = Field(..., description="Additional metadata")


class SearchResponse(BaseModel):
    """Model for search responses"""
    success: bool = Field(..., description="Search success status")
    query: str = Field(..., description="Original query")
    results: List[SearchResult] = Field(..., description="Search results")
    total: int = Field(..., description="Total results count")
    processingTime: Optional[float] = Field(None, description="Processing time in seconds")


class DataLoadRequest(BaseModel):
    """Model for data loading requests"""
    source: str = Field(..., description="Data source")
    category: str = Field(..., description="Data category")
    filePath: Optional[str] = Field(None, description="File path for local data")


class DataLoadResponse(BaseModel):
    """Model for data loading responses"""
    success: bool = Field(..., description="Load success status")
    source: str = Field(..., description="Data source")
    category: str = Field(..., description="Data category")
    itemsLoaded: int = Field(..., description="Number of items loaded")
    errors: List[str] = Field(default_factory=list, description="Loading errors")
    timestamp: str = Field(..., description="Load timestamp")


class UserProfile(BaseModel):
    """User profile model"""
    id: str = Field(..., description="User ID")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    travelHistory: List[Dict[str, Any]] = Field(default_factory=list, description="Travel history")
    savedDestinations: List[str] = Field(default_factory=list, description="Saved destination IDs")
    budgetRange: Optional[CostRange] = Field(None, description="Preferred budget range")
    travelStyle: Optional[str] = Field(None, description="Travel style preference")
    lastUpdated: str = Field(..., description="Last update timestamp")


class ConversationContext(BaseModel):
    """Conversation context model"""
    userId: str = Field(..., description="User ID")
    sessionId: str = Field(..., description="Session ID")
    messages: List[Dict[str, Any]] = Field(default_factory=list, description="Conversation messages")
    context: Dict[str, Any] = Field(default_factory=dict, description="Conversation context")
    lastUpdated: str = Field(..., description="Last update timestamp")
