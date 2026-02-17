from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class Coordinates(BaseModel):
    latitude: float
    longitude: float


class CostRange(BaseModel):
    min: int
    max: int
    currency: str = "INR"


class Duration(BaseModel):
    days: int
    nights: int
    hours: Optional[int] = None


class GroupSize(BaseModel):
    min: int
    max: Optional[int] = None
    type: str = "people"


class EmergencyContacts(BaseModel):
    police: str
    ambulance: str
    tourist_police: Optional[str] = None
    fire: Optional[str] = None


class DestinationMetadata(BaseModel):
    state: str
    region: str
    coordinates: Optional[Coordinates] = None
    best_time_to_visit: str
    activities: List[str]
    cost_range: CostRange
    duration: Optional[Duration] = None
    difficulty: str = "moderate"
    accessibility: str = "good"
    popularity_score: Optional[float] = None


class Destination(BaseModel):
    id: str
    name: str
    category: str = "destination"
    description: str
    metadata: DestinationMetadata
    content: str
    source: str
    source_url: Optional[str] = None
    last_updated: datetime
    tags: List[str] = []


class ItineraryMetadata(BaseModel):
    duration_days: int
    difficulty: str = "moderate"
    transportation: List[str]
    accommodation_types: List[str]
    total_cost_estimate: CostRange
    best_season: str
    group_size: GroupSize
    includes: List[str]
    excludes: List[str]


class Itinerary(BaseModel):
    id: str
    name: str
    category: str = "itinerary"
    description: str
    metadata: ItineraryMetadata
    content: str
    source: str
    source_url: Optional[str] = None
    last_updated: datetime
    tags: List[str] = []


class SafetyMetadata(BaseModel):
    region: str
    risk_level: str = "medium"
    emergency_contacts: EmergencyContacts
    last_updated: datetime
    applicable_for: List[str]
    seasonal_considerations: List[str]


class SafetyInfo(BaseModel):
    id: str
    name: str
    category: str = "safety"
    description: str
    metadata: SafetyMetadata
    content: str
    source: str
    source_url: Optional[str] = None
    last_updated: datetime
    tags: List[str] = []


class BudgetMetadata(BaseModel):
    destination: str
    duration_days: int
    travel_style: str  # budget, mid-range, luxury
    group_size: int
    season: str
    currency: str = "INR"
    last_updated: datetime
    includes: List[str]
    excludes: List[str]


class BudgetGuide(BaseModel):
    id: str
    name: str
    category: str = "budget"
    description: str
    metadata: BudgetMetadata
    content: str
    source: str
    source_url: Optional[str] = None
    last_updated: datetime
    tags: List[str] = []


# LLM-specific models for Phase 4

class DestinationRecommendation(BaseModel):
    name: str
    state: str
    region: str
    description: str
    best_time_to_visit: str
    estimated_cost: str
    activities: List[str]
    highlights: List[str]
    travel_tips: List[str]
    confidence_score: Optional[float] = None


class ItineraryDay(BaseModel):
    day: int
    theme: str
    morning: Dict[str, Any]
    afternoon: Dict[str, Any]
    evening: Dict[str, Any]
    meals: Dict[str, str]


class ItineraryPlan(BaseModel):
    overview: str
    total_estimated_cost: str
    best_transportation: str
    accommodation_suggestions: List[str]
    days: List[ItineraryDay]


class SafetyInfo(BaseModel):
    overall_safety_rating: str
    emergency_contacts: Dict[str, str]
    common_scam_warnings: List[str]
    transportation_safety: Dict[str, List[str]]
    accommodation_safety: Dict[str, List[str]]
    health_precautions: List[str]
    cultural_considerations: List[str]
    women_safety: Dict[str, List[str]]
    local_laws: List[str]
    seasonal_considerations: List[str]


class BudgetBreakdown(BaseModel):
    accommodation: str
    food: str
    transportation: str
    activities: str
    miscellaneous: str


class AccommodationOptions(BaseModel):
    budget_options: List[str]
    mid_range_options: List[str]
    luxury_options: List[str]


class FoodBudget(BaseModel):
    street_food_budget: str
    restaurant_budget: str
    local_specialties: List[str]


class TransportationBudget(BaseModel):
    local_transport: str
    intercity_transport: str
    money_saving_tips: List[str]


class ActivitiesBudget(BaseModel):
    free_activities: List[str]
    paid_activities: List[str]
    must_do_experiences: List[str]


class BudgetInfo(BaseModel):
    total_estimated_cost: str
    cost_per_person: str
    daily_breakdown: BudgetBreakdown
    accommodation: AccommodationOptions
    food: FoodBudget
    transportation: TransportationBudget
    activities: ActivitiesBudget
    money_saving_tips: List[str]
    hidden_costs: List[str]


# Request/Response models for LLM API

class DestinationRecommendationRequest(BaseModel):
    preferences: Dict[str, Any]
    budget: Optional[float] = None
    duration: Optional[int] = None
    group_size: Optional[int] = None


class DestinationRecommendationResponse(BaseModel):
    success: bool
    recommendations: List[DestinationRecommendation]
    preferences: Dict[str, Any]
    budget: Optional[float] = None
    duration: Optional[int] = None
    group_size: Optional[int] = None
    timestamp: datetime
    fallback: Optional[bool] = False


class ItineraryRecommendationRequest(BaseModel):
    destination: str
    duration: int
    preferences: Dict[str, Any]
    budget: Optional[float] = None


class ItineraryRecommendationResponse(BaseModel):
    success: bool
    destination: str
    duration: int
    itinerary: ItineraryPlan
    preferences: Dict[str, Any]
    budget: Optional[float] = None
    timestamp: datetime
    fallback: Optional[bool] = False


class SafetyRecommendationRequest(BaseModel):
    destination: str
    travel_type: str = "solo"
    duration: Optional[int] = None


class SafetyRecommendationResponse(BaseModel):
    success: bool
    destination: str
    travel_type: str
    safety_info: SafetyInfo
    timestamp: datetime
    fallback: Optional[bool] = False


class BudgetRecommendationRequest(BaseModel):
    destination: str
    duration: int
    travel_style: str = "mid-range"
    group_size: int = 1


class BudgetRecommendationResponse(BaseModel):
    success: bool
    destination: str
    duration: int
    travel_style: str
    group_size: int
    budget_info: BudgetInfo
    timestamp: datetime
    fallback: Optional[bool] = False


class ComprehensiveRecommendationRequest(BaseModel):
    destination: str
    duration: int
    preferences: Dict[str, Any]
    budget: Optional[float] = None
    travel_style: str = "mid-range"
    group_size: int = 1
    travel_type: str = "solo"


class ComprehensiveRecommendationResponse(BaseModel):
    success: bool
    destination: str
    duration: int
    comprehensive_recommendations: Dict[str, Any]
    preferences: Dict[str, Any]
    timestamp: datetime


class HealthCheckResponse(BaseModel):
    status: str
    model: str
    api_key_configured: bool
    timestamp: datetime
    error: Optional[str] = None
