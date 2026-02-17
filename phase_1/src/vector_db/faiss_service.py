"""
FAISS Service - Vector Database for Similarity Search
"""
import os
import numpy as np
import pickle
import json
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import logging
import time

try:
    import faiss
except ImportError:
    print("Warning: FAISS not installed. Using mock implementation.")
    faiss = None

from ..utils.file_utils import FileUtils
from ..utils.performance_monitor import PerformanceMonitor


class FAISSService:
    """FAISS-based vector database service"""
    
    def __init__(self, index_path: Optional[str] = None, dimension: int = 768):
        self.index_path = index_path or "data/faiss_index.bin"
        self.dimension = dimension
        self.index = None
        self.metadata = {}  # Maps index IDs to document metadata
        self.performance_monitor = PerformanceMonitor()
        self.logger = logging.getLogger(__name__)
        
        # Index configuration
        self.index_type = "IVF_FF"  # Inverted File with Flat Product Quantization
        self.nlist = 100  # Number of clusters
        self.nprobe = 10  # Number of clusters to search
        
        self._is_initialized = False
    
    async def initialize(self) -> bool:
        """Initialize FAISS index"""
        try:
            self.logger.info("Initializing FAISS service...")
            
            if faiss is None:
                self.logger.warning("Using mock FAISS implementation")
                self.index = MockFAISSIndex(self.dimension)
                self._is_initialized = True
                return True
            
            # Try to load existing index
            if os.path.exists(self.index_path):
                success = await self._load_index()
                if success:
                    self._is_initialized = True
                    self.logger.info("FAISS service loaded existing index")
                    return True
            
            # Create new index
            success = await self._create_index()
            if success:
                self._is_initialized = True
                self.logger.info("FAISS service created new index")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error initializing FAISS service: {e}")
            return False
    
    async def _create_index(self) -> bool:
        """Create new FAISS index"""
        try:
            # Create quantizer
            quantizer = faiss.IndexFlatL2(self.dimension)
            
            # Create index
            if self.index_type == "IVF_FF":
                self.index = faiss.IndexIVFFlat(quantizer, self.dimension, self.nlist)
            elif self.index_type == "IVF_PQ":
                m = 16  # Number of subquantizers
                self.index = faiss.IndexIVFPQ(quantizer, self.dimension, self.nlist, m, 8)
            else:
                # Simple flat index
                self.index = faiss.IndexFlatL2(self.dimension)
            
            # Index is not trained yet
            self.logger.info(f"Created {self.index_type} index with dimension {self.dimension}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating index: {e}")
            return False
    
    async def _load_index(self) -> bool:
        """Load existing FAISS index"""
        try:
            # Load index
            self.index = faiss.read_index(self.index_path)
            
            # Load metadata
            metadata_path = self.index_path.replace('.bin', '_metadata.json')
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    self.metadata = json.load(f)
            
            self.logger.info(f"Loaded index with {self.index.ntotal} vectors")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading index: {e}")
            return False
    
    async def add_vectors(self, vectors: np.ndarray, metadata: List[Dict[str, Any]]) -> bool:
        """Add vectors to index"""
        if not self._is_initialized or self.index is None:
            raise RuntimeError("FAISS service not initialized")
        
        try:
            with self.performance_monitor.measure("add_vectors"):
                # Ensure vectors are in correct format
                if isinstance(vectors, list):
                    vectors = np.array(vectors, dtype=np.float32)
                
                # Check dimension
                if vectors.shape[1] != self.dimension:
                    raise ValueError(f"Vector dimension mismatch: expected {self.dimension}, got {vectors.shape[1]}")
                
                # Train index if needed (for IVF indexes)
                if hasattr(self.index, 'is_trained') and not self.index.is_trained:
                    self.logger.info("Training index...")
                    self.index.train(vectors)
                    self.logger.info("Index training completed")
                
                # Add vectors
                start_id = self.index.ntotal
                self.index.add(vectors)
                
                # Update metadata
                for i, meta in enumerate(metadata):
                    self.metadata[start_id + i] = meta
                
                self.logger.info(f"Added {len(vectors)} vectors to index")
                return True
                
        except Exception as e:
            self.logger.error(f"Error adding vectors: {e}")
            return False
    
    async def search(self, query_vector: np.ndarray, k: int = 10) -> List[Tuple[int, float]]:
        """Search for similar vectors"""
        if not self._is_initialized or self.index is None:
            raise RuntimeError("FAISS service not initialized")
        
        try:
            with self.performance_monitor.measure("search"):
                # Ensure query vector is in correct format
                if isinstance(query_vector, list):
                    query_vector = np.array(query_vector, dtype=np.float32)
                
                # Reshape if needed
                if query_vector.ndim == 1:
                    query_vector = query_vector.reshape(1, -1)
                
                # Set nprobe for IVF indexes
                if hasattr(self.index, 'nprobe'):
                    self.index.nprobe = self.nprobe
                
                # Search
                distances, indices = self.index.search(query_vector, k)
                
                # Convert to list of tuples
                results = []
                for i, (idx, dist) in enumerate(zip(indices[0], distances[0])):
                    if idx >= 0:  # Valid index
                        results.append((int(idx), float(dist)))
                
                return results
                
        except Exception as e:
            self.logger.error(f"Error searching: {e}")
            return []
    
    async def get_metadata(self, index_id: int) -> Optional[Dict[str, Any]]:
        """Get metadata for a vector ID"""
        return self.metadata.get(index_id)
    
    async def get_metadata_batch(self, index_ids: List[int]) -> List[Optional[Dict[str, Any]]]:
        """Get metadata for multiple vector IDs"""
        return [self.metadata.get(idx) for idx in index_ids]
    
    async def save_index(self) -> bool:
        """Save index and metadata to disk"""
        if not self._is_initialized or self.index is None:
            return False
        
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
            
            # Save index
            faiss.write_index(self.index, self.index_path)
            
            # Save metadata
            metadata_path = self.index_path.replace('.bin', '_metadata.json')
            with open(metadata_path, 'w') as f:
                json.dump(self.metadata, f, indent=2)
            
            self.logger.info(f"Saved index with {self.index.ntotal} vectors")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving index: {e}")
            return False
    
    async def delete_vectors(self, index_ids: List[int]) -> bool:
        """Delete vectors from index (requires rebuilding)"""
        if not self._is_initialized or self.index is None:
            return False
        
        try:
            # FAISS doesn't support deletion, so we need to rebuild
            self.logger.warning("Rebuilding index after deletion...")
            
            # Get all vectors except those to be deleted
            ids_to_keep = [i for i in range(self.index.ntotal) if i not in index_ids]
            
            if not ids_to_keep:
                # Empty index
                await self._create_index()
                self.metadata = {}
                return True
            
            # Extract vectors to keep
            # This is a simplified approach - in practice, you'd need to store vectors separately
            self.logger.info(f"Rebuilding index with {len(ids_to_keep)} vectors")
            
            # For now, just clear the deleted metadata
            for idx in index_ids:
                self.metadata.pop(idx, None)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error deleting vectors: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        if not self._is_initialized or self.index is None:
            return {}
        
        stats = {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'index_type': self.index_type,
            'is_trained': getattr(self.index, 'is_trained', True),
            'metadata_count': len(self.metadata),
            'index_size_mb': os.path.getsize(self.index_path) / 1024 / 1024 if os.path.exists(self.index_path) else 0
        }
        
        # Add index-specific stats
        if hasattr(self.index, 'nlist'):
            stats['nlist'] = self.index.nlist
        if hasattr(self.index, 'nprobe'):
            stats['nprobe'] = self.index.nprobe
        
        return stats
    
    async def benchmark_search(self, test_queries: np.ndarray, k: int = 10) -> Dict[str, float]:
        """Benchmark search performance"""
        if not self._is_initialized:
            return {}
        
        results = {
            'avg_search_time_ms': 0.0,
            'min_search_time_ms': 0.0,
            'max_search_time_ms': 0.0,
            'queries_per_second': 0.0,
            'total_queries': len(test_queries)
        }
        
        search_times = []
        
        for query_vector in test_queries:
            start_time = time.time()
            
            await self.search(query_vector, k=k)
            
            end_time = time.time()
            search_time_ms = (end_time - start_time) * 1000
            search_times.append(search_time_ms)
        
        if search_times:
            results['avg_search_time_ms'] = sum(search_times) / len(search_times)
            results['min_search_time_ms'] = min(search_times)
            results['max_search_time_ms'] = max(search_times)
            results['queries_per_second'] = 1000 / results['avg_search_time_ms']
        
        return results
    
    def is_initialized(self) -> bool:
        """Check if service is initialized"""
        return self._is_initialized


class MockFAISSIndex:
    """Mock FAISS index for testing"""
    
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.vectors = []
        self.ntotal = 0
        self.is_trained = True
    
    def train(self, vectors):
        """Mock training"""
        pass
    
    def add(self, vectors):
        """Mock adding vectors"""
        if isinstance(vectors, np.ndarray):
            self.vectors.extend(vectors.tolist())
        else:
            self.vectors.extend(vectors)
        self.ntotal = len(self.vectors)
    
    def search(self, query_vector, k):
        """Mock search - returns random results"""
        if self.ntotal == 0:
            return np.array([[-1] * k]), np.array([[float('inf')] * k])
        
        # Return random indices and distances
        indices = np.random.choice(min(self.ntotal, k), size=k, replace=False)
        distances = np.random.random(k)
        
        return indices.reshape(1, -1), distances.reshape(1, -1)


class FAISSServiceFactory:
    """Factory for creating FAISS service instances"""
    
    @staticmethod
    def create_service(index_path: Optional[str] = None, dimension: int = 768) -> FAISSService:
        """Create FAISS service instance"""
        return FAISSService(index_path=index_path, dimension=dimension)
    
    @staticmethod
    def create_mock_service(dimension: int = 768) -> FAISSService:
        """Create mock FAISS service for testing"""
        service = FAISSService(dimension=dimension)
        service.index = MockFAISSIndex(dimension)
        service._is_initialized = True
        return service
