import pytest
import asyncio
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

from app.llm.llm_service import LLMService


class TestLLMService:
    """Test cases for OpenRouter LLM Service"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.llm_service = LLMService()
    
    def test_initialization(self):
        """Test LLM service initialization"""
        assert self.llm_service.api_key is None
        assert self.llm_service.model_name == "anthropic/claude-3-haiku"
        assert self.llm_service.base_url == "https://openrouter.ai/api/v1"
        assert self.llm_service.client is None
        assert self.llm_service._initialized is False
        assert self.llm_service.generation_config is not None
    
    @pytest.mark.asyncio
    async def test_successful_initialization(self):
        """Test successful OpenRouter LLM service initialization"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock successful response
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Hello! I can help with travel recommendations."
            
            mock_client.chat.completions.create.return_value = mock_response
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            
            await self.llm_service.initialize()
            
            assert self.llm_service._initialized is True
            mock_openai.assert_called_once_with(
                api_key="sk-or-v1-test-key",
                base_url="https://openrouter.ai/api/v1"
            )
    
    @pytest.mark.asyncio
    async def test_initialization_without_api_key(self):
        """Test initialization failure without API key"""
        with patch('os.getenv', return_value=None):
            with pytest.raises(ValueError, match="OPENROUTER_API_KEY environment variable is not set"):
                await self.llm_service.initialize()
    
    @pytest.mark.asyncio
    async def test_initialization_with_model_failure(self):
        """Test initialization failure when model doesn't respond"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock empty response
            mock_client.chat.completions.create.return_value = None
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            
            with pytest.raises(Exception, match="Failed to get response from OpenRouter"):
                await self.llm_service.initialize()
    
    @pytest.mark.asyncio
    async def test_generate_text_success(self):
        """Test successful text generation"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock response
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Generated travel recommendation"
            
            mock_client.chat.completions.create.return_value = mock_response
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            await self.llm_service.initialize()
            
            result = await self.llm_service._generate_text("Test prompt")
            
            assert result == "Generated travel recommendation"
            mock_client.chat.completions.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_text_failure(self):
        """Test text generation failure"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock exception
            mock_client.chat.completions.create.side_effect = Exception("API Error")
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            await self.llm_service.initialize()
            
            result = await self.llm_service._generate_text("Test prompt")
            
            assert result is None
    
    @pytest.mark.asyncio
    async def test_get_destination_recommendations_success(self):
        """Test successful destination recommendations"""
        mock_response = json.dumps({
            "recommendations": [
                {
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "region": "North India",
                    "description": "The Pink City with rich heritage",
                    "best_time_to_visit": "October to March",
                    "estimated_cost": "₹5,000 - ₹10,000 per day",
                    "activities": ["Palace tours", "Shopping", "Cultural shows"],
                    "highlights": ["Hawa Mahal", "City Palace", "Amber Fort"],
                    "travel_tips": ["Hire a guide", "Bargain at markets"]
                }
            ]
        })
        
        with patch.object(self.llm_service, '_generate_text', return_value=mock_response):
            result = await self.llm_service.get_destination_recommendations(
                preferences={"interests": "heritage", "climate": "winter"},
                budget=10000,
                duration=5,
                group_size=2
            )
            
            assert result["success"] is True
            assert len(result["recommendations"]) == 1
            assert result["recommendations"][0]["name"] == "Jaipur"
            assert result["budget"] == 10000
            assert result["duration"] == 5
            assert result["group_size"] == 2
    
    @pytest.mark.asyncio
    async def test_get_destination_recommendations_with_invalid_json(self):
        """Test destination recommendations with invalid JSON response"""
        mock_response = "Here are some great destinations: 1. Jaipur, 2. Udaipur"
        
        with patch.object(self.llm_service, '_generate_text', return_value=mock_response):
            result = await self.llm_service.get_destination_recommendations(
                preferences={"interests": "heritage"}
            )
            
            assert result["success"] is True
            # Should fallback to text parsing
            assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_get_destination_recommendations_failure(self):
        """Test destination recommendations failure"""
        with patch.object(self.llm_service, '_generate_text', return_value=None):
            result = await self.llm_service.get_destination_recommendations(
                preferences={"interests": "heritage"}
            )
            
            assert result["success"] is False
            assert result["fallback"] is True
            assert len(result["recommendations"]) == 1
            assert result["recommendations"][0]["name"] == "Jaipur, Rajasthan"
    
    @pytest.mark.asyncio
    async def test_get_itinerary_recommendations_success(self):
        """Test successful itinerary recommendations"""
        mock_response = json.dumps({
            "itinerary": {
                "overview": "5-day cultural exploration of Rajasthan",
                "total_estimated_cost": "₹25,000",
                "best_transportation": "Train and taxi",
                "accommodation_suggestions": ["Heritage Hotel", "Palace Resort"],
                "days": [
                    {
                        "day": 1,
                        "theme": "Arrival and Jaipur Exploration",
                        "morning": {
                            "activity": "Check-in and freshen up",
                            "location": "Hotel",
                            "duration": "2 hours",
                            "cost": "Included"
                        },
                        "afternoon": {
                            "activity": "City Palace tour",
                            "location": "City Palace",
                            "duration": "3 hours",
                            "cost": "₹500"
                        },
                        "evening": {
                            "activity": "Local market visit",
                            "location": "Johari Bazaar",
                            "duration": "2 hours",
                            "cost": "Shopping"
                        },
                        "meals": {
                            "breakfast": "Hotel breakfast",
                            "lunch": "Local restaurant",
                            "dinner": "Rajasthani thali"
                        }
                    }
                ]
            }
        })
        
        with patch.object(self.llm_service, '_generate_text', return_value=mock_response):
            result = await self.llm_service.get_itinerary_recommendations(
                destination="Jaipur",
                duration=5,
                preferences={"interests": "heritage", "budget": "mid-range"},
                budget=25000
            )
            
            assert result["success"] is True
            assert result["destination"] == "Jaipur"
            assert result["duration"] == 5
            assert result["itinerary"]["overview"] == "5-day cultural exploration of Rajasthan"
            assert len(result["itinerary"]["days"]) == 1
    
    @pytest.mark.asyncio
    async def test_get_itinerary_recommendations_failure(self):
        """Test itinerary recommendations failure"""
        with patch.object(self.llm_service, '_generate_text', return_value=None):
            result = await self.llm_service.get_itinerary_recommendations(
                destination="Jaipur",
                duration=5,
                preferences={"interests": "heritage"}
            )
            
            assert result["success"] is False
            assert result["fallback"] is True
            assert result["itinerary"]["overview"] == "Basic 5-day plan for Jaipur"
    
    @pytest.mark.asyncio
    async def test_get_safety_recommendations_success(self):
        """Test successful safety recommendations"""
        mock_response = json.dumps({
            "safety_info": {
                "overall_safety_rating": "Medium",
                "emergency_contacts": {
                    "police": "100",
                    "ambulance": "108",
                    "tourist_police": "011-2336-8333"
                },
                "common_scam_warnings": ["Fake tour guides", "Overcharging at tourist spots"],
                "transportation_safety": {
                    "tips": ["Use registered taxis", "Verify auto-rickshaw meters"],
                    "recommended_services": ["Uber", "Ola"]
                },
                "accommodation_safety": {
                    "tips": ["Choose hotels in safe areas", "Lock your room"],
                    "recommended_areas": ["Civil Lines", "Malviya Nagar"]
                },
                "health_precautions": ["Drink bottled water", "Carry basic medicines"],
                "cultural_considerations": ["Dress modestly", "Respect local customs"],
                "women_safety": {
                    "tips": ["Avoid isolated areas at night", "Dress conservatively"],
                    "safe_areas": ["MG Road", "C-Scheme"]
                },
                "local_laws": ["Alcohol prohibited in public", "Photography restrictions at some sites"],
                "seasonal_considerations": ["Monsoon flooding", "Summer heat"]
            }
        })
        
        with patch.object(self.llm_service, '_generate_text', return_value=mock_response):
            result = await self.llm_service.get_safety_recommendations(
                destination="Jaipur",
                travel_type="solo",
                duration=5
            )
            
            assert result["success"] is True
            assert result["destination"] == "Jaipur"
            assert result["travel_type"] == "solo"
            assert result["safety_info"]["overall_safety_rating"] == "Medium"
            assert result["safety_info"]["emergency_contacts"]["police"] == "100"
    
    @pytest.mark.asyncio
    async def test_get_safety_recommendations_failure(self):
        """Test safety recommendations failure"""
        with patch.object(self.llm_service, '_generate_text', return_value=None):
            result = await self.llm_service.get_safety_recommendations(
                destination="Jaipur",
                travel_type="solo"
            )
            
            assert result["success"] is False
            assert result["fallback"] is True
            assert result["safety_info"]["general_tips"] is not None
    
    @pytest.mark.asyncio
    async def test_get_budget_recommendations_success(self):
        """Test successful budget recommendations"""
        mock_response = json.dumps({
            "budget_info": {
                "total_estimated_cost": "₹25,000",
                "cost_per_person": "₹12,500",
                "daily_breakdown": {
                    "accommodation": "₹2,000",
                    "food": "₹1,500",
                    "transportation": "₹800",
                    "activities": "₹1,200",
                    "miscellaneous": "₹500"
                },
                "accommodation": {
                    "budget_options": ["Guest house - ₹800/night", "Budget hotel - ₹1,500/night"],
                    "mid_range_options": ["3-star hotel - ₹2,500/night", "Heritage hotel - ₹3,000/night"],
                    "luxury_options": ["5-star hotel - ₹5,000/night", "Palace hotel - ₹8,000/night"]
                },
                "food": {
                    "street_food_budget": "₹300/day",
                    "restaurant_budget": "₹800/day",
                    "local_specialties": ["Dal Baati Churma", "Gatte ki Sabzi", "Laal Maas"]
                },
                "transportation": {
                    "local_transport": "Auto-rickshaw, taxi, city bus",
                    "intercity_transport": "Train, bus, flight",
                    "money_saving_tips": ["Use public transport", "Book trains in advance"]
                },
                "activities": {
                    "free_activities": ["City walking tour", "Temple visits", "Market browsing"],
                    "paid_activities": ["Amber Fort - ₹500", "City Palace - ₹300", "Hawa Mahal - ₹200"],
                    "must_do_experiences": ["Elephant ride at Amber Fort", "Traditional Rajasthani dinner"]
                },
                "money_saving_tips": ["Bargain at markets", "Eat at local dhabas", "Use public transport"],
                "hidden_costs": ["Guide fees", "Photography charges", "Service charges"]
            }
        })
        
        with patch.object(self.llm_service, '_generate_text', return_value=mock_response):
            result = await self.llm_service.get_budget_recommendations(
                destination="Jaipur",
                duration=5,
                travel_style="mid-range",
                group_size=2
            )
            
            assert result["success"] is True
            assert result["destination"] == "Jaipur"
            assert result["duration"] == 5
            assert result["travel_style"] == "mid-range"
            assert result["group_size"] == 2
            assert result["budget_info"]["total_estimated_cost"] == "₹25,000"
            assert result["budget_info"]["daily_breakdown"]["accommodation"] == "₹2,000"
    
    @pytest.mark.asyncio
    async def test_get_budget_recommendations_failure(self):
        """Test budget recommendations failure"""
        with patch.object(self.llm_service, '_generate_text', return_value=None):
            result = await self.llm_service.get_budget_recommendations(
                destination="Jaipur",
                duration=5,
                travel_style="mid-range",
                group_size=2
            )
            
            assert result["success"] is False
            assert result["fallback"] is True
            assert result["budget_info"]["total_estimated_cost"] == "₹15,000 - ₹40,000"
    
    def test_build_destination_prompt(self):
        """Test destination prompt building"""
        preferences = {
            "interests": "heritage",
            "climate": "winter",
            "activities": "sightseeing"
        }
        
        prompt = self.llm_service._build_destination_prompt(
            preferences=preferences,
            budget=10000,
            duration=5,
            group_size=2
        )
        
        assert "Jaipur, Rajasthan" in prompt or "destination" in prompt.lower()
        assert "heritage" in prompt
        assert "winter" in prompt
        assert "sightseeing" in prompt
        assert "₹10,000" in prompt
        assert "5 days" in prompt
        assert "2 people" in prompt
        assert "JSON format" in prompt
    
    def test_build_itinerary_prompt(self):
        """Test itinerary prompt building"""
        preferences = {
            "interests": "heritage",
            "pace": "relaxed"
        }
        
        prompt = self.llm_service._build_itinerary_prompt(
            destination="Jaipur",
            duration=5,
            preferences=preferences,
            budget=25000
        )
        
        assert "Jaipur" in prompt
        assert "5 days" in prompt
        assert "heritage" in prompt
        assert "relaxed" in prompt
        assert "₹25,000" in prompt
        assert "JSON format" in prompt
    
    def test_build_safety_prompt(self):
        """Test safety prompt building"""
        prompt = self.llm_service._build_safety_prompt(
            destination="Jaipur",
            travel_type="solo",
            duration=5
        )
        
        assert "Jaipur" in prompt
        assert "solo" in prompt
        assert "5 days" in prompt
        assert "JSON format" in prompt
        assert "safety information" in prompt.lower()
    
    def test_build_budget_prompt(self):
        """Test budget prompt building"""
        prompt = self.llm_service._build_budget_prompt(
            destination="Jaipur",
            duration=5,
            travel_style="mid-range",
            group_size=2
        )
        
        assert "Jaipur" in prompt
        assert "5 days" in prompt
        assert "mid-range" in prompt
        assert "2 people" in prompt
        assert "JSON format" in prompt
        assert "budget breakdown" in prompt.lower()
    
    def test_parse_destination_response_valid_json(self):
        """Test parsing valid JSON destination response"""
        response = json.dumps({
            "recommendations": [
                {
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "description": "Heritage city"
                }
            ]
        })
        
        result = self.llm_service._parse_destination_response(response)
        
        assert len(result) == 1
        assert result[0]["name"] == "Jaipur"
        assert result[0]["state"] == "Rajasthan"
    
    def test_parse_destination_response_invalid_json(self):
        """Test parsing invalid JSON destination response"""
        response = "1. Jaipur, Rajasthan - Heritage city\n2. Udaipur, Rajasthan - Lake city"
        
        result = self.llm_service._parse_destination_response(response)
        
        assert len(result) >= 1
        assert any("Jaipur" in dest.get("name", "") for dest in result)
    
    def test_parse_itinerary_response_valid_json(self):
        """Test parsing valid JSON itinerary response"""
        response = json.dumps({
            "itinerary": {
                "overview": "5-day trip",
                "days": [
                    {
                        "day": 1,
                        "theme": "Arrival"
                    }
                ]
            }
        })
        
        result = self.llm_service._parse_itinerary_response(response)
        
        assert result["overview"] == "5-day trip"
        assert len(result["days"]) == 1
        assert result["days"][0]["day"] == 1
    
    def test_parse_safety_response_valid_json(self):
        """Test parsing valid JSON safety response"""
        response = json.dumps({
            "safety_info": {
                "overall_safety_rating": "Medium",
                "emergency_contacts": {
                    "police": "100"
                }
            }
        })
        
        result = self.llm_service._parse_safety_response(response)
        
        assert result["overall_safety_rating"] == "Medium"
        assert result["emergency_contacts"]["police"] == "100"
    
    def test_parse_budget_response_valid_json(self):
        """Test parsing valid JSON budget response"""
        response = json.dumps({
            "budget_info": {
                "total_estimated_cost": "₹25,000",
                "cost_per_person": "₹12,500"
            }
        })
        
        result = self.llm_service._parse_budget_response(response)
        
        assert result["total_estimated_cost"] == "₹25,000"
        assert result["cost_per_person"] == "₹12,500"
    
    def test_fallback_destination_recommendations(self):
        """Test fallback destination recommendations"""
        preferences = {"interests": "heritage"}
        
        result = self.llm_service._fallback_destination_recommendations(preferences)
        
        assert result["success"] is False
        assert result["fallback"] is True
        assert len(result["recommendations"]) == 1
        assert "Jaipur" in result["recommendations"][0]["name"]
    
    def test_fallback_itinerary_recommendations(self):
        """Test fallback itinerary recommendations"""
        result = self.llm_service._fallback_itinerary_recommendations("Jaipur", 5)
        
        assert result["success"] is False
        assert result["fallback"] is True
        assert result["itinerary"]["overview"] == "Basic 5-day plan for Jaipur"
    
    def test_fallback_safety_recommendations(self):
        """Test fallback safety recommendations"""
        result = self.llm_service._fallback_safety_recommendations("Jaipur")
        
        assert result["success"] is False
        assert result["fallback"] is True
        assert result["safety_info"]["general_tips"] is not None
        assert result["safety_info"]["emergency_contacts"]["police"] == "100"
    
    def test_fallback_budget_recommendations(self):
        """Test fallback budget recommendations"""
        result = self.llm_service._fallback_budget_recommendations("Jaipur", 5)
        
        assert result["success"] is False
        assert result["fallback"] is True
        assert result["budget_info"]["total_estimated_cost"] == "₹15,000 - ₹40,000"
    
    @pytest.mark.asyncio
    async def test_health_check_uninitialized(self):
        """Test health check when service is not initialized"""
        result = await self.llm_service.health_check()
        
        assert result["status"] == "uninitialized"
        assert result["model"] == "anthropic/claude-3-haiku"
        assert result["provider"] == "OpenRouter"
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_health_check_healthy(self):
        """Test health check when service is healthy"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock response
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Hello"
            
            mock_client.chat.completions.create.return_value = mock_response
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            await self.llm_service.initialize()
            
            result = await self.llm_service.health_check()
            
            assert result["status"] == "healthy"
            assert result["model"] == "anthropic/claude-3-haiku"
            assert result["provider"] == "OpenRouter"
            assert result["api_key_configured"] is True
            assert result["base_url"] == "https://openrouter.ai/api/v1"
            assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_health_check_unhealthy(self):
        """Test health check when service is unhealthy"""
        with patch('os.getenv', return_value="sk-or-v1-test-key"), \
             patch('openai.OpenAI') as mock_openai:
            
            # Mock OpenAI client
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock empty response
            mock_client.chat.completions.create.return_value = None
            
            self.llm_service.api_key = "sk-or-v1-test-key"
            await self.llm_service.initialize()
            
            result = await self.llm_service.health_check()
            
            assert result["status"] == "unhealthy"
            assert result["model"] == "anthropic/claude-3-haiku"
            assert result["provider"] == "OpenRouter"
            assert result["api_key_configured"] is True
    
    @pytest.mark.asyncio
    async def test_health_check_error(self):
        """Test health check when error occurs"""
        with patch.object(self.llm_service, '_generate_text', side_effect=Exception("API Error")):
            result = await self.llm_service.health_check()
            
            assert result["status"] == "error"
            assert result["error"] == "API Error"
            assert result["model"] == "anthropic/claude-3-haiku"
            assert result["provider"] == "OpenRouter"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
