from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import uuid
import logging
import asyncio

from .base_agent import BaseAgent, DestinationAgent, ItineraryAgent, SafetyAgent, BudgetAgent, AgentContext
from ..models.agent_models import AgentResponse, OrchestratedResponse, IntentClassification


class OrchestratorAgent:
    """Main orchestrator that coordinates all specialized agents"""
    
    def __init__(self):
        self.name = "OrchestratorAgent"
        self.logger = logging.getLogger(f"Agent.{self.name}")
        
        # Initialize specialized agents
        self.destination_agent = DestinationAgent()
        self.itinerary_agent = ItineraryAgent()
        self.safety_agent = SafetyAgent()
        self.budget_agent = BudgetAgent()
        
        self.agents = {
            "destination": self.destination_agent,
            "itinerary": self.itinerary_agent,
            "safety": self.safety_agent,
            "budget": self.budget_agent,
        }
        
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize all agents"""
        if self._initialized:
            return
        
        self.logger.info("Initializing orchestrator and all agents...")
        
        # Initialize all agents concurrently
        init_tasks = [agent.initialize() for agent in self.agents.values()]
        await asyncio.gather(*init_tasks)
        
        self._initialized = True
        self.logger.info("Orchestrator initialization complete")
    
    async def process_query(
        self,
        query: str,
        intent_classification: Optional[IntentClassification] = None,
        user_preferences: Optional[Dict[str, Any]] = None,
        location_context: Optional[Dict[str, Any]] = None
    ) -> OrchestratedResponse:
        """Process a query through the appropriate agents"""
        
        if not self._initialized:
            await self.initialize()
        
        query_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        # Create context
        context = AgentContext(
            query=query,
            intent=intent_classification.intent if intent_classification else "generalInquiry",
            user_preferences=user_preferences or {},
            location_context=location_context
        )
        
        # Determine which agents to invoke
        agents_to_invoke = self._determine_agents(context, intent_classification)
        
        # Process through selected agents
        agent_responses = await self._invoke_agents(context, agents_to_invoke)
        
        # Aggregate responses
        orchestrated_response = self._aggregate_responses(
            query_id, context, agent_responses
        )
        
        return orchestrated_response
    
    def _determine_agents(
        self,
        context: AgentContext,
        intent_classification: Optional[IntentClassification] = None
    ) -> List[str]:
        """Determine which agents should process this query"""
        
        if not intent_classification:
            # If no intent classification, use keyword-based routing
            return self._keyword_based_routing(context.query)
        
        # Primary agent based on intent
        primary_agent = self._get_agent_for_intent(intent_classification.intent)
        
        # Secondary agents that might provide additional context
        secondary_agents = self._get_secondary_agents(
            intent_classification.intent, context.query
        )
        
        return [primary_agent] + secondary_agents
    
    def _keyword_based_routing(self, query: str) -> List[str]:
        """Fallback routing based on keywords when no intent classification"""
        query_lower = query.lower()
        agents = []
        
        # Check for destination keywords
        if any(keyword in query_lower for keyword in [
            'destination', 'place', 'visit', 'go to', 'travel', 'location'
        ]):
            agents.append('destination')
        
        # Check for itinerary keywords
        if any(keyword in query_lower for keyword in [
            'itinerary', 'plan', 'schedule', 'trip', 'journey'
        ]):
            agents.append('itinerary')
        
        # Check for safety keywords
        if any(keyword in query_lower for keyword in [
            'safe', 'danger', 'emergency', 'risk', 'security', 'health'
        ]):
            agents.append('safety')
        
        # Check for budget keywords
        if any(keyword in query_lower for keyword in [
            'budget', 'cost', 'price', 'money', 'expense', 'cheap', 'expensive'
        ]):
            agents.append('budget')
        
        # Default to destination agent if no specific keywords found
        if not agents:
            agents.append('destination')
        
        return agents
    
    def _get_agent_for_intent(self, intent: str) -> str:
        """Map intent to primary agent"""
        intent_to_agent = {
            'destinationQuery': 'destination',
            'destinationRecommendation': 'destination',
            'destinationInfo': 'destination',
            'itineraryRequest': 'itinerary',
            'itineraryPlanning': 'itinerary',
            'itineraryInfo': 'itinerary',
            'safetyInquiry': 'safety',
            'emergencyInfo': 'safety',
            'healthSafety': 'safety',
            'budgetQuestion': 'budget',
            'costInquiry': 'budget',
            'moneySavingTips': 'budget',
        }
        
        return intent_to_agent.get(intent, 'destination')
    
    def _get_secondary_agents(self, intent: str, query: str) -> List[str]:
        """Get secondary agents that might provide additional context"""
        secondary = []
        query_lower = query.lower()
        
        # Safety is often relevant for any travel query
        if intent != 'safetyInquiry' and any(keyword in query_lower for keyword in [
            'travel', 'trip', 'visit', 'go to'
        ]):
            secondary.append('safety')
        
        # Budget is often relevant for planning queries
        if intent != 'budgetQuestion' and any(keyword in query_lower for keyword in [
            'plan', 'itinerary', 'trip', 'journey'
        ]):
            secondary.append('budget')
        
        return secondary
    
    async def _invoke_agents(
        self,
        context: AgentContext,
        agent_names: List[str]
    ) -> List[AgentResponse]:
        """Invoke the specified agents concurrently"""
        
        tasks = []
        for agent_name in agent_names:
            if agent_name in self.agents:
                agent = self.agents[agent_name]
                task = self._safe_agent_invoke(agent, context)
                tasks.append(task)
        
        # Wait for all agents to complete
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and None responses
        valid_responses = []
        for response in responses:
            if isinstance(response, AgentResponse):
                valid_responses.append(response)
            elif isinstance(response, Exception):
                self.logger.warning(f"Agent error: {response}")
        
        return valid_responses
    
    async def _safe_agent_invoke(self, agent: BaseAgent, context: AgentContext) -> Optional[AgentResponse]:
        """Safely invoke an agent with error handling"""
        try:
            return await agent.process(context)
        except Exception as e:
            self.logger.error(f"Error in agent {agent.name}: {e}")
            return None
    
    def _aggregate_responses(
        self,
        query_id: str,
        context: AgentContext,
        agent_responses: List[AgentResponse]
    ) -> OrchestratedResponse:
        """Aggregate responses from multiple agents"""
        
        if not agent_responses:
            # Fallback response
            return OrchestratedResponse(
                queryId=query_id,
                primaryResponse="I'm sorry, I couldn't process your request at the moment. Please try again later.",
                agentResponses=[],
                aggregatedMetadata={"error": "no_agent_responses"},
                overallConfidence=0.1,
                timestamp=datetime.now().isoformat()
            )
        
        # Sort responses by confidence
        agent_responses.sort(key=lambda r: r.confidence, reverse=True)
        
        # Primary response is the highest confidence response
        primary_response = agent_responses[0].response
        
        # Aggregate metadata
        aggregated_metadata = {
            "agents_invoked": len(agent_responses),
            "primary_agent": agent_responses[0].agentName,
            "all_agents": [r.agentName for r in agent_responses],
            "intent": context.intent,
        }
        
        # Combine metadata from all responses
        for response in agent_responses:
            aggregated_metadata.update(response.metadata)
        
        # Calculate overall confidence
        if len(agent_responses) == 1:
            overall_confidence = agent_responses[0].confidence
        else:
            # Weighted average based on confidence
            total_weight = sum(r.confidence for r in agent_responses)
            overall_confidence = sum(r.confidence * r.confidence for r in agent_responses) / total_weight
        
        # If multiple high-confidence responses, combine them
        if len(agent_responses) > 1 and agent_responses[1].confidence > 0.7:
            primary_response = self._combine_responses(agent_responses[:2])
        
        return OrchestratedResponse(
            queryId=query_id,
            primaryResponse=primary_response,
            agentResponses=agent_responses,
            aggregatedMetadata=aggregated_metadata,
            overallConfidence=overall_confidence,
            timestamp=datetime.now().isoformat()
        )
    
    def _combine_responses(self, responses: List[AgentResponse]) -> str:
        """Combine multiple high-quality responses"""
        if len(responses) == 1:
            return responses[0].response
        
        combined = responses[0].response + "\n\n"
        
        # Add supplementary information from other responses
        for i, response in enumerate(responses[1:], 1):
            combined += f"**Additional Information ({response.agentName}):**\n"
            combined += response.response + "\n\n"
        
        return combined
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of orchestrator and all agents"""
        health_status = {
            "orchestrator": {
                "status": "healthy" if self._initialized else "initializing",
                "timestamp": datetime.now().isoformat()
            },
            "agents": {}
        }
        
        # Check each agent
        for name, agent in self.agents.items():
            try:
                agent_health = await agent.health_check()
                health_status["agents"][name] = agent_health
            except Exception as e:
                health_status["agents"][name] = {
                    "status": "unhealthy",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }
        
        return health_status
