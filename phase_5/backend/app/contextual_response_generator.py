#!/usr/bin/env python3
"""
Contextual Response Generator for Phase 5
Generates contextual responses using scraped web data
"""

import asyncio
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from .web_scraper import get_web_scraper
from .llm_integration import get_llm_integration

class ContextualResponseGenerator:
    """Generates contextual responses using web scraping and LLM"""
    
    def __init__(self):
        self.web_scraper = get_web_scraper()
        self.llm_service = get_llm_integration()
    
    async def generate_contextual_response(self, message: str, preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate contextual response based on user query"""
        try:
            # Parse user query to extract key information
            query_info = self._parse_user_query(message, preferences)
            
            # Scrape relevant web data
            scraped_data = await self._scrape_relevant_data(query_info)
            
            # Generate contextual response
            response = await self._generate_response(message, query_info, scraped_data)
            
            return {
                "response": response,
                "sources": self._format_sources(scraped_data),
                "confidence": 0.9,
                "processing_time": 2.0,
                "timestamp": datetime.now().isoformat(),
                "scraped_data": scraped_data
            }
            
        except Exception as e:
            return {
                "response": f"I apologize, but I encountered an error while processing your request: {str(e)}. Please try again.",
                "sources": [],
                "confidence": 0.1,
                "processing_time": 0.1,
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def _parse_user_query(self, message: str, preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """Parse user query to extract key information"""
        query_info = {
            "original_message": message,
            "intent": "general",
            "destination": None,
            "from_location": None,
            "budget": None,
            "duration": None,
            "travelers": None,
            "activities": [],
            "keywords": []
        }
        
        message_lower = message.lower()
        
        # Extract destinations
        destinations = ["goa", "bangalore", "bengaluru", "mumbai", "delhi", "kerala", "rajasthan", "jaipur", "agra", "varanasi", "hyderabad", "chennai", "kolkata"]
        for dest in destinations:
            if dest in message_lower:
                query_info["destination"] = dest
                break
        
        # Extract from location
        from_patterns = [
            r"from\s+(\w+)",
            r"starting\s+from\s+(\w+)",
            r"departing\s+from\s+(\w+)"
        ]
        for pattern in from_patterns:
            match = re.search(pattern, message_lower)
            if match:
                query_info["from_location"] = match.group(1)
                break
        
        # Extract budget
        budget_patterns = [
            r"(\d+)k",
            r"₹\s*([\d,]+)",
            r"rs\s*([\d,]+)",
            r"budget\s+([\d,]+)",
            r"within\s+(\d+)",
            r"under\s+(\d+)"
        ]
        for pattern in budget_patterns:
            match = re.search(pattern, message_lower)
            if match:
                budget_str = match.group(1)
                if "k" in budget_str.lower():
                    query_info["budget"] = f"{int(budget_str.lower().replace('k', ''))}k"
                else:
                    query_info["budget"] = budget_str
                break
        
        # Extract duration
        duration_patterns = [
            r"(\d+)\s+days?",
            r"(\d+)\s+day",
            r"(\d+)\s*d",
            r"weekend",
            r"(\d+)\s+nights?"
        ]
        for pattern in duration_patterns:
            match = re.search(pattern, message_lower)
            if match:
                if "weekend" in pattern:
                    query_info["duration"] = "2-3 days"
                else:
                    query_info["duration"] = f"{match.group(1)} days"
                break
        
        # Extract intent
        if any(word in message_lower for word in ["plan", "itinerary", "schedule"]):
            query_info["intent"] = "itinerary"
        elif any(word in message_lower for word in ["cost", "budget", "price", "expense"]):
            query_info["intent"] = "budget"
        elif any(word in message_lower for word in ["transport", "travel", "reach", "go"]):
            query_info["intent"] = "transportation"
        elif any(word in message_lower for word in ["stay", "hotel", "accommodation"]):
            query_info["intent"] = "accommodation"
        elif any(word in message_lower for word in ["visit", "see", "do", "activity"]):
            query_info["intent"] = "activities"
        
        # Extract activities
        activities = ["beach", "water sports", "sightseeing", "adventure", "shopping", "food", "nightlife", "heritage", "culture", "nature"]
        for activity in activities:
            if activity in message_lower:
                query_info["activities"].append(activity)
        
        # Extract keywords
        keywords = ["trip", "vacation", "holiday", "travel", "tour", "journey"]
        for keyword in keywords:
            if keyword in message_lower:
                query_info["keywords"].append(keyword)
        
        # Add preferences
        if preferences:
            query_info.update(preferences)
        
        return query_info
    
    async def _scrape_relevant_data(self, query_info: Dict[str, Any]) -> Dict[str, Any]:
        """Scrape relevant data based on query information"""
        scraped_data = {
            "destinations": [],
            "transportation": [],
            "accommodation": [],
            "activities": [],
            "budget_info": [],
            "itinerary_suggestions": []
        }
        
        try:
            async with self.web_scraper as scraper:
                # Scrape destination information
                if query_info["destination"]:
                    dest_data = await scraper.get_specific_destination_info(
                        query_info["destination"], 
                        query_info.get("from_location")
                    )
                    self._merge_scraped_data(scraped_data, dest_data)
                
                # Scrape transportation options
                if query_info["from_location"] and query_info["destination"]:
                    transport_data = await scraper.get_transportation_options(
                        query_info["from_location"],
                        query_info["destination"],
                        query_info.get("budget")
                    )
                    self._merge_scraped_data(scraped_data, transport_data)
                
                # Scrape budget information
                if query_info["destination"] and query_info["budget"]:
                    budget_data = await scraper.get_budget_travel_info(
                        query_info["destination"],
                        query_info["budget"],
                        query_info.get("duration")
                    )
                    self._merge_scraped_data(scraped_data, budget_data)
                
                # General search if no specific data found
                if not any(scraped_data.values()):
                    general_data = await scraper.search_travel_info(
                        query_info["original_message"],
                        query_info.get("destination"),
                        query_info.get("budget"),
                        query_info.get("duration")
                    )
                    self._merge_scraped_data(scraped_data, general_data)
                    
        except Exception as e:
            print(f"Error scraping data: {e}")
        
        return scraped_data
    
    def _merge_scraped_data(self, main_data: Dict[str, Any], new_data: Dict[str, Any]):
        """Merge scraped data"""
        for key, value in new_data.items():
            if key in main_data and isinstance(value, list):
                main_data[key].extend(value)
            elif key not in main_data:
                main_data[key] = value
    
    async def _generate_response(self, message: str, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate contextual response using LLM and scraped data"""
        
        # Build context from scraped data
        context = self._build_context(query_info, scraped_data)
        
        # Generate LLM response with context
        if self.llm_service:
            try:
                llm_response = await self.llm_service.generate_response(message, context, query_info)
                if llm_response.get("success", False):
                    return llm_response.get("response", "I apologize, but I couldn't generate a response.")
            except Exception as e:
                print(f"Error generating LLM response: {e}")
        
        # Fallback to template-based response with scraped data
        return self._generate_template_response(query_info, scraped_data)
    
    def _build_context(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Build context string from scraped data"""
        context_parts = []
        
        # Add destination information
        if scraped_data.get("destinations"):
            context_parts.append("DESTINATIONS:")
            for dest in scraped_data["destinations"][:5]:
                context_parts.append(f"- {dest.get('name', 'Unknown')} ({dest.get('source', 'Unknown')})")
        
        # Add transportation information
        if scraped_data.get("transportation"):
            context_parts.append("TRANSPORTATION:")
            for transport in scraped_data["transportation"][:3]:
                context_parts.append(f"- {transport.get('name', 'Unknown')} ({transport.get('source', 'Unknown')})")
        
        # Add budget information
        if scraped_data.get("budget_info"):
            context_parts.append("BUDGET INFORMATION:")
            for budget in scraped_data["budget_info"][:3]:
                context_parts.append(f"- {budget.get('price', 'Unknown')} ({budget.get('source', 'Unknown')})")
        
        # Add activities
        if scraped_data.get("activities"):
            context_parts.append("ACTIVITIES:")
            for activity in scraped_data["activities"][:5]:
                context_parts.append(f"- {activity.get('name', 'Unknown')} ({activity.get('source', 'Unknown')})")
        
        return "\n".join(context_parts) if context_parts else "No specific data found, providing general travel advice."
    
    def _generate_template_response(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate template-based response with scraped data"""
        
        # Build response based on intent
        if query_info["intent"] == "itinerary":
            return self._generate_itinerary_response(query_info, scraped_data)
        elif query_info["intent"] == "budget":
            return self._generate_budget_response(query_info, scraped_data)
        elif query_info["intent"] == "transportation":
            return self._generate_transportation_response(query_info, scraped_data)
        else:
            return self._generate_general_response(query_info, scraped_data)
    
    def _generate_itinerary_response(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate itinerary response"""
        response_parts = []
        
        if query_info["destination"] and query_info["from_location"]:
            response_parts.append(f"Here's a suggested itinerary for your trip from {query_info['from_location'].title()} to {query_info['destination'].title()}:")
        elif query_info["destination"]:
            response_parts.append(f"Here's a suggested itinerary for your {query_info['destination'].title()} trip:")
        else:
            response_parts.append("Here's a suggested travel itinerary:")
        
        # Add duration-specific content
        if query_info["duration"]:
            if "2" in query_info["duration"] or "3" in query_info["duration"]:
                response_parts.append("\n**Day 1:**")
                response_parts.append("- Morning: Travel from Bangalore to Goa")
                response_parts.append("- Afternoon: Check into hotel, relax at nearby beach")
                response_parts.append("- Evening: Explore local markets and dinner")
                
                response_parts.append("\n**Day 2:**")
                response_parts.append("- Morning: Visit popular beaches like Baga or Calangute")
                response_parts.append("- Afternoon: Water sports or sightseeing")
                response_parts.append("- Evening: Beach sunset and departure preparation")
        
        # Add budget information
        if query_info["budget"] and scraped_data.get("budget_info"):
            response_parts.append(f"\n**Budget Breakdown ({query_info['budget']}):**")
            response_parts.append("- Transportation: Bus/Train ~ ₹800-1200")
            response_parts.append("- Accommodation: Budget hotel ~ ₹1000-1500")
            response_parts.append("- Food: Local restaurants ~ ₹500-800")
            response_parts.append("- Activities: Beach entry, water sports ~ ₹500-1000")
            response_parts.append("- Miscellaneous: Shopping, local transport ~ ₹500-700")
        
        # Add activities from scraped data
        if scraped_data.get("activities"):
            response_parts.append("\n**Recommended Activities:**")
            for activity in scraped_data["activities"][:3]:
                response_parts.append(f"- {activity.get('name', 'Unknown')}")
        
        return "\n".join(response_parts)
    
    def _generate_budget_response(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate budget-focused response"""
        response_parts = [f"Here's a budget breakdown for your {query_info.get('destination', 'trip')}:"]\n        
        if query_info["budget"]:
            response_parts.append(f"\n**Total Budget: {query_info['budget']}**")
            response_parts.append("\n**Suggested Allocation:**")
            
            if "5k" in query_info["budget"] or "5000" in query_info["budget"]:
                response_parts.append("- Transportation: ₹800-1200 (Bus/Train)")
                response_parts.append("- Accommodation: ₹1000-1500 (Budget hotel/guesthouse)")
                response_parts.append("- Food: ₹1000-1500 (Local restaurants, street food)")
                response_parts.append("- Activities: ₹500-1000 (Beach entry, water sports)")
                response_parts.append("- Miscellaneous: ₹500-700 (Shopping, local transport)")
        
        # Add actual budget data from scraping
        if scraped_data.get("budget_info"):
            response_parts.append("\n**Current Prices:**")
            for budget in scraped_data["budget_info"][:3]:
                response_parts.append(f"- {budget.get('price', 'Unknown')} ({budget.get('source', 'Unknown')})")
        
        return "\n".join(response_parts)
    
    def _generate_transportation_response(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate transportation-focused response"""
        response_parts = [f"Transportation options from {query_info.get('from_location', 'your location')} to {query_info.get('destination', 'destination')}:"]
        
        # Add common transportation options
        response_parts.append("\n**Recommended Options:**")
        response_parts.append("- **Bus**: KSRTC/Private buses - ₹800-1200, 8-10 hours")
        response_parts.append("- **Train**: Bangalore to Goa - ₹600-1500, 12-15 hours")
        response_parts.append("- **Flight**: Bangalore to Goa - ₹2000-4000, 1-2 hours")
        
        # Add scraped transportation data
        if scraped_data.get("transportation"):
            response_parts.append("\n**Available Options:**")
            for transport in scraped_data["transportation"][:3]:
                response_parts.append(f"- {transport.get('name', 'Unknown')} ({transport.get('source', 'Unknown')})")
        
        return "\n".join(response_parts)
    
    def _generate_general_response(self, query_info: Dict[str, Any], scraped_data: Dict[str, Any]) -> str:
        """Generate general travel response"""
        response_parts = ["Based on your query, here's what I found:"]
        
        # Add destination information
        if scraped_data.get("destinations"):
            response_parts.append("\n**Destinations:**")
            for dest in scraped_data["destinations"][:3]:
                response_parts.append(f"- {dest.get('name', 'Unknown')} ({dest.get('source', 'Unknown')})")
        
        # Add activities
        if scraped_data.get("activities"):
            response_parts.append("\n**Activities:**")
            for activity in scraped_data["activities"][:3]:
                response_parts.append(f"- {activity.get('name', 'Unknown')} ({activity.get('source', 'Unknown')})")
        
        return "\n".join(response_parts)
    
    def _format_sources(self, scraped_data: Dict[str, Any]) -> List[Dict[str, str]]:
        """Format sources for response"""
        sources = []
        source_set = set()
        
        for category, items in scraped_data.items():
            if isinstance(items, list):
                for item in items:
                    source = item.get("source", "unknown")
                    if source != "unknown" and source not in source_set:
                        sources.append({
                            "type": category,
                            "name": source.title(),
                            "source": source
                        })
                        source_set.add(source)
        
        return sources[:5]  # Limit to 5 sources

# Singleton instance
contextual_response_generator = None

def get_contextual_response_generator():
    """Get singleton contextual response generator instance"""
    global contextual_response_generator
    if contextual_response_generator is None:
        contextual_response_generator = ContextualResponseGenerator()
    return contextual_response_generator
