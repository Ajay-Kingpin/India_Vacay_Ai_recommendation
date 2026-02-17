#!/usr/bin/env python3
"""
Integration Tests for Phase 5 RAG Chatbot Testing Interface
"""

import pytest
import asyncio
import json
from fastapi.testclient import TestClient
from pathlib import Path
import sys

# Add the backend path to import the app
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from app.main import app
from app.models.chat_models import ChatRequest

client = TestClient(app)

class TestPhase5Integration:
    """Integration tests for Phase 5 RAG Chatbot"""
    
    def test_root_endpoint(self):
        """Test the root endpoint returns HTML"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "components" in data
        assert "timestamp" in data
        
        # Check component structure
        components = data["components"]
        expected_components = ["rag_pipeline", "orchestrator", "llm_service", "data_integration"]
        for component in expected_components:
            assert component in components
    
    def test_metrics_endpoint(self):
        """Test metrics endpoint"""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        data = response.json()
        assert "metrics" in data
        assert "timestamp" in data
        
        metrics = data["metrics"]
        expected_metrics = ["total_queries", "avg_response_time", "success_rate", "active_connections"]
        for metric in expected_metrics:
            assert metric in metrics
    
    def test_data_status_endpoint(self):
        """Test data status endpoint"""
        response = client.get("/data/status")
        assert response.status_code == 200
        
        data = response.json()
        assert "phase_1_data" in data
        assert "phase_2_backend" in data
        assert "phase_3_backend" in data
        assert "phase_4_backend" in data
        assert "rag_vectors" in data
        assert "timestamp" in data
        
        # Check Phase 1 data files
        phase_1_data = data["phase_1_data"]
        expected_files = ["destinations", "itineraries", "safety", "budget"]
        for file_type in expected_files:
            assert file_type in phase_1_data
    
    def test_chat_endpoint(self):
        """Test chat endpoint with basic query"""
        chat_request = {
            "message": "What are the best destinations in India?",
            "preferences": {"interests": "heritage"},
            "use_llm": True
        }
        
        response = client.post("/chat", json=chat_request)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "sources" in data
        assert "confidence" in data
        assert "processing_time" in data
        assert "timestamp" in data
        
        # Check response is not empty
        assert len(data["response"]) > 0
        assert isinstance(data["confidence"], (int, float))
        assert 0 <= data["confidence"] <= 1
    
    def test_chat_endpoint_without_llm(self):
        """Test chat endpoint without LLM enhancement"""
        chat_request = {
            "message": "Tell me about safety in India",
            "preferences": {},
            "use_llm": False
        }
        
        response = client.post("/chat", json=chat_request)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert len(data["response"]) > 0
    
    def test_chat_endpoint_invalid_request(self):
        """Test chat endpoint with invalid request"""
        # Missing required field
        invalid_request = {
            "preferences": {}
        }
        
        response = client.post("/chat", json=invalid_request)
        assert response.status_code == 422  # Validation error
    
    def test_test_scenarios_endpoint(self):
        """Test test scenarios endpoint"""
        response = client.get("/test/scenarios")
        assert response.status_code == 200
        
        data = response.json()
        assert "scenarios" in data
        
        scenarios = data["scenarios"]
        assert len(scenarios) > 0
        
        # Check scenario structure
        for scenario in scenarios:
            assert "id" in scenario
            assert "name" in scenario
            assert "query" in scenario
            assert "expected_type" in scenario
    
    def test_integration_test_endpoint(self):
        """Test integration test endpoint"""
        response = client.post("/test/integration")
        assert response.status_code == 200
        
        data = response.json()
        assert "test_results" in data
        assert "overall_status" in data
        assert "timestamp" in data
        
        test_results = data["test_results"]
        expected_tests = ["rag_pipeline", "llm_service", "data_integration"]
        for test in expected_tests:
            assert test in test_results
    
    def test_multiple_chat_requests(self):
        """Test multiple chat requests in sequence"""
        requests = [
            {"message": "What destinations do you recommend?", "use_llm": True},
            {"message": "How about safety guidelines?", "use_llm": True},
            {"message": "What's a good budget for travel?", "use_llm": False}
        ]
        
        responses = []
        for req in requests:
            response = client.post("/chat", json=req)
            assert response.status_code == 200
            responses.append(response.json())
        
        # Check all responses are valid
        for resp in responses:
            assert "response" in resp
            assert len(resp["response"]) > 0
            assert "processing_time" in resp
    
    def test_chat_with_preferences(self):
        """Test chat with user preferences"""
        chat_request = {
            "message": "Recommend destinations for my trip",
            "preferences": {
                "interests": "heritage, culture",
                "budget": 10000,
                "duration": 5,
                "group_size": 2
            },
            "use_llm": True
        }
        
        response = client.post("/chat", json=chat_request)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert len(data["response"]) > 0
    
    def test_error_handling(self):
        """Test error handling in various scenarios"""
        # Test with very long message
        long_message = "test " * 10000
        chat_request = {
            "message": long_message,
            "use_llm": True
        }
        
        response = client.post("/chat", json=chat_request)
        # Should either succeed or fail gracefully
        assert response.status_code in [200, 400, 422, 500]
    
    def test_concurrent_requests(self):
        """Test handling concurrent requests"""
        import threading
        import time
        
        results = []
        errors = []
        
        def make_request():
            try:
                chat_request = {
                    "message": "Test concurrent request",
                    "use_llm": True
                }
                response = client.post("/chat", json=chat_request)
                results.append(response.status_code)
            except Exception as e:
                errors.append(str(e))
        
        # Create multiple threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Check results
        assert len(errors) == 0, f"Errors occurred: {errors}"
        assert len(results) == 5
        # Most should succeed
        successful = sum(1 for code in results if code == 200)
        assert successful >= 3, f"Too many failed requests: {results}"

class TestDataIntegration:
    """Test data integration with previous phases"""
    
    def test_phase_1_data_accessibility(self):
        """Test that Phase 1 data is accessible"""
        phase_1_path = Path(__file__).parent.parent.parent / "phase_1" / "data"
        
        required_files = [
            "destinations/incredible_india_destinations.json",
            "itineraries/sample_itineraries.json",
            "safety/safety_guidelines.json",
            "budget/budget_guides.json"
        ]
        
        for file_path in required_files:
            full_path = phase_1_path / file_path
            assert full_path.exists(), f"Required file not found: {file_path}"
            
            # Check file is valid JSON
            with open(full_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                assert isinstance(data, list), f"File should contain a list: {file_path}"
                assert len(data) > 0, f"File should not be empty: {file_path}"
    
    def test_phase_2_backend_accessibility(self):
        """Test that Phase 2 backend is accessible"""
        phase_2_path = Path(__file__).parent.parent.parent / "phase_2" / "backend"
        
        required_files = [
            "app/agents/base_agent.py",
            "app/agents/orchestrator.py",
            "app/api/main.py",
            "app/models/agent_models.py"
        ]
        
        for file_path in required_files:
            full_path = phase_2_path / file_path
            assert full_path.exists(), f"Required file not found: {file_path}"
    
    def test_phase_3_backend_accessibility(self):
        """Test that Phase 3 backend is accessible"""
        phase_3_path = Path(__file__).parent.parent.parent / "phase_3" / "backend"
        
        required_files = [
            "app/nlp/advanced_intent_classifier.py",
            "app/speech/speech_service.py",
            "app/multilanguage/translation_service.py",
            "app/api/main.py"
        ]
        
        for file_path in required_files:
            full_path = phase_3_path / file_path
            assert full_path.exists(), f"Required file not found: {file_path}"
    
    def test_phase_4_backend_accessibility(self):
        """Test that Phase 4 backend is accessible"""
        phase_4_path = Path(__file__).parent.parent.parent / "phase_4" / "backend"
        
        required_files = [
            "app/llm/llm_service.py",
            "app/api/main.py",
            "requirements.txt",
            ".env.example"
        ]
        
        for file_path in required_files:
            full_path = phase_4_path / file_path
            assert full_path.exists(), f"Required file not found: {file_path}"

class TestRAGPipeline:
    """Test RAG Pipeline functionality"""
    
    @pytest.mark.asyncio
    async def test_rag_pipeline_initialization(self):
        """Test RAG pipeline can be initialized"""
        from app.rag.rag_pipeline import RAGPipeline
        
        pipeline = RAGPipeline()
        await pipeline.initialize()
        
        assert pipeline.initialized
        assert len(pipeline.documents) > 0
        assert len(pipeline.metadata) > 0
    
    @pytest.mark.asyncio
    async def test_rag_pipeline_query_processing(self):
        """Test RAG pipeline can process queries"""
        from app.rag.rag_pipeline import RAGPipeline
        
        pipeline = RAGPipeline()
        await pipeline.initialize()
        
        query = "What are the best destinations in India?"
        result = await pipeline.process_query(query)
        
        assert "response" in result
        assert "sources" in result
        assert "confidence" in result
        assert "processing_time" in result
        
        assert len(result["response"]) > 0
        assert isinstance(result["confidence"], (int, float))
        assert 0 <= result["confidence"] <= 1

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
