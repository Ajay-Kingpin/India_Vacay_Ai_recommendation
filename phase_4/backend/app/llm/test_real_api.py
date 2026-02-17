#!/usr/bin/env python3
"""
Real OpenRouter API Test Script
Tests the actual LLM service with real API calls (no mocking)
"""

import asyncio
import os
import sys
import json
from datetime import datetime

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.llm.llm_service import LLMService


async def test_real_openrouter_api():
    """Test the real OpenRouter API with actual calls"""
    print("🚀 Starting Real OpenRouter API Test")
    print("=" * 50)
    
    # Set environment variables
    os.environ["OPENROUTER_API_KEY"] = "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"
    os.environ["OPENROUTER_BASE_URL"] = "https://openrouter.ai/api/v1"
    os.environ["OPENROUTER_MODEL"] = "anthropic/claude-3-haiku"
    
    # Initialize LLM service
    llm_service = LLMService()
    
    try:
        print("📡 Initializing OpenRouter LLM Service...")
        await llm_service.initialize()
        print("✅ LLM Service initialized successfully")
        
        # Test 1: Health Check
        print("\n🔍 Test 1: Health Check")
        health = await llm_service.health_check()
        print(f"Status: {health['status']}")
        print(f"Model: {health['model']}")
        print(f"Provider: {health['provider']}")
        print(f"API Key Configured: {health['api_key_configured']}")
        assert health['status'] == 'healthy', "Health check failed"
        print("✅ Health check passed")
        
        # Test 2: Destination Recommendations
        print("\n🏝️  Test 2: Destination Recommendations")
        destination_result = await llm_service.get_destination_recommendations(
            preferences={
                "interests": "heritage",
                "climate": "winter",
                "activities": "sightseeing",
                "budget_type": "moderate"
            },
            budget=15000,
            duration=7,
            group_size=2
        )
        
        print(f"Success: {destination_result['success']}")
        if destination_result['success']:
            print(f"Number of recommendations: {len(destination_result['recommendations'])}")
            for i, rec in enumerate(destination_result['recommendations'][:2], 1):
                print(f"  {i}. {rec.get('name', 'Unknown')}")
                print(f"     {rec.get('description', 'No description')[:100]}...")
        else:
            print(f"Fallback used: {destination_result.get('fallback', False)}")
        
        assert destination_result['success'], "Destination recommendations failed"
        print("✅ Destination recommendations passed")
        
        # Test 3: Itinerary Recommendations
        print("\n📅 Test 3: Itinerary Recommendations")
        itinerary_result = await llm_service.get_itinerary_recommendations(
            destination="Jaipur, Rajasthan",
            duration=5,
            preferences={
                "interests": "heritage",
                "pace": "relaxed",
                "budget_type": "moderate"
            },
            budget=25000
        )
        
        print(f"Success: {itinerary_result['success']}")
        if itinerary_result['success']:
            print(f"Destination: {itinerary_result['destination']}")
            print(f"Duration: {itinerary_result['duration']} days")
            if 'overview' in itinerary_result['itinerary']:
                print(f"Overview: {itinerary_result['itinerary']['overview'][:100]}...")
            if 'days' in itinerary_result['itinerary']:
                print(f"Number of days planned: {len(itinerary_result['itinerary']['days'])}")
        else:
            print(f"Fallback used: {itinerary_result.get('fallback', False)}")
        
        assert itinerary_result['success'], "Itinerary recommendations failed"
        print("✅ Itinerary recommendations passed")
        
        # Test 4: Safety Recommendations
        print("\n🛡️  Test 4: Safety Recommendations")
        safety_result = await llm_service.get_safety_recommendations(
            destination="Jaipur, Rajasthan",
            travel_type="solo",
            duration=5
        )
        
        print(f"Success: {safety_result['success']}")
        if safety_result['success']:
            print(f"Destination: {safety_result['destination']}")
            print(f"Travel Type: {safety_result['travel_type']}")
            if 'overall_safety_rating' in safety_result['safety_info']:
                print(f"Safety Rating: {safety_result['safety_info']['overall_safety_rating']}")
            if 'emergency_contacts' in safety_result['safety_info']:
                print(f"Emergency Contacts: {list(safety_result['safety_info']['emergency_contacts'].keys())}")
        else:
            print(f"Fallback used: {safety_result.get('fallback', False)}")
        
        assert safety_result['success'], "Safety recommendations failed"
        print("✅ Safety recommendations passed")
        
        # Test 5: Budget Recommendations
        print("\n💰 Test 5: Budget Recommendations")
        budget_result = await llm_service.get_budget_recommendations(
            destination="Jaipur, Rajasthan",
            duration=5,
            travel_style="mid-range",
            group_size=2
        )
        
        print(f"Success: {budget_result['success']}")
        if budget_result['success']:
            print(f"Destination: {budget_result['destination']}")
            print(f"Duration: {budget_result['duration']} days")
            print(f"Travel Style: {budget_result['travel_style']}")
            print(f"Group Size: {budget_result['group_size']}")
            if 'total_estimated_cost' in budget_result['budget_info']:
                print(f"Total Cost: {budget_result['budget_info']['total_estimated_cost']}")
        else:
            print(f"Fallback used: {budget_result.get('fallback', False)}")
        
        assert budget_result['success'], "Budget recommendations failed"
        print("✅ Budget recommendations passed")
        
        # Test 6: Complex Query
        print("\n🧠 Test 6: Complex Query Test")
        complex_result = await llm_service.get_destination_recommendations(
            preferences={
                "interests": "adventure, wildlife photography, cultural immersion",
                "climate": "winter",
                "difficulty": "moderate",
                "accommodation": "eco-friendly",
                "transportation": "public_transport"
            },
            budget=20000,
            duration=10,
            group_size=3
        )
        
        print(f"Success: {complex_result['success']}")
        print(f"Number of recommendations: {len(complex_result['recommendations'])}")
        assert complex_result['success'], "Complex query failed"
        print("✅ Complex query passed")
        
        print("\n🎉 ALL TESTS PASSED!")
        print("=" * 50)
        print("✅ OpenRouter API is working correctly")
        print("✅ All LLM services are functional")
        print("✅ Real API calls successful")
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        if hasattr(llm_service, 'client') and llm_service.client:
            print("\n🧹 Cleaning up...")
            llm_service.client = None
            llm_service._initialized = False


async def test_api_endpoints():
    """Test the actual API endpoints with real LLM calls"""
    print("\n🌐 Testing API Endpoints with Real LLM")
    print("=" * 50)
    
    try:
        import httpx
        
        # Start the API server in background (assuming it's already running)
        base_url = "http://localhost:8080"
        
        async with httpx.AsyncClient() as client:
            # Test health endpoint
            print("🔍 Testing /api/llm/health")
            response = await client.get(f"{base_url}/api/llm/health")
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Health endpoint working - Status: {health_data.get('status')}")
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                return False
            
            # Test destination recommendations
            print("\n🏝️  Testing /api/llm/destinations/recommend")
            response = await client.post(
                f"{base_url}/api/llm/destinations/recommend",
                json={
                    "preferences": {"interests": "heritage", "climate": "winter"},
                    "budget": 10000,
                    "duration": 5,
                    "group_size": 2
                }
            )
            if response.status_code == 200:
                dest_data = response.json()
                print(f"✅ Destination endpoint working - Success: {dest_data.get('success')}")
                print(f"   Recommendations: {len(dest_data.get('recommendations', []))}")
            else:
                print(f"❌ Destination endpoint failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
            
            # Test models endpoint
            print("\n🤖 Testing /api/llm/models")
            response = await client.get(f"{base_url}/api/llm/models")
            if response.status_code == 200:
                models_data = response.json()
                print(f"✅ Models endpoint working - Provider: {models_data.get('provider')}")
                print(f"   Model: {models_data.get('current_model')}")
            else:
                print(f"❌ Models endpoint failed: {response.status_code}")
                return False
        
        print("\n✅ All API endpoints working with real LLM!")
        return True
        
    except Exception as e:
        print(f"\n❌ API endpoint test failed: {e}")
        return False


async def main():
    """Main test function"""
    print("🧪 COMPREHENSIVE OPENROUTER API TEST")
    print("=" * 60)
    print("Testing real OpenRouter API integration")
    print("API Key: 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")
    print("Model: anthropic/claude-3-haiku")
    print("=" * 60)
    
    # Test 1: Direct LLM service
    llm_success = await test_real_openrouter_api()
    
    # Test 2: API endpoints (if server is running)
    api_success = await test_api_endpoints()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"LLM Service Test: {'✅ PASSED' if llm_success else '❌ FAILED'}")
    print(f"API Endpoints Test: {'✅ PASSED' if api_success else '❌ FAILED'}")
    
    if llm_success and api_success:
        print("\n🎉 ALL TESTS PASSED!")
        print("🚀 OpenRouter integration is ready for production!")
    else:
        print("\n⚠️  Some tests failed. Check the logs above.")
    
    return llm_success and api_success


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
