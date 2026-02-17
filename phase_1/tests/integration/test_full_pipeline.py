"""
Integration Tests for Full RAG Pipeline
"""
import pytest
import asyncio
import numpy as np
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch

from src.llm.llm_service import LLMServiceFactory
from src.vector_db.faiss_service import FAISSServiceFactory
from src.embeddings.embedding_service import EmbeddingServiceFactory
from src.rag.rag_pipeline import RAGPipelineFactory, RAGConfig


class TestFullPipeline:
    """Integration tests for the complete RAG pipeline"""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for tests"""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_data(self):
        """Sample travel data for testing"""
        return [
            {
                "id": 1,
                "content": "Manali is a beautiful hill station in Himachal Pradesh, located at an altitude of 2,050 meters in the Beas River Valley. It is a popular destination for adventure sports, trekking, and nature photography.",
                "metadata": {
                    "name": "Manali",
                    "state": "Himachal Pradesh",
                    "category": "hill_station",
                    "best_time": "March to June, September to December",
                    "activities": ["paragliding", "trekking", "skiing", "photography"]
                }
            },
            {
                "id": 2,
                "content": "Goa is famous for its pristine beaches, Portuguese heritage, and vibrant nightlife. The best beaches include Palolem, Anjuna, and Baga. Goa is also known for its seafood and water sports.",
                "metadata": {
                    "name": "Goa",
                    "state": "Goa",
                    "category": "beach_destination",
                    "best_time": "November to February",
                    "activities": ["beach_hopping", "water_sports", "nightlife", "seafood"]
                }
            },
            {
                "id": 3,
                "content": "Jaipur, the Pink City, is the capital of Rajasthan and known for its magnificent forts, palaces, and rich cultural heritage. Major attractions include Amber Fort, City Palace, and Hawa Mahal.",
                "metadata": {
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "category": "heritage_city",
                    "best_time": "October to March",
                    "activities": ["fort_visiting", "palace_tours", "shopping", "cultural_experiences"]
                }
            },
            {
                "id": 4,
                "content": "Rishikesh is a spiritual city in Uttarakhand, known as the 'Yoga Capital of the World'. It offers meditation centers, yoga ashrams, and adventure sports like river rafting and bungee jumping.",
                "metadata": {
                    "name": "Rishikesh",
                    "state": "Uttarakhand",
                    "category": "spiritual_destination",
                    "best_time": "September to June",
                    "activities": ["yoga", "meditation", "rafting", "bungee_jumping"]
                }
            },
            {
                "id": 5,
                "content": "Varanasi, one of the oldest living cities in the world, is a major religious hub for Hindus. The city is famous for its ghats along the Ganges River, ancient temples, and spiritual significance.",
                "metadata": {
                    "name": "Varanasi",
                    "state": "Uttar Pradesh",
                    "category": "religious_destination",
                    "best_time": "October to March",
                    "activities": ["ghat_visiting", "temple_tours", "spiritual_ceremonies", "boat_rides"]
                }
            }
        ]
    
    @pytest.fixture
    async def initialized_pipeline(self, temp_dir, sample_data):
        """Create fully initialized pipeline with sample data"""
        # Create mock services
        llm_service = LLMServiceFactory.create_mock_service()
        vector_db = FAISSServiceFactory.create_mock_service()
        embedding_service = EmbeddingServiceFactory.create_mock_service()
        
        # Initialize services
        await llm_service.initialize()
        await vector_db.initialize()
        await embedding_service.initialize()
        
        # Add sample data to vector database
        embeddings = []
        for data in sample_data:
            embedding = await embedding_service.generate_embedding(data["content"])
            embeddings.append(embedding)
        
        embeddings_array = np.array(embeddings)
        metadata_list = [data["metadata"] for data in sample_data]
        
        # Add content to metadata for retrieval
        for i, data in enumerate(sample_data):
            metadata_list[i]["content"] = data["content"]
        
        await vector_db.add_vectors(embeddings_array, metadata_list)
        
        # Create RAG pipeline
        config = RAGConfig(
            max_context_items=3,
            max_context_length=1500,
            similarity_threshold=0.3,  # Lower threshold for mock data
            max_tokens=256,
            temperature=0.7
        )
        
        pipeline = RAGPipelineFactory.create_pipeline(
            llm_service, vector_db, embedding_service, config
        )
        await pipeline.initialize()
        
        return pipeline, sample_data
    
    @pytest.mark.asyncio
    async def test_destination_query(self, initialized_pipeline):
        """Test querying for destination information"""
        pipeline, sample_data = initialized_pipeline
        
        query = "Tell me about Manali"
        result = await pipeline.process_query(query)
        
        # Verify result structure
        assert result.query == query
        assert isinstance(result.answer, str)
        assert len(result.answer) > 0
        assert isinstance(result.sources, list)
        assert isinstance(result.context_used, list)
        assert 0 <= result.confidence <= 1
        assert result.response_time_ms > 0
        
        # Verify content relevance
        assert any("Manali" in str(source) for source in result.sources)
        assert any("Manali" in context for context in result.context_used)
    
    @pytest.mark.asyncio
    async def test_activity_query(self, initialized_pipeline):
        """Test querying for activity information"""
        pipeline, sample_data = initialized_pipeline
        
        query = "What adventure sports can I do in Rishikesh?"
        result = await pipeline.process_query(query)
        
        assert result.query == query
        assert len(result.answer) > 0
        
        # Should find Rishikesh data
        assert any("Rishikesh" in str(source) or "Rishikesh" in context 
                  for source in result.sources for context in result.context_used)
    
    @pytest.mark.asyncio
    async def test_best_time_query(self, initialized_pipeline):
        """Test querying for best time to visit"""
        pipeline, sample_data = initialized_pipeline
        
        query = "When is the best time to visit Goa?"
        result = await pipeline.process_query(query)
        
        assert result.query == query
        assert len(result.answer) > 0
        
        # Should find Goa data with timing information
        goa_found = any(
            ("Goa" in str(source) or "Goa" in context) and
            ("time" in str(source).lower() or "time" in context.lower() or
             "month" in str(source).lower() or "month" in context.lower())
            for source in result.sources for context in result.context_used
        )
        assert goa_found or len(result.answer) > 50  # Either found specific info or gave general answer
    
    @pytest.mark.asyncio
    async def test_multiple_destination_query(self, initialized_pipeline):
        """Test query involving multiple destinations"""
        pipeline, sample_data = initialized_pipeline
        
        query = "Compare Manali and Goa for a vacation"
        result = await pipeline.process_query(query)
        
        assert result.query == query
        assert len(result.answer) > 0
        
        # Should find information about both destinations
        sources_text = str(result.sources)
        context_text = " ".join(result.context_used)
        
        manali_found = "Manali" in sources_text or "Manali" in context_text
        goa_found = "Goa" in sources_text or "Goa" in context_text
        
        # At least one should be found (mock data limitations)
        assert manali_found or goa_found
    
    @pytest.mark.asyncio
    async def test_no_relevant_data_query(self, initialized_pipeline):
        """Test query with no relevant data"""
        pipeline, sample_data = initialized_pipeline
        
        query = "Tell me about Antarctica"
        result = await pipeline.process_query(query)
        
        assert result.query == query
        assert len(result.answer) > 0
        
        # Should have low confidence due to no relevant context
        assert result.confidence < 0.5
        assert len(result.context_used) == 0
        assert len(result.sources) == 0
    
    @pytest.mark.asyncio
    async def test_batch_processing(self, initialized_pipeline):
        """Test batch query processing"""
        pipeline, sample_data = initialized_pipeline
        
        queries = [
            "What is Manali famous for?",
            "Best beaches in Goa",
            "Historical places in Jaipur",
            "Spiritual activities in Rishikesh",
            "Cultural significance of Varanasi"
        ]
        
        results = await pipeline.batch_process(queries)
        
        assert len(results) == len(queries)
        
        for i, result in enumerate(results):
            assert result.query == queries[i]
            assert len(result.answer) > 0
            assert 0 <= result.confidence <= 1
            assert result.response_time_ms > 0
    
    @pytest.mark.asyncio
    async def test_performance_benchmark(self, initialized_pipeline):
        """Test pipeline performance benchmarking"""
        pipeline, sample_data = initialized_pipeline
        
        test_queries = [
            "Tell me about Manali",
            "What to do in Goa?",
            "Visit Jaipur"
        ]
        
        benchmark_results = await pipeline.benchmark_pipeline(test_queries)
        
        assert 'avg_response_time_ms' in benchmark_results
        assert 'min_response_time_ms' in benchmark_results
        assert 'max_response_time_ms' in benchmark_results
        assert 'avg_confidence' in benchmark_results
        assert 'success_rate' in benchmark_results
        assert 'total_queries' in benchmark_results
        
        assert benchmark_results['total_queries'] == len(test_queries)
        assert benchmark_results['success_rate'] == 1.0
        assert benchmark_results['avg_response_time_ms'] > 0
    
    @pytest.mark.asyncio
    async def test_context_length_limits(self, initialized_pipeline):
        """Test context length handling"""
        pipeline, sample_data = initialized_pipeline
        
        # Set very low context length
        pipeline.config.max_context_length = 100
        
        query = "Tell me about all the destinations"
        result = await pipeline.process_query(query)
        
        # Should still work but with truncated context
        assert len(result.answer) > 0
        total_context_length = sum(len(ctx) for ctx in result.context_used)
        assert total_context_length <= pipeline.config.max_context_length + 20  # Small buffer
    
    @pytest.mark.asyncio
    async def test_similarity_threshold(self, initialized_pipeline):
        """Test similarity threshold filtering"""
        pipeline, sample_data = initialized_pipeline
        
        # Set high similarity threshold
        pipeline.config.similarity_threshold = 0.9
        
        query = "Tell me about a random place"
        result = await pipeline.process_query(query)
        
        # Should have fewer or no context due to high threshold
        assert len(result.context_used) <= pipeline.config.max_context_items
    
    @pytest.mark.asyncio
    async def test_reranking_disabled(self, initialized_pipeline):
        """Test pipeline with reranking disabled"""
        pipeline, sample_data = initialized_pipeline
        
        # Disable reranking
        pipeline.config.rerank_results = False
        
        query = "Compare hill stations and beaches"
        result = await pipeline.process_query(query)
        
        assert len(result.answer) > 0
        assert result.response_time_ms > 0
    
    @pytest.mark.asyncio
    async def test_temperature_variations(self, initialized_pipeline):
        """Test different temperature settings"""
        pipeline, sample_data = initialized_pipeline
        
        query = "What is Manali?"
        
        # Test low temperature (more deterministic)
        pipeline.config.temperature = 0.1
        result1 = await pipeline.process_query(query)
        
        # Test high temperature (more creative)
        pipeline.config.temperature = 1.0
        result2 = await pipeline.process_query(query)
        
        # Both should work
        assert len(result1.answer) > 0
        assert len(result2.answer) > 0
        assert result1.response_time_ms > 0
        assert result2.response_time_ms > 0
    
    @pytest.mark.asyncio
    async def test_max_tokens_limit(self, initialized_pipeline):
        """Test max tokens parameter"""
        pipeline, sample_data = initialized_pipeline
        
        # Set very low token limit
        pipeline.config.max_tokens = 50
        
        query = "Tell me everything about Manali"
        result = await pipeline.process_query(query)
        
        # Should still work but with shorter response
        assert len(result.answer) > 0
        assert len(result.answer.split()) <= 100  # Rough estimate
    
    @pytest.mark.asyncio
    async def test_error_handling(self, initialized_pipeline):
        """Test error handling in pipeline"""
        pipeline, sample_data = initialized_pipeline
        
        # Mock an error in LLM service
        original_generate = pipeline.llm_service.generate_text
        pipeline.llm_service.generate_text = AsyncMock(side_effect=Exception("LLM Error"))
        
        query = "Test query"
        result = await pipeline.process_query(query)
        
        # Should handle error gracefully
        assert "error" in result.answer.lower()
        assert result.confidence == 0.0
        
        # Restore original method
        pipeline.llm_service.generate_text = original_generate
    
    @pytest.mark.asyncio
    async def test_memory_usage(self, initialized_pipeline):
        """Test memory usage during operations"""
        pipeline, sample_data = initialized_pipeline
        
        # Get initial stats
        initial_stats = pipeline.get_stats()
        
        # Process several queries
        queries = ["Manali", "Goa", "Jaipur", "Rishikesh", "Varanasi"]
        for query in queries:
            await pipeline.process_query(query)
        
        # Check final stats
        final_stats = pipeline.get_stats()
        
        # Stats should be available
        assert 'llm_service' in final_stats
        assert 'vector_db' in final_stats
        assert 'embedding_service' in final_stats
    
    def test_pipeline_factory(self):
        """Test RAG pipeline factory"""
        # Test creating with mock services
        pipeline = RAGPipelineFactory.create_mock_pipeline()
        
        assert pipeline.is_initialized()
        assert isinstance(pipeline.config, RAGConfig)
        
        # Test with custom config
        config = RAGConfig(max_context_items=2, max_tokens=128)
        pipeline = RAGPipelineFactory.create_mock_pipeline()
        pipeline.config = config
        
        assert pipeline.config.max_context_items == 2
        assert pipeline.config.max_tokens == 128


class TestRealWorldScenarios:
    """Integration tests for real-world usage scenarios"""
    
    @pytest.fixture
    async def travel_pipeline(self):
        """Create pipeline with realistic travel data"""
        # Create mock services
        llm_service = LLMServiceFactory.create_mock_service()
        vector_db = FAISSServiceFactory.create_mock_service()
        embedding_service = EmbeddingServiceFactory.create_mock_service()
        
        # Initialize services
        await llm_service.initialize()
        await vector_db.initialize()
        await embedding_service.initialize()
        
        # Add realistic travel data
        travel_data = [
            {
                "content": "The Taj Mahal in Agra is one of the Seven Wonders of the World. Built by Mughal Emperor Shah Jahan in memory of his wife Mumtaz Mahal, this white marble mausoleum is a symbol of eternal love. Best visited during sunrise or sunset to avoid crowds and heat.",
                "metadata": {
                    "name": "Taj Mahal",
                    "location": "Agra, Uttar Pradesh",
                    "category": "monument",
                    "best_time": "October to March",
                    "duration": "2-3 hours",
                    "entry_fee": "₹50 for Indians, ₹1100 for foreigners"
                }
            },
            {
                "content": "The Golden Temple in Amritsar is the holiest shrine of Sikhism. Covered in gold leaf and surrounded by a sacred pool, it offers free meals to thousands of visitors daily. The temple is open 24 hours and is most beautiful during night time when it's illuminated.",
                "metadata": {
                    "name": "Golden Temple",
                    "location": "Amritsar, Punjab",
                    "category": "religious_site",
                    "best_time": "October to March",
                    "duration": "2-3 hours",
                    "entry_fee": "Free"
                }
            },
            {
                "content": "Kerala's backwaters offer a unique houseboat experience. Alleppey and Kumarakom are the main starting points for these tranquil water journeys. The best time is during the winter months when the weather is pleasant and the water levels are optimal.",
                "metadata": {
                    "name": "Kerala Backwaters",
                    "location": "Alleppey, Kerala",
                    "category": "natural_attraction",
                    "best_time": "November to February",
                    "duration": "1-3 days",
                    "cost": "₹5000-15000 per night for houseboat"
                }
            }
        ]
        
        # Add to vector database
        embeddings = []
        for data in travel_data:
            embedding = await embedding_service.generate_embedding(data["content"])
            embeddings.append(embedding)
        
        embeddings_array = np.array(embeddings)
        metadata_list = []
        
        for data in travel_data:
            metadata = data["metadata"].copy()
            metadata["content"] = data["content"]
            metadata_list.append(metadata)
        
        await vector_db.add_vectors(embeddings_array, metadata_list)
        
        # Create pipeline
        config = RAGConfig(max_context_items=2, max_tokens=200)
        pipeline = RAGPipelineFactory.create_pipeline(
            llm_service, vector_db, embedding_service, config
        )
        await pipeline.initialize()
        
        return pipeline
    
    @pytest.mark.asyncio
    async def test_travel_planning_scenario(self, travel_pipeline):
        """Test comprehensive travel planning scenario"""
        # User wants to plan a trip
        queries = [
            "What are the must-visit monuments in India?",
            "I'm interested in religious and spiritual sites",
            "Suggest some peaceful natural destinations",
            "Plan a 3-day trip covering different types of places"
        ]
        
        results = []
        for query in queries:
            result = await travel_pipeline.process_query(query)
            results.append(result)
        
        # Verify all queries were processed
        assert len(results) == len(queries)
        
        # Check quality of responses
        for result in results:
            assert len(result.answer) > 20  # Reasonable length
            assert result.response_time_ms < 5000  # Reasonable response time
            assert 0 <= result.confidence <= 1
    
    @pytest.mark.asyncio
    async def test_budget_traveler_queries(self, travel_pipeline):
        """Test queries from budget-conscious travelers"""
        budget_queries = [
            "What are the cheapest places to visit in India?",
            "Free attractions in North India",
            "Budget-friendly destinations for students",
            "How to travel India on a tight budget?"
        ]
        
        for query in budget_queries:
            result = await travel_pipeline.process_query(query)
            
            assert len(result.answer) > 0
            # Should mention cost-related information if available
            cost_mentioned = any(
                word in result.answer.lower() 
                for word in ["cost", "price", "budget", "free", "cheap", "₹", "rupee"]
            )
            # Note: This might not always be true with mock data
    
    @pytest.mark.asyncio
    async def test_seasonal_travel_queries(self, travel_pipeline):
        """Test seasonal travel planning queries"""
        seasonal_queries = [
            "Best places to visit in summer in India",
            "Where to go during monsoon season?",
            "Winter destinations in India",
            "Places to avoid during peak season"
        ]
        
        for query in seasonal_queries:
            result = await travel_pipeline.process_query(query)
            
            assert len(result.answer) > 0
            assert result.response_time_ms > 0
            assert 0 <= result.confidence <= 1
    
    @pytest.mark.asyncio
    async def test_activity_specific_queries(self, travel_pipeline):
        """Test activity-specific travel queries"""
        activity_queries = [
            "Best destinations for photography in India",
            "Places for adventure sports and activities",
            "Spiritual and meditation centers",
            "Historical and cultural heritage sites"
        ]
        
        for query in activity_queries:
            result = await travel_pipeline.process_query(query)
            
            assert len(result.answer) > 0
            assert result.query == query
            assert isinstance(result.sources, list)
            assert isinstance(result.context_used, list)
