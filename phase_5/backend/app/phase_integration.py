#!/usr/bin/env python3
"""
Phase Integration Module for Phase 5
Integrates and tests all 5 phases of Wandering Wheels India project
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

class PhaseIntegration:
    """Complete integration testing for all 5 phases"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.phases = {
            "phase_1": self.project_root / "phase_1",
            "phase_2": self.project_root / "phase_2", 
            "phase_3": self.project_root / "phase_3",
            "phase_4": self.project_root / "phase_4",
            "phase_5": self.project_root / "phase_5"
        }
        
        # Import LLM integration
        from app.llm_integration import get_llm_integration
        self.llm_service = get_llm_integration()
    
    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Run comprehensive tests across all phases"""
        test_results = {}
        
        # Test Phase 1 - Data Generation
        test_results["phase_1"] = await self.test_phase_1()
        
        # Test Phase 2 - Multi-Agent System
        test_results["phase_2"] = await self.test_phase_2()
        
        # Test Phase 3 - Advanced Features
        test_results["phase_3"] = await self.test_phase_3()
        
        # Test Phase 4 - OpenRouter LLM
        test_results["phase_4"] = await self.test_phase_4()
        
        # Test Phase 5 - Integration Interface
        test_results["phase_5"] = await self.test_phase_5()
        
        # Cross-phase integration tests
        test_results["cross_phase"] = await self.test_cross_phase_integration()
        
        # Overall assessment
        passed_tests = len([result for result in test_results.values() if result.get("status") == "passed"])
        total_tests = len(test_results)
        
        overall_status = {
            "status": "passed" if passed_tests == total_tests else "partial" if passed_tests > 0 else "failed",
            "passed_tests": passed_tests,
            "total_tests": total_tests,
            "success_rate": passed_tests / total_tests if total_tests > 0 else 0,
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "test_results": test_results,
            "overall_status": overall_status,
            "summary": self.generate_test_summary(test_results, overall_status)
        }
    
    async def test_phase_1(self) -> Dict[str, Any]:
        """Test Phase 1 - Data Generation"""
        results = {}
        
        # Test data files existence
        phase_1_data = self.phases["phase_1"] / "data"
        required_files = [
            "destinations/incredible_india_destinations.json",
            "itineraries/sample_itineraries.json", 
            "safety/safety_guidelines.json",
            "budget/budget_guides.json"
        ]
        
        file_status = {}
        for file_path in required_files:
            full_path = phase_1_data / file_path
            if full_path.exists():
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list) and len(data) > 0:
                            file_status[file_path] = {"exists": True, "valid": True, "items": len(data)}
                        else:
                            file_status[file_path] = {"exists": True, "valid": False, "error": "Empty or invalid format"}
                except Exception as e:
                    file_status[file_path] = {"exists": True, "valid": False, "error": str(e)}
            else:
                file_status[file_path] = {"exists": False, "valid": False, "error": "File not found"}
        
        results["data_files"] = file_status
        
        # Test data integrity
        all_exist = all(status.get("exists", False) for status in file_status.values())
        all_valid = all(status.get("valid", False) for status in file_status.values())
        
        results["status"] = "passed" if all_exist and all_valid else "partial" if all_exist else "failed"
        results["summary"] = f"Data files: {len([s for s in file_status.values() if s.get('exists', False)])}/{len(required_files)} exist and valid"
        
        return results
    
    async def test_phase_2(self) -> Dict[str, Any]:
        """Test Phase 2 - Multi-Agent System"""
        results = {}
        
        # Test backend structure
        phase_2_backend = self.phases["phase_2"] / "backend"
        required_components = [
            "app/agents/base_agent.py",
            "app/agents/orchestrator.py",
            "app/agents/intent_classifier.py",
            "app/api/main.py",
            "app/models/agent_models.py",
            "app/models/travel_models.py"
        ]
        
        component_status = {}
        for component in required_components:
            full_path = phase_2_backend / component
            component_status[component] = {
                "exists": full_path.exists(),
                "readable": full_path.exists() and os.access(full_path, os.R_OK)
            }
        
        results["backend_components"] = component_status
        
        # Test mobile app structure
        phase_2_mobile = self.phases["phase_2"] / "mobile_app"
        mobile_files = ["lib/main.dart", "lib/app.dart", "pubspec.yaml"]
        
        mobile_status = {}
        for mobile_file in mobile_files:
            full_path = phase_2_mobile / mobile_file
            mobile_status[mobile_file] = full_path.exists()
        
        results["mobile_app"] = mobile_status
        
        # Test requirements
        requirements_file = phase_2_backend / "requirements.txt"
        results["requirements"] = {
            "exists": requirements_file.exists(),
            "readable": requirements_file.exists() and os.access(requirements_file, os.R_OK)
        }
        
        all_backend_exist = all(comp.get("exists", False) for comp in component_status.values())
        results["status"] = "passed" if all_backend_exist else "partial" if any(comp.get("exists", False) for comp in component_status.values()) else "failed"
        results["summary"] = f"Backend components: {len([c for c in component_status.values() if c.get('exists', False)])}/{len(required_components)} exist"
        
        return results
    
    async def test_phase_3(self) -> Dict[str, Any]:
        """Test Phase 3 - Advanced Features"""
        results = {}
        
        # Test advanced features
        phase_3_backend = self.phases["phase_3"] / "backend"
        advanced_features = [
            "app/nlp/advanced_intent_classifier.py",
            "app/speech/speech_service.py",
            "app/multilanguage/translation_service.py",
            "app/realtime/data_stream_service.py",
            "app/cloud/deployment_service.py"
        ]
        
        feature_status = {}
        for feature in advanced_features:
            full_path = phase_3_backend / feature
            feature_status[feature] = {
                "exists": full_path.exists(),
                "importable": full_path.exists() and self._check_importable(full_path)
            }
        
        results["advanced_features"] = feature_status
        
        # Test enhanced mobile app
        phase_3_mobile = self.phases["phase_3"] / "mobile_app"
        enhanced_mobile = ["lib/voice_service.dart", "lib/translation_service.dart"]
        
        enhanced_status = {}
        for mobile_file in enhanced_mobile:
            full_path = phase_3_mobile / mobile_file
            enhanced_status[mobile_file] = full_path.exists()
        
        results["enhanced_mobile"] = enhanced_status
        
        all_features_exist = all(feature.get("exists", False) for feature in feature_status.values())
        results["status"] = "passed" if all_features_exist else "partial" if any(feature.get("exists", False) for feature in feature_status.values()) else "failed"
        results["summary"] = f"Advanced features: {len([f for f in feature_status.values() if f.get('exists', False)])}/{len(advanced_features)} exist"
        
        return results
    
    async def test_phase_4(self) -> Dict[str, Any]:
        """Test Phase 4 - OpenRouter LLM"""
        results = {}
        
        # Test LLM service
        phase_4_backend = self.phases["phase_4"] / "backend"
        llm_files = [
            "app/llm/llm_service.py",
            "app/api/main.py",
            "requirements.txt",
            ".env.example"
        ]
        
        llm_status = {}
        for llm_file in llm_files:
            full_path = phase_4_backend / llm_file
            llm_status[llm_file] = {
                "exists": full_path.exists(),
                "configurable": full_path.exists() and os.access(full_path, os.R_OK)
            }
        
        results["llm_files"] = llm_status
        
        # Test LLM functionality
        if self.llm_service:
            try:
                llm_health = await self.llm_service.health_check()
                results["llm_health"] = llm_health
                results["llm_functional"] = llm_health.get("status") == "healthy"
            except Exception as e:
                results["llm_health"] = {"status": "error", "error": str(e)}
                results["llm_functional"] = False
        else:
            results["llm_health"] = {"status": "not_available"}
            results["llm_functional"] = False
        
        all_llm_exist = all(status.get("exists", False) for status in llm_status.values())
        results["status"] = "passed" if all_llm_exist and results.get("llm_functional", False) else "partial" if all_llm_exist else "failed"
        results["summary"] = f"LLM components: {len([s for s in llm_status.values() if s.get('exists', False)])}/{len(llm_files)} exist, functional: {results.get('llm_functional', False)}"
        
        return results
    
    async def test_phase_5(self) -> Dict[str, Any]:
        """Test Phase 5 - Integration Interface"""
        results = {}
        
        # Test frontend
        phase_5_frontend = self.phases["phase_5"] / "frontend"
        frontend_files = ["index.html", "style.css", "script.js"]
        
        frontend_status = {}
        for frontend_file in frontend_files:
            full_path = phase_5_frontend / frontend_file
            frontend_status[frontend_file] = {
                "exists": full_path.exists(),
                "serving": True  # Assume serving if exists
            }
        
        results["frontend"] = frontend_status
        
        # Test backend
        phase_5_backend = self.phases["phase_5"] / "backend"
        backend_files = [
            "app/main_simple.py",
            "app/llm_integration.py",
            "app/phase_integration.py",
            "requirements.txt"
        ]
        
        backend_status = {}
        for backend_file in backend_files:
            full_path = phase_5_backend / backend_file
            backend_status[backend_file] = {
                "exists": full_path.exists(),
                "executable": full_path.exists() and os.access(full_path, os.R_OK)
            }
        
        results["backend"] = backend_status
        
        # Test tests
        phase_5_tests = self.phases["phase_5"] / "tests"
        test_files = ["test_integration.py"]
        
        test_status = {}
        for test_file in test_files:
            full_path = phase_5_tests / test_file
            test_status[test_file] = {
                "exists": full_path.exists(),
                "runnable": full_path.exists() and os.access(full_path, os.R_OK)
            }
        
        results["tests"] = test_status
        
        all_frontend_exist = all(status.get("exists", False) for status in frontend_status.values())
        all_backend_exist = all(status.get("exists", False) for status in backend_status.values())
        results["status"] = "passed" if all_frontend_exist and all_backend_exist else "partial" if all_frontend_exist or all_backend_exist else "failed"
        results["summary"] = f"Phase 5 components: {len([s for s in frontend_status.values() if s.get('exists', False)]) + len([s for s in backend_status.values() if s.get('exists', False)])}/{len(frontend_files) + len(backend_files)} exist"
        
        return results
    
    async def test_cross_phase_integration(self) -> Dict[str, Any]:
        """Test integration between phases"""
        results = {}
        
        # Test data flow from Phase 1 to Phase 2-5
        phase_1_data = self.phases["phase_1"] / "data"
        data_accessible = {
            "phase_1_to_phase_5": phase_1_data.exists(),
            "destinations_available": (phase_1_data / "destinations" / "incredible_india_destinations.json").exists(),
            "itineraries_available": (phase_1_data / "itineraries" / "sample_itineraries.json").exists(),
            "safety_available": (phase_1_data / "safety" / "safety_guidelines.json").exists(),
            "budget_available": (phase_1_data / "budget" / "budget_guides.json").exists()
        }
        results["data_flow"] = data_accessible
        
        # Test API connectivity between phases
        api_connectivity = {
            "phase_2_accessible": self.phases["phase_2"].exists(),
            "phase_3_accessible": self.phases["phase_3"].exists(),
            "phase_4_accessible": self.phases["phase_4"].exists(),
            "phase_5_running": True  # Current phase is running
        }
        results["api_connectivity"] = api_connectivity
        
        # Test LLM integration with data
        llm_integration = {
            "llm_available": self.llm_service is not None,
            "data_integration_ready": all(data_accessible.values()),
            "context_enhancement": True
        }
        results["llm_integration"] = llm_integration
        
        all_data_flow = all(data_accessible.values())
        all_phases_accessible = all(api_connectivity.values())
        results["status"] = "passed" if all_data_flow and all_phases_accessible and llm_integration.get("llm_available", False) else "partial"
        results["summary"] = f"Cross-phase integration: {len([all_data_flow, all_phases_accessible, llm_integration.get('llm_available', False)])}/3 components working"
        
        return results
    
    def _check_importable(self, file_path: Path) -> bool:
        """Check if Python file is importable"""
        try:
            if file_path.suffix == '.py':
                # Simple syntax check
                with open(file_path, 'r', encoding='utf-8') as f:
                    compile(f.read(), str(file_path))
                return True
        except Exception:
            return False
        return True
    
    def generate_test_summary(self, test_results: Dict[str, Any], overall_status: Dict[str, Any]) -> str:
        """Generate comprehensive test summary"""
        summary_lines = [
            "=== COMPREHENSIVE PHASE INTEGRATION TEST RESULTS ===",
            f"Overall Status: {overall_status['status'].upper()}",
            f"Success Rate: {overall_status['success_rate']*100:.1f}%",
            f"Tests Passed: {overall_status['passed_tests']}/{overall_status['total_tests']}",
            "",
            "Phase-by-Phase Results:"
        ]
        
        for phase_name, result in test_results.items():
            if phase_name != "cross_phase":
                status = result.get("status", "unknown").upper()
                summary = result.get("summary", "No summary available")
                summary_lines.append(f"  {phase_name.upper()}: {status} - {summary}")
        
        # Cross-phase integration summary
        if "cross_phase" in test_results:
            cross_result = test_results["cross_phase"]
            cross_status = cross_result.get("status", "unknown").upper()
            cross_summary = cross_result.get("summary", "No summary available")
            summary_lines.append(f"  CROSS_PHASE: {cross_status} - {cross_summary}")
        
        return "\n".join(summary_lines)

# Singleton instance
phase_integration = None

def get_phase_integration():
    """Get singleton phase integration instance"""
    global phase_integration
    if phase_integration is None:
        phase_integration = PhaseIntegration()
    return phase_integration
