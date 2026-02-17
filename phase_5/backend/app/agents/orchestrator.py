#!/usr/bin/env python3
"""
Travel Orchestrator for Phase 5
Coordinates between different agents and services
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class TravelOrchestrator:
    """Orchestrates travel recommendation services"""
    
    def __init__(self):
        self.agents = {}
        self.services = {}
        self.initialized = False
    
    async def initialize(self):
        """Initialize the orchestrator"""
        try:
            # Initialize specialized agents
            await self._initialize_agents()
            
            # Initialize services
            await self._initialize_services()
            
            self.initialized = True
            print("✅ Travel Orchestrator initialized")
            
        except Exception as e:
            print(f"❌ Travel Orchestrator initialization failed: {e}")
            raise
    
    async def _initialize_agents(self):
        """Initialize specialized agents"""
        # Destination Agent
        self.agents["destination"] = DestinationAgent()
        
        # Itinerary Agent
        self.agents["itinerary"] = ItineraryAgent()
        
        # Safety Agent
        self.agents["safety"] = SafetyAgent()
        
        # Budget Agent
        self.agents["budget"] = BudgetAgent()
        
        print("✅ Initialized travel agents")
    
    async def _initialize_services(self):
        """Initialize supporting services"""
        # Intent Classifier
        self.services["intent_classifier"] = IntentClassifier()
        
        # Context Manager
        self.services["context_manager"] = ContextManager()
        
        print("✅ Initialized supporting services")
    
    async def process_request(self, query: str, preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process user request through orchestrated agents"""
        try:
            start_time = datetime.now()
            
            # Classify intent
            intent = await self.services["intent_classifier"].classify(query)
            
            # Get context
            context = await self.services["context_manager"].get_context(query, preferences)
            
            # Route to appropriate agent(s)
            results = await self._route_to_agents(intent, query, context, preferences)
            
            # Synthesize response
            response = await self._synthesize_response(results, intent, context)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "response": response,
                "intent": intent,
                "agent_results": results,
                "context": context,
                "processing_time": processing_time,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Request processing failed: {e}")
            return await self._fallback_response(query)
    
    async def _route_to_agents(self, intent: str, query: str, context: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Route query to appropriate agents"""
        results = {}
        
        # Primary agent based on intent
        if intent in self.agents:
            primary_result = await self.agents[intent].process(query, context, preferences)
            results["primary"] = primary_result
        
        # Secondary agents for comprehensive response
        if intent == "destination":
            # Also get safety and budget info
            if "safety" in self.agents:
                results["safety"] = await self.agents["safety"].process(query, context, preferences)
            if "budget" in self.agents:
                results["budget"] = await self.agents["budget"].process(query, context, preferences)
        
        elif intent == "itinerary":
            # Also get destination and safety info
            if "destination" in self.agents:
                results["destination"] = await self.agents["destination"].process(query, context, preferences)
            if "safety" in self.agents:
                results["safety"] = await self.agents["safety"].process(query, context, preferences)
        
        return results
    
    async def _synthesize_response(self, results: Dict[str, Any], intent: str, context: Dict[str, Any]) -> str:
        """Synthesize response from agent results"""
        response_parts = []
        
        # Primary response
        if "primary" in results:
            primary = results["primary"]
            if isinstance(primary, dict) and "response" in primary:
                response_parts.append(primary["response"])
            elif isinstance(primary, str):
                response_parts.append(primary)
        
        # Additional information from secondary agents
        for agent_type, result in results.items():
            if agent_type != "primary" and result:
                if isinstance(result, dict) and "response" in result:
                    response_parts.append(f"\n\nAdditional {agent_type} information: {result['response']}")
                elif isinstance(result, str):
                    response_parts.append(f"\n\nAdditional {agent_type} information: {result}")
        
        return "\n".join(response_parts) if response_parts else "I apologize, but I couldn't process your request at this time."
    
    async def _fallback_response(self, query: str) -> Dict[str, Any]:
        """Fallback response when orchestrator fails"""
        return {
            "response": f"I understand you're asking about: {query}\n\nI'm currently experiencing some technical difficulties. Please try again later or contact support if the issue persists.",
            "intent": "unknown",
            "agent_results": {},
            "context": {},
            "processing_time": 0.1,
            "timestamp": datetime.now().isoformat()
        }

class DestinationAgent:
    """Specialized agent for destination recommendations"""
    
    async def process(self, query: str, context: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Process destination-related queries"""
        return {
            "response": "Based on your preferences, I recommend exploring destinations like Rajasthan for heritage, Kerala for backwaters, or Himachal Pradesh for mountains. Each offers unique experiences tailored to different interests.",
            "recommendations": ["Rajasthan", "Kerala", "Himachal Pradesh"],
            "agent_type": "destination"
        }

class ItineraryAgent:
    """Specialized agent for itinerary planning"""
    
    async def process(self, query: str, context: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Process itinerary-related queries"""
        return {
            "response": "I can help you create a detailed itinerary. For a 5-day trip, consider Day 1-2: Explore main attractions, Day 3: Local experiences, Day 4: Day trips, Day 5: Shopping and departure.",
            "duration": "5 days",
            "agent_type": "itinerary"
        }

class SafetyAgent:
    """Specialized agent for safety information"""
    
    async def process(self, query: str, context: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Process safety-related queries"""
        return {
            "response": "For safe travel in India: keep valuables secure, use reputable transportation, drink bottled water, dress modestly at religious sites, and keep emergency contacts handy. Women should take additional precautions like avoiding isolated areas at night.",
            "safety_tips": ["Keep valuables secure", "Use reputable transport", "Drink bottled water"],
            "agent_type": "safety"
        }

class BudgetAgent:
    """Specialized agent for budget planning"""
    
    async def process(self, query: str, context: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Process budget-related queries"""
        return {
            "response": "For budget travel in India: consider budget hotels (₹800-1500/night), local transport, street food, and free attractions. A reasonable daily budget would be ₹1500-2500 for mid-range travel.",
            "daily_budget": "₹1500-2500",
            "agent_type": "budget"
        }

class IntentClassifier:
    """Classifies user intent"""
    
    async def classify(self, query: str) -> str:
        """Classify user query intent"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["destination", "place", "where", "visit"]):
            return "destination"
        elif any(word in query_lower for word in ["itinerary", "plan", "schedule", "day"]):
            return "itinerary"
        elif any(word in query_lower for word in ["safety", "safe", "danger", "precaution"]):
            return "safety"
        elif any(word in query_lower for word in ["budget", "cost", "price", "money", "expense"]):
            return "budget"
        else:
            return "general"

class ContextManager:
    """Manages conversation context"""
    
    async def get_context(self, query: str, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Get context for query processing"""
        return {
            "query": query,
            "preferences": preferences or {},
            "timestamp": datetime.now().isoformat(),
            "session_info": "active"
        }
