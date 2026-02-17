#!/usr/bin/env python3
"""
Phase 5 Integration Test
Tests the current Phase 5 implementation
"""

import asyncio
import sys
import json
from datetime import datetime
from pathlib import Path

# Add backend path to imports
sys.path.append(str(Path(__file__).parent / "backend"))

from app.llm_integration import get_llm_integration

async def test_phase_5():
    """Test Phase 5 components"""
    print("🧪 PHASE 5 INTEGRATION TEST")
    print("=" * 50)
    print(f"📅 Started at: {datetime.now().isoformat()}")
    print()
    
    results = {}
    
    # Test LLM Integration
    print("🤖 Testing LLM Integration...")
    llm_service = get_llm_integration()
    
    if llm_service:
        try:
            # Test LLM health
            llm_health = await llm_service.health_check()
            results["llm_health"] = llm_health
            
            # Test LLM response generation
            test_query = "What are the best destinations in India for heritage tourism?"
            llm_response = await llm_service.generate_response(test_query, "", {"interests": "heritage"})
            
            results["llm_response"] = {
                "success": llm_response.get("success", False),
                "response_length": len(llm_response.get("response", "")),
                "has_content": len(llm_response.get("response", "")) > 0
            }
            
            print(f"   ✅ LLM Health: {llm_health.get('status', 'unknown')}")
            print(f"   ✅ LLM Response: {llm_response.get('success', False)} ({len(llm_response.get('response', ''))} chars)")
            
        except Exception as e:
            results["llm_health"] = {"status": "error", "error": str(e)}
            results["llm_response"] = {"success": False, "error": str(e)}
            print(f"   ❌ LLM Error: {e}")
    else:
        results["llm_health"] = {"status": "not_available"}
        results["llm_response"] = {"success": False, "error": "LLM service not available"}
        print("   ❌ LLM Service: Not available")
    
    # Test Frontend Components
    print("\n🌐 Testing Frontend Components...")
    phase_5_frontend = Path(__file__).parent / "frontend"
    frontend_files = ["index.html", "style.css", "script.js"]
    
    frontend_status = {}
    for frontend_file in frontend_files:
        full_path = phase_5_frontend / frontend_file
        exists = full_path.exists()
        frontend_status[frontend_file] = exists
        status_icon = "✅" if exists else "❌"
        print(f"   {frontend_file}: {status_icon}")
    
    results["frontend"] = frontend_status
    
    # Test Backend Components
    print("\n⚙️ Testing Backend Components...")
    phase_5_backend = Path(__file__).parent / "backend"
    backend_files = ["app/main_simple.py", "app/llm_integration.py", "app/phase_integration.py"]
    
    backend_status = {}
    for backend_file in backend_files:
        full_path = phase_5_backend / backend_file
        exists = full_path.exists()
        backend_status[backend_file] = exists
        status_icon = "✅" if exists else "❌"
        print(f"   {backend_file}: {status_icon}")
    
    results["backend"] = backend_status
    
    # Overall Assessment
    print("\n📊 OVERALL ASSESSMENT:")
    all_frontend_exist = all(frontend_status.values())
    all_backend_exist = all(backend_status.values())
    llm_working = results.get("llm_response", {}).get("success", False)
    
    overall_status = "passed" if all_frontend_exist and all_backend_exist and llm_working else "partial"
    
    print(f"   Frontend: {'✅ Complete' if all_frontend_exist else '❌ Incomplete'}")
    print(f"   Backend: {'✅ Complete' if all_backend_exist else '❌ Incomplete'}")
    print(f"   LLM: {'✅ Working' if llm_working else '❌ Not Working'}")
    print(f"   Overall: {overall_status.upper()}")
    
    # Save results
    test_results = {
        "phase_5": {
            "status": overall_status,
            "components": results,
            "timestamp": datetime.now().isoformat()
        }
    }
    
    results_file = Path(__file__).parent / "phase_5_test_results.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(test_results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {results_file}")
    print(f"\n✅ Phase 5 Integration Test completed at: {datetime.now().isoformat()}")
    
    return overall_status == "passed"

if __name__ == "__main__":
    success = asyncio.run(test_phase_5())
    sys.exit(0 if success else 1)
