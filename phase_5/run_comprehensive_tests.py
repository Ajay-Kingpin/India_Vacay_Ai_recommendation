#!/usr/bin/env python3
"""
Comprehensive Test Runner for All 5 Phases
Runs complete integration tests across the entire Wandering Wheels India project
"""

import asyncio
import sys
import json
from datetime import datetime
from pathlib import Path

# Add backend path to imports
sys.path.append(str(Path(__file__).parent / "backend"))

from app.phase_integration import get_phase_integration

async def main():
    """Main test runner"""
    print("🧪 COMPREHENSIVE PHASE INTEGRATION TESTS")
    print("=" * 60)
    print(f"📅 Started at: {datetime.now().isoformat()}")
    print()
    
    # Initialize phase integration
    integration = get_phase_integration()
    
    print("🔍 Running comprehensive tests across all 5 phases...")
    print()
    
    try:
        # Run comprehensive tests
        results = await integration.run_comprehensive_tests()
        
        # Display results
        print("📊 TEST RESULTS:")
        print("-" * 40)
        print(results["summary"])
        print("-" * 40)
        print()
        
        # Display detailed results
        print("📋 DETAILED RESULTS:")
        for phase_name, result in results["test_results"].items():
            status = result.get("status", "unknown").upper()
            print(f"\n🏷️  {phase_name.upper()}")
            print(f"   Status: {status}")
            if "summary" in result:
                print(f"   Summary: {result['summary']}")
            
            # Show sub-results
            for key, value in result.items():
                if key not in ["status", "summary"]:
                    if isinstance(value, dict):
                        for sub_key, sub_value in value.items():
                            if isinstance(sub_value, dict):
                                status_icon = "✅" if sub_value.get("exists", False) or sub_value.get("available", False) else "❌"
                                print(f"   {sub_key}: {status_icon} {sub_value}")
                            else:
                                print(f"   {key}: {value}")
                    else:
                        print(f"   {key}: {value}")
        
        # Overall assessment
        overall = results["overall_status"]
        print(f"\n🎯 OVERALL ASSESSMENT:")
        print(f"   Status: {overall['status'].upper()}")
        print(f"   Success Rate: {overall['success_rate']*100:.1f}%")
        print(f"   Tests Passed: {overall['passed_tests']}/{overall['total_tests']}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if overall['status'] == 'passed':
            print("   ✅ All phases are properly integrated and functional!")
            print("   🚀 System is ready for production deployment")
        elif overall['status'] == 'partial':
            print("   ⚠️  Some components need attention")
            print("   🔧 Review failed components and fix issues")
        else:
            print("   ❌ Critical issues found")
            print("   🚨 Immediate attention required")
        
        # Save results to file
        results_file = Path(__file__).parent / "test_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {results_file}")
        
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        sys.exit(1)
    
    print(f"\n✅ Tests completed at: {datetime.now().isoformat()}")

if __name__ == "__main__":
    asyncio.run(main())
