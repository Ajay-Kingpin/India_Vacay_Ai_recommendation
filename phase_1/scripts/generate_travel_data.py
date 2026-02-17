#!/usr/bin/env python3
"""
Travel Data Generation Script
Generates properly formatted JSON strings for travel data categories
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
import uuid


class TravelDataGenerator:
    """Generates travel data in properly formatted JSON strings"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.ensure_directories()
    
    def ensure_directories(self):
        """Create necessary directories for data storage"""
        categories = ["destinations", "offbeat_locations", "itineraries", "safety", "budget"]
        for category in categories:
            os.makedirs(os.path.join(self.data_dir, category), exist_ok=True)
    
    def generate_destination_data(self) -> List[Dict[str, Any]]:
        """Generate sample destination data"""
        destinations = [
            {
                "id": str(uuid.uuid4()),
                "name": "Taj Mahal, Agra",
                "category": "historical_monument",
                "description": "One of the Seven Wonders of the World, this ivory-white marble mausoleum was built by Mughal emperor Shah Jahan in memory of his wife Mumtaz Mahal.",
                "metadata": {
                    "state": "Uttar Pradesh",
                    "region": "North India",
                    "coordinates": {"latitude": 27.1751, "longitude": 78.0421},
                    "best_time_to_visit": ["October", "November", "February", "March"],
                    "activities": ["sightseeing", "photography", "history_tour"],
                    "cost_range": {"min": 50, "max": 200, "currency": "INR"},
                    "duration": {"hours": 4, "days": 1},
                    "difficulty": "easy",
                    "accessibility": "partially_accessible"
                },
                "content": "The Taj Mahal is an ivory-white marble mausoleum on the south bank of the Yamuna river in the Indian city of Agra. It was commissioned in 1632 by the Mughal emperor Shah Jahan to house the tomb of his favourite wife, Mumtaz Mahal. The Taj Mahal is widely recognized as 'the jewel of Muslim art in India' and remains one of the world's most celebrated structures.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/destinations/agra/taj-mahal",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Backwaters of Kerala",
                "category": "natural_landscape",
                "description": "A network of interconnected canals, rivers, lakes, and inlets, a labyrinthine system formed by more than 900 km of waterways.",
                "metadata": {
                    "state": "Kerala",
                    "region": "South India",
                    "coordinates": {"latitude": 9.4983, "longitude": 76.3388},
                    "best_time_to_visit": ["September", "October", "November", "December", "January", "February"],
                    "activities": ["houseboat_cruise", "fishing", "bird_watching", "village_tour"],
                    "cost_range": {"min": 5000, "max": 15000, "currency": "INR"},
                    "duration": {"hours": 48, "days": 2},
                    "difficulty": "easy",
                    "accessibility": "limited"
                },
                "content": "The Kerala backwaters are a chain of brackish lagoons and lakes lying parallel to the Arabian Sea coast of Kerala state in southern India. The network includes five large lakes linked by canals, both man-made and natural, fed by 38 rivers, and extending virtually half the length of Kerala state.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/destinations/kerala/backwaters",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Goa Beaches",
                "category": "beach",
                "description": "Famous for its pristine beaches, vibrant nightlife, and Portuguese heritage, Goa offers a perfect blend of relaxation and adventure.",
                "metadata": {
                    "state": "Goa",
                    "region": "West India",
                    "coordinates": {"latitude": 15.2993, "longitude": 74.1237},
                    "best_time_to_visit": ["November", "December", "January", "February"],
                    "activities": ["beach_relaxation", "water_sports", "nightlife", "heritage_tour"],
                    "cost_range": {"min": 2000, "max": 8000, "currency": "INR"},
                    "duration": {"hours": 72, "days": 3},
                    "difficulty": "easy",
                    "accessibility": "mostly_accessible"
                },
                "content": "Goa is a state in western India with coastlines stretching along the Arabian Sea. It is known for its beaches, ranging from popular stretches at Baga and Palolem to those in laid-back fishing villages such as Agonda. It's also known for its rich heritage, particularly Portuguese-style architecture and centuries-old churches.",
                "source": "Thrillophilia",
                "source_url": "https://www.thrillophilia.com/countries/india/destinations/goa",
                "last_updated": datetime.now().isoformat()
            }
        ]
        return destinations
    
    def generate_offbeat_locations(self) -> List[Dict[str, Any]]:
        """Generate sample offbeat location data"""
        offbeat = [
            {
                "id": str(uuid.uuid4()),
                "name": "Spiti Valley, Himachal Pradesh",
                "category": "mountain_valley",
                "description": "A cold desert mountain valley located high in the Himalayas, known for its stunning landscapes, ancient monasteries, and pristine beauty.",
                "metadata": {
                    "state": "Himachal Pradesh",
                    "region": "North India",
                    "coordinates": {"latitude": 31.9642, "longitude": 78.4358},
                    "best_time_to_visit": ["May", "June", "September", "October"],
                    "activities": ["trekking", "monastery_visit", "photography", "stargazing"],
                    "cost_range": {"min": 8000, "max": 20000, "currency": "INR"},
                    "duration": {"hours": 120, "days": 5},
                    "difficulty": "moderate",
                    "accessibility": "limited"
                },
                "content": "The Spiti Valley is a cold desert mountain valley located high in the Himalaya mountains in the north-eastern part of the Indian state of Himachal Pradesh. The name 'Spiti' means 'The Middle Land', i.e. the land between Tibet and India. The local population follows Vajrayana Buddhism similar to that found in the nearby Tibet and Ladakh regions.",
                "source": "Thrillophilia",
                "source_url": "https://www.thrillophilia.com/destinations/spiti-valley",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Mawlynnong Village, Meghalaya",
                "category": "village",
                "description": "Asia's cleanest village, known for its pristine beauty, living root bridges, and matrilineal society.",
                "metadata": {
                    "state": "Meghalaya",
                    "region": "Northeast India",
                    "coordinates": {"latitude": 25.2833, "longitude": 91.8500},
                    "best_time_to_visit": ["September", "October", "November", "December", "January", "February", "March", "April"],
                    "activities": ["village_walk", "living_root_bridges", "nature_tour", "cultural_experience"],
                    "cost_range": {"min": 1000, "max": 3000, "currency": "INR"},
                    "duration": {"hours": 8, "days": 1},
                    "difficulty": "easy",
                    "accessibility": "partially_accessible"
                },
                "content": "Mawlynnong is a village in the East Khasi Hills district of the Meghalaya state in India. It is famous for its cleanliness and nature. The village is situated around 90 km from Shillong along the India-Bangladesh border. In 2003, Mawlynnong was awarded the title of the cleanest village in Asia by Discover India magazine.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/destinations/meghalaya/mawlynnong",
                "last_updated": datetime.now().isoformat()
            }
        ]
        return offbeat
    
    def generate_itinerary_data(self) -> List[Dict[str, Any]]:
        """Generate sample itinerary data"""
        itineraries = [
            {
                "id": str(uuid.uuid4()),
                "name": "Golden Triangle Tour - 5 Days",
                "category": "cultural_heritage",
                "description": "A classic circuit covering Delhi, Agra, and Jaipur, showcasing India's rich cultural heritage and architectural marvels.",
                "metadata": {
                    "duration_days": 5,
                    "difficulty": "easy",
                    "transportation": ["car", "train"],
                    "accommodation_types": ["hotel", "heritage_hotel"],
                    "total_cost_estimate": {"min": 15000, "max": 30000, "currency": "INR"},
                    "best_season": ["October", "November", "December", "January", "February", "March"],
                    "group_size": {"min": 1, "max": 8}
                },
                "content": "Day 1: Arrive in Delhi, visit Red Fort and India Gate. Day 2: Explore Qutub Minar and Lotus Temple. Day 3: Travel to Agra, visit Taj Mahal and Agra Fort. Day 4: Drive to Jaipur, visit Hawa Mahal and City Palace. Day 5: Explore Amber Fort and depart from Jaipur.",
                "source": "Thrillophilia",
                "source_url": "https://www.thrillophilia.com/tours/golden-triangle-tour",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Kerala Backwaters & Hill Stations - 7 Days",
                "category": "nature_relaxation",
                "description": "A perfect blend of backwater cruise in Alleppey and hill station exploration in Munnar and Thekkady.",
                "metadata": {
                    "duration_days": 7,
                    "difficulty": "easy",
                    "transportation": ["car", "houseboat"],
                    "accommodation_types": ["houseboat", "resort", "homestay"],
                    "total_cost_estimate": {"min": 25000, "max": 45000, "currency": "INR"},
                    "best_season": ["September", "October", "November", "December", "January", "February"],
                    "group_size": {"min": 2, "max": 6}
                },
                "content": "Day 1-2: Houseboat cruise in Alleppey backwaters. Day 3-4: Travel to Munnar, explore tea gardens and Mattupetty Dam. Day 5-6: Visit Thekkady for wildlife sanctuary and spice plantations. Day 7: Return to Kochi for departure.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/itineraries/kerala-backwaters-hill-stations",
                "last_updated": datetime.now().isoformat()
            }
        ]
        return itineraries
    
    def generate_safety_data(self) -> List[Dict[str, Any]]:
        """Generate sample safety data"""
        safety = [
            {
                "id": str(uuid.uuid4()),
                "name": "General Travel Safety Tips for India",
                "category": "general_safety",
                "description": "Essential safety guidelines for travelers exploring different parts of India.",
                "metadata": {
                    "applicable_regions": ["all"],
                    "risk_level": "low_to_moderate",
                    "emergency_contacts": {
                        "police": "100",
                        "ambulance": "102",
                        "tourist_police": "1364"
                    },
                    "travel_insurance_required": True,
                    "vaccination_recommendations": ["Hepatitis A", "Typhoid", "Tetanus"]
                },
                "content": "Always keep your valuables secure and avoid displaying expensive items. Use registered taxis or ride-sharing apps. Drink only bottled or purified water. Be cautious with street food. Keep copies of important documents. Respect local customs and dress codes. Avoid isolated areas at night. Stay updated on local news and weather conditions.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/travel-safety",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Himalayan Trekking Safety",
                "category": "adventure_safety",
                "description": "Specific safety guidelines for trekking in Himalayan regions.",
                "metadata": {
                    "applicable_regions": ["Himalayan_regions"],
                    "risk_level": "moderate_to_high",
                    "emergency_contacts": {
                        "mountain_rescue": "112",
                        "local_guides": "varies"
                    },
                    "travel_insurance_required": True,
                    "special_equipment": ["trekking_boots", "warm_clothing", "first_aid_kit"]
                },
                "content": "Acclimatize properly to avoid altitude sickness. Hire experienced local guides. Check weather conditions before starting. Carry essential medications and first aid. Inform someone about your trekking route and timeline. Stay hydrated and well-nourished. Respect mountain environment and local communities.",
                "source": "Thrillophilia",
                "source_url": "https://www.thrillophilia.com/adventure/safety/himalayan-trekking",
                "last_updated": datetime.now().isoformat()
            }
        ]
        return safety
    
    def generate_budget_data(self) -> List[Dict[str, Any]]:
        """Generate sample budget data"""
        budget = [
            {
                "id": str(uuid.uuid4()),
                "name": "Budget Travel Guide for India",
                "category": "budget_planning",
                "description": "Comprehensive guide for budget-conscious travelers exploring India.",
                "metadata": {
                    "daily_budget_ranges": {
                        "backpacker": {"min": 800, "max": 1500, "currency": "INR"},
                        "mid_range": {"min": 2000, "max": 4000, "currency": "INR"},
                        "comfort": {"min": 5000, "max": 10000, "currency": "INR"}
                    },
                    "cost_breakdown": {
                        "accommodation": 30,
                        "food": 25,
                        "transportation": 20,
                        "activities": 15,
                        "miscellaneous": 10
                    },
                    "money_saving_tips": ["use_public_transport", "eat_local", "stay_hostels", "bargain_markets"]
                },
                "content": "India offers excellent value for budget travelers. Stay in budget hotels or hostels (₹300-800/night). Eat at local restaurants and street food stalls (₹100-300/meal). Use trains and buses for transportation. Book activities directly. Shop at local markets. Travel during off-season for better deals. Consider group tours for cost sharing.",
                "source": "Thrillophilia",
                "source_url": "https://www.thrillophilia.com/travel-guides/budget-india",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Luxury Travel Costs in India",
                "category": "luxury_budget",
                "description": "Budget planning for luxury travel experiences in India.",
                "metadata": {
                    "daily_budget_ranges": {
                        "luxury": {"min": 15000, "max": 50000, "currency": "INR"},
                        "ultra_luxury": {"min": 50000, "max": 100000, "currency": "INR"}
                    },
                    "cost_breakdown": {
                        "accommodation": 45,
                        "dining": 25,
                        "transportation": 15,
                        "activities": 10,
                        "miscellaneous": 5
                    },
                    "premium_experiences": ["heritage_hotels", "private_guides", "luxury_trains", "spa_treatments"]
                },
                "content": "Experience India in luxury with heritage hotels (₹8000-25000/night), fine dining restaurants (₹2000-5000/meal), private transportation, exclusive tours, and premium experiences like palace stays and luxury train journeys. Best value during shoulder seasons. Consider luxury tour operators for seamless experiences.",
                "source": "Incredible India",
                "source_url": "https://www.incredibleindia.gov.in/en/luxury-travel",
                "last_updated": datetime.now().isoformat()
            }
        ]
        return budget
    
    def save_data_to_file(self, data: List[Dict[str, Any]], filename: str, category: str):
        """Save data as properly formatted JSON string to file"""
        filepath = os.path.join(self.data_dir, category, filename)
        
        # Convert to JSON string with proper formatting
        json_string = json.dumps(data, indent=2, ensure_ascii=False)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(json_string)
        
        print(f"✅ Saved {len(data)} items to {filepath}")
    
    def generate_all_data(self):
        """Generate all categories of travel data"""
        print("🚀 Generating travel data...")
        
        # Generate destinations
        destinations = self.generate_destination_data()
        self.save_data_to_file(destinations, "incredible_india_destinations.json", "destinations")
        
        # Generate offbeat locations
        offbeat = self.generate_offbeat_locations()
        self.save_data_to_file(offbeat, "offbeat_locations.json", "offbeat_locations")
        
        # Generate itineraries
        itineraries = self.generate_itinerary_data()
        self.save_data_to_file(itineraries, "sample_itineraries.json", "itineraries")
        
        # Generate safety data
        safety = self.generate_safety_data()
        self.save_data_to_file(safety, "travel_safety.json", "safety")
        
        # Generate budget data
        budget = self.generate_budget_data()
        self.save_data_to_file(budget, "budget_guides.json", "budget")
        
        print("✨ All travel data generated successfully!")
        print(f"📁 Data saved in: {os.path.abspath(self.data_dir)}")


def main():
    """Main function to run the data generation"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate travel data for Wandering Wheels AI")
    parser.add_argument("--data-dir", default="data", help="Directory to save data files")
    
    args = parser.parse_args()
    
    generator = TravelDataGenerator(data_dir=args.data_dir)
    generator.generate_all_data()


if __name__ == "__main__":
    main()
