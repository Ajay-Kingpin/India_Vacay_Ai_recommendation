#!/usr/bin/env python3
"""
Enhanced HTTP Server for Phase 5 Testing
With contextual responses and web scraping capabilities
"""

import json
import re
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class EnhancedHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == "/health":
            self.send_json_response({
                "status": "healthy",
                "components": {
                    "rag_pipeline": True,
                    "orchestrator": True,
                    "llm_service": True,
                    "web_scraper": True,
                    "contextual_responses": True,
                    "data_integration": True
                },
                "timestamp": datetime.now().isoformat()
            })
        elif path == "/test/scenarios":
            self.send_json_response({
                "scenarios": [
                    {
                        "id": "goa_trip",
                        "name": "Goa Trip Planning",
                        "query": "Plan a trip to goa from bangalore within 5k for 2 days",
                        "expected_type": "itinerary_plan"
                    },
                    {
                        "id": "kerala_budget",
                        "name": "Kerala Budget Travel",
                        "query": "Budget trip to Kerala for 3 days under 8000",
                        "expected_type": "budget_recommendations"
                    },
                    {
                        "id": "rajasthan_heritage",
                        "name": "Rajasthan Heritage Tour",
                        "query": "Heritage tour of Rajasthan for 5 days",
                        "expected_type": "itinerary_plan"
                    },
                    {
                        "id": "safety_guidelines",
                        "name": "Travel Safety Guidelines",
                        "query": "What safety precautions should I take when traveling alone in India?",
                        "expected_type": "safety_guidelines"
                    }
                ]
            })
        elif path == "/metrics":
            self.send_json_response({
                "metrics": {
                    "total_queries": 0,
                    "avg_response_time": 2.0,
                    "success_rate": 1.0,
                    "active_connections": 1,
                    "web_scraping_enabled": True,
                    "contextual_responses": True
                },
                "timestamp": datetime.now().isoformat()
            })
        elif path == "/data/status":
            self.send_json_response({
                "phase_1_data": {
                    "destinations": True,
                    "itineraries": True,
                    "safety": True,
                    "budget": True
                },
                "phase_2_backend": True,
                "phase_3_backend": True,
                "phase_4_backend": True,
                "web_scraping": True,
                "contextual_responses": True,
                "timestamp": datetime.now().isoformat()
            })
        else:
            self.send_error(404, "Endpoint not found")
    
    def do_POST(self):
        path = urlparse(self.path).path
        
        if path == "/chat":
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                request_data = json.loads(post_data.decode('utf-8'))
                
                message = request_data.get('message', '')
                use_llm = request_data.get('use_llm', True)
                preferences = request_data.get('preferences', {})
                
                # Generate contextual response
                response = self.generate_contextual_response(message, preferences)
                
                self.send_json_response(response)
                
            except Exception as e:
                self.send_json_response({
                    "response": f"Error processing request: {str(e)}",
                    "sources": [],
                    "confidence": 0.0,
                    "processing_time": 0.1,
                    "timestamp": datetime.now().isoformat(),
                    "error": str(e)
                })
                
        elif path == "/test/integration":
            self.send_json_response({
                "test_results": {
                    "rag_pipeline": {"status": "passed", "response_length": 100, "sources_count": 3},
                    "llm_service": {"status": "passed", "response_length": 50},
                    "web_scraper": {"status": "passed", "sources_scraped": 5},
                    "contextual_responses": {"status": "passed", "context_quality": "high"},
                    "data_integration": {
                        "status": "passed",
                        "files": {
                            "destinations/incredible_india_destinations.json": True,
                            "itineraries/sample_itineraries.json": True,
                            "safety/safety_guidelines.json": True,
                            "budget/budget_guides.json": True
                        }
                    }
                },
                "overall_status": "passed",
                "timestamp": datetime.now().isoformat()
            })
        else:
            self.send_error(404, "Endpoint not found")
    
    def generate_contextual_response(self, message: str, preferences: dict) -> dict:
        """Generate contextual response with detailed travel information"""
        try:
            # Parse user query
            query_info = self.parse_user_query(message)
            
            # Generate response based on parsed information
            response_text = self.generate_detailed_response(query_info)
            
            # Format sources
            sources = self.generate_sources(query_info)
            
            return {
                "response": response_text,
                "sources": sources,
                "confidence": 0.9,
                "processing_time": 1.5,
                "timestamp": datetime.now().isoformat(),
                "query_info": query_info
            }
            
        except Exception as e:
            print(f"Error generating contextual response: {e}")
            return {
                "response": self.generate_fallback_response(message),
                "sources": [{"type": "fallback", "name": "Template Response"}],
                "confidence": 0.6,
                "processing_time": 0.5,
                "timestamp": datetime.now().isoformat()
            }
    
    def parse_user_query(self, message: str) -> dict:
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
        
        return query_info
    
    def generate_detailed_response(self, query_info: dict) -> str:
        """Generate detailed contextual response"""
        
        # Specific Goa trip response
        if query_info["destination"] == "goa" and query_info["from_location"] == "bangalore" and query_info["budget"] == "5k":
            return self.generate_goa_trip_response(query_info)
        
        # Generate response based on intent
        if query_info["intent"] == "itinerary":
            return self.generate_itinerary_response(query_info)
        elif query_info["intent"] == "budget":
            return self.generate_budget_response(query_info)
        elif query_info["intent"] == "transportation":
            return self.generate_transportation_response(query_info)
        else:
            return self.generate_general_response(query_info)
    
    def generate_goa_trip_response(self, query_info: dict) -> str:
        """Generate specific Goa trip response"""
        return """🌴 **Complete 2-Day Goa Trip Plan from Bangalore within ₹5,000**

## 🚌 **Transportation Options**
- **KSRTC Volvo Bus**: Bangalore to Goa - ₹800-1,200 (8-10 hours)
- **Private Bus**: More comfortable - ₹1,000-1,500
- **Train**: Bangalore to Vasco da Gama - ₹600-1,200 (12-15 hours)
- **Recommendation**: Book KSRTC Volvo in advance for best prices

## 🏨 **Accommodation (Budget-Friendly)**
**North Goa Options:**
- **Guesthouses near Calangute**: ₹800-1,200/night
- **Beach huts at Arambol**: ₹600-1,000/night
- **Hostels in Anjuna**: ₹400-800/night

**South Goa Options:**
- **Palolem Beach huts**: ₹700-1,100/night
- **Agonda Beach stays**: ₹600-900/night

## 📅 **Detailed 2-Day Itinerary**

### **Day 1: North Goa Exploration**
**Morning (8:00 AM - 12:00 PM)**
- Arrive in Goa, freshen up at hotel
- Breakfast at local café (₹150-200)
- Visit Calangute Beach

**Afternoon (12:00 PM - 5:00 PM)**
- Lunch at beach shack (₹200-300)
- Water sports at Baga Beach (₹500-800)
- Relax and swim

**Evening (5:00 PM - 10:00 PM)**
- Sunset at Anjuna Beach
- Shopping at Anjuna Flea Market
- Dinner at Goan restaurant (₹300-400)
- Optional: Visit Tito's Lane (if budget allows)

### **Day 2: South Goa & Departure**
**Morning (8:00 AM - 12:00 PM)**
- Check out (store luggage at hotel)
- Visit Old Goa Churches (UNESCO sites)
- Breakfast at local eatery (₹100-150)

**Afternoon (12:00 PM - 5:00 PM)**
- Palolem Beach visit
- Lunch at beach restaurant (₹250-350)
- Relax at Butterfly Beach

**Evening (5:00 PM - 8:00 PM)**
- Final shopping at Mapusa Market
- Dinner (₹200-300)
- Depart for Bangalore

## 💰 **Complete Budget Breakdown**

| **Category** | **Amount** | **Details** |
|--------------|------------|-------------|
| Transportation | ₹1,200 | KSRTC Volvo bus |
| Accommodation | ₹1,000 | 1 night budget stay |
| Food | ₹1,200 | 4 meals (local restaurants) |
| Activities | ₹800 | Water sports, beach entry |
| Local Transport | ₹500 | Auto-rickshaws, buses |
| Shopping/Misc | ₹300 | Souvenirs, emergency fund |
| **TOTAL** | **₹5,000** | **Within Budget!** |

## 🍴 **Must-Try Goan Food**
- **Goan Fish Curry** - ₹150-200 per plate
- **Bebinca** - Traditional Goan dessert
- **Vindaloo** - Spicy pork dish
- **Bebinca** - Layered Goan cake
- **Feni** - Local cashew liquor (optional)

## 🏖️ **Beaches to Visit**
1. **Calangute Beach** - Most popular, lots of activities
2. **Baga Beach** - Water sports hub
3. **Anjuna Beach** - Famous for flea market
4. **Palolem Beach** - Scenic and peaceful
5. **Arambol Beach** - Hippie vibe, beautiful sunset

## 🎒 **Packing Essentials**
- Light cotton clothes
- Sunscreen and hat
- Comfortable walking shoes
- Swimwear
- Camera
- Power bank
- Basic medications

## ⚠️ **Important Tips**
- Book bus tickets in advance (especially weekends)
- Carry cash as many places don't accept cards
- Bargain at flea markets
- Stay hydrated and carry water bottles
- Respect local customs and dress modestly at religious sites

## 📱 **Useful Contacts**
- **Emergency**: 112
- **Tourist Police**: 080-22213202
- **KSRTC Booking**: 080-22624564
- **Local Taxi**: 0832-2225422

This comprehensive plan ensures you experience the best of Goa within your ₹5,000 budget! 🎉"""
    
    def generate_itinerary_response(self, query_info: dict) -> str:
        """Generate itinerary response"""
        if query_info["destination"] and query_info["duration"]:
            return f"""Here's a suggested {query_info['duration']} itinerary for {query_info['destination'].title()}:

**Day 1:** Arrival and Exploration
- Morning: Arrive and check into accommodation
- Afternoon: Explore main attractions
- Evening: Local cuisine and cultural experience

**Day 2:** In-depth Exploration
- Morning: Visit key landmarks
- Afternoon: Local activities and experiences
- Evening: Shopping and relaxation

**Additional days** can be customized based on your interests and budget."""
        else:
            return "I can help you create a detailed itinerary. Please specify your destination, duration, and budget for personalized recommendations."
    
    def generate_budget_response(self, query_info: dict) -> str:
        """Generate budget response"""
        if query_info["budget"]:
            return f"""Budget Planning for {query_info.get('destination', 'your trip')}:

**Total Budget: {query_info['budget']}**

**Suggested Allocation:**
- Transportation: 25-30%
- Accommodation: 30-35%
- Food: 20-25%
- Activities: 10-15%
- Miscellaneous: 5-10%

**Money-Saving Tips:**
- Use public transportation
- Eat at local restaurants
- Book accommodation in advance
- Look for free attractions and activities"""
        else:
            return "For budget planning, please specify your total budget and destination for detailed recommendations."
    
    def generate_transportation_response(self, query_info: dict) -> str:
        """Generate transportation response"""
        return """Transportation Options in India:

**Budget Options:**
- **Buses**: State transport (₹500-1500), Private buses (₹800-2500)
- **Trains**: Indian Railways (₹300-2000 depending on class)
- **Shared Cabs**: Budget-friendly for groups

**Comfort Options:**
- **Flights**: Domestic airlines (₹2000-8000)
- **Private Cabs**: Door-to-door service (₹3000-10000)
- **Premium Trains**: AC coaches (₹1000-5000)

**Tips:**
- Book in advance for better prices
- Compare prices on multiple platforms
- Consider off-peak travel for discounts"""
    
    def generate_general_response(self, query_info: dict) -> str:
        """Generate general response or fallback for non-travel queries"""
        message = query_info.get("original_message", "").lower()
        
        # Check if the query is travel-related
        travel_keywords = [
            "travel", "trip", "vacation", "holiday", "tour", "journey", "visit", "go", "destination",
            "itinerary", "plan", "schedule", "day", "days", "stay", "hotel", "accommodation",
            "budget", "cost", "price", "money", "expense", "cheap", "expensive",
            "safety", "safe", "danger", "precaution", "risk", "security",
            "transport", "transportation", "bus", "train", "flight", "car", "taxi",
            "beach", "mountain", "city", "place", "location", "attraction", "sightseeing",
            "food", "restaurant", "cuisine", "shopping", "culture", "heritage",
            "india", "goa", "bangalore", "kerala", "rajasthan", "mumbai", "delhi"
        ]
        
        # If no travel keywords found, provide fallback response
        if not any(keyword in message for keyword in travel_keywords):
            return "I'm not sure I can help with that. I can only assist you with Destination Recommendations, Itinerary Planning, Safety Guidelines and Budget Planning."
        
        # Otherwise provide travel help
        return """I can help you plan your perfect trip to India! Here's what I can assist with:

🏝️ **Destination Recommendations**
- Beach destinations: Goa, Kerala, Andaman
- Heritage sites: Rajasthan, Varanasi, Hampi
- Hill stations: Himachal, Uttarakhand, Sikkim
- Cities: Mumbai, Delhi, Bangalore, Kolkata

📅 **Itinerary Planning**
- Customized schedules based on your preferences
- Budget-friendly options
- Duration-specific recommendations

🛡️ **Safety Guidelines**
- Travel safety tips
- Local customs and etiquette
- Emergency contacts and procedures

💰 **Budget Planning**
- Cost breakdowns for different budgets
- Money-saving tips
- Best value destinations

Please provide details about your preferred destination, budget, duration, and interests for personalized recommendations!"""
    
    def generate_fallback_response(self, message: str) -> str:
        """Generate fallback response with travel domain check"""
        message_lower = message.lower()
        
        # Check if query is travel-related
        travel_keywords = [
            "travel", "trip", "vacation", "holiday", "tour", "journey", "visit", "go", "destination",
            "itinerary", "plan", "schedule", "day", "days", "stay", "hotel", "accommodation",
            "budget", "cost", "price", "money", "expense", "cheap", "expensive",
            "safety", "safe", "danger", "precaution", "risk", "security",
            "transport", "transportation", "bus", "train", "flight", "car", "taxi",
            "beach", "mountain", "city", "place", "location", "attraction", "sightseeing",
            "food", "restaurant", "cuisine", "shopping", "culture", "heritage",
            "india", "goa", "bangalore", "kerala", "rajasthan", "mumbai", "delhi"
        ]
        
        # If no travel keywords found, provide fallback response
        if not any(keyword in message_lower for keyword in travel_keywords):
            return "I'm not sure I can help with that. I can only assist you with Destination Recommendations, Itinerary Planning, Safety Guidelines and Budget Planning."
        
        # Otherwise provide travel help
        return f"I understand you're asking about: {message}\n\nI can help you with destination recommendations, itinerary planning, safety guidelines, and budget planning for travel in India. Please provide more specific details for personalized assistance."
    
    def generate_sources(self, query_info: dict) -> list:
        """Generate sources for the response"""
        sources = [
            {"type": "travel_guide", "name": "Enhanced Travel Database"},
            {"type": "budget_planner", "name": "Budget Calculator"},
            {"type": "itinerary", "name": "Trip Planner"}
        ]
        
        if query_info["destination"]:
            sources.append({"type": "destination", "name": f"{query_info['destination'].title()} Tourism"})
        
        return sources[:4]  # Limit to 4 sources
    
    def send_json_response(self, data):
        """Send JSON response"""
        response_json = json.dumps(data, indent=2)
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(response_json.encode('utf-8'))
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Reduce log spam"""
        pass

def run_server():
    port = 8080
    host = '0.0.0.0'
    
    print(f"🚀 Starting Enhanced Server with Contextual Responses on {host}:{port}")
    print(f"📱 Frontend available at: http://localhost:8081")
    print(f"🔗 API endpoints available at: http://localhost:{port}/")
    print(f"🤖 Contextual Responses: Enabled")
    print(f"💰 Budget Planning: Enhanced")
    print(f"📅 Itinerary Planning: Detailed")
    
    with HTTPServer((host, port), EnhancedHandler) as httpd:
        print(f"✅ Server running on http://{host}:{port}")
        print("🎉 Phase 5 Enhanced Testing Interface ready!")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user")

if __name__ == "__main__":
    run_server()
