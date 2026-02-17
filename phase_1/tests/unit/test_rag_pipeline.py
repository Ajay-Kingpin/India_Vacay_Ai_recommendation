"""
Unit Tests for RAG Pipeline
"""
import pytest
import asyncio
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from dataclasses import dataclass

from src.rag.rag_pipeline import RAGPipeline, RAGConfig, RAGResult, RAGPipelineFactory
from src.llm.llm_service import LLMService, MockLLM
from src.vector_db.faiss_service import FAISSService, MockFAISSIndex
from src.embeddings.embedding_service import EmbeddingService, MockEmbeddingModel


class TestRAGConfig:
    """Test cases for RAG Config"""
    
    def test_rag_config_defaults(self):
        """Test RAG config default values"""
        config = RAGConfig()
        
        assert config.max_context_items == 5
        assert config.max_context_length == 2000
        assert config.similarity_threshold == 0.7
        assert config.max_tokens == 512
        assert config.temperature == 0.7
        assert config.include_sources is True
        assert config.rerank_results is True
    
    def test_rag_config_custom(self):
        """Test RAG config with custom values"""
        config = RAGConfig(
            max_context_items=3,
            max_context_length=1000,
            similarity_threshold=0.8,
            max_tokens=256,
            temperature=0.5,
            include_sources=False,
            rerank_results=False
        )
        
        assert config.max_context_items == 3
        assert config.max_context_length == 1000
        assert config.similarity_threshold == 0.8
        assert config.max_tokens == 256
        assert config.temperature == 0.5
        assert config.include_sources is False
        assert config.rerank_results is False


class TestRAGResult:
    """Test cases for RAG Result"""
    
    def test_rag_result_creation(self):
        """Test RAG result creation"""
        result = RAGResult(
            answer="This is a test answer",
            sources=[{"title": "Test Source"}],
            context_used=["Context 1", "Context 2"],
            confidence=0.85,
            response_time_ms=150.0,
            query="Test query"
        )
        
        assert result.answer == "This is a test answer"
        assert len(result.sources) == 1
        assert result.sources[0]["title"] == "Test Source"
        assert len(result.context_used) == 2
        assert result.confidence == 0.85
        assert result.response_time_ms == 150.0
        assert result.query == "Test query"


class TestRAGPipeline:
    """Test cases for RAG Pipeline"""
    
    @pytest.fixture
    def mock_services(self):
        """Create mock services"""
        # Mock LLM service
        llm_service = Mock(spec=LLMService)
        llm_service.initialize = AsyncMock(return_value=True)
        llm_service.generate_text = AsyncMock(return_value="Mock response about Manali")
        
        # Mock vector DB service
        vector_db = Mock(spec=FAISSService)
        vector_db.initialize = AsyncMock(return_value=True)
        vector_db.search = AsyncMock(return_value=[(0, 0.3), (1, 0.5), (2, 0.7)])
        vector_db.get_metadata = AsyncMock(side_effect=[
            {"content": "Manali is a hill station in Himachal Pradesh"},
            {"content": "Manali offers adventure sports like paragliding"},
            {"content": "Best time to visit Manali is summer"}
        ])
        
        # Mock embedding service
        embedding_service = Mock(spec=EmbeddingService)
        embedding_service.initialize = AsyncMock(return_value=True)
        embedding_service.generate_embedding = AsyncMock(
            return_value=np.random.rand(384).astype(np.float32)
        )
        embedding_service.generate_batch_embeddings = AsyncMock(
            return_value=np.random.rand(3, 384).astype(np.float32)
        )
        
        return llm_service, vector_db, embedding_service
    
    @pytest.fixture
    def rag_pipeline(self, mock_services):
        """Create RAG pipeline with mock services"""
        llm_service, vector_db, embedding_service = mock_services
        config = RAGConfig(max_context_items=3, max_tokens=256)
        
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service, config)
        pipeline._is_initialized = True
        
        return pipeline
    
    def test_init(self, mock_services):
        """Test RAG pipeline initialization"""
        llm_service, vector_db, embedding_service = mock_services
        config = RAGConfig()
        
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service, config)
        
        assert pipeline.llm_service == llm_service
        assert pipeline.vector_db == vector_db
        assert pipeline.embedding_service == embedding_service
        assert pipeline.config == config
        assert not pipeline._is_initialized
    
    @pytest.mark.asyncio
    async def test_initialize_success(self, mock_services):
        """Test successful initialization"""
        llm_service, vector_db, embedding_service = mock_services
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        
        success = await pipeline.initialize()
        
        assert success
        assert pipeline._is_initialized
        
        # Verify all services were initialized
        llm_service.initialize.assert_called_once()
        vector_db.initialize.assert_called_once()
        embedding_service.initialize.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_initialize_failure(self, mock_services):
        """Test initialization failure"""
        llm_service, vector_db, embedding_service = mock_services
        llm_service.initialize = AsyncMock(return_value=False)
        
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        
        success = await pipeline.initialize()
        
        assert not success
        assert not pipeline._is_initialized
    
    @pytest.mark.asyncio
    async def test_process_query_not_initialized(self, mock_services):
        """Test query processing when not initialized"""
        llm_service, vector_db, embedding_service = mock_services
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        
        with pytest.raises(RuntimeError):
            await pipeline.process_query("Tell me about Manali")
    
    @pytest.mark.asyncio
    async def test_process_query_success(self, rag_pipeline):
        """Test successful query processing"""
        query = "Tell me about Manali"
        
        result = await rag_pipeline.process_query(query)
        
        assert isinstance(result, RAGResult)
        assert result.query == query
        assert result.answer == "Mock response about Manali"
        assert len(result.sources) == 3
        assert len(result.context_used) == 3
        assert result.confidence > 0
        assert result.response_time_ms > 0
    
    @pytest.mark.asyncio
    async def test_process_query_no_context(self, mock_services):
        """Test query processing with no context"""
        llm_service, vector_db, embedding_service = mock_services
        
        # Mock empty search results
        vector_db.search = AsyncMock(return_value=[])
        
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        pipeline._is_initialized = True
        
        result = await pipeline.process_query("Random query")
        
        assert isinstance(result, RAGResult)
        assert result.query == "Random query"
        assert len(result.sources) == 0
        assert len(result.context_used) == 0
        assert result.confidence < 0.5  # Low confidence for fallback
    
    @pytest.mark.asyncio
    async def test_retrieve_documents(self, rag_pipeline):
        """Test document retrieval"""
        search_results = [(0, 0.3), (1, 0.5), (2, 0.7), (3, 0.2)]
        
        documents = await rag_pipeline._retrieve_documents(search_results)
        
        assert len(documents) == 4
        
        # Check document structure
        for doc in documents:
            assert 'id' in doc
            assert 'content' in doc
            assert 'metadata' in doc
            assert 'similarity' in doc
            assert 'distance' in doc
        
        # Check similarity calculation
        assert documents[0]['similarity'] == 1 / (1 + 0.3)
        assert documents[1]['similarity'] == 1 / (1 + 0.5)
        assert documents[2]['similarity'] == 1 / (1 + 0.7)
    
    @pytest.mark.asyncio
    async def test_retrieve_documents_with_threshold(self, rag_pipeline):
        """Test document retrieval with similarity threshold"""
        # Set high threshold
        rag_pipeline.config.similarity_threshold = 0.6
        
        search_results = [(0, 0.3), (1, 0.5), (2, 0.7), (3, 0.8)]
        
        documents = await rag_pipeline._retrieve_documents(search_results)
        
        # Only documents with similarity > 0.6 should be included
        assert len(documents) == 2
        assert documents[0]['similarity'] > 0.6
        assert documents[1]['similarity'] > 0.6
    
    @pytest.mark.asyncio
    async def test_select_context_no_rerank(self, rag_pipeline):
        """Test context selection without reranking"""
        rag_pipeline.config.rerank_results = False
        
        documents = [
            {'id': 0, 'content': 'Short content', 'similarity': 0.8},
            {'id': 1, 'content': 'Medium length content with more details', 'similarity': 0.7},
            {'id': 2, 'content': 'Very long content that exceeds the maximum context length limit', 'similarity': 0.6},
            {'id': 3, 'content': 'Another medium content', 'similarity': 0.5}
        ]
        
        selected = await rag_pipeline._select_context(documents, "test query")
        
        assert len(selected) <= rag_pipeline.config.max_context_items
        assert all(doc['similarity'] >= doc.get('rerank_score', doc['similarity']) for doc in selected)
    
    @pytest.mark.asyncio
    async def test_select_context_with_truncation(self, rag_pipeline):
        """Test context selection with content truncation"""
        rag_pipeline.config.max_context_length = 50
        
        documents = [
            {'id': 0, 'content': 'A' * 100, 'similarity': 0.9},
            {'id': 1, 'content': 'B' * 30, 'similarity': 0.8},
            {'id': 2, 'content': 'C' * 40, 'similarity': 0.7}
        ]
        
        selected = await rag_pipeline._select_context(documents, "test query")
        
        # Check that total content length is within limit
        total_length = sum(len(doc['content']) for doc in selected)
        assert total_length <= rag_pipeline.config.max_context_length + 20  # Small buffer
    
    @pytest.mark.asyncio
    async def test_rerank_documents(self, rag_pipeline):
        """Test document reranking"""
        documents = [
            {'id': 0, 'content': 'Manali hill station', 'similarity': 0.5},
            {'id': 1, 'content': 'Goa beaches', 'similarity': 0.7},
            {'id': 2, 'content': 'Jaipur forts', 'similarity': 0.6}
        ]
        
        # Mock embedding generation for reranking
        query_embedding = np.random.rand(384)
        content_embeddings = np.random.rand(3, 384)
        
        with patch.object(rag_pipeline.embedding_service, 'generate_embedding', 
                        AsyncMock(return_value=query_embedding)):
            with patch.object(rag_pipeline.embedding_service, 'generate_batch_embeddings',
                            AsyncMock(return_value=content_embeddings)):
                reranked = await rag_pipeline._rerank_documents(documents, "Manali")
        
        # Check that all documents have rerank scores
        for doc in reranked:
            assert 'rerank_score' in doc
            assert isinstance(doc['rerank_score'], float)
        
        # Check that documents are sorted by rerank score
        scores = [doc['rerank_score'] for doc in reranked]
        assert scores == sorted(scores, reverse=True)
    
    @pytest.mark.asyncio
    async def test_generate_response_with_context(self, rag_pipeline):
        """Test response generation with context"""
        context = [
            {'content': 'Manali is a beautiful hill station in Himachal Pradesh'},
            {'content': 'It offers adventure sports like paragliding and skiing'}
        ]
        
        response = await rag_pipeline._generate_response("What is Manali?", context)
        
        assert isinstance(response, str)
        assert len(response) > 0
        
        # Verify LLM service was called
        rag_pipeline.llm_service.generate_text.assert_called_once()
        
        # Check call arguments
        call_args = rag_pipeline.llm_service.generate_text.call_args
        assert 'prompt' in call_args.kwargs
        assert 'max_tokens' in call_args.kwargs
        assert 'temperature' in call_args.kwargs
    
    @pytest.mark.asyncio
    async def test_generate_response_without_context(self, rag_pipeline):
        """Test response generation without context"""
        response = await rag_pipeline._generate_response("Random query", [])
        
        assert isinstance(response, str)
        assert len(response) > 0
        
        # Verify fallback prompt was used
        call_args = rag_pipeline.llm_service.generate_text.call_args
        prompt = call_args.kwargs['prompt']
        assert "general knowledge" in prompt.lower()
    
    @pytest.mark.asyncio
    async def test_calculate_confidence_with_context(self, rag_pipeline):
        """Test confidence calculation with context"""
        context = [
            {'similarity': 0.8},
            {'similarity': 0.7},
            {'similarity': 0.6}
        ]
        
        confidence = await rag_pipeline._calculate_confidence("Test query", context, "Good answer")
        
        assert 0 <= confidence <= 1
        assert confidence > 0.5  # Should be reasonably high with good context
    
    @pytest.mark.asyncio
    async def test_calculate_confidence_without_context(self, rag_pipeline):
        """Test confidence calculation without context"""
        confidence = await rag_pipeline._calculate_confidence("Test query", [], "Short answer")
        
        assert confidence == 0.3  # Low confidence for fallback
    
    @pytest.mark.asyncio
    async def test_calculate_confidence_with_uncertainty(self, rag_pipeline):
        """Test confidence calculation with uncertainty indicators"""
        context = [{'similarity': 0.8}]
        answer = "I'm not sure, but perhaps it might be..."
        
        confidence = await rag_pipeline._calculate_confidence("Test query", context, answer)
        
        assert confidence < 0.5  # Should be reduced due to uncertainty
    
    @pytest.mark.asyncio
    async def test_batch_process(self, rag_pipeline):
        """Test batch query processing"""
        queries = ["What is Manali?", "Tell me about Goa", "Best time to visit Jaipur?"]
        
        results = await rag_pipeline.batch_process(queries)
        
        assert len(results) == 3
        assert all(isinstance(result, RAGResult) for result in results)
        assert results[0].query == queries[0]
        assert results[1].query == queries[1]
        assert results[2].query == queries[2]
    
    @pytest.mark.asyncio
    async def test_batch_process_with_errors(self, rag_pipeline):
        """Test batch processing with some errors"""
        # Make one query fail
        rag_pipeline.llm_service.generate_text = AsyncMock(side_effect=[Exception("Error"), "Success", "Success"])
        
        queries = ["Query 1", "Query 2", "Query 3"]
        
        results = await rag_pipeline.batch_process(queries)
        
        assert len(results) == 3
        assert "error" in results[0].answer.lower()
        assert results[1].answer == "Success"
        assert results[2].answer == "Success"
        assert results[0].confidence == 0.0
        assert results[1].confidence > 0
        assert results[2].confidence > 0
    
    @pytest.mark.asyncio
    async def test_benchmark_pipeline(self, rag_pipeline):
        """Test pipeline benchmarking"""
        test_queries = ["Test query 1", "Test query 2", "Test query 3"]
        
        results = await rag_pipeline.benchmark_pipeline(test_queries)
        
        assert 'avg_response_time_ms' in results
        assert 'min_response_time_ms' in results
        assert 'max_response_time_ms' in results
        assert 'avg_confidence' in results
        assert 'success_rate' in results
        assert 'total_queries' in results
        
        assert results['total_queries'] == 3
        assert results['success_rate'] == 1.0
    
    @pytest.mark.asyncio
    async def test_benchmark_pipeline_not_initialized(self, mock_services):
        """Test benchmarking when not initialized"""
        llm_service, vector_db, embedding_service = mock_services
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        
        test_queries = ["Test query"]
        results = await pipeline.benchmark_pipeline(test_queries)
        
        assert results == {}
    
    def test_get_stats_not_initialized(self, mock_services):
        """Test getting stats when not initialized"""
        llm_service, vector_db, embedding_service = mock_services
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service)
        
        stats = pipeline.get_stats()
        
        assert not stats['is_initialized']
        assert 'config' in stats
        assert 'llm_service' not in stats
        assert 'vector_db' not in stats
        assert 'embedding_service' not in stats
    
    def test_get_stats_initialized(self, rag_pipeline):
        """Test getting stats when initialized"""
        # Mock service stats
        rag_pipeline.llm_service.get_model_info = Mock(return_value={"model": "test"})
        rag_pipeline.vector_db.get_stats = Mock(return_value={"vectors": 100})
        rag_pipeline.embedding_service.get_stats = Mock(return_value={"dimension": 384})
        
        stats = rag_pipeline.get_stats()
        
        assert stats['is_initialized']
        assert 'config' in stats
        assert 'llm_service' in stats
        assert 'vector_db' in stats
        assert 'embedding_service' in stats
    
    def test_is_initialized(self, rag_pipeline):
        """Test is_initialized method"""
        assert rag_pipeline.is_initialized()
        
        rag_pipeline._is_initialized = False
        assert not rag_pipeline.is_initialized()


class TestRAGPipelineFactory:
    """Test cases for RAG Pipeline Factory"""
    
    @pytest.fixture
    def mock_services(self):
        """Create mock services"""
        llm_service = Mock(spec=LLMService)
        vector_db = Mock(spec=FAISSService)
        embedding_service = Mock(spec=EmbeddingService)
        
        return llm_service, vector_db, embedding_service
    
    def test_create_pipeline(self, mock_services):
        """Test creating RAG pipeline"""
        llm_service, vector_db, embedding_service = mock_services
        
        pipeline = RAGPipelineFactory.create_pipeline(
            llm_service, vector_db, embedding_service
        )
        
        assert isinstance(pipeline, RAGPipeline)
        assert pipeline.llm_service == llm_service
        assert pipeline.vector_db == vector_db
        assert pipeline.embedding_service == embedding_service
        assert isinstance(pipeline.config, RAGConfig)
    
    def test_create_pipeline_with_config(self, mock_services):
        """Test creating RAG pipeline with custom config"""
        llm_service, vector_db, embedding_service = mock_services
        
        config = RAGConfig(max_context_items=3, max_tokens=256)
        pipeline = RAGPipelineFactory.create_pipeline(
            llm_service, vector_db, embedding_service, config
        )
        
        assert pipeline.config == config
        assert pipeline.config.max_context_items == 3
        assert pipeline.config.max_tokens == 256
    
    def test_create_mock_pipeline(self):
        """Test creating mock RAG pipeline"""
        pipeline = RAGPipelineFactory.create_mock_pipeline()
        
        assert isinstance(pipeline, RAGPipeline)
        assert pipeline.is_initialized()
        assert isinstance(pipeline.llm_service.model, MockLLM)
        assert isinstance(pipeline.vector_db.index, MockFAISSIndex)
        assert isinstance(pipeline.embedding_service.model, MockEmbeddingModel)
