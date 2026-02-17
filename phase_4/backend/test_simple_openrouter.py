#!/usr/bin/env python3
"""
Simple OpenRouter API Test - Direct API call without complex dependencies
"""

import requests
import json
import os
from datetime import datetime

def test_openrouter_direct():
    """Test OpenRouter API directly with requests"""
    print("🚀 Testing OpenRouter API Directly")
    print("=" * 50)
    
    # API configuration
    api_key = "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"
    base_url = "https://openrouter.ai/api/v1"
    model = "anthropic/claude-3-haiku"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Test 1: Simple chat completion
    print("📝 Test 1: Simple Chat Completion")
    data = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are an expert travel advisor for India. Provide helpful, accurate, and detailed travel recommendations."
            },
            {
                "role": "user",
                "content": "Hello! Can you help me with travel recommendations for India?"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
    
    try:
        response = requests.post(f"{base_url}/chat/completions", headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print(f"✅ API Response: {content[:100]}...")
                print(f"Model: {result.get('model', 'Unknown')}")
                print(f"Usage: {result.get('usage', {})}")
            else:
                print("❌ No choices in response")
                return False
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False
    
    # Test 2: Travel destination recommendation
    print("\n🏝️  Test 2: Travel Destination Recommendation")
    travel_prompt = """
    Based on the following preferences, recommend 3 amazing destinations in India:

    User Preferences:
    - interests: heritage, culture, temples
    - climate: winter
    - budget: ₹10,000 per day
    - duration: 5 days
    - group_size: 2 people

    Please provide recommendations in JSON format with name, state, description, and best_time_to_visit for each destination.
    """
    
    data = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are an expert travel advisor for India. Provide recommendations in valid JSON format."
            },
            {
                "role": "user",
                "content": travel_prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 800
    }
    
    try:
        response = requests.post(f"{base_url}/chat/completions", headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print(f"✅ Travel Recommendation Response:")
                print(f"{content[:200]}...")
                
                # Try to parse as JSON
                try:
                    # Look for JSON in the response
                    start_idx = content.find('{')
                    end_idx = content.rfind('}') + 1
                    if start_idx != -1 and end_idx != -1:
                        json_str = content[start_idx:end_idx]
                        parsed = json.loads(json_str)
                        print(f"✅ Successfully parsed JSON with {len(parsed.get('recommendations', []))} recommendations")
                    else:
                        print("⚠️  Could not find JSON in response")
                except json.JSONDecodeError:
                    print("⚠️  Response is not valid JSON")
                    
            else:
                print("❌ No choices in response")
                return False
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False
    
    # Test 3: Model availability
    print("\n🤖 Test 3: Model Availability")
    try:
        response = requests.get(f"{base_url}/models", headers=headers)
        
        if response.status_code == 200:
            models = response.json()
            print(f"✅ Available models: {len(models.get('data', []))}")
            
            # Check if our model is available
            model_names = [m['id'] for m in models.get('data', [])]
            if model in model_names:
                print(f"✅ Model '{model}' is available")
            else:
                print(f"⚠️  Model '{model}' not found. Available models include:")
                for m in model_names[:5]:
                    print(f"   - {m}")
        else:
            print(f"❌ Failed to get models: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Model check failed: {e}")
    
    print("\n🎉 OpenRouter API Test Completed Successfully!")
    print("=" * 50)
    print("✅ API key is working")
    print("✅ Model is responding")
    print("✅ Travel recommendations working")
    print("✅ Ready for integration!")
    
    return True

if __name__ == "__main__":
    success = test_openrouter_direct()
    if success:
        print("\n🚀 OpenRouter integration is ready!")
    else:
        print("\n❌ OpenRouter integration needs attention.")
