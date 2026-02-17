import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import openai
from openai import OpenAI

from ..models.travel_models import Destination, Itinerary, SafetyInfo, BudgetGuide


class LLMService:
    """OpenRouter API integration for travel recommendations"""
    
    def __init__(self):
        self.logger = logging.getLogger("LLMService")
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.model_name = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku")
        self.client = None
        self._initialized = False
        
        # Generation config
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.8,
            "max_tokens": 2048,
        }
    
    async def initialize(self) -> None:
        """Initialize the LLM service"""
        try:
            if not self.api_key:
                raise ValueError("OPENROUTER_API_KEY environment variable is not set")
            
            # Initialize OpenAI client with OpenRouter
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
            
            # Test the model
            test_response = await self._generate_text("Hello, can you help with travel recommendations?")
            if test_response:
                self._initialized = True
                self.logger.info("OpenRouter LLM service initialized successfully")
            else:
                raise Exception("Failed to get response from OpenRouter")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize OpenRouter LLM service: {e}")
            raise
    
    async def _generate_text(self, prompt: str) -> Optional[str]:
        """Generate text using the LLM"""
        try:
            if not self._initialized:
                await self.initialize()
            
            # Generate response
            response = await asyncio.to_thread(
                self.client.chat.completions.create,
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert travel advisor for India. Provide helpful, accurate, and detailed travel recommendations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.generation_config["temperature"],
                top_p=self.generation_config["top_p"],
                max_tokens=self.generation_config["max_tokens"]
            )
            
            if response and response.choices and len(response.choices) > 0:
                return response.choices[0].message.content.strip()
            else:
                self.logger.warning("Empty response from OpenRouter")
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to generate text: {e}")
            return None
    
    async def get_destination_recommendations(
        self, 
        preferences: Dict[str, Any],
        budget: Optional[float] = None,
        duration: Optional[int] = None,
        group_size: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get personalized destination recommendations"""
        try:
            # Build prompt
            prompt = self._build_destination_prompt(preferences, budget, duration, group_size)
            
            # Generate recommendations
            response = await self._generate_text(prompt)
            
            if not response:
                return self._fallback_destination_recommendations(preferences)
            
            # Parse response
            recommendations = self._parse_destination_response(response)
            
            return {
                "success": True,
                "recommendations": recommendations,
                "preferences": preferences,
                "budget": budget,
                "duration": duration,
                "group_size": group_size,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get destination recommendations: {e}")
            return self._fallback_destination_recommendations(preferences)
    
    def _build_destination_prompt(
        self, 
        preferences: Dict[str, Any],
        budget: Optional[float],
        duration: Optional[int],
        group_size: Optional[int]
    ) -> str:
        """Build prompt for destination recommendations"""
        prompt = """
You are an expert travel advisor for India. Based on the following preferences, recommend 5 amazing destinations in India.

User Preferences:
"""
        
        # Add preferences to prompt
        for key, value in preferences.items():
            if value:
                prompt += f"- {key.replace('_', ' ').title()}: {value}\n"
        
        # Add constraints
        if budget:
            prompt += f"- Budget: ₹{budget:,.0f}\n"
        if duration:
            prompt += f"- Duration: {duration} days\n"
        if group_size:
            prompt += f"- Group Size: {group_size} people\n"
        
        prompt += """

Please provide recommendations in the following JSON format:
{
  "recommendations": [
    {
      "name": "Destination Name",
      "state": "State Name",
      "region": "North/South/East/West/Northeast India",
      "description": "Brief description of why this destination is perfect",
      "best_time_to_visit": "Month-Season",
      "estimated_cost": "Cost range in INR",
      "activities": ["Activity 1", "Activity 2", "Activity 3"],
      "highlights": ["Highlight 1", "Highlight 2"],
      "travel_tips": ["Tip 1", "Tip 2"]
    }
  ]
}

Focus on authentic Indian experiences, cultural immersion, and offbeat destinations. Consider safety, accessibility, and sustainability.
"""
        
        return prompt
    
    def _parse_destination_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response for destination recommendations"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get("recommendations", [])
            else:
                # Fallback: parse as plain text
                return self._parse_text_destinations(response)
                
        except json.JSONDecodeError:
            self.logger.warning("Failed to parse JSON response, using text parsing")
            return self._parse_text_destinations(response)
    
    def _parse_text_destinations(self, response: str) -> List[Dict[str, Any]]:
        """Parse plain text response for destinations"""
        # Simple fallback parsing
        lines = response.strip().split('\n')
        destinations = []
        
        current_dest = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith(('1.', '2.', '3.', '4.', '5.')):
                if current_dest:
                    destinations.append(current_dest)
                current_dest = {"name": line.split('.', 1)[1].strip()}
            elif ':' in line and current_dest:
                key, value = line.split(':', 1)
                current_dest[key.strip().lower().replace(' ', '_')] = value.strip()
        
        if current_dest:
            destinations.append(current_dest)
        
        return destinations
    
    async def get_itinerary_recommendations(
        self,
        destination: str,
        duration: int,
        preferences: Dict[str, Any],
        budget: Optional[float] = None
    ) -> Dict[str, Any]:
        """Get personalized itinerary recommendations"""
        try:
            # Build prompt
            prompt = self._build_itinerary_prompt(destination, duration, preferences, budget)
            
            # Generate recommendations
            response = await self._generate_text(prompt)
            
            if not response:
                return self._fallback_itinerary_recommendations(destination, duration)
            
            # Parse response
            itinerary = self._parse_itinerary_response(response)
            
            return {
                "success": True,
                "destination": destination,
                "duration": duration,
                "itinerary": itinerary,
                "preferences": preferences,
                "budget": budget,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get itinerary recommendations: {e}")
            return self._fallback_itinerary_recommendations(destination, duration)
    
    def _build_itinerary_prompt(
        self,
        destination: str,
        duration: int,
        preferences: Dict[str, Any],
        budget: Optional[float]
    ) -> str:
        """Build prompt for itinerary recommendations"""
        prompt = f"""
Create a detailed {duration}-day itinerary for {destination}, India.

User Preferences:
"""
        
        # Add preferences to prompt
        for key, value in preferences.items():
            if value:
                prompt += f"- {key.replace('_', ' ').title()}: {value}\n"
        
        if budget:
            prompt += f"- Budget: ₹{budget:,.0f}\n"
        
        prompt += """

Please provide a day-by-day itinerary in the following JSON format:
{
  "itinerary": {
    "overview": "Brief overview of the trip",
    "total_estimated_cost": "Total cost estimate in INR",
    "best_transportation": "Recommended transportation",
    "accommodation_suggestions": ["Hotel 1", "Hotel 2"],
    "days": [
      {
        "day": 1,
        "theme": "Day theme (e.g., Heritage Exploration)",
        "morning": {
          "activity": "Morning activity",
          "location": "Location",
          "duration": "Duration",
          "cost": "Estimated cost"
        },
        "afternoon": {
          "activity": "Afternoon activity",
          "location": "Location",
          "duration": "Duration",
          "cost": "Estimated cost"
        },
        "evening": {
          "activity": "Evening activity",
          "location": "Location",
          "duration": "Duration",
          "cost": "Estimated cost"
        },
        "meals": {
          "breakfast": "Breakfast suggestion",
          "lunch": "Lunch suggestion",
          "dinner": "Dinner suggestion"
        }
      }
    ]
  }
}

Include authentic local experiences, cultural activities, and practical travel tips. Consider travel time between locations.
"""
        
        return prompt
    
    def _parse_itinerary_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response for itinerary recommendations"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get("itinerary", {})
            else:
                # Fallback: parse as plain text
                return self._parse_text_itinerary(response)
                
        except json.JSONDecodeError:
            self.logger.warning("Failed to parse JSON response, using text parsing")
            return self._parse_text_itinerary(response)
    
    def _parse_text_itinerary(self, response: str) -> Dict[str, Any]:
        """Parse plain text response for itinerary"""
        # Simple fallback parsing
        return {
            "overview": "Generated itinerary based on your preferences",
            "total_estimated_cost": "To be determined",
            "days": [],
            "notes": response
        }
    
    async def get_safety_recommendations(
        self,
        destination: str,
        travel_type: str = "solo",
        duration: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get safety recommendations for a destination"""
        try:
            # Build prompt
            prompt = self._build_safety_prompt(destination, travel_type, duration)
            
            # Generate recommendations
            response = await self._generate_text(prompt)
            
            if not response:
                return self._fallback_safety_recommendations(destination)
            
            # Parse response
            safety_info = self._parse_safety_response(response)
            
            return {
                "success": True,
                "destination": destination,
                "travel_type": travel_type,
                "safety_info": safety_info,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get safety recommendations: {e}")
            return self._fallback_safety_recommendations(destination)
    
    def _build_safety_prompt(
        self,
        destination: str,
        travel_type: str,
        duration: Optional[int]
    ) -> str:
        """Build prompt for safety recommendations"""
        prompt = f"""
Provide comprehensive safety recommendations for {destination}, India for {travel_type} travelers.
"""
        
        if duration:
            prompt += f"Trip duration: {duration} days.\n"
        
        prompt += """
Please provide safety information in the following JSON format:
{
  "safety_info": {
    "overall_safety_rating": "Low/Medium/High",
    "emergency_contacts": {
      "police": "Police emergency number",
      "ambulance": "Ambulance number",
      "tourist_police": "Tourist police number if available"
    },
    "common_scam_warnings": ["Scam 1", "Scam 2"],
    "transportation_safety": {
      "tips": ["Tip 1", "Tip 2"],
      "recommended_services": ["Service 1", "Service 2"]
    },
    "accommodation_safety": {
      "tips": ["Tip 1", "Tip 2"],
      "recommended_areas": ["Area 1", "Area 2"]
    },
    "health_precautions": ["Precaution 1", "Precaution 2"],
    "cultural_considerations": ["Consideration 1", "Consideration 2"],
    "women_safety": {
      "tips": ["Tip 1", "Tip 2"],
      "safe_areas": ["Area 1", "Area 2"]
    },
    "local_laws": ["Law 1", "Law 2"],
    "seasonal_considerations": ["Consideration 1", "Consideration 2"]
  }
}

Focus on practical, actionable advice that travelers can use to stay safe.
"""
        
        return prompt
    
    def _parse_safety_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response for safety recommendations"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get("safety_info", {})
            else:
                # Fallback: parse as plain text
                return {"notes": response}
                
        except json.JSONDecodeError:
            self.logger.warning("Failed to parse JSON response, using text parsing")
            return {"notes": response}
    
    async def get_budget_recommendations(
        self,
        destination: str,
        duration: int,
        travel_style: str = "mid-range",
        group_size: int = 1
    ) -> Dict[str, Any]:
        """Get budget recommendations for a trip"""
        try:
            # Build prompt
            prompt = self._build_budget_prompt(destination, duration, travel_style, group_size)
            
            # Generate recommendations
            response = await self._generate_text(prompt)
            
            if not response:
                return self._fallback_budget_recommendations(destination, duration)
            
            # Parse response
            budget_info = self._parse_budget_response(response)
            
            return {
                "success": True,
                "destination": destination,
                "duration": duration,
                "travel_style": travel_style,
                "group_size": group_size,
                "budget_info": budget_info,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get budget recommendations: {e}")
            return self._fallback_budget_recommendations(destination, duration)
    
    def _build_budget_prompt(
        self,
        destination: str,
        duration: int,
        travel_style: str,
        group_size: int
    ) -> str:
        """Build prompt for budget recommendations"""
        prompt = f"""
Provide detailed budget breakdown for {duration} days in {destination}, India.
Travel style: {travel_style}
Group size: {group_size} people
"""
        
        prompt += """
Please provide budget information in the following JSON format:
{
  "budget_info": {
    "total_estimated_cost": "Total cost in INR",
    "cost_per_person": "Cost per person in INR",
    "daily_breakdown": {
      "accommodation": "Daily accommodation cost",
      "food": "Daily food cost",
      "transportation": "Daily transportation cost",
      "activities": "Daily activities cost",
      "miscellaneous": "Daily miscellaneous cost"
    },
    "accommodation": {
      "budget_options": ["Budget option 1 with price", "Budget option 2 with price"],
      "mid_range_options": ["Mid-range option 1 with price", "Mid-range option 2 with price"],
      "luxury_options": ["Luxury option 1 with price", "Luxury option 2 with price"]
    },
    "food": {
      "street_food_budget": "Daily street food budget",
      "restaurant_budget": "Daily restaurant budget",
      "local_specialties": ["Specialty 1", "Specialty 2"]
    },
    "transportation": {
      "local_transport": "Local transport options and costs",
      "intercity_transport": "Intercity transport options and costs",
      "money_saving_tips": ["Tip 1", "Tip 2"]
    },
    "activities": {
      "free_activities": ["Free activity 1", "Free activity 2"],
      "paid_activities": ["Paid activity 1 with cost", "Paid activity 2 with cost"],
      "must_do_experiences": ["Experience 1", "Experience 2"]
    },
    "money_saving_tips": ["Tip 1", "Tip 2", "Tip 3"],
    "hidden_costs": ["Hidden cost 1", "Hidden cost 2"]
  }
}

Include realistic prices in Indian Rupees (INR) and practical money-saving advice.
"""
        
        return prompt
    
    def _parse_budget_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response for budget recommendations"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get("budget_info", {})
            else:
                # Fallback: parse as plain text
                return {"notes": response}
                
        except json.JSONDecodeError:
            self.logger.warning("Failed to parse JSON response, using text parsing")
            return {"notes": response}
    
    def _fallback_destination_recommendations(self, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback destination recommendations"""
        return {
            "success": False,
            "recommendations": [
                {
                    "name": "Jaipur, Rajasthan",
                    "description": "The Pink City known for its palaces and forts",
                    "best_time_to_visit": "October to March",
                    "estimated_cost": "₹5,000 - ₹10,000 per day",
                    "activities": ["Palace tours", "Shopping", "Cultural shows"]
                }
            ],
            "fallback": True,
            "timestamp": datetime.now().isoformat()
        }
    
    def _fallback_itinerary_recommendations(self, destination: str, duration: int) -> Dict[str, Any]:
        """Fallback itinerary recommendations"""
        return {
            "success": False,
            "itinerary": {
                "overview": f"Basic {duration}-day plan for {destination}",
                "days": [
                    {
                        "day": 1,
                        "theme": "Arrival and Exploration",
                        "activities": ["Check-in", "Local sightseeing"]
                    }
                ]
            },
            "fallback": True,
            "timestamp": datetime.now().isoformat()
        }
    
    def _fallback_safety_recommendations(self, destination: str) -> Dict[str, Any]:
        """Fallback safety recommendations"""
        return {
            "success": False,
            "safety_info": {
                "general_tips": [
                    "Keep important documents secure",
                    "Be aware of your surroundings",
                    "Use reputable transportation"
                ],
                "emergency_contacts": {
                    "police": "100",
                    "ambulance": "108"
                }
            },
            "fallback": True,
            "timestamp": datetime.now().isoformat()
        }
    
    def _fallback_budget_recommendations(self, destination: str, duration: int) -> Dict[str, Any]:
        """Fallback budget recommendations"""
        return {
            "success": False,
            "budget_info": {
                "total_estimated_cost": f"₹{duration * 3000} - ₹{duration * 8000}",
                "cost_per_person": "₹3,000 - ₹8,000 per day",
                "notes": "Budget estimates vary based on travel style and preferences"
            },
            "fallback": True,
            "timestamp": datetime.now().isoformat()
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of LLM service"""
        try:
            if not self._initialized:
                return {
                    "status": "uninitialized",
                    "model": self.model_name,
                    "provider": "OpenRouter",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Test model with simple query
            test_response = await self._generate_text("Hello")
            
            return {
                "status": "healthy" if test_response else "unhealthy",
                "model": self.model_name,
                "provider": "OpenRouter",
                "api_key_configured": bool(self.api_key),
                "base_url": self.base_url,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "model": self.model_name,
                "provider": "OpenRouter",
                "timestamp": datetime.now().isoformat()
            }
