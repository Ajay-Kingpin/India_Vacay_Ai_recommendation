"""
LLM Service - Offline Large Language Model Integration
"""
import os
import gc
import torch
import logging
from typing import Optional, Dict, Any, List
from pathlib import Path
from contextlib import contextmanager
import psutil
import time

try:
    from llama_cpp import Llama
except ImportError:
    print("Warning: llama-cpp-python not installed. Using mock implementation.")
    Llama = None

from .model_manager import ModelManager
from ..utils.performance_monitor import PerformanceMonitor


class LLMService:
    """Offline LLM service using quantized models"""
    
    def __init__(self, model_path: Optional[str] = None, max_memory_mb: int = 512):
        self.model_path = model_path or self._get_default_model_path()
        self.max_memory_mb = max_memory_mb
        self.model = None
        self.model_manager = ModelManager()
        self.performance_monitor = PerformanceMonitor()
        self.logger = logging.getLogger(__name__)
        
        # Model configuration
        self.config = {
            'n_ctx': 2048,  # Context window
            'n_batch': 512,  # Batch size
            'n_gpu_layers': 0,  # CPU-only for mobile
            'f16_kv': True,  # Use half-precision
            'use_mmap': True,  # Memory mapping
            'use_mlock': False,  # Don't lock memory
            'embedding': False,  # Text generation only
            'verbose': False,  # Reduce logging
        }
        
        self._is_loaded = False
    
    def _get_default_model_path(self) -> str:
        """Get default model path"""
        return os.path.join(os.path.dirname(__file__), '..', '..', 'models', 'model.ggml')
    
    async def initialize(self) -> bool:
        """Initialize the LLM model"""
        try:
            self.logger.info("Initializing LLM service...")
            
            # Check memory availability
            available_memory = self._get_available_memory_mb()
            if available_memory < self.max_memory_mb:
                self.logger.warning(f"Low memory: {available_memory}MB available, {self.max_memory_mb}MB required")
                return False
            
            # Check if model file exists
            if not os.path.exists(self.model_path):
                self.logger.error(f"Model file not found: {self.model_path}")
                return False
            
            # Load model with performance monitoring
            with self.performance_monitor.measure("model_loading"):
                success = await self._load_model()
            
            if success:
                self._is_loaded = True
                self.logger.info("LLM service initialized successfully")
                return True
            else:
                self.logger.error("Failed to initialize LLM service")
                return False
                
        except Exception as e:
            self.logger.error(f"Error initializing LLM service: {e}")
            return False
    
    async def _load_model(self) -> bool:
        """Load the quantized model"""
        try:
            if Llama is None:
                # Mock implementation for testing
                self.logger.warning("Using mock LLM implementation")
                self.model = MockLLM()
                return True
            
            # Configure based on available memory
            config = self._optimize_config()
            
            # Load model
            self.model = Llama(
                model_path=self.model_path,
                **config
            )
            
            # Test generation
            test_response = self.model("Hello", max_tokens=5, stop=["\n"])
            self.logger.info(f"Model test successful: {test_response}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            return False
    
    def _optimize_config(self) -> Dict[str, Any]:
        """Optimize model configuration based on available resources"""
        config = self.config.copy()
        
        # Adjust batch size based on memory
        available_memory = self._get_available_memory_mb()
        if available_memory < 256:
            config['n_batch'] = 256
        elif available_memory < 512:
            config['n_batch'] = 512
        else:
            config['n_batch'] = 1024
        
        # Adjust context size based on memory
        if available_memory < 256:
            config['n_ctx'] = 1024
        elif available_memory < 512:
            config['n_ctx'] = 1536
        
        self.logger.info(f"Optimized config: n_batch={config['n_batch']}, n_ctx={config['n_ctx']}")
        
        return config
    
    def _get_available_memory_mb(self) -> int:
        """Get available memory in MB"""
        memory = psutil.virtual_memory()
        return int(memory.available / 1024 / 1024)
    
    async def generate_text(self, prompt: str, max_tokens: int = 512, 
                           temperature: float = 0.7, stop: Optional[List[str]] = None) -> str:
        """Generate text using the loaded model"""
        if not self._is_loaded or self.model is None:
            raise RuntimeError("LLM service not initialized")
        
        try:
            with self.performance_monitor.measure("text_generation"):
                # Generate response
                response = self.model(
                    prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stop=stop or ["\n", "Human:", "User:"],
                    echo=False
                )
                
                # Extract text from response
                if isinstance(response, dict) and 'choices' in response:
                    text = response['choices'][0]['text']
                elif isinstance(response, list):
                    text = response[0]['text'] if response else ""
                else:
                    text = str(response)
                
                return text.strip()
                
        except Exception as e:
            self.logger.error(f"Error generating text: {e}")
            raise
    
    async def generate_with_context(self, query: str, context: List[str], 
                                 max_tokens: int = 512) -> str:
        """Generate text with retrieved context"""
        # Build prompt with context
        context_text = "\n\n".join(context)
        prompt = f"""Based on the following information about Indian travel destinations, answer the user's question.

Context:
{context_text}

Question: {query}

Answer:"""
        
        return await self.generate_text(prompt, max_tokens=max_tokens)
    
    @contextmanager
    def memory_management(self):
        """Context manager for memory optimization"""
        try:
            # Clear cache before generation
            if hasattr(torch, 'cuda') and torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            # Force garbage collection
            gc.collect()
            
            yield
            
        finally:
            # Clean up after generation
            if hasattr(torch, 'cuda') and torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            gc.collect()
    
    async def benchmark_model(self, test_prompts: List[str]) -> Dict[str, float]:
        """Benchmark model performance"""
        if not self._is_loaded:
            return {}
        
        results = {
            'avg_response_time': 0.0,
            'avg_tokens_per_second': 0.0,
            'memory_usage_mb': 0.0,
            'success_rate': 0.0
        }
        
        response_times = []
        tokens_generated = []
        successful_runs = 0
        
        for prompt in test_prompts:
            try:
                start_time = time.time()
                
                with self.memory_management():
                    response = await self.generate_text(prompt, max_tokens=100)
                
                end_time = time.time()
                response_time = end_time - start_time
                
                response_times.append(response_time)
                tokens_generated.append(len(response.split()))
                successful_runs += 1
                
            except Exception as e:
                self.logger.error(f"Benchmark error: {e}")
        
        if successful_runs > 0:
            results['avg_response_time'] = sum(response_times) / len(response_times)
            results['avg_tokens_per_second'] = sum(tokens_generated) / sum(response_times)
            results['memory_usage_mb'] = self._get_current_memory_usage()
            results['success_rate'] = successful_runs / len(test_prompts)
        
        return results
    
    def _get_current_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    
    async def unload_model(self):
        """Unload model to free memory"""
        if self.model:
            del self.model
            self.model = None
        
        if hasattr(torch, 'cuda') and torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        gc.collect()
        self._is_loaded = False
        
        self.logger.info("Model unloaded")
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self._is_loaded
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            'model_path': self.model_path,
            'is_loaded': self._is_loaded,
            'config': self.config,
            'memory_limit_mb': self.max_memory_mb,
            'available_memory_mb': self._get_available_memory_mb(),
            'current_memory_usage_mb': self._get_current_memory_usage()
        }


class MockLLM:
    """Mock LLM implementation for testing"""
    
    def __call__(self, prompt: str, max_tokens: int = 512, 
                temperature: float = 0.7, stop: Optional[List[str]] = None, 
                echo: bool = False) -> str:
        """Mock text generation"""
        
        # Simple rule-based responses for testing
        prompt_lower = prompt.lower()
        
        if 'manali' in prompt_lower:
            return "Manali is a beautiful hill station in Himachal Pradesh known for its scenic beauty and adventure sports."
        elif 'goa' in prompt_lower:
            return "Goa is famous for its beaches, Portuguese heritage, and vibrant nightlife."
        elif 'jaipur' in prompt_lower:
            return "Jaipur, the Pink City, is known for its magnificent forts, palaces, and rich cultural heritage."
        elif 'best time' in prompt_lower:
            return "The best time to visit depends on the destination. Generally, October to March is ideal for most places in India."
        else:
            return "This is a mock response for testing purposes. The actual LLM will provide detailed travel information."


class LLMServiceFactory:
    """Factory for creating LLM service instances"""
    
    @staticmethod
    def create_service(model_path: Optional[str] = None, 
                       max_memory_mb: int = 512) -> LLMService:
        """Create LLM service instance"""
        return LLMService(model_path=model_path, max_memory_mb=max_memory_mb)
    
    @staticmethod
    def create_mock_service() -> LLMService:
        """Create mock LLM service for testing"""
        service = LLMService()
        service.model = MockLLM()
        service._is_loaded = True
        return service
