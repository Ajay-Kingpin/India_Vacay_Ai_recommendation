import pytest
import asyncio
import json
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
import httpx

from app.llm.llm_service import LLMService
from app.api.main import app


class TestOpenRouterIntegration:
    """Integration tests for OpenRouter LLM service with travel data"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.llm_service = LLMService()
        self.base_url = "http://testserver"
    
    @pytest.mark.asyncio
    async def test_destination_recommendations_api_integration(self):
        """Test destination recommendations API endpoint integration"""
        # Mock OpenRouter LLM service
        mock_response = {
            "success": True,
            "recommendations": [
                {
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "region": "North India",
                    "description": "The Pink City with rich heritage and culture",
                    "best_time_to_visit": "October to March",
                    "estimated_cost": "₹5,000 - ₹10,000 per day",
                    "activities": ["Palace tours", "Shopping", "Cultural shows"],
                    "highlights": ["Hawa Mahal", "City Palace", "Amber Fort"],
                    "travel_tips": ["Hire a guide", "Bargain at markets"]
                }
            ],
            "preferences": {"interests": "heritage", "climate": "winter"},
            "budget": 10000,
            "duration": 5,
            "group_size": 2,
            "timestamp": datetime.now().isoformat()
        }
        
        with patch('app.api.main.llm_service') as mock_llm:
            mock_llm.get_destination_recommendations = AsyncMock(return_value=mock_response)
            
            # Test API endpoint
            async with httpx.AsyncClient(app=app, base_url=self.base_url) as client:
                response = await client.post(
                    "/api/llm/destinations/recommend",
                    json={
                        "preferences": {"interests": "heritage", "climate": "winter"},
                        "budget": 10000,
                        "duration": 5,
                        "group_size": 2
                    }
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["success"] is True
                assert len(data["recommendations"]) == 1
                assert data["recommendations"][0]["name"] == "Jaipur"
                assert data["budget"] == 10000
                assert data["duration"] == 5
                assert data["group_size"] == 2
    
    @pytest.mark.asyncio
    async def test_llm_health_check_api_integration(self):
        """Test OpenRouter LLM health check API endpoint integration"""
        mock_health_response = {
            "status": "healthy",
            "model": "anthropic/claude-3-haiku",
            "provider": "OpenRouter",
            "api_key_configured": True,
            "base_url": "https://openrouter.ai/api/v1",
            "timestamp": datetime.now().isoformat()
        }
        
        with patch('app.api.main.llm_service') as mock_llm:
            mock_llm.health_check = AsyncMock(return_value=mock_health_response)
            
            async with httpx.AsyncClient(app=app, base_url=self.base_url) as client:
                response = await client.get("/api/llm/health")
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "healthy"
                assert data["model"] == "anthropic/claude-3-haiku"
                assert data["provider"] == "OpenRouter"
                assert data["api_key_configured"] is True
    
    @pytest.mark.asyncio
    async def test_openrouter_models_endpoint(self):
        """Test OpenRouter models endpoint"""
        async with httpx.AsyncClient(app=app, base_url=self.base_url) as client:
            response = await client.get("/api/llm/models")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["provider"] == "OpenRouter"
            assert "anthropic/claude-3-haiku" in data["current_model"]
            assert data["api_key_configured"] is not None
            assert "base_url" in data
    
    @pytest.mark.asyncio
    async def test_openrouter_stats_endpoint(self):
        """Test OpenRouter stats endpoint"""
        async with httpx.AsyncClient(app=app, base_url=self.base_url) as client:
            response = await client.get("/api/llm/stats")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["stats"]["provider"] == "OpenRouter"
            assert "anthropic/claude-3-haiku" in data["stats"]["model"]
    
    @pytest.mark.asyncio
    async def test_openrouter_service_with_real_api_key(self):
        """Test OpenRouter service with real API key configuration"""
        # This test would require actual API key and should be run manually
        # For automated testing, we'll mock the API calls
        
        with patch('os.getenv', return_value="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"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock response
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Based on your preferences, I recommend visiting Jaipur for its rich heritage and cultural experiences."
            
            mock_client.chat.completions.create.return_value = mock_response
            
            llm_service = LLMService()
            llm_service.api_key = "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"
            
            await llm_service.initialize()
            
            assert llm_service._initialized is True
            mock_openai.assert_called_once_with(
                api_key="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",
                base_url="https://openrouter.ai/api/v1"
            )
            
            # Test recommendation generation
            result = await llm_service.get_destination_recommendations(
                preferences={"interests": "heritage"},
                budget=10000,
                duration=5,
                group_size=2
            )
            
            assert result["success"] is True
            assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_error_handling_openrouter_api_failure(self):
        """Test error handling when OpenRouter API fails"""
        with patch('app.api.main.llm_service') as mock_llm:
            mock_llm.get_destination_recommendations = AsyncMock(
                side_effect=Exception("OpenRouter API Error")
            )
            
            async with httpx.AsyncClient(app=app, base_url=self.base_url) as client:
                response = await client.post(
                    "/api/llm/destinations/recommend",
                    json={
                        "preferences": {"interests": "heritage"},
                        "budget": 10000
                    }
                )
                
                assert response.status_code == 500
                data = response.json()
                assert "detail" in data
                assert "OpenRouter API Error" in data["detail"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
