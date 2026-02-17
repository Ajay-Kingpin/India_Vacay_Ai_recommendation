"""
Unit Tests for FAISS Service
"""
import pytest
import asyncio
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path

from src.vector_db.faiss_service import FAISSService, MockFAISSIndex, FAISSServiceFactory


class TestFAISSService:
    """Test cases for FAISS Service"""
    
    @pytest.fixture
    def faiss_service(self):
        """Create FAISS service instance"""
        return FAISSService(dimension=384)
    
    @pytest.fixture
    def mock_faiss_service(self):
        """Create mock FAISS service"""
        service = FAISSService(dimension=384)
        service.index = MockFAISSIndex(384)
        service._is_initialized = True
        return service
    
    def test_init(self, faiss_service):
        """Test FAISS service initialization"""
        assert faiss_service.dimension == 384
        assert faiss_service.index is None
        assert not faiss_service._is_initialized
        assert faiss_service.index_type == "IVF_FF"
        assert faiss_service.nlist == 100
        assert faiss_service.nprobe == 10
    
    @pytest.mark.asyncio
    async def test_initialize_with_faiss(self, faiss_service):
        """Test initialization with FAISS available"""
        mock_index = Mock()
        mock_index.ntotal = 0
        
        with patch('src.vector_db.faiss_service.faiss') as mock_faiss:
            mock_faiss.IndexFlatL2.return_value = mock_index
            mock_faiss.IndexIVFFlat.return_value = mock_index
            mock_faiss.read_index.return_value = mock_index
            
            # Test creating new index
            success = await faiss_service.initialize()
            assert success
            assert faiss_service._is_initialized
            assert faiss_service.index is not None
    
    @pytest.mark.asyncio
    async def test_initialize_without_faiss(self, faiss_service):
        """Test initialization without FAISS (mock implementation)"""
        with patch('src.vector_db.faiss_service.faiss', None):
            success = await faiss_service.initialize()
            assert success
            assert faiss_service._is_initialized
            assert isinstance(faiss_service.index, MockFAISSIndex)
    
    @pytest.mark.asyncio
    async def test_load_existing_index(self, faiss_service, tmp_path):
        """Test loading existing index"""
        index_path = tmp_path / "test_index.bin"
        index_path.touch()  # Create empty file
        
        faiss_service.index_path = str(index_path)
        
        mock_index = Mock()
        mock_index.ntotal = 100
        
        with patch('src.vector_db.faiss_service.faiss') as mock_faiss:
            mock_faiss.read_index.return_value = mock_index
            
            with patch('builtins.open', side_effect=FileNotFoundError):
                # Metadata file doesn't exist
                success = await faiss_service._load_index()
                assert success
                assert faiss_service.index == mock_index
    
    @pytest.mark.asyncio
    async def test_create_index_flat(self, faiss_service):
        """Test creating flat index"""
        faiss_service.index_type = "flat"
        
        with patch('src.vector_db.faiss_service.faiss') as mock_faiss:
            mock_index = Mock()
            mock_faiss.IndexFlatL2.return_value = mock_index
            
            success = await faiss_service._create_index()
            assert success
            mock_faiss.IndexFlatL2.assert_called_once_with(384)
    
    @pytest.mark.asyncio
    async def test_create_index_ivf_flat(self, faiss_service):
        """Test creating IVF flat index"""
        with patch('src.vector_db.faiss_service.faiss') as mock_faiss:
            mock_quantizer = Mock()
            mock_index = Mock()
            mock_faiss.IndexFlatL2.return_value = mock_quantizer
            mock_faiss.IndexIVFFlat.return_value = mock_index
            
            success = await faiss_service._create_index()
            assert success
            mock_faiss.IndexFlatL2.assert_called_once_with(384)
            mock_faiss.IndexIVFFlat.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_add_vectors_not_initialized(self, faiss_service):
        """Test adding vectors when not initialized"""
        with pytest.raises(RuntimeError):
            await faiss_service.add_vectors(np.random.rand(10, 384), [{"id": 1}])
    
    @pytest.mark.asyncio
    async def test_add_vectors_success(self, mock_faiss_service):
        """Test successful vector addition"""
        vectors = np.random.rand(10, 384).astype(np.float32)
        metadata = [{"id": i, "content": f"Document {i}"} for i in range(10)]
        
        success = await mock_faiss_service.add_vectors(vectors, metadata)
        
        assert success
        assert mock_faiss_service.index.ntotal == 10
        
        # Check metadata
        for i in range(10):
            assert i in mock_faiss_service.metadata
            assert mock_faiss_service.metadata[i]["id"] == i
    
    @pytest.mark.asyncio
    async def test_add_vectors_dimension_mismatch(self, mock_faiss_service):
        """Test adding vectors with wrong dimension"""
        vectors = np.random.rand(10, 256).astype(np.float32)  # Wrong dimension
        metadata = [{"id": i} for i in range(10)]
        
        with pytest.raises(ValueError):
            await mock_faiss_service.add_vectors(vectors, metadata)
    
    @pytest.mark.asyncio
    async def test_add_vectors_list_input(self, mock_faiss_service):
        """Test adding vectors as list"""
        vectors = [np.random.rand(384).astype(np.float32) for _ in range(5)]
        metadata = [{"id": i} for i in range(5)]
        
        success = await mock_faiss_service.add_vectors(vectors, metadata)
        
        assert success
        assert mock_faiss_service.index.ntotal == 5
    
    @pytest.mark.asyncio
    async def test_search_not_initialized(self, faiss_service):
        """Test search when not initialized"""
        with pytest.raises(RuntimeError):
            await faiss_service.search(np.random.rand(384))
    
    @pytest.mark.asyncio
    async def test_search_success(self, mock_faiss_service):
        """Test successful search"""
        # Add some vectors first
        vectors = np.random.rand(10, 384).astype(np.float32)
        metadata = [{"id": i, "content": f"Document {i}"} for i in range(10)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Search
        query_vector = np.random.rand(384).astype(np.float32)
        results = await mock_faiss_service.search(query_vector, k=5)
        
        assert isinstance(results, list)
        assert len(results) <= 5
        
        for result in results:
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert isinstance(result[0], int)  # index
            assert isinstance(result[1], float)  # distance
    
    @pytest.mark.asyncio
    async def test_search_empty_index(self, mock_faiss_service):
        """Test search on empty index"""
        query_vector = np.random.rand(384).astype(np.float32)
        results = await mock_faiss_service.search(query_vector, k=5)
        
        assert results == []
    
    @pytest.mark.asyncio
    async def test_search_list_input(self, mock_faiss_service):
        """Test search with list input"""
        query_vector = np.random.rand(384).astype(np.float32).tolist()
        results = await mock_faiss_service.search(query_vector, k=5)
        
        assert isinstance(results, list)
    
    @pytest.mark.asyncio
    async def test_get_metadata(self, mock_faiss_service):
        """Test getting metadata"""
        # Add some vectors first
        vectors = np.random.rand(5, 384).astype(np.float32)
        metadata = [{"id": i, "content": f"Document {i}"} for i in range(5)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Get metadata
        meta = await mock_faiss_service.get_metadata(2)
        assert meta is not None
        assert meta["id"] == 2
        assert meta["content"] == "Document 2"
        
        # Get non-existent metadata
        meta = await mock_faiss_service.get_metadata(99)
        assert meta is None
    
    @pytest.mark.asyncio
    async def test_get_metadata_batch(self, mock_faiss_service):
        """Test getting metadata in batch"""
        # Add some vectors first
        vectors = np.random.rand(5, 384).astype(np.float32)
        metadata = [{"id": i, "content": f"Document {i}"} for i in range(5)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Get batch metadata
        indices = [0, 2, 4, 99]  # 99 doesn't exist
        batch_meta = await mock_faiss_service.get_metadata_batch(indices)
        
        assert len(batch_meta) == 4
        assert batch_meta[0]["id"] == 0
        assert batch_meta[2]["id"] == 2
        assert batch_meta[4]["id"] == 4
        assert batch_meta[3] is None  # Non-existent
    
    @pytest.mark.asyncio
    async def test_save_index(self, mock_faiss_service, tmp_path):
        """Test saving index"""
        mock_faiss_service.index_path = str(tmp_path / "test_index.bin")
        
        with patch('src.vector_db.faiss_service.faiss') as mock_faiss:
            mock_faiss.write_index = Mock()
            
            success = await mock_faiss_service.save_index()
            assert success
            mock_faiss.write_index.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_save_index_not_initialized(self, faiss_service):
        """Test saving index when not initialized"""
        success = await faiss_service.save_index()
        assert not success
    
    @pytest.mark.asyncio
    async def test_delete_vectors(self, mock_faiss_service):
        """Test deleting vectors"""
        # Add some vectors first
        vectors = np.random.rand(10, 384).astype(np.float32)
        metadata = [{"id": i} for i in range(10)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Delete some vectors
        success = await mock_faiss_service.delete_vectors([2, 4, 6])
        assert success
        
        # Check metadata is removed
        assert 2 not in mock_faiss_service.metadata
        assert 4 not in mock_faiss_service.metadata
        assert 6 not in mock_faiss_service.metadata
    
    @pytest.mark.asyncio
    async def test_delete_all_vectors(self, mock_faiss_service):
        """Test deleting all vectors"""
        # Add some vectors first
        vectors = np.random.rand(5, 384).astype(np.float32)
        metadata = [{"id": i} for i in range(5)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Delete all
        success = await mock_faiss_service.delete_vectors([0, 1, 2, 3, 4])
        assert success
        
        assert len(mock_faiss_service.metadata) == 0
    
    def test_get_stats_not_initialized(self, faiss_service):
        """Test getting stats when not initialized"""
        stats = faiss_service.get_stats()
        assert stats == {}
    
    def test_get_stats_initialized(self, mock_faiss_service):
        """Test getting stats when initialized"""
        stats = mock_faiss_service.get_stats()
        
        assert 'total_vectors' in stats
        assert 'dimension' in stats
        assert 'index_type' in stats
        assert 'is_trained' in stats
        assert 'metadata_count' in stats
        
        assert stats['total_vectors'] == 0  # Empty index
        assert stats['dimension'] == 384
        assert stats['metadata_count'] == 0
    
    @pytest.mark.asyncio
    async def test_benchmark_search(self, mock_faiss_service):
        """Test search benchmarking"""
        # Add some vectors first
        vectors = np.random.rand(10, 384).astype(np.float32)
        metadata = [{"id": i} for i in range(10)]
        await mock_faiss_service.add_vectors(vectors, metadata)
        
        # Benchmark
        test_queries = np.random.rand(5, 384).astype(np.float32)
        results = await mock_faiss_service.benchmark_search(test_queries, k=3)
        
        assert 'avg_search_time_ms' in results
        assert 'min_search_time_ms' in results
        assert 'max_search_time_ms' in results
        assert 'queries_per_second' in results
        assert 'total_queries' in results
        
        assert results['total_queries'] == 5
    
    @pytest.mark.asyncio
    async def test_benchmark_search_not_initialized(self, faiss_service):
        """Test benchmarking when not initialized"""
        test_queries = np.random.rand(3, 384).astype(np.float32)
        results = await faiss_service.benchmark_search(test_queries)
        assert results == {}
    
    def test_is_initialized(self, faiss_service):
        """Test is_initialized method"""
        assert not faiss_service.is_initialized()
        
        faiss_service._is_initialized = True
        assert faiss_service.is_initialized()


class TestMockFAISSIndex:
    """Test cases for Mock FAISS Index"""
    
    def test_mock_index_init(self):
        """Test MockFAISSIndex initialization"""
        index = MockFAISSIndex(384)
        assert index.dimension == 384
        assert index.ntotal == 0
        assert index.is_trained is True
    
    def test_mock_index_train(self):
        """Mock index training (no-op)"""
        index = MockFAISSIndex(384)
        vectors = np.random.rand(10, 384)
        
        index.train(vectors)
        assert index.is_trained is True
    
    def test_mock_index_add(self):
        """Test adding vectors to mock index"""
        index = MockFAISSIndex(384)
        
        # Add as numpy array
        vectors = np.random.rand(5, 384)
        index.add(vectors)
        assert index.ntotal == 5
        assert len(index.vectors) == 5
        
        # Add as list
        vectors_list = [np.random.rand(384) for _ in range(3)]
        index.add(vectors_list)
        assert index.ntotal == 8
        assert len(index.vectors) == 8
    
    def test_mock_index_search_empty(self):
        """Test search on empty mock index"""
        index = MockFAISSIndex(384)
        query = np.random.rand(384)
        
        indices, distances = index.search(query, k=5)
        
        assert indices.shape == (1, 5)
        assert distances.shape == (1, 5)
        assert indices[0][0] == -1
        assert distances[0][0] == float('inf')
    
    def test_mock_index_search_with_vectors(self):
        """Test search on mock index with vectors"""
        index = MockFAISSIndex(384)
        
        # Add some vectors
        vectors = np.random.rand(10, 384)
        index.add(vectors)
        
        query = np.random.rand(384)
        indices, distances = index.search(query, k=5)
        
        assert indices.shape == (1, 5)
        assert distances.shape == (1, 5)
        
        # Check that indices are valid (not -1)
        for idx in indices[0]:
            assert 0 <= idx < index.ntotal


class TestFAISSServiceFactory:
    """Test cases for FAISS Service Factory"""
    
    def test_create_service(self):
        """Test creating FAISS service"""
        service = FAISSServiceFactory.create_service(
            index_path="test_index.bin",
            dimension=512
        )
        
        assert isinstance(service, FAISSService)
        assert service.index_path == "test_index.bin"
        assert service.dimension == 512
    
    def test_create_mock_service(self):
        """Test creating mock FAISS service"""
        service = FAISSServiceFactory.create_mock_service(dimension=256)
        
        assert isinstance(service, FAISSService)
        assert service.dimension == 256
        assert service.is_initialized()
        assert isinstance(service.index, MockFAISSIndex)
