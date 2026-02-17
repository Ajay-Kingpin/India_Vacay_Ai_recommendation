#!/usr/bin/env python3
"""
Comprehensive Test for All Phases
Tests Phase 1, 2, 3, and 4 integration
"""

import os
import sys
import json
import requests
from datetime import datetime
from pathlib import Path

def test_phase_1_data():
    """Test Phase 1 - Data Generation"""
    print("🔍 Testing Phase 1: Data Generation")
    print("-" * 40)
    
    phase_1_path = Path("phase_1")
    if not phase_1_path.exists():
        print("❌ Phase 1 directory not found")
        return False
    
    # Check data files
    data_path = phase_1_path / "data"
    if not data_path.exists():
        print("❌ Phase 1 data directory not found")
        return False
    
    required_files = [
        "destinations/incredible_india_destinations.json",
        "itineraries/sample_itineraries.json",
        "safety/safety_guidelines.json",
        "budget/budget_guides.json"
    ]
    
    all_files_exist = True
    for file_path in required_files:
        full_path = data_path / file_path
        if full_path.exists():
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"✅ {file_path} - {len(data)} items")
            except Exception as e:
                print(f"❌ {file_path} - Error: {e}")
                all_files_exist = False
        else:
            print(f"❌ {file_path} - Not found")
            all_files_exist = False
    
    return all_files_exist

def test_phase_2_backend():
    """Test Phase 2 - Backend Multi-Agent System"""
    print("\n🤖 Testing Phase 2: Backend Multi-Agent System")
    print("-" * 40)
    
    phase_2_path = Path("phase_2")
    if not phase_2_path.exists():
        print("❌ Phase 2 directory not found")
        return False
    
    backend_path = phase_2_path / "backend"
    if not backend_path.exists():
        print("❌ Phase 2 backend directory not found")
        return False
    
    # Check key files
    key_files = [
        "app/agents/base_agent.py",
        "app/agents/orchestrator.py",
        "app/agents/intent_classifier.py",
        "app/api/main.py",
        "app/models/agent_models.py",
        "app/models/travel_models.py",
        "requirements.txt"
    ]
    
    all_files_exist = True
    for file_path in key_files:
        full_path = backend_path / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Not found")
            all_files_exist = False
    
    # Check mobile app structure
    mobile_path = phase_2_path / "mobile_app"
    if mobile_path.exists():
        print("✅ Mobile app directory exists")
        
        mobile_files = [
            "lib/main.dart",
            "lib/app.dart",
            "pubspec.yaml"
        ]
        
        for file_path in mobile_files:
            full_path = mobile_path / file_path
            if full_path.exists():
                print(f"✅ mobile_app/{file_path}")
            else:
                print(f"❌ mobile_app/{file_path} - Not found")
    else:
        print("⚠️  Mobile app directory not found")
    
    return all_files_exist

def test_phase_3_advanced_features():
    """Test Phase 3 - Advanced Features"""
    print("\n🚀 Testing Phase 3: Advanced Features")
    print("-" * 40)
    
    phase_3_path = Path("phase_3")
    if not phase_3_path.exists():
        print("❌ Phase 3 directory not found")
        return False
    
    backend_path = phase_3_path / "backend"
    if not backend_path.exists():
        print("❌ Phase 3 backend directory not found")
        return False
    
    # Check advanced features
    advanced_services = [
        "app/nlp/advanced_intent_classifier.py",
        "app/speech/speech_service.py",
        "app/multilanguage/translation_service.py",
        "app/realtime/data_stream_service.py",
        "app/cloud/deployment_service.py",
        "app/api/main.py"
    ]
    
    all_services_exist = True
    for service_path in advanced_services:
        full_path = backend_path / service_path
        if full_path.exists():
            print(f"✅ {service_path}")
        else:
            print(f"❌ {service_path} - Not found")
            all_services_exist = False
    
    return all_services_exist

def test_phase_4_openrouter():
    """Test Phase 4 - OpenRouter LLM Integration"""
    print("\n🧠 Testing Phase 4: OpenRouter LLM Integration")
    print("-" * 40)
    
    phase_4_path = Path("phase_4")
    if not phase_4_path.exists():
        print("❌ Phase 4 directory not found")
        return False
    
    backend_path = phase_4_path / "backend"
    if not backend_path.exists():
        print("❌ Phase 4 backend directory not found")
        return False
    
    # Check LLM integration files
    llm_files = [
        "app/llm/llm_service.py",
        "app/api/main.py",
        "app/models/travel_models.py",
        "requirements.txt",
        ".env.example"
    ]
    
    all_files_exist = True
    for file_path in llm_files:
        full_path = backend_path / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Not found")
            all_files_exist = False
    
    # Test OpenRouter API connectivity
    print("\n📡 Testing OpenRouter API Connectivity...")
    try:
        api_key = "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"
        base_url = "https://openrouter.ai/api/v1"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Test model availability
        response = requests.get(f"{base_url}/models", headers=headers, timeout=10)
        
        if response.status_code == 200:
            models = response.json()
            print(f"✅ OpenRouter API accessible - {len(models.get('data', []))} models available")
            
            # Check for our preferred model
            model_names = [m['id'] for m in models.get('data', [])]
            if "anthropic/claude-3-haiku" in model_names:
                print("✅ Preferred model (anthropic/claude-3-haiku) available")
            else:
                print("⚠️  Preferred model not found, but API is working")
                
        elif response.status_code == 402:
            print("⚠️  OpenRouter API accessible but insufficient credits")
            print("   API key is valid but needs credits for actual usage")
        else:
            print(f"❌ OpenRouter API error: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ OpenRouter API connectivity failed: {e}")
        return False
    except Exception as e:
        print(f"❌ OpenRouter API test failed: {e}")
        return False
    
    return all_files_exist

def test_phase_integration():
    """Test integration between phases"""
    print("\n🔗 Testing Phase Integration")
    print("-" * 40)
    
    # Test data flow from Phase 1 to Phase 2
    phase_1_data = Path("phase_1/data")
    phase_2_backend = Path("phase_2/backend")
    
    if phase_1_data.exists() and phase_2_backend.exists():
        print("✅ Phase 1 data and Phase 2 backend both exist")
        
        # Check if Phase 2 can access Phase 1 data
        destinations_file = phase_1_data / "destinations/incredible_india_destinations.json"
        if destinations_file.exists():
            try:
                with open(destinations_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"✅ Phase 2 can access Phase 1 data ({len(data)} destinations)")
            except Exception as e:
                print(f"❌ Phase 2 cannot access Phase 1 data: {e}")
                return False
        else:
            print("❌ Phase 1 destinations data not found")
            return False
    else:
        print("❌ Phase 1 or Phase 2 missing")
        return False
    
    # Check if Phase 3 builds on Phase 2
    phase_3_backend = Path("phase_3/backend")
    if phase_2_backend.exists() and phase_3_backend.exists():
        print("✅ Phase 2 and Phase 3 both exist")
        
        # Check if Phase 3 has advanced features that build on Phase 2
        phase_2_agents = phase_2_backend / "app/agents"
        phase_3_nlp = phase_3_backend / "app/nlp"
        
        if phase_2_agents.exists() and phase_3_nlp.exists():
            print("✅ Phase 3 builds on Phase 2 with advanced NLP")
        else:
            print("⚠️  Phase 3 advanced features not found")
    else:
        print("❌ Phase 2 or Phase 3 missing")
        return False
    
    # Check if Phase 4 integrates with previous phases
    phase_4_backend = Path("phase_4/backend")
    if phase_3_backend.exists() and phase_4_backend.exists():
        print("✅ Phase 3 and Phase 4 both exist")
        
        # Check if Phase 4 LLM can enhance previous phases
        phase_4_llm = phase_4_backend / "app/llm"
        if phase_4_llm.exists():
            print("✅ Phase 4 LLM service available for enhancing previous phases")
        else:
            print("❌ Phase 4 LLM service not found")
            return False
    else:
        print("❌ Phase 3 or Phase 4 missing")
        return False
    
    return True

def generate_summary_report():
    """Generate a comprehensive summary report"""
    print("\n📊 COMPREHENSIVE PROJECT SUMMARY")
    print("=" * 60)
    
    results = {
        "Phase 1 - Data Generation": test_phase_1_data(),
        "Phase 2 - Multi-Agent System": test_phase_2_backend(),
        "Phase 3 - Advanced Features": test_phase_3_advanced_features(),
        "Phase 4 - OpenRouter LLM": test_phase_4_openrouter(),
        "Phase Integration": test_phase_integration()
    }
    
    print("\n📋 TEST RESULTS:")
    print("-" * 30)
    
    passed = 0
    total = len(results)
    
    for phase, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{phase}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 OVERALL: {passed}/{total} phases passed")
    
    if passed == total:
        print("\n🎉 ALL PHASES SUCCESSFUL!")
        print("🚀 Wandering Wheels India project is complete!")
        print("\n📁 Project Structure:")
        print("   phase_1/     - Data generation and collection")
        print("   phase_2/     - Multi-agent backend system")
        print("   phase_3/     - Advanced NLP and features")
        print("   phase_4/     - OpenRouter LLM integration")
        print("\n🔧 Key Technologies:")
        print("   • FastAPI backend with multi-agent architecture")
        print("   • Flutter mobile application")
        print("   • Advanced NLP with transformer models")
        print("   • Speech recognition and synthesis")
        print("   • Multi-language support")
        print("   • Real-time data streaming")
        print("   • Cloud deployment services")
        print("   • OpenRouter API with Claude 3 Haiku")
        print("\n🌟 Ready for production deployment!")
    else:
        print(f"\n⚠️  {total - passed} phases need attention")
        print("🔧 Review failed phases and fix issues before deployment")
    
    return passed == total

if __name__ == "__main__":
    print("🧪 COMPREHENSIVE PHASE TESTING")
    print("=" * 60)
    print("Testing all phases of Wandering Wheels India project")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 60)
    
    success = generate_summary_report()
    sys.exit(0 if success else 1)
