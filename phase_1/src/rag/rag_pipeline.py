"""
RAG Pipeline - Retrieval-Augmented Generation Pipeline
"""
import asyncio
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
import time
from dataclasses import dataclass

from ..llm.llm_service import LLMService
from ..vector_db.faiss_service import FAISSService
from ..embeddings.embedding_service import EmbeddingService
from ..utils.performance_monitor import PerformanceMonitor


@dataclass
class RAGConfig:
    """Configuration for RAG pipeline"""
    max_context_items: int = 5
    max_context_length: int = 2000
    similarity_threshold: float = 0.7
    max_tokens: int = 512
    temperature: float = 0.7
    include_sources: bool = True
    rerank_results: bool = True


@dataclass
class RAGResult:
    """Result from RAG pipeline"""
    answer: str
    sources: List[Dict[str, Any]]
    context_used: List[str]
    confidence: float
    response_time_ms: float
    query: str


class RAGPipeline:
    """Retrieval-Augmented Generation Pipeline"""
    
    def __init__(self, llm_service: LLMService, vector_db: FAISSService, 
                 embedding_service: EmbeddingService, config: RAGConfig):
        self.llm_service = llm_service
        self.vector_db = vector_db
        self.embedding_service = embedding_service
        self.config = config
        self.performance_monitor = PerformanceMonitor()
        self.logger = logging.getLogger(__name__)
        
        self._is_initialized = False
    
    async def initialize(self) -> bool:
        """Initialize all components"""
        try:
            self.logger.info("Initializing RAG pipeline...")
            
            # Initialize components
            llm_ready = await self.llm_service.initialize()
            vector_db_ready = await self.vector_db.initialize()
            embedding_ready = await self.embedding_service.initialize()
            
            if not all([llm_ready, vector_db_ready, embedding_ready]):
                self.logger.error("Failed to initialize RAG components")
                return False
            
            self._is_initialized = True
            self.logger.info("RAG pipeline initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error initializing RAG pipeline: {e}")
            return False
    
    async def process_query(self, query: str) -> RAGResult:
        """Process a user query through the RAG pipeline"""
        if not self._is_initialized:
            raise RuntimeError("RAG pipeline not initialized")
        
        start_time = time.time()
        
        try:
            # Step 1: Generate query embedding
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            # Step 2: Retrieve relevant documents
            search_results = await self.vector_db.search(query_embedding, k=self.config.max_context_items * 2)
            
            # Step 3: Get document metadata and filter
            documents = await self._retrieve_documents(search_results)
            
            # Step 4: Rerank and select context
            context = await self._select_context(documents, query)
            
            # Step 5: Generate response
            answer = await self._generate_response(query, context)
            
            # Step 6: Calculate confidence
            confidence = await self._calculate_confidence(query, context, answer)
            
            # Step 7: Prepare result
            response_time_ms = (time.time() - start_time) * 1000
            
            result = RAGResult(
                answer=answer,
                sources=[doc.get('metadata', {}) for doc in context],
                context_used=[doc.get('content', '') for doc in context],
                confidence=confidence,
                response_time_ms=response_time_ms,
                query=query
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            raise
    
    async def _retrieve_documents(self, search_results: List[Tuple[int, float]]) -> List[Dict[str, Any]]:
        """Retrieve documents based on search results"""
        documents = []
        
        for idx, distance in search_results:
            # Filter by similarity threshold
            similarity = 1 / (1 + distance)  # Convert distance to similarity
            if similarity < self.config.similarity_threshold:
                continue
            
            # Get metadata
            metadata = await self.vector_db.get_metadata(idx)
            if metadata:
                documents.append({
                    'id': idx,
                    'content': metadata.get('content', ''),
                    'metadata': metadata,
                    'similarity': similarity,
                    'distance': distance
                })
        
        return documents
    
    async def _select_context(self, documents: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Select and rank context documents"""
        if not documents:
            return []
        
        # Rerank if enabled
        if self.config.rerank_results:
            documents = await self._rerank_documents(documents, query)
        
        # Select top documents
        selected = documents[:self.config.max_context_items]
        
        # Truncate content if too long
        total_length = 0
        truncated = []
        
        for doc in selected:
            content = doc.get('content', '')
            if total_length + len(content) > self.config.max_context_length:
                # Truncate this document
                remaining = self.config.max_context_length - total_length
                if remaining > 100:  # Only include if meaningful
                    doc['content'] = content[:remaining] + "..."
                    truncated.append(doc)
                break
            else:
                truncated.append(doc)
                total_length += len(content)
        
        return truncated
    
    async def _rerank_documents(self, documents: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Rerank documents based on query relevance"""
        # Simple reranking based on content similarity
        # In practice, you might use a cross-encoder or more sophisticated method
        
        query_embedding = await self.embedding_service.generate_embedding(query)
        
        for doc in documents:
            content = doc.get('content', '')
            if content:
                content_embedding = await self.embedding_service.generate_embedding(content)
                
                # Calculate cosine similarity
                similarity = np.dot(query_embedding, content_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(content_embedding)
                )
                
                # Combine with original similarity
                doc['rerank_score'] = (doc.get('similarity', 0) + similarity) / 2
            else:
                doc['rerank_score'] = doc.get('similarity', 0)
        
        # Sort by rerank score
        documents.sort(key=lambda x: x.get('rerank_score', 0), reverse=True)
        
        return documents
    
    async def _generate_response(self, query: str, context: List[Dict[str, Any]]) -> str:
        """Generate response using LLM with context"""
        if not context:
            # Fallback response without context
            fallback_prompt = f"""You are a helpful travel assistant for India. Answer the following question based on your general knowledge:

Question: {query}

Provide a helpful and informative answer:"""
            
            return await self.llm_service.generate_text(
                fallback_prompt, 
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
        
        # Build context-aware prompt
        context_text = "\n\n".join([
            f"Source {i+1}: {doc.get('content', '')}"
            for i, doc in enumerate(context)
        ])
        
        prompt = f"""You are a helpful travel assistant for India. Based on the following information, answer the user's question.

Context Information:
{context_text}

Question: {query}

Instructions:
1. Use only the provided context information to answer
2. If the context doesn't contain enough information, say so politely
3. Provide specific and helpful details
4. Include relevant practical information
5. Be concise but comprehensive

Answer:"""
        
        return await self.llm_service.generate_text(
            prompt,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature
        )
    
    async def _calculate_confidence(self, query: str, context: List[Dict[str, Any]], answer: str) -> float:
        """Calculate confidence score for the response"""
        if not context:
            return 0.3  # Low confidence for fallback responses
        
        # Base confidence from context similarity
        avg_similarity = sum(doc.get('similarity', 0) for doc in context) / len(context)
        
        # Adjust based on answer quality
        answer_length = len(answer)
        if answer_length < 50:
            length_factor = 0.5  # Too short
        elif answer_length > 500:
            length_factor = 0.8  # Too long
        else:
            length_factor = 1.0  # Good length
        
        # Check for uncertainty indicators
        uncertainty_phrases = ["i'm not sure", "i don't know", "unclear", "might be", "perhaps"]
        uncertainty_count = sum(1 for phrase in uncertainty_phrases if phrase in answer.lower())
        uncertainty_factor = max(0.3, 1.0 - (uncertainty_count * 0.2))
        
        # Calculate final confidence
        confidence = avg_similarity * length_factor * uncertainty_factor
        confidence = max(0.0, min(1.0, confidence))
        
        return confidence
    
    async def batch_process(self, queries: List[str]) -> List[RAGResult]:
        """Process multiple queries in batch"""
        results = []
        
        for query in queries:
            try:
                result = await self.process_query(query)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error processing query '{query}': {e}")
                # Add error result
                results.append(RAGResult(
                    answer=f"Sorry, I encountered an error processing your query: {str(e)}",
                    sources=[],
                    context_used=[],
                    confidence=0.0,
                    response_time_ms=0.0,
                    query=query
                ))
        
        return results
    
    async def benchmark_pipeline(self, test_queries: List[str]) -> Dict[str, float]:
        """Benchmark pipeline performance"""
        if not self._is_initialized:
            return {}
        
        results = {
            'avg_response_time_ms': 0.0,
            'min_response_time_ms': 0.0,
            'max_response_time_ms': 0.0,
            'avg_confidence': 0.0,
            'success_rate': 0.0,
            'total_queries': len(test_queries)
        }
        
        response_times = []
        confidences = []
        successful_runs = 0
        
        for query in test_queries:
            try:
                result = await self.process_query(query)
                
                response_times.append(result.response_time_ms)
                confidences.append(result.confidence)
                successful_runs += 1
                
            except Exception as e:
                self.logger.error(f"Benchmark error for query '{query}': {e}")
        
        if successful_runs > 0:
            results['avg_response_time_ms'] = sum(response_times) / len(response_times)
            results['min_response_time_ms'] = min(response_times)
            results['max_response_time_ms'] = max(response_times)
            results['avg_confidence'] = sum(confidences) / len(confidences)
            results['success_rate'] = successful_runs / len(test_queries)
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        stats = {
            'is_initialized': self._is_initialized,
            'config': {
                'max_context_items': self.config.max_context_items,
                'max_context_length': self.config.max_context_length,
                'similarity_threshold': self.config.similarity_threshold,
                'max_tokens': self.config.max_tokens,
                'temperature': self.config.temperature
            }
        }
        
        if self._is_initialized:
            # Add component stats
            stats['llm_service'] = self.llm_service.get_model_info()
            stats['vector_db'] = self.vector_db.get_stats()
            stats['embedding_service'] = self.embedding_service.get_stats()
        
        return stats
    
    def is_initialized(self) -> bool:
        """Check if pipeline is initialized"""
        return self._is_initialized


class RAGPipelineFactory:
    """Factory for creating RAG pipeline instances"""
    
    @staticmethod
    def create_pipeline(llm_service: LLMService, vector_db: FAISSService, 
                       embedding_service: EmbeddingService, 
                       config: Optional[RAGConfig] = None) -> RAGPipeline:
        """Create RAG pipeline instance"""
        if config is None:
            config = RAGConfig()
        
        return RAGPipeline(llm_service, vector_db, embedding_service, config)
    
    @staticmethod
    def create_mock_pipeline() -> RAGPipeline:
        """Create mock RAG pipeline for testing"""
        from ..llm.llm_service import LLMServiceFactory
        from ..vector_db.faiss_service import FAISSServiceFactory
        from ..embeddings.embedding_service import EmbeddingServiceFactory
        
        llm_service = LLMServiceFactory.create_mock_service()
        vector_db = FAISSServiceFactory.create_mock_service()
        embedding_service = EmbeddingServiceFactory.create_mock_service()
        
        config = RAGConfig(max_context_items=3, max_tokens=256)
        
        pipeline = RAGPipeline(llm_service, vector_db, embedding_service, config)
        pipeline._is_initialized = True
        
        return pipeline
