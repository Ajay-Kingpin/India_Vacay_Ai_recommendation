"""
Sample Travel Data for Testing
"""
import json
from typing import List, Dict, Any


# Sample Indian travel destinations for testing
SAMPLE_DESTINATIONS = [
    {
        "id": "manali_001",
        "name": "Manali",
        "state": "Himachal Pradesh",
        "region": "North India",
        "category": "Hill Station",
        "description": "Manali is a beautiful hill station in Himachal Pradesh, located at an altitude of 2,050 meters in the Beas River Valley. It is a popular destination for adventure sports, trekking, and nature photography.",
        "attractions": [
            "Solang Valley",
            "Rohtang Pass",
            "Hadimba Temple",
            "Old Manali",
            "Vashisht Hot Water Springs"
        ],
        "best_time_to_visit": "March to June, September to December",
        "activities": [
            "Paragliding",
            "Skiing",
            "Trekking",
            "River Rafting",
            "Photography",
            "Camping"
        ],
        "how_to_reach": "By air: Bhuntar Airport (50km), By road: Well connected from Delhi and Chandigarh",
        "things_to_do": [
            "Adventure sports at Solang Valley",
            "Visit ancient Hadimba Temple",
            "Relax at Vashisht hot springs",
            "Trek to Hamta Pass",
            "Explore Old Manali cafes"
        ],
        "budget_range": {
            "budget": "₹2000-4000 per day",
            "mid_range": "₹5000-8000 per day",
            "luxury": "₹10000+ per day"
        },
        "duration_suggested": "3-5 days",
        "difficulty_level": "Easy to Moderate",
        "coordinates": {
            "latitude": 32.2396,
            "longitude": 77.1887
        }
    },
    {
        "id": "goa_001",
        "name": "Goa",
        "state": "Goa",
        "region": "West India",
        "category": "Beach Destination",
        "description": "Goa is famous for its pristine beaches, Portuguese heritage, and vibrant nightlife. The smallest state of India offers a perfect blend of Indian and Portuguese cultures.",
        "attractions": [
            "Baga Beach",
            "Anjuna Beach",
            "Palolem Beach",
            "Basilica of Bom Jesus",
            "Fort Aguada",
            "Dudhsagar Falls"
        ],
        "best_time_to_visit": "November to February",
        "activities": [
            "Beach Hopping",
            "Water Sports",
            "Nightlife",
            "Seafood",
            "Heritage Walks",
            "Cruise Parties"
        ],
        "how_to_reach": "By air: Dabolim Airport, By train: Madgaon and Vasco da Gama stations",
        "things_to_do": [
            "Relax on beautiful beaches",
            "Try water sports at Baga",
            "Explore Portuguese heritage",
            "Enjoy nightlife in North Goa",
            "Visit spice plantations"
        ],
        "budget_range": {
            "budget": "₹1500-3000 per day",
            "mid_range": "₹4000-7000 per day",
            "luxury": "₹8000+ per day"
        },
        "duration_suggested": "4-6 days",
        "difficulty_level": "Easy",
        "coordinates": {
            "latitude": 15.2993,
            "longitude": 74.1240
        }
    },
    {
        "id": "jaipur_001",
        "name": "Jaipur",
        "state": "Rajasthan",
        "region": "North India",
        "category": "Heritage City",
        "description": "Jaipur, the Pink City, is the capital of Rajasthan and known for its magnificent forts, palaces, and rich cultural heritage. Founded in 1727 by Maharaja Sawai Jai Singh II.",
        "attractions": [
            "Amber Fort",
            "City Palace",
            "Hawa Mahal",
            "Jantar Mantar",
            "Nahargarh Fort",
            "Albert Hall Museum"
        ],
        "best_time_to_visit": "October to March",
        "activities": [
            "Fort Visiting",
            "Palace Tours",
            "Shopping",
            "Cultural Experiences",
            "Photography",
            "Food Tours"
        ],
        "how_to_reach": "By air: Jaipur International Airport, By train: Well connected to major cities",
        "things_to_do": [
            "Explore Amber Fort",
            "Shop for handicrafts at Johri Bazaar",
            "Visit City Palace museum",
            "Watch sunset at Nahargarh Fort",
            "Try Rajasthani cuisine"
        ],
        "budget_range": {
            "budget": "₹2000-3500 per day",
            "mid_range": "₹4000-6000 per day",
            "luxury": "₹7000+ per day"
        },
        "duration_suggested": "2-3 days",
        "difficulty_level": "Easy",
        "coordinates": {
            "latitude": 26.9124,
            "longitude": 75.7873
        }
    },
    {
        "id": "rishikesh_001",
        "name": "Rishikesh",
        "state": "Uttarakhand",
        "region": "North India",
        "category": "Spiritual Destination",
        "description": "Rishikesh is a spiritual city in Uttarakhand, known as the 'Yoga Capital of the World'. Located on the banks of the Ganges River, it offers a perfect blend of spirituality and adventure.",
        "attractions": [
            "Triveni Ghat",
            "Lakshman Jhula",
            "Ram Jhula",
            "Parmarth Niketan",
            "Beatles Ashram",
            "Kunjapuri Temple"
        ],
        "best_time_to_visit": "September to June",
        "activities": [
            "Yoga and Meditation",
            "River Rafting",
            "Bungee Jumping",
            "Camping",
            "Spiritual Ceremonies",
            "Trekking"
        ],
        "how_to_reach": "By air: Jolly Grant Airport (20km), By train: Rishikesh railway station",
        "things_to_do": [
            "Attend evening Ganga Aarti",
            "Try river rafting",
            "Visit yoga ashrams",
            "Jump from bungee platform",
            "Trek to Kunjapuri temple"
        ],
        "budget_range": {
            "budget": "₹1500-2500 per day",
            "mid_range": "₹3000-5000 per day",
            "luxury": "₹6000+ per day"
        },
        "duration_suggested": "2-3 days",
        "difficulty_level": "Easy to Moderate",
        "coordinates": {
            "latitude": 30.0869,
            "longitude": 78.2676
        }
    },
    {
        "id": "varanasi_001",
        "name": "Varanasi",
        "state": "Uttar Pradesh",
        "region": "North India",
        "category": "Religious Destination",
        "description": "Varanasi, one of the oldest living cities in the world, is a major religious hub for Hindus. The city is famous for its ghats along the Ganges River and ancient temples.",
        "attractions": [
            "Kashi Vishwanath Temple",
            "Dashashwamedh Ghat",
            "Man Mandir Ghat",
            "Sarnath",
            "Assi Ghat",
            "Ramnagar Fort"
        ],
        "best_time_to_visit": "October to March",
        "activities": [
            "Ghat Visiting",
            "Temple Tours",
            "Spiritual Ceremonies",
            "Boat Rides",
            "Photography",
            "Shopping"
        ],
        "how_to_reach": "By air: Lal Bahadur Shastri Airport, By train: Varanasi Junction",
        "things_to_do": [
            "Attend morning Ganga Aarti",
            "Take boat ride on Ganges",
            "Visit Kashi Vishwanath Temple",
            "Explore Sarnath Buddhist site",
            "Shop for Banarasi silk"
        ],
        "budget_range": {
            "budget": "₹1000-2000 per day",
            "mid_range": "₹2500-4000 per day",
            "luxury": "₹5000+ per day"
        },
        "duration_suggested": "2-3 days",
        "difficulty_level": "Easy",
        "coordinates": {
            "latitude": 25.3176,
            "longitude": 82.9739
        }
    }
]

# Sample safety information
SAMPLE_SAFETY_DATA = [
    {
        "id": "safety_general_001",
        "region": "General India",
        "category": "safety",
        "risk_level": 2,
        "risk_category": "moderate",
        "general_info": {
            "overview": "India is generally safe for travelers, but certain precautions should be taken",
            "legal_considerations": "Foreign nationals must carry passport at all times",
            "emergency_contacts": {
                "police": "100",
                "ambulance": "108",
                "tourist_police": "1364"
            }
        },
        "safety_sections": [
            {
                "title": "Personal Safety",
                "content": "Avoid walking alone at night in isolated areas. Keep valuables hidden and be aware of your surroundings."
            },
            {
                "title": "Health Safety",
                "content": "Drink only bottled water. Get necessary vaccinations before travel. Carry basic medications."
            },
            {
                "title": "Transport Safety",
                "content": "Use reputable taxi services. Avoid traveling in overcrowded buses. Verify driver credentials."
            }
        ],
        "transport_info": {
            "trains": "Indian Railways is extensive but can be crowded. Book AC classes for comfort",
            "buses": "State transport buses are economical but can be uncomfortable. Private buses are better",
            "autos": "Negotiate fares before boarding. Use metered taxis when available"
        },
        "accommodation_info": {
            "budget": "Guesthouses and hostels available in most tourist areas",
            "mid_range": "3-star hotels offer good value for money",
            "luxury": "5-star hotels available in major cities"
        }
    },
    {
        "id": "safety_hitchhiking_001",
        "region": "Hitchhiking",
        "category": "safety",
        "risk_level": 4,
        "risk_category": "high",
        "general_info": {
            "overview": "Hitchhiking in India is not common and can be risky",
            "legal_considerations": "No specific laws against hitchhiking, but not culturally accepted",
            "risk_factors": ["Language barrier", "Cultural differences", "Safety concerns"]
        },
        "safety_sections": [
            {
                "title": "Hitchhiking Risks",
                "content": "High risk due to cultural unfamiliarity and safety concerns. Not recommended for solo female travelers."
            },
            {
                "title": "Alternative Transport",
                "content": "Use buses, trains, or ride-sharing apps like Ola and Uber for safer travel."
            }
        ]
    }
]

# Sample itinerary data
SAMPLE_ITINERARIES = [
    {
        "id": "itinerary_manali_001",
        "title": "3-Day Manali Adventure Trip",
        "duration": "3 days",
        "duration_days": 3,
        "destinations": ["Manali"],
        "category": "itinerary",
        "description": "A perfect 3-day adventure trip to Manali covering the best attractions and activities.",
        "days": [
            {
                "day": 1,
                "theme": "Local Exploration",
                "activities": [
                    {
                        "time": "09:00",
                        "activity": "Visit Hadimba Temple",
                        "duration": "2 hours",
                        "cost": "Free",
                        "description": "Ancient temple dedicated to Hadimba Devi"
                    },
                    {
                        "time": "12:00",
                        "activity": "Lunch at Old Manali Cafe",
                        "duration": "1 hour",
                        "cost": "₹300-500",
                        "description": "Enjoy local Himachali cuisine"
                    },
                    {
                        "time": "15:00",
                        "activity": "Explore Vashisht Hot Springs",
                        "duration": "2 hours",
                        "cost": "Free",
                        "description": "Natural hot water springs with medicinal properties"
                    }
                ]
            },
            {
                "day": 2,
                "theme": "Adventure Sports",
                "activities": [
                    {
                        "time": "08:00",
                        "activity": "Paragliding at Solang Valley",
                        "duration": "3 hours",
                        "cost": "₹3000-4000",
                        "description": "Tandem paragliding with expert pilot"
                    },
                    {
                        "time": "14:00",
                        "activity": "Zorbing and Skiing",
                        "duration": "2 hours",
                        "cost": "₹1000-1500",
                        "description": "Adventure activities at Solang Valley"
                    }
                ]
            },
            {
                "day": 3,
                "theme": "Scenic Beauty",
                "activities": [
                    {
                        "time": "07:00",
                        "activity": "Trip to Rohtang Pass",
                        "duration": "6 hours",
                        "cost": "₹2000-3000",
                        "description": "Scenic mountain pass with snow views"
                    },
                    {
                        "time": "16:00",
                        "activity": "Shopping in Manali Market",
                        "duration": "2 hours",
                        "cost": "Variable",
                        "description": "Buy local handicrafts and souvenirs"
                    }
                ]
            }
        ],
        "total_estimated_cost": "₹8000-15000",
        "best_season": "March to June",
        "difficulty": "Moderate",
        "transport": "Local taxis and walking"
    },
    {
        "id": "itinerary_goa_beaches_001",
        "title": "4-Day Goa Beach Hopping",
        "duration": "4 days",
        "duration_days": 4,
        "destinations": ["Goa"],
        "category": "itinerary",
        "description": "A relaxing 4-day beach hopping tour covering the best beaches in Goa.",
        "days": [
            {
                "day": 1,
                "theme": "North Goa Exploration",
                "activities": [
                    {
                        "time": "10:00",
                        "activity": "Baga Beach Relaxation",
                        "duration": "3 hours",
                        "cost": "Free",
                        "description": "Relax on the famous Baga Beach"
                    },
                    {
                        "time": "15:00",
                        "activity": "Water Sports at Calangute",
                        "duration": "2 hours",
                        "cost": "₹1500-2500",
                        "description": "Jet skiing, banana boat ride, parasailing"
                    }
                ]
            },
            {
                "day": 2,
                "theme": "Heritage and Culture",
                "activities": [
                    {
                        "time": "09:00",
                        "activity": "Visit Old Goa Churches",
                        "duration": "3 hours",
                        "cost": "Free",
                        "description": "UNESCO World Heritage sites"
                    },
                    {
                        "time": "15:00",
                        "activity": "Panjim City Tour",
                        "duration": "2 hours",
                        "cost": "Free",
                        "description": "Explore the capital city"
                    }
                ]
            },
            {
                "day": 3,
                "theme": "South Goa Beaches",
                "activities": [
                    {
                        "time": "10:00",
                        "activity": "Palolem Beach",
                        "duration": "4 hours",
                        "cost": "Free",
                        "description": "Beautiful crescent-shaped beach"
                    },
                    {
                        "time": "16:00",
                        "activity": "Butterfly Beach",
                        "duration": "2 hours",
                        "cost": "Free",
                        "description": "Secluded beach accessible by boat"
                    }
                ]
            },
            {
                "day": 4,
                "theme": "Adventure and Nightlife",
                "activities": [
                    {
                        "time": "11:00",
                        "activity": "Dudhsagar Falls Trip",
                        "duration": "5 hours",
                        "cost": "₹2000-3000",
                        "description": "Magnificent waterfall on Goa-Karnataka border"
                    },
                    {
                        "time": "20:00",
                        "activity": "Beach Club Nightlife",
                        "duration": "3 hours",
                        "cost": "₹2000-4000",
                        "description": "Experience Goa's famous nightlife"
                    }
                ]
            }
        ],
        "total_estimated_cost": "₹10000-20000",
        "best_season": "November to February",
        "difficulty": "Easy",
        "transport": "Scooter rental or taxis"
    }
]

# Sample budget data
SAMPLE_BUDGET_DATA = [
    {
        "id": "budget_manali_001",
        "destination": "Manali",
        "category": "budget",
        "title": "Manali Budget Guide",
        "description": "Comprehensive budget breakdown for Manali trip",
        "min_cost": 2000,
        "max_cost": 4000,
        "avg_cost": 3000,
        "currency": "INR",
        "breakdown": {
            "accommodation": {
                "budget": "₹500-1000 per night (guesthouse)",
                "mid_range": "₹1500-3000 per night (3-star hotel)",
                "luxury": "₹4000+ per night (5-star hotel)"
            },
            "food": {
                "budget": "₹300-500 per day (local dhabas)",
                "mid_range": "₹800-1500 per day (restaurants)",
                "luxury": "₹2000+ per day (fine dining)"
            },
            "transport": {
                "local": "₹200-500 per day (auto/taxi)",
                "intercity": "₹1500-3000 (bus from Delhi)",
                "air": "₹4000-8000 (flight to Bhuntar)"
            },
            "activities": {
                "sightseeing": "Free or minimal cost",
                "adventure_sports": "₹3000-5000 per activity",
                "trekking": "₹1000-2000 per day with guide"
            }
        },
        "money_saving_tips": [
            "Visit during off-season (July-September) for better rates",
            "Stay in guesthouses instead of hotels",
            "Eat at local dhabas for authentic cheap food",
            "Use public transport for local travel",
            "Book activities in advance for discounts"
        ],
        "hidden_costs": [
            "Environmental fees for certain areas",
            "Guide charges for trekking",
            "Parking fees at popular spots",
            "Service charges at restaurants"
        ]
    },
    {
        "id": "budget_goa_001",
        "destination": "Goa",
        "category": "budget",
        "title": "Goa Budget Guide",
        "description": "Budget breakdown for Goa trip including beaches and nightlife",
        "min_cost": 1500,
        "max_cost": 3000,
        "avg_cost": 2250,
        "currency": "INR",
        "breakdown": {
            "accommodation": {
                "budget": "₹400-800 per night (beach huts)",
                "mid_range": "₹1500-3000 per night (guesthouses)",
                "luxury": "₹4000+ per night (resorts)"
            },
            "food": {
                "budget": "₹400-600 per day (beach shacks)",
                "mid_range": "₹1000-2000 per day (restaurants)",
                "luxury": "₹2500+ per day (fine dining)"
            },
            "transport": {
                "scooter_rental": "₹300-500 per day",
                "taxi": "₹800-1500 for full day",
                "bus": "₹20-100 per trip"
            },
            "activities": {
                "water_sports": "₹1500-3000 per session",
                "nightlife": "₹2000-5000 per night",
                "sightseeing": "Free or minimal cost"
            }
        },
        "money_saving_tips": [
            "Rent a scooter for local transport",
            "Eat at beach shacks instead of restaurants",
            "Visit during weekdays for better rates",
            "Look for happy hour deals",
            "Stay away from main beaches for cheaper accommodation"
        ]
    }
]

# Sample events and festivals
SAMPLE_EVENTS = [
    {
        "id": "event_kumbh_001",
        "name": "Kumbh Mela",
        "location": "Prayagraj (Allahabad)",
        "state": "Uttar Pradesh",
        "category": "religious_festival",
        "description": "The Kumbh Mela is a mass Hindu pilgrimage of faith in which Hindus gather to bathe in a sacred river.",
        "date": "January-March (every 12 years)",
        "duration": "48 days",
        "significance": "Largest peaceful gathering in the world",
        "activities": [
            "Holy bathing in Sangam",
            "Religious discourses",
            "Cultural performances",
            "Community kitchens"
        ],
        "best_time_to_visit": "Main bathing days",
        "crowd_level": "Extremely High",
        "facilities": ["Temporary camps", "Medical facilities", "Food stalls"],
        "travel_tips": [
            "Book accommodation well in advance",
            "Carry essentials as crowds can be overwhelming",
            "Follow safety guidelines",
            "Keep emergency contacts handy"
        ]
    },
    {
        "id": "event_pushkar_001",
        "name": "Pushkar Camel Fair",
        "location": "Pushkar",
        "state": "Rajasthan",
        "category": "cultural_festival",
        "description": "Annual five-day camel and livestock fair held in the town of Pushkar.",
        "date": "November",
        "duration": "5 days",
        "significance": "One of the largest camel fairs in the world",
        "activities": [
            "Camel trading",
            "Camel races",
            "Cultural performances",
            "Hot air balloon rides",
            "Traditional Rajasthani music and dance"
        ],
        "best_time_to_visit": "Peak days (2nd-4th day)",
        "crowd_level": "High",
        "facilities": ["Temporary camps", "Food stalls", "Shopping areas"],
        "travel_tips": [
            "Book accommodation 2-3 months in advance",
            "Carry warm clothing for evenings",
            "Bargain fairly while shopping",
            "Respect local customs and traditions"
        ]
    }
]

# Sample crafts and culture data
SAMPLE_CRAFTS_CULTURE = [
    {
        "id": "craft_rajasthan_001",
        "title": "Rajasthani Handicrafts",
        "category": "crafts",
        "region": "Rajasthan",
        "description": "Rajasthan is famous for its rich tradition of handicrafts, reflecting the vibrant culture and artistic skills of the people.",
        "crafts": [
            {
                "name": "Blue Pottery",
                "description": "Unique pottery made from quartz, not clay, with blue and white designs",
                "places_to_buy": ["Jaipur", "Jodhpur"],
                "price_range": "₹200-2000 depending on size"
            },
            {
                "name": "Rajasthani Miniatures",
                "description": "Intricate paintings depicting royal courts and mythological stories",
                "places_to_buy": ["Udaipur", "Bikaner"],
                "price_range": "₹500-10000 depending on complexity"
            },
            {
                "name": "Block Printing",
                "description": "Traditional textile printing using wooden blocks with natural dyes",
                "places_to_buy": ["Bagru", "Sanganer", "Barmer"],
                "price_range": "₹300-5000 for fabrics"
            }
        ],
        "cultural_significance": "These crafts represent centuries-old traditions passed down through generations",
        "best_places_to_shop": ["Jaipur markets", "Jodhpur bazaars", "Udaipur shops"],
        "shopping_tips": [
            "Bargain respectfully",
            "Check for authenticity",
            "Buy from government emporiums for genuine products",
            "Ask about the making process"
        ]
    },
    {
        "id": "culture_kerala_001",
        "title": "Kerala Culture and Arts",
        "category": "culture",
        "region": "Kerala",
        "description": "Kerala has a rich cultural heritage with classical art forms, festivals, and unique traditions.",
        "art_forms": [
            {
                "name": "Kathakali",
                "description": "Classical dance form with elaborate makeup and costumes",
                "performance_venues": ["Kochi Cultural Centre", "Thrissur"],
                "ticket_price": "₹200-1000"
            },
            {
                "name": "Mohiniyattam",
                "description": "Graceful classical dance form performed by women",
                "performance_venues": ["Thiruvananthapuram", "Kozhikode"],
                "ticket_price": "₹150-800"
            },
            {
                "name": "Theyyam",
                "description": "Ancient ritual dance form performed in temples",
                "performance_venues": ["North Kerala temples"],
                "ticket_price": "Usually free"
            }
        ],
        "festivals": [
            "Onam",
            "Vishu",
            "Thrissur Pooram",
            "Onam"
        ],
        "cultural_experiences": [
            "Watch Kathakali performance",
            "Experience Onam celebrations",
            "Visit Kerala Kalamandalam",
            "Try traditional Kerala cuisine"
        ]
    }
]


def get_sample_data(data_type: str = "all") -> Dict[str, List[Dict[str, Any]]]:
    """Get sample data for testing"""
    data = {}
    
    if data_type in ["all", "destinations"]:
        data["destinations"] = SAMPLE_DESTINATIONS
    
    if data_type in ["all", "safety"]:
        data["safety"] = SAMPLE_SAFETY_DATA
    
    if data_type in ["all", "itineraries"]:
        data["itineraries"] = SAMPLE_ITINERARIES
    
    if data_type in ["all", "budget"]:
        data["budget"] = SAMPLE_BUDGET_DATA
    
    if data_type in ["all", "events"]:
        data["events"] = SAMPLE_EVENTS
    
    if data_type in ["all", "crafts_culture"]:
        data["crafts_culture"] = SAMPLE_CRAFTS_CULTURE
    
    return data


def save_sample_data_to_file(filepath: str, data_type: str = "all"):
    """Save sample data to JSON file"""
    import json
    from pathlib import Path
    
    data = get_sample_data(data_type)
    
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # Save all sample data
    save_sample_data_to_file("tests/fixtures/sample_data.json", "all")
    print("Sample data saved to tests/fixtures/sample_data.json")
