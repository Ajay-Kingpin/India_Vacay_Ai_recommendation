from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import uuid
import logging

from ..models.agent_models import AgentResponse, IntentClassification
from ..models.travel_models import Destination, Itinerary, SafetyInfo, BudgetGuide


@dataclass
class AgentContext:
    """Context information for agent processing"""
    query: str
    intent: str
    user_preferences: Dict[str, Any]
    location_context: Optional[Dict[str, Any]] = None
    previous_interactions: Optional[List[Dict[str, Any]]] = None


class BaseAgent(ABC):
    """Base class for all specialized agents"""
    
    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type
        self.logger = logging.getLogger(f"Agent.{name}")
        
    @abstractmethod
    async def process(self, context: AgentContext) -> AgentResponse:
        """Process the query and return an agent response"""
        pass
    
    @abstractmethod
    def get_supported_intents(self) -> List[str]:
        """Return list of supported intent types"""
        pass
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the agent with necessary resources"""
        pass
    
    def create_response(
        self,
        context: AgentContext,
        response_text: str,
        confidence: float,
        metadata: Optional[Dict[str, Any]] = None,
        sources: Optional[List[str]] = None
    ) -> AgentResponse:
        """Create a standardized agent response"""
        return AgentResponse(
            id=str(uuid.uuid4()),
            agentName=self.name,
            intent=context.intent,
            response=response_text,
            confidence=confidence,
            metadata=metadata or {},
            sources=sources or [],
            timestamp=datetime.now().isoformat()
        )
    
    def validate_context(self, context: AgentContext) -> bool:
        """Validate that the context is appropriate for this agent"""
        return context.intent in self.get_supported_intents()
    
    async def health_check(self) -> Dict[str, Any]:
        """Check the health status of the agent"""
        return {
            "agent": self.name,
            "type": self.agent_type,
            "status": "healthy",
            "timestamp": datetime.now().isoformat()
        }


class DestinationAgent(BaseAgent):
    """Specialized agent for destination-related queries"""
    
    def __init__(self):
        super().__init__("DestinationAgent", "destination")
        self.destinations: List[Destination] = []
        
    async def initialize(self) -> None:
        """Initialize with destination data"""
        # Load destination data from storage
        self.destinations = await self._load_destinations()
        self.logger.info(f"Initialized with {len(self.destinations)} destinations")
    
    def get_supported_intents(self) -> List[str]:
        return ["destinationQuery", "destinationRecommendation", "destinationInfo"]
    
    async def process(self, context: AgentContext) -> AgentResponse:
        """Process destination-related queries"""
        if not self.validate_context(context):
            return self.create_response(
                context,
                "I'm not equipped to handle this type of query.",
                0.1
            )
        
        query_lower = context.query.lower()
        
        # Search for destinations
        matching_destinations = self._search_destinations(query_lower)
        
        if not matching_destinations:
            return self.create_response(
                context,
                "I couldn't find any destinations matching your query. Try searching for popular Indian destinations like Taj Mahal, Goa beaches, or Kerala backwaters.",
                0.3,
                sources=["destinations_database"]
            )
        
        # Generate response based on found destinations
        response_text = self._generate_destination_response(
            matching_destinations, 
            context.query
        )
        
        confidence = min(0.9, 0.5 + (len(matching_destinations) * 0.1))
        
        return self.create_response(
            context,
            response_text,
            confidence,
            metadata={
                "destinations_found": len(matching_destinations),
                "destination_ids": [d.id for d in matching_destinations]
            },
            sources=[d.source for d in matching_destinations]
        )
    
    async def _load_destinations(self) -> List[Destination]:
        """Load destinations from data source"""
        # This would load from the actual data source
        # For now, return empty list - will be implemented with actual data loading
        return []
    
    def _search_destinations(self, query: str) -> List[Destination]:
        """Search destinations based on query"""
        results = []
        query_terms = query.split()
        
        for destination in self.destinations:
            score = 0
            
            # Check name matches
            if any(term.lower() in destination.name.lower() for term in query_terms):
                score += 3
            
            # Check description matches
            if any(term.lower() in destination.description.lower() for term in query_terms):
                score += 2
            
            # Check content matches
            if any(term.lower() in destination.content.lower() for term in query_terms):
                score += 1
            
            # Check category matches
            if any(term.lower() in destination.category.lower() for term in query_terms):
                score += 2
            
            # Check state/region matches
            if any(term.lower() in destination.metadata.state.lower() for term in query_terms):
                score += 2
            
            if score > 0:
                results.append((destination, score))
        
        # Sort by score and return destinations
        results.sort(key=lambda x: x[1], reverse=True)
        return [dest for dest, score in results[:5]]  # Return top 5
    
    def _generate_destination_response(self, destinations: List[Destination], query: str) -> str:
        """Generate a response about destinations"""
        if len(destinations) == 1:
            dest = destinations[0]
            response = f"**{dest.name}**\n\n"
            response += f"{dest.description}\n\n"
            response += f"**Location:** {dest.metadata.state}, {dest.metadata.region}\n"
            response += f"**Best time to visit:** {', '.join(dest.metadata.bestTimeToVisit)}\n"
            response += f"**Activities:** {', '.join(dest.metadata.activities)}\n"
            response += f"**Cost range:** ₹{dest.metadata.costRange.min} - ₹{dest.metadata.costRange.max}\n"
            response += f"**Duration:** {dest.metadata.duration.days} days\n"
            return response
        else:
            response = f"I found {len(destinations)} destinations matching your query:\n\n"
            for i, dest in enumerate(destinations[:3], 1):
                response += f"{i}. **{dest.name}** - {dest.description}\n"
                response += f"   Location: {dest.metadata.state}\n"
                response += f"   Best time: {', '.join(dest.metadata.bestTimeToVisit[:2])}...\n\n"
            
            if len(destinations) > 3:
                response += f"And {len(destinations) - 3} more destinations. Would you like details about any specific one?"
            
            return response


class ItineraryAgent(BaseAgent):
    """Specialized agent for itinerary planning"""
    
    def __init__(self):
        super().__init__("ItineraryAgent", "itinerary")
        self.itineraries: List[Itinerary] = []
    
    async def initialize(self) -> None:
        """Initialize with itinerary data"""
        self.itineraries = await self._load_itineraries()
        self.logger.info(f"Initialized with {len(self.itineraries)} itineraries")
    
    def get_supported_intents(self) -> List[str]:
        return ["itineraryRequest", "itineraryPlanning", "itineraryInfo"]
    
    async def process(self, context: AgentContext) -> AgentResponse:
        """Process itinerary-related queries"""
        if not self.validate_context(context):
            return self.create_response(
                context,
                "I'm not equipped to handle this type of query.",
                0.1
            )
        
        query_lower = context.query.lower()
        
        # Find relevant itineraries
        relevant_itineraries = self._find_itineraries(query_lower)
        
        if not relevant_itineraries:
            return self.create_response(
                context,
                "I couldn't find specific itineraries matching your request. However, I can suggest some popular options like the Golden Triangle tour (Delhi-Agra-Jaipur) or Kerala backwaters experience.",
                0.4,
                sources=["itineraries_database"]
            )
        
        response_text = self._generate_itinerary_response(relevant_itineraries, context.query)
        
        confidence = min(0.9, 0.6 + (len(relevant_itineraries) * 0.1))
        
        return self.create_response(
            context,
            response_text,
            confidence,
            metadata={
                "itineraries_found": len(relevant_itineraries),
                "itinerary_ids": [i.id for i in relevant_itineraries]
            },
            sources=[i.source for i in relevant_itineraries]
        )
    
    async def _load_itineraries(self) -> List[Itinerary]:
        """Load itineraries from data source"""
        return []
    
    def _find_itineraries(self, query: str) -> List[Itinerary]:
        """Find itineraries based on query"""
        results = []
        query_terms = query.split()
        
        for itinerary in self.itineraries:
            score = 0
            
            if any(term.lower() in itinerary.name.lower() for term in query_terms):
                score += 3
            
            if any(term.lower() in itinerary.description.lower() for term in query_terms):
                score += 2
            
            if any(term.lower() in itinerary.content.lower() for term in query_terms):
                score += 1
            
            if score > 0:
                results.append((itinerary, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return [itinerary for itinerary, score in results[:3]]
    
    def _generate_itinerary_response(self, itineraries: List[Itinerary], query: str) -> str:
        """Generate response about itineraries"""
        if len(itineraries) == 1:
            itinerary = itineraries[0]
            response = f"**{itinerary.name}**\n\n"
            response += f"{itinerary.description}\n\n"
            response += f"**Duration:** {itinerary.metadata.durationDays} days\n"
            response += f"**Difficulty:** {itinerary.metadata.difficulty}\n"
            response += f"**Transportation:** {', '.join(itinerary.metadata.transportation)}\n"
            response += f"**Cost:** ₹{itinerary.metadata.totalCostEstimate.min} - ₹{itinerary.metadata.totalCostEstimate.max}\n"
            response += f"**Best season:** {', '.join(itinerary.metadata.bestSeason)}\n\n"
            response += f"**Overview:** {itinerary.content}"
            return response
        else:
            response = f"I found {len(itineraries)} itineraries for you:\n\n"
            for i, itinerary in enumerate(itineraries, 1):
                response += f"{i}. **{itinerary.name}** ({itinerary.metadata.durationDays} days)\n"
                response += f"   {itinerary.description}\n"
                response += f"   Cost: ₹{itinerary.metadata.totalCostEstimate.min} - ₹{itinerary.metadata.totalCostEstimate.max}\n\n"
            
            return response


class SafetyAgent(BaseAgent):
    """Specialized agent for safety information"""
    
    def __init__(self):
        super().__init__("SafetyAgent", "safety")
        self.safety_info: List[SafetyInfo] = []
    
    async def initialize(self) -> None:
        """Initialize with safety data"""
        self.safety_info = await self._load_safety_info()
        self.logger.info(f"Initialized with {len(self.safety_info)} safety guides")
    
    def get_supported_intents(self) -> List[str]:
        return ["safetyInquiry", "emergencyInfo", "healthSafety"]
    
    async def process(self, context: AgentContext) -> AgentResponse:
        """Process safety-related queries"""
        if not self.validate_context(context):
            return self.create_response(
                context,
                "I'm not equipped to handle this type of query.",
                0.1
            )
        
        query_lower = context.query.lower()
        
        # Find relevant safety information
        relevant_safety = self._find_safety_info(query_lower)
        
        if not relevant_safety:
            return self.create_response(
                context,
                "For general travel safety in India: Keep valuables secure, use registered transport, drink bottled water, respect local customs, and avoid isolated areas at night. Emergency numbers: Police (100), Ambulance (102), Tourist Police (1364).",
                0.7,
                sources=["general_safety_guidelines"]
            )
        
        response_text = self._generate_safety_response(relevant_safety, context.query)
        
        confidence = min(0.95, 0.7 + (len(relevant_safety) * 0.1))
        
        return self.create_response(
            context,
            response_text,
            confidence,
            metadata={
                "safety_guides_found": len(relevant_safety),
                "safety_ids": [s.id for s in relevant_safety]
            },
            sources=[s.source for s in relevant_safety]
        )
    
    async def _load_safety_info(self) -> List[SafetyInfo]:
        """Load safety information from data source"""
        return []
    
    def _find_safety_info(self, query: str) -> List[SafetyInfo]:
        """Find safety information based on query"""
        results = []
        query_terms = query.split()
        
        for safety in self.safety_info:
            score = 0
            
            if any(term.lower() in safety.name.lower() for term in query_terms):
                score += 3
            
            if any(term.lower() in safety.description.lower() for term in query_terms):
                score += 2
            
            if any(term.lower() in safety.content.lower() for term in query_terms):
                score += 1
            
            if score > 0:
                results.append((safety, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return [safety for safety, score in results[:3]]
    
    def _generate_safety_response(self, safety_info: List[SafetyInfo], query: str) -> str:
        """Generate response about safety"""
        if len(safety_info) == 1:
            safety = safety_info[0]
            response = f"**{safety.name}**\n\n"
            response += f"{safety.description}\n\n"
            response += f"**Risk Level:** {safety.metadata.riskLevel}\n"
            response += f"**Applicable Regions:** {', '.join(safety.metadata.applicableRegions)}\n"
            response += f"**Emergency Contacts:** Police: {safety.metadata.emergencyContacts.police}, "
            response += f"Ambulance: {safety.metadata.emergencyContacts.ambulance}, "
            response += f"Tourist Police: {safety.metadata.emergencyContacts.touristPolice}\n\n"
            response += f"**Key Safety Guidelines:**\n{safety.content}"
            return response
        else:
            response = f"Here's relevant safety information:\n\n"
            for i, safety in enumerate(safety_info, 1):
                response += f"{i}. **{safety.name}**\n"
                response += f"   {safety.description}\n"
                response += f"   Risk Level: {safety.metadata.riskLevel}\n\n"
            
            return response


class BudgetAgent(BaseAgent):
    """Specialized agent for budget information"""
    
    def __init__(self):
        super().__init__("BudgetAgent", "budget")
        self.budget_guides: List[BudgetGuide] = []
    
    async def initialize(self) -> None:
        """Initialize with budget data"""
        self.budget_guides = await self._load_budget_guides()
        self.logger.info(f"Initialized with {len(self.budget_guides)} budget guides")
    
    def get_supported_intents(self) -> List[str]:
        return ["budgetQuestion", "costInquiry", "moneySavingTips"]
    
    async def process(self, context: AgentContext) -> AgentResponse:
        """Process budget-related queries"""
        if not self.validate_context(context):
            return self.create_response(
                context,
                "I'm not equipped to handle this type of query.",
                0.1
            )
        
        query_lower = context.query.lower()
        
        # Find relevant budget information
        relevant_budget = self._find_budget_guides(query_lower)
        
        if not relevant_budget:
            return self.create_response(
                context,
                "For budget travel in India: Backpackers can manage ₹800-1500/day, mid-range travelers ₹2000-4000/day, and comfort travelers ₹5000-10000/day. Key savings include using public transport, eating local food, and staying in budget accommodations.",
                0.7,
                sources=["general_budget_guidelines"]
            )
        
        response_text = self._generate_budget_response(relevant_budget, context.query)
        
        confidence = min(0.9, 0.6 + (len(relevant_budget) * 0.1))
        
        return self.create_response(
            context,
            response_text,
            confidence,
            metadata={
                "budget_guides_found": len(relevant_budget),
                "budget_ids": [b.id for b in relevant_budget]
            },
            sources=[b.source for b in relevant_budget]
        )
    
    async def _load_budget_guides(self) -> List[BudgetGuide]:
        """Load budget guides from data source"""
        return []
    
    def _find_budget_guides(self, query: str) -> List[BudgetGuide]:
        """Find budget guides based on query"""
        results = []
        query_terms = query.split()
        
        for guide in self.budget_guides:
            score = 0
            
            if any(term.lower() in guide.name.lower() for term in query_terms):
                score += 3
            
            if any(term.lower() in guide.description.lower() for term in query_terms):
                score += 2
            
            if any(term.lower() in guide.content.lower() for term in query_terms):
                score += 1
            
            if score > 0:
                results.append((guide, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return [guide for guide, score in results[:3]]
    
    def _generate_budget_response(self, budget_guides: List[BudgetGuide], query: str) -> str:
        """Generate response about budget"""
        if len(budget_guides) == 1:
            guide = budget_guides[0]
            response = f"**{guide.name}**\n\n"
            response += f"{guide.description}\n\n"
            
            # Show budget ranges
            if guide.metadata.dailyBudgetRanges:
                response += "**Daily Budget Ranges:**\n"
                for category, cost_range in guide.metadata.dailyBudgetRanges.items():
                    response += f"- {category.title()}: ₹{cost_range.min} - ₹{cost_range.max}\n"
                response += "\n"
            
            # Show cost breakdown
            if guide.metadata.costBreakdown:
                response += "**Cost Breakdown:**\n"
                for category, percentage in guide.metadata.costBreakdown.items():
                    response += f"- {category.title()}: {percentage}%\n"
                response += "\n"
            
            response += f"**Money Saving Tips:**\n{guide.content}"
            
            return response
        else:
            response = f"Here's relevant budget information:\n\n"
            for i, guide in enumerate(budget_guides, 1):
                response += f"{i}. **{guide.name}**\n"
                response += f"   {guide.description}\n\n"
            
            return response
