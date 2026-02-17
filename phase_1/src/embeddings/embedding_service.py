"""
Embedding Service - Text to Vector Conversion
"""
import os
import numpy as np
import pickle
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import logging
import time

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    print("Warning: sentence-transformers not installed. Using mock implementation.")
    SentenceTransformer = None

from ..utils.file_utils import FileUtils
from ..utils.performance_monitor import PerformanceMonitor


class EmbeddingService:
    """Service for generating text embeddings"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: Optional[str] = None):
        self.model_name = model_name
        self.cache_dir = Path(cache_dir or "data/embeddings_cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.model = None
        self.performance_monitor = PerformanceMonitor()
        self.logger = logging.getLogger(__name__)
        
        # Cache configuration
        self.cache_file = self.cache_dir / f"{model_name.replace('/', '_')}_cache.pkl"
        self.embedding_cache = {}
        
        self._is_initialized = False
        self._dimension = 384  # Default for MiniLM
    
    async def initialize(self) -> bool:
        """Initialize the embedding model"""
        try:
            self.logger.info("Initializing embedding service...")
            
            # Load cache if exists
            await self._load_cache()
            
            # Initialize model
            if SentenceTransformer is None:
                self.logger.warning("Using mock embedding implementation")
                self.model = MockEmbeddingModel()
                self._dimension = 384
            else:
                with self.performance_monitor.measure("model_loading"):
                    self.model = SentenceTransformer(self.model_name)
                    self._dimension = self.model.get_sentence_embedding_dimension()
            
            self._is_initialized = True
            self.logger.info(f"Embedding service initialized with model: {self.model_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error initializing embedding service: {e}")
            return False
    
    async def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a single text"""
        if not self._is_initialized or self.model is None:
            raise RuntimeError("Embedding service not initialized")
        
        # Check cache first
        cache_key = self._get_cache_key(text)
        if cache_key in self.embedding_cache:
            return self.embedding_cache[cache_key]
        
        try:
            with self.performance_monitor.measure("embedding_generation"):
                # Generate embedding
                embedding = self.model.encode(text, convert_to_numpy=True)
                
                # Ensure correct format
                if isinstance(embedding, list):
                    embedding = np.array(embedding, dtype=np.float32)
                elif embedding.dtype != np.float32:
                    embedding = embedding.astype(np.float32)
                
                # Cache the result
                self.embedding_cache[cache_key] = embedding
                
                return embedding
                
        except Exception as e:
            self.logger.error(f"Error generating embedding: {e}")
            raise
    
    async def generate_batch_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for multiple texts"""
        if not self._is_initialized or self.model is None:
            raise RuntimeError("Embedding service not initialized")
        
        # Check cache for each text
        cached_embeddings = {}
        uncached_texts = []
        uncached_indices = []
        
        for i, text in enumerate(texts):
            cache_key = self._get_cache_key(text)
            if cache_key in self.embedding_cache:
                cached_embeddings[i] = self.embedding_cache[cache_key]
            else:
                uncached_texts.append(text)
                uncached_indices.append(i)
        
        # Generate embeddings for uncached texts
        if uncached_texts:
            try:
                with self.performance_monitor.measure("batch_embedding_generation"):
                    batch_embeddings = self.model.encode(
                        uncached_texts, 
                        convert_to_numpy=True,
                        batch_size=32,
                        show_progress_bar=False
                    )
                
                # Ensure correct format
                if isinstance(batch_embeddings, list):
                    batch_embeddings = np.array(batch_embeddings, dtype=np.float32)
                elif batch_embeddings.dtype != np.float32:
                    batch_embeddings = batch_embeddings.astype(np.float32)
                
                # Cache new embeddings
                for text, embedding in zip(uncached_texts, batch_embeddings):
                    cache_key = self._get_cache_key(text)
                    self.embedding_cache[cache_key] = embedding
                
            except Exception as e:
                self.logger.error(f"Error generating batch embeddings: {e}")
                raise
        
        # Combine cached and new embeddings
        all_embeddings = np.zeros((len(texts), self._dimension), dtype=np.float32)
        
        # Fill cached embeddings
        for i, embedding in cached_embeddings.items():
            all_embeddings[i] = embedding
        
        # Fill new embeddings
        for i, embedding in zip(uncached_indices, batch_embeddings):
            all_embeddings[i] = embedding
        
        return all_embeddings
    
    async def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts"""
        embedding1 = await self.generate_embedding(text1)
        embedding2 = await self.generate_embedding(text2)
        
        return self._cosine_similarity(embedding1, embedding2)
    
    async def find_most_similar(self, query: str, candidates: List[str], top_k: int = 5) -> List[Tuple[str, float]]:
        """Find most similar texts to query"""
        query_embedding = await self.generate_embedding(query)
        candidate_embeddings = await self.generate_batch_embeddings(candidates)
        
        # Compute similarities
        similarities = []
        for i, candidate_embedding in enumerate(candidate_embeddings):
            similarity = self._cosine_similarity(query_embedding, candidate_embedding)
            similarities.append((candidates[i], similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return similarities[:top_k]
    
    def _cosine_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """Compute cosine similarity between two embeddings"""
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        import hashlib
        return hashlib.md5(text.encode()).hexdigest()
    
    async def _load_cache(self):
        """Load embedding cache from disk"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'rb') as f:
                    self.embedding_cache = pickle.load(f)
                self.logger.info(f"Loaded {len(self.embedding_cache)} cached embeddings")
            except Exception as e:
                self.logger.error(f"Error loading cache: {e}")
                self.embedding_cache = {}
    
    async def save_cache(self):
        """Save embedding cache to disk"""
        try:
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.embedding_cache, f)
            self.logger.info(f"Saved {len(self.embedding_cache)} embeddings to cache")
        except Exception as e:
            self.logger.error(f"Error saving cache: {e}")
    
    def clear_cache(self):
        """Clear embedding cache"""
        self.embedding_cache.clear()
        if self.cache_file.exists():
            self.cache_file.unlink()
        self.logger.info("Embedding cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        cache_size_mb = 0
        if self.cache_file.exists():
            cache_size_mb = self.cache_file.stat().st_size / 1024 / 1024
        
        return {
            'cached_embeddings': len(self.embedding_cache),
            'cache_size_mb': cache_size_mb,
            'cache_file': str(self.cache_file),
            'model_name': self.model_name,
            'dimension': self._dimension
        }
    
    async def benchmark_embeddings(self, test_texts: List[str]) -> Dict[str, float]:
        """Benchmark embedding generation performance"""
        if not self._is_initialized:
            return {}
        
        results = {
            'avg_single_embedding_ms': 0.0,
            'avg_batch_embedding_ms': 0.0,
            'embeddings_per_second': 0.0,
            'cache_hit_rate': 0.0,
            'total_texts': len(test_texts)
        }
        
        # Benchmark single embeddings
        single_times = []
        for text in test_texts[:10]:  # Test first 10
            start_time = time.time()
            await self.generate_embedding(text)
            single_times.append((time.time() - start_time) * 1000)
        
        if single_times:
            results['avg_single_embedding_ms'] = sum(single_times) / len(single_times)
        
        # Benchmark batch embeddings
        start_time = time.time()
        await self.generate_batch_embeddings(test_texts)
        batch_time = (time.time() - start_time) * 1000
        
        if len(test_texts) > 0:
            results['avg_batch_embedding_ms'] = batch_time / len(test_texts)
            results['embeddings_per_second'] = 1000 / results['avg_batch_embedding_ms']
        
        # Calculate cache hit rate
        cache_hits = sum(1 for text in test_texts if self._get_cache_key(text) in self.embedding_cache)
        results['cache_hit_rate'] = cache_hits / len(test_texts) if test_texts else 0
        
        return results
    
    def is_initialized(self) -> bool:
        """Check if service is initialized"""
        return self._is_initialized
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self._dimension


class MockEmbeddingModel:
    """Mock embedding model for testing"""
    
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        np.random.seed(42)  # For reproducible results
    
    def encode(self, texts: Union[str, List[str]], convert_to_numpy: bool = True, 
              batch_size: int = 32, show_progress_bar: bool = True) -> Union[np.ndarray, List]:
        """Generate mock embeddings"""
        if isinstance(texts, str):
            texts = [texts]
        
        # Generate deterministic embeddings based on text hash
        embeddings = []
        for text in texts:
            # Create deterministic but unique embedding based on text content
            hash_val = hash(text) % (2**32)
            np.random.seed(hash_val)
            embedding = np.random.randn(self.dimension).astype(np.float32)
            embeddings.append(embedding)
        
        if convert_to_numpy:
            return np.array(embeddings)
        else:
            return embeddings


class EmbeddingServiceFactory:
    """Factory for creating embedding service instances"""
    
    @staticmethod
    def create_service(model_name: str = "all-MiniLM-L6-v2", 
                      cache_dir: Optional[str] = None) -> EmbeddingService:
        """Create embedding service instance"""
        return EmbeddingService(model_name=model_name, cache_dir=cache_dir)
    
    @staticmethod
    def create_mock_service(dimension: int = 384) -> EmbeddingService:
        """Create mock embedding service for testing"""
        service = EmbeddingService()
        service.model = MockEmbeddingModel(dimension)
        service._dimension = dimension
        service._is_initialized = True
        return service
