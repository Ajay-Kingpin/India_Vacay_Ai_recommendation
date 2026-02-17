"""
Unit Tests for LLM Service
"""
import pytest
import asyncio
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path

from src.llm.llm_service import LLMService, MockLLM, LLMServiceFactory
from src.llm.model_manager import ModelManager


class TestLLMService:
    """Test cases for LLM Service"""
    
    @pytest.fixture
    def llm_service(self):
        """Create LLM service instance"""
        return LLMService(max_memory_mb=256)
    
    @pytest.fixture
    def mock_llm_service(self):
        """Create mock LLM service"""
        service = LLMService()
        service.model = MockLLM()
        service._is_loaded = True
        return service
    
    def test_init(self, llm_service):
        """Test LLM service initialization"""
        assert llm_service.max_memory_mb == 256
        assert llm_service.model is None
        assert not llm_service._is_loaded
        assert llm_service.config['n_ctx'] == 2048
    
    def test_get_default_model_path(self, llm_service):
        """Test default model path"""
        path = llm_service._get_default_model_path()
        assert path.endswith('model.ggml')
        assert 'models' in path
    
    def test_get_available_memory_mb(self, llm_service):
        """Test memory availability check"""
        memory = llm_service._get_available_memory_mb()
        assert isinstance(memory, int)
        assert memory > 0
    
    @patch('src.llm.llm_service.psutil')
    def test_get_available_memory_mb_mock(self, mock_psutil, llm_service):
        """Test memory check with mock"""
        mock_memory = Mock()
        mock_memory.available = 1024 * 1024 * 1024  # 1GB
        mock_psutil.virtual_memory.return_value = mock_memory
        
        memory = llm_service._get_available_memory_mb()
        assert memory == 1024
    
    def test_optimize_config_low_memory(self, llm_service):
        """Test config optimization for low memory"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=200):
            config = llm_service._optimize_config()
            
            assert config['n_batch'] == 256
            assert config['n_ctx'] == 1024
    
    def test_optimize_config_medium_memory(self, llm_service):
        """Test config optimization for medium memory"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=400):
            config = llm_service._optimize_config()
            
            assert config['n_batch'] == 512
            assert config['n_ctx'] == 1536
    
    def test_optimize_config_high_memory(self, llm_service):
        """Test config optimization for high memory"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=800):
            config = llm_service._optimize_config()
            
            assert config['n_batch'] == 1024
            assert config['n_ctx'] == 2048
    
    @pytest.mark.asyncio
    async def test_initialize_no_model_file(self, llm_service):
        """Test initialization with no model file"""
        with patch.object(llm_service, '_get_default_model_path', return_value='nonexistent.ggml'):
            success = await llm_service.initialize()
            assert not success
    
    @pytest.mark.asyncio
    async def test_initialize_insufficient_memory(self, llm_service):
        """Test initialization with insufficient memory"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=100):
            success = await llm_service.initialize()
            assert not success
    
    @pytest.mark.asyncio
    async def test_initialize_success(self, llm_service):
        """Test successful initialization"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=512):
            with patch.object(llm_service, '_load_model', return_value=True):
                success = await llm_service.initialize()
                assert success
                assert llm_service._is_loaded
    
    @pytest.mark.asyncio
    async def test_load_model_with_llama_cpp(self, llm_service):
        """Test model loading with llama-cpp"""
        mock_llama = Mock()
        mock_llama.return_value = "Test response"
        
        with patch('src.llm.llm_service.Llama', mock_llama):
            success = await llm_service._load_model()
            assert success
            assert llm_service.model is not None
    
    @pytest.mark.asyncio
    async def test_load_model_mock_implementation(self, llm_service):
        """Test model loading with mock implementation"""
        with patch('src.llm.llm_service.Llama', None):
            success = await llm_service._load_model()
            assert success
            assert isinstance(llm_service.model, MockLLM)
    
    @pytest.mark.asyncio
    async def test_generate_text_not_initialized(self, llm_service):
        """Test text generation when not initialized"""
        with pytest.raises(RuntimeError):
            await llm_service.generate_text("Hello")
    
    @pytest.mark.asyncio
    async def test_generate_text_success(self, mock_llm_service):
        """Test successful text generation"""
        response = await mock_llm_service.generate_text("Tell me about Manali")
        
        assert isinstance(response, str)
        assert len(response) > 0
        assert "Manali" in response
    
    @pytest.mark.asyncio
    async def test_generate_text_with_context(self, mock_llm_service):
        """Test text generation with context"""
        context = ["Manali is a hill station", "It's in Himachal Pradesh"]
        response = await mock_llm_service.generate_with_context("What is Manali?", context)
        
        assert isinstance(response, str)
        assert len(response) > 0
    
    @pytest.mark.asyncio
    async def test_generate_text_with_parameters(self, mock_llm_service):
        """Test text generation with custom parameters"""
        response = await mock_llm_service.generate_text(
            "Hello", 
            max_tokens=100, 
            temperature=0.5,
            stop=["\n"]
        )
        
        assert isinstance(response, str)
    
    @pytest.mark.asyncio
    async def test_memory_management_context(self, mock_llm_service):
        """Test memory management context"""
        with mock_llm_service.memory_management():
            response = await mock_llm_service.generate_text("Hello")
            assert response is not None
    
    @pytest.mark.asyncio
    async def test_benchmark_model(self, mock_llm_service):
        """Test model benchmarking"""
        test_prompts = ["Hello", "Tell me about India", "What is the best time to visit?"]
        
        with patch.object(mock_llm_service, '_get_current_memory_usage', return_value=200.0):
            results = await mock_llm_service.benchmark_model(test_prompts)
        
        assert 'avg_response_time' in results
        assert 'avg_tokens_per_second' in results
        assert 'memory_usage_mb' in results
        assert 'success_rate' in results
        
        assert results['success_rate'] == 1.0
        assert results['memory_usage_mb'] == 200.0
    
    @pytest.mark.asyncio
    async def test_unload_model(self, mock_llm_service):
        """Test model unloading"""
        await mock_llm_service.unload_model()
        
        assert mock_llm_service.model is None
        assert not mock_llm_service._is_loaded
    
    def test_is_loaded(self, llm_service):
        """Test is_loaded method"""
        assert not llm_service.is_loaded()
        
        llm_service._is_loaded = True
        assert llm_service.is_loaded()
    
    def test_get_model_info(self, llm_service):
        """Test get_model_info method"""
        with patch.object(llm_service, '_get_available_memory_mb', return_value=512):
            with patch.object(llm_service, '_get_current_memory_usage', return_value=200.0):
                info = llm_service.get_model_info()
                
                assert 'model_path' in info
                assert 'is_loaded' in info
                assert 'config' in info
                assert 'memory_limit_mb' in info
                assert 'available_memory_mb' in info
                assert 'current_memory_usage_mb' in info
                
                assert info['memory_limit_mb'] == 256
                assert info['available_memory_mb'] == 512
                assert info['current_memory_usage_mb'] == 200.0


class TestMockLLM:
    """Test cases for Mock LLM"""
    
    def test_mock_llm_init(self):
        """Test MockLLM initialization"""
        mock_llm = MockLLM()
        assert mock_llm is not None
    
    def test_mock_llm_call_manali(self):
        """Test MockLLM response for Manali"""
        mock_llm = MockLLM()
        response = mock_llm("Tell me about Manali")
        
        assert "Manali" in response
        assert "Himachal Pradesh" in response
    
    def test_mock_llm_call_goa(self):
        """Test MockLLM response for Goa"""
        mock_llm = MockLLM()
        response = mock_llm("What about Goa?")
        
        assert "Goa" in response
        assert "beaches" in response
    
    def test_mock_llm_call_default(self):
        """Test MockLLM default response"""
        mock_llm = MockLLM()
        response = mock_llm("Random question")
        
        assert "mock response" in response.lower()
    
    def test_mock_llm_call_with_parameters(self):
        """Test MockLLM with parameters"""
        mock_llm = MockLLM()
        response = mock_llm("Hello", max_tokens=100, temperature=0.5, stop=["\n"], echo=False)
        
        assert isinstance(response, str)


class TestLLMServiceFactory:
    """Test cases for LLM Service Factory"""
    
    def test_create_service(self):
        """Test creating LLM service"""
        service = LLMServiceFactory.create_service(
            model_path="test.ggml",
            max_memory_mb=512
        )
        
        assert isinstance(service, LLMService)
        assert service.model_path == "test.ggml"
        assert service.max_memory_mb == 512
    
    def test_create_mock_service(self):
        """Test creating mock LLM service"""
        service = LLMServiceFactory.create_mock_service()
        
        assert isinstance(service, LLMService)
        assert service.is_loaded()
        assert isinstance(service.model, MockLLM)


class TestModelManager:
    """Test cases for Model Manager"""
    
    @pytest.fixture
    def model_manager(self, tmp_path):
        """Create ModelManager instance"""
        return ModelManager(str(tmp_path / "models"))
    
    def test_init(self, model_manager):
        """Test ModelManager initialization"""
        assert model_manager.models_dir.exists()
        assert model_manager.cache_dir.exists()
        assert isinstance(model_manager.models_metadata, dict)
    
    def test_register_model(self, model_manager, tmp_path):
        """Test model registration"""
        # Create a dummy model file
        model_file = tmp_path / "test_model.ggml"
        model_file.write_text("dummy model content")
        
        metadata = {
            "description": "Test model",
            "parameters": "7B",
            "language": "en"
        }
        
        success = model_manager.register_model("test_model", str(model_file), metadata)
        
        assert success
        assert "test_model" in model_manager.models_metadata['models']
        
        model_info = model_manager.get_model_info("test_model")
        assert model_info['name'] == "test_model"
        assert model_info['description'] == "Test model"
    
    def test_get_model_info_not_found(self, model_manager):
        """Test getting info for non-existent model"""
        info = model_manager.get_model_info("nonexistent")
        assert info is None
    
    def test_list_models_empty(self, model_manager):
        """Test listing models when empty"""
        models = model_manager.list_models()
        assert models == []
    
    def test_verify_model_not_found(self, model_manager):
        """Test verifying non-existent model"""
        success = model_manager.verify_model("nonexistent")
        assert not success
    
    def test_verify_model_success(self, model_manager, tmp_path):
        """Test successful model verification"""
        # Create a dummy model file
        model_file = tmp_path / "test_model.ggml"
        model_file.write_text("dummy model content")
        
        metadata = {"description": "Test model"}
        model_manager.register_model("test_model", str(model_file), metadata)
        
        success = model_manager.verify_model("test_model")
        assert success
    
    def test_get_memory_requirements(self, model_manager, tmp_path):
        """Test memory requirements calculation"""
        # Create a dummy model file
        model_file = tmp_path / "test_model.ggml"
        model_file.write_text("dummy model content" * 1000)  # Make it larger
        
        metadata = {"description": "Test model"}
        model_manager.register_model("test_model", str(model_file), metadata)
        
        requirements = model_manager.get_memory_requirements("test_model")
        
        assert 'model_size_mb' in requirements
        assert 'inference_memory_mb' in requirements
        assert 'total_memory_mb' in requirements
        assert 'recommended_ram_mb' in requirements
        
        assert requirements['model_size_mb'] > 0
        assert requirements['total_memory_mb'] > requirements['model_size_mb']
    
    @patch('src.llm.model_manager.psutil')
    def test_check_system_compatibility(self, mock_psutil, model_manager):
        """Test system compatibility check"""
        # Mock system memory
        mock_memory = Mock()
        mock_memory.available = 2 * 1024 * 1024 * 1024  # 2GB
        mock_psutil.virtual_memory.return_value = mock_memory
        
        # Mock disk space
        mock_disk = Mock()
        mock_disk.free = 10 * 1024 * 1024 * 1024  # 10GB
        mock_psutil.disk_usage.return_value = mock_disk
        
        # Create a dummy model
        model_file = model_manager.models_dir / "test_model.ggml"
        model_file.write_text("dummy content")
        
        metadata = {"description": "Test model"}
        model_manager.register_model("test_model", str(model_file), metadata)
        
        compatibility = model_manager.check_system_compatibility("test_model")
        
        assert 'compatible' in compatibility
        assert 'available_memory_mb' in compatibility
        assert 'required_memory_mb' in compatibility
        assert 'memory_sufficient' in compatibility
        assert 'recommendations' in compatibility
    
    def test_get_model_stats(self, model_manager, tmp_path):
        """Test model statistics"""
        # Create a dummy model file
        model_file = tmp_path / "test_model.ggml"
        model_file.write_text("dummy model content")
        
        metadata = {"description": "Test model"}
        model_manager.register_model("test_model", str(model_file), metadata)
        
        stats = model_manager.get_model_stats()
        
        assert 'total_models' in stats
        assert 'total_size_mb' in stats
        assert 'optimized_models' in stats
        assert 'cached_models' in stats
        assert 'last_updated' in stats
        
        assert stats['total_models'] == 1
        assert stats['total_size_mb'] > 0
