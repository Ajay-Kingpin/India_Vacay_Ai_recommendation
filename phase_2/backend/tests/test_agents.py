import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from app.agents.base_agent import BaseAgent, DestinationAgent, ItineraryAgent, SafetyAgent, BudgetAgent, AgentContext
from app.agents.orchestrator import OrchestratorAgent
from app.agents.intent_classifier import IntentClassifier
from app.models.agent_models import AgentResponse, IntentClassification
from app.models.travel_models import Destination, Itinerary, SafetyInfo, BudgetGuide


class TestIntentClassifier:
    """Test cases for IntentClassifier"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.classifier = IntentClassifier()
    
    def test_classify_destination_intent(self):
        """Test classification of destination queries"""
        queries = [
            "What are the best places to visit in Goa?",
            "Tell me about the Taj Mahal",
            "Where should I go in Rajasthan?",
            "Show me destinations in Kerala"
        ]
        
        for query in queries:
            result = self.classifier.classify_intent(query)
            assert result.intent == "destinationQuery"
            assert result.confidence > 0.5
            assert "destinationQuery" in result.allIntents
    
    def test_classify_itinerary_intent(self):
        """Test classification of itinerary queries"""
        queries = [
            "Plan a 5-day trip to Rajasthan",
            "Create an itinerary for Goa",
            "What should I do in 3 days in Kerala?",
            "Schedule a trip to North India"
        ]
        
        for query in queries:
            result = self.classifier.classify_intent(query)
            assert result.intent == "itineraryRequest"
            assert result.confidence > 0.5
    
    def test_classify_safety_intent(self):
        """Test classification of safety queries"""
        queries = [
            "Is it safe to travel alone in India?",
            "What are the emergency numbers?",
            "Health and safety tips for India",
            "Travel insurance requirements"
        ]
        
        for query in queries:
            result = self.classifier.classify_intent(query)
            assert result.intent == "safetyInquiry"
            assert result.confidence > 0.5
    
    def test_classify_budget_intent(self):
        """Test classification of budget queries"""
        queries = [
            "How much does a trip to Kerala cost?",
            "Budget for Rajasthan trip",
            "Cheap places to stay in Goa",
            "Money saving tips for India travel"
        ]
        
        for query in queries:
            result = self.classifier.classify_intent(query)
            assert result.intent == "budgetQuestion"
            assert result.confidence > 0.5
    
    def test_classify_general_inquiry(self):
        """Test classification of general inquiries"""
        queries = [
            "Hello",
            "How are you?",
            "What's the weather like?",
            "Tell me a joke"
        ]
        
        for query in queries:
            result = self.classifier.classify_intent(query)
            assert result.intent == "generalInquiry"
            assert result.confidence >= 0.5
    
    def test_extract_entities(self):
        """Test entity extraction"""
        query = "Plan a 5-day trip to Goa in December with budget of 10000 rupees"
        entities = self.classifier.extract_entities(query)
        
        assert "goa" in [loc.lower() for loc in entities["locations"]]
        assert "5" in entities["duration"] or "5 days" in entities["duration"]
        assert "december" in [time.lower() for time in entities["time"]]
        assert any("10000" in budget or "rupees" in budget for budget in entities["budget"])
    
    def test_get_contextual_info(self):
        """Test contextual information extraction"""
        query = "What are the best beaches in Goa for a weekend trip?"
        context = self.classifier.get_contextual_info(query)
        
        assert context["intent"] == "destinationQuery"
        assert context["focus"] == "location_discovery"
        assert context["has_locations"] is True
        assert context["is_travel_query"] is True
    
    def test_is_travel_query(self):
        """Test travel query detection"""
        travel_queries = [
            "Best places to visit in India",
            "Plan a trip to Goa",
            "How to reach Taj Mahal",
            "Hotels in Kerala"
        ]
        
        non_travel_queries = [
            "What's the weather today?",
            "Stock market updates",
            "Cooking recipes",
            "Sports news"
        ]
        
        for query in travel_queries:
            assert self.classifier.is_travel_query(query) is True
        
        for query in non_travel_queries:
            assert self.classifier.is_travel_query(query) is False
    
    def test_get_query_complexity(self):
        """Test query complexity assessment"""
        simple_query = "Goa"
        moderate_query = "Best beaches in Goa"
        complex_query = "Plan a 5-day budget trip to Goa in December with focus on adventure activities and local cuisine"
        
        assert self.classifier.get_query_complexity(simple_query) == "simple"
        assert self.classifier.get_query_complexity(moderate_query) == "moderate"
        assert self.classifier.get_query_complexity(complex_query) == "complex"


class TestDestinationAgent:
    """Test cases for DestinationAgent"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.agent = DestinationAgent()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test agent initialization"""
        await self.agent.initialize()
        assert self.agent.name == "DestinationAgent"
        assert self.agent.agent_type == "destination"
    
    def test_get_supported_intents(self):
        """Test supported intents"""
        intents = self.agent.get_supported_intents()
        assert "destinationQuery" in intents
        assert "destinationRecommendation" in intents
        assert "destinationInfo" in intents
    
    @pytest.mark.asyncio
    async def test_process_destination_query(self):
        """Test processing destination queries"""
        context = AgentContext(
            query="Tell me about the Taj Mahal",
            intent="destinationQuery",
            user_preferences={}
        )
        
        # Mock destination data
        mock_destination = Mock(spec=Destination)
        mock_destination.id = "1"
        mock_destination.name = "Taj Mahal, Agra"
        mock_destination.description = "Beautiful monument"
        mock_destination.metadata.state = "Uttar Pradesh"
        
        self.agent.destinations = [mock_destination]
        
        response = await self.agent.process(context)
        
        assert isinstance(response, AgentResponse)
        assert response.agentName == "DestinationAgent"
        assert response.intent == "destinationQuery"
        assert response.confidence > 0.0
        assert "Taj Mahal" in response.response
    
    @pytest.mark.asyncio
    async def test_process_invalid_intent(self):
        """Test processing with invalid intent"""
        context = AgentContext(
            query="How much does it cost?",
            intent="budgetQuestion",
            user_preferences={}
        )
        
        response = await self.agent.process(context)
        
        assert response.confidence < 0.5
        assert "not equipped" in response.response.lower()
    
    def test_search_destinations(self):
        """Test destination search functionality"""
        # Create mock destinations
        dest1 = Mock(spec=Destination)
        dest1.name = "Taj Mahal, Agra"
        dest1.description = "Historical monument"
        dest1.metadata.state = "Uttar Pradesh"
        dest1.metadata.region = "North India"
        dest1.category = "historical_monument"
        
        dest2 = Mock(spec=Destination)
        dest2.name = "Goa Beaches"
        dest2.description = "Beautiful beaches"
        dest2.metadata.state = "Goa"
        dest2.metadata.region = "West India"
        dest2.category = "beach"
        
        self.agent.destinations = [dest1, dest2]
        
        # Test search
        results = self.agent._search_destinations("taj mahal")
        assert len(results) == 1
        assert results[0].name == "Taj Mahal, Agra"
        
        results = self.agent._search_destinations("beach")
        assert len(results) == 1
        assert results[0].name == "Goa Beaches"
        
        results = self.agent._search_destinations("india")
        assert len(results) == 2  # Both should match
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.agent.health_check()
        
        assert health["agent"] == "DestinationAgent"
        assert health["type"] == "destination"
        assert health["status"] == "healthy"
        assert "timestamp" in health


class TestOrchestratorAgent:
    """Test cases for OrchestratorAgent"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.orchestrator = OrchestratorAgent()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test orchestrator initialization"""
        await self.orchestrator.initialize()
        assert self.orchestrator._initialized is True
        assert len(self.orchestrator.agents) == 4
    
    @pytest.mark.asyncio
    async def test_process_query_with_intent(self):
        """Test query processing with intent classification"""
        # Mock intent classification
        intent_classification = IntentClassification(
            intent="destinationQuery",
            confidence=0.8,
            allIntents={"destinationQuery": 0.8, "generalInquiry": 0.2}
        )
        
        # Mock agent responses
        mock_response = AgentResponse(
            id="1",
            agentName="DestinationAgent",
            intent="destinationQuery",
            response="Here's information about destinations",
            confidence=0.9,
            metadata={},
            sources=[],
            timestamp=datetime.now().isoformat()
        )
        
        # Mock the destination agent
        with patch.object(self.orchestrator.destination_agent, 'process', return_value=mock_response):
            await self.orchestrator.initialize()
            
            response = await self.orchestrator.process_query(
                query="Best places to visit in India",
                intent_classification=intent_classification
            )
            
            assert response.queryId is not None
            assert response.primaryResponse is not None
            assert response.overallConfidence > 0.0
            assert len(response.agentResponses) > 0
    
    @pytest.mark.asyncio
    async def test_determine_agents_with_intent(self):
        """Test agent determination with intent classification"""
        intent_classification = IntentClassification(
            intent="destinationQuery",
            confidence=0.8,
            allIntents={"destinationQuery": 0.8}
        )
        
        context = AgentContext(
            query="Best places in India",
            intent="destinationQuery",
            user_preferences={}
        )
        
        agents = self.orchestrator._determine_agents(context, intent_classification)
        
        assert "destination" in agents
        assert len(agents) >= 1
    
    def test_keyword_based_routing(self):
        """Test keyword-based routing fallback"""
        # Test destination keywords
        agents = self.orchestrator._keyword_based_routing("What are the best places to visit?")
        assert "destination" in agents
        
        # Test itinerary keywords
        agents = self.orchestrator._keyword_based_routing("Plan a trip to Goa")
        assert "itinerary" in agents
        
        # Test safety keywords
        agents = self.orchestrator._keyword_based_routing("Is it safe to travel?")
        assert "safety" in agents
        
        # Test budget keywords
        agents = self.orchestrator._keyword_based_routing("How much does it cost?")
        assert "budget" in agents
        
        # Test default routing
        agents = self.orchestrator._keyword_based_routing("Hello there")
        assert "destination" in agents  # Default agent
    
    def test_get_agent_for_intent(self):
        """Test intent to agent mapping"""
        assert self.orchestrator._get_agent_for_intent("destinationQuery") == "destination"
        assert self.orchestrator._get_agent_for_intent("itineraryRequest") == "itinerary"
        assert self.orchestrator._get_agent_for_intent("safetyInquiry") == "safety"
        assert self.orchestrator._get_agent_for_intent("budgetQuestion") == "budget"
        assert self.orchestrator._get_agent_for_intent("unknown") == "destination"  # Default
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        await self.orchestrator.initialize()
        health = await self.orchestrator.health_check()
        
        assert "orchestrator" in health
        assert "agents" in health
        assert health["orchestrator"]["status"] == "healthy"
        assert len(health["agents"]) == 4


class TestAgentIntegration:
    """Integration tests for the agent system"""
    
    @pytest.mark.asyncio
    async def test_full_query_processing_pipeline(self):
        """Test complete query processing pipeline"""
        orchestrator = OrchestratorAgent()
        classifier = IntentClassifier()
        
        await orchestrator.initialize()
        
        # Test various query types
        test_queries = [
            "What are the best places to visit in Goa?",
            "Plan a 3-day trip to Rajasthan",
            "Is it safe to travel alone in India?",
            "How much does a budget trip to Kerala cost?"
        ]
        
        for query in test_queries:
            # Classify intent
            intent = classifier.classify_intent(query)
            
            # Process through orchestrator
            response = await orchestrator.process_query(
                query=query,
                intent_classification=intent
            )
            
            # Verify response structure
            assert response.queryId is not None
            assert response.primaryResponse is not None
            assert response.overallConfidence > 0.0
            assert response.timestamp is not None
    
    @pytest.mark.asyncio
    async def test_concurrent_agent_processing(self):
        """Test concurrent processing of multiple agents"""
        orchestrator = OrchestratorAgent()
        await orchestrator.initialize()
        
        # Create a query that should trigger multiple agents
        query = "Plan a safe budget trip to Goa for 3 days"
        intent = IntentClassification(
            intent="itineraryRequest",
            confidence=0.7,
            allIntents={"itineraryRequest": 0.7, "safetyInquiry": 0.3, "budgetQuestion": 0.2}
        )
        
        response = await orchestrator.process_query(
            query=query,
            intent_classification=intent
        )
        
        # Should have responses from multiple agents
        assert len(response.agentResponses) >= 1
        assert response.aggregatedMetadata["agents_invoked"] >= 1
    
    @pytest.mark.asyncio
    async def test_error_handling_and_fallbacks(self):
        """Test error handling and fallback mechanisms"""
        orchestrator = OrchestratorAgent()
        
        # Test without initialization (should auto-initialize)
        response = await orchestrator.process_query("Test query")
        
        assert response.queryId is not None
        assert response.primaryResponse is not None
        # Should handle gracefully even without proper initialization


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
