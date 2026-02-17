#!/usr/bin/env python3
"""
RAG Pipeline for Phase 5
Integrates data from all phases for comprehensive travel recommendations
"""

import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
import numpy as np
from datetime import datetime

try:
    import faiss
    from sentence_transformers import SentenceTransformer
    FAISS_AVAILABLE = True
except ImportError:
    print("Warning: FAISS or sentence-transformers not available. Using fallback.")
    FAISS_AVAILABLE = False

class RAGPipeline:
    """RAG Pipeline for travel recommendation system"""
    
    def __init__(self):
        self.vector_index = None
        self.embedding_model = None
        self.documents = []
        self.metadata = []
        self.initialized = False
        
    async def initialize(self):
        """Initialize the RAG pipeline"""
        try:
            # Load data from Phase 1
            await self._load_phase_1_data()
            
            # Initialize embedding model
            if FAISS_AVAILABLE:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                await self._build_vector_index()
            
            self.initialized = True
            print("✅ RAG Pipeline initialized successfully")
            
        except Exception as e:
            print(f"❌ RAG Pipeline initialization failed: {e}")
            raise
    
    async def _load_phase_1_data(self):
        """Load travel data from Phase 1"""
        phase_1_data_path = Path(__file__).parent.parent.parent.parent / "phase_1" / "data"
        
        # Load destinations
        destinations_file = phase_1_data_path / "destinations" / "incredible_india_destinations.json"
        if destinations_file.exists():
            with open(destinations_file, 'r', encoding='utf-8') as f:
                destinations = json.load(f)
                for dest in destinations:
                    doc_text = f"""
                    Destination: {dest.get('name', '')}
                    State: {dest.get('state', '')}
                    Description: {dest.get('description', '')}
                    Best Time: {dest.get('best_time_to_visit', '')}
                    Activities: {', '.join(dest.get('activities', []))}
                    Budget Range: {dest.get('budget_range', '')}
                    """
                    self.documents.append(doc_text.strip())
                    self.metadata.append({
                        "type": "destination",
                        "name": dest.get('name', ''),
                        "state": dest.get('state', ''),
                        "source": "phase_1_destinations"
                    })
        
        # Load itineraries
        itineraries_file = phase_1_data_path / "itineraries" / "sample_itineraries.json"
        if itineraries_file.exists():
            with open(itineraries_file, 'r', encoding='utf-8') as f:
                itineraries = json.load(f)
                for itinerary in itineraries:
                    doc_text = f"""
                    Itinerary: {itinerary.get('name', '')}
                    Duration: {itinerary.get('duration', '')} days
                    Budget: {itinerary.get('budget', '')}
                    Description: {itinerary.get('description', '')}
                    Highlights: {', '.join(itinerary.get('highlights', []))}
                    """
                    self.documents.append(doc_text.strip())
                    self.metadata.append({
                        "type": "itinerary",
                        "name": itinerary.get('name', ''),
                        "duration": itinerary.get('duration', ''),
                        "source": "phase_1_itineraries"
                    })
        
        # Load safety guidelines
        safety_file = phase_1_data_path / "safety" / "safety_guidelines.json"
        if safety_file.exists():
            with open(safety_file, 'r', encoding='utf-8') as f:
                safety_guidelines = json.load(f)
                for guideline in safety_guidelines:
                    doc_text = f"""
                    Safety Topic: {guideline.get('name', '')}
                    Category: {guideline.get('category', '')}
                    Guidelines: {guideline.get('content', '')}
                    """
                    self.documents.append(doc_text.strip())
                    self.metadata.append({
                        "type": "safety",
                        "name": guideline.get('name', ''),
                        "category": guideline.get('category', ''),
                        "source": "phase_1_safety"
                    })
        
        # Load budget guides
        budget_file = phase_1_data_path / "budget" / "budget_guides.json"
        if budget_file.exists():
            with open(budget_file, 'r', encoding='utf-8') as f:
                budget_guides = json.load(f)
                for guide in budget_guides:
                    doc_text = f"""
                    Budget Guide: {guide.get('name', '')}
                    Category: {guide.get('category', '')}
                    Daily Budget: {guide.get('daily_budget', '')}
                    Tips: {guide.get('tips', '')}
                    """
                    self.documents.append(doc_text.strip())
                    self.metadata.append({
                        "type": "budget",
                        "name": guide.get('name', ''),
                        "category": guide.get('category', ''),
                        "source": "phase_1_budget"
                    })
        
        print(f"✅ Loaded {len(self.documents)} documents from Phase 1")
    
    async def _build_vector_index(self):
        """Build FAISS vector index for document retrieval"""
        if not FAISS_AVAILABLE or not self.documents:
            return
        
        try:
            # Generate embeddings
            embeddings = self.embedding_model.encode(self.documents)
            
            # Create FAISS index
            dimension = embeddings.shape[1]
            self.vector_index = faiss.IndexFlatL2(dimension)
            self.vector_index.add(embeddings.astype(np.float32))
            
            print(f"✅ Built vector index with {len(embeddings)} documents")
            
        except Exception as e:
            print(f"❌ Failed to build vector index: {e}")
    
    async def process_query(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """Process user query and retrieve relevant documents"""
        start_time = datetime.now()
        
        try:
            if not self.initialized:
                return await self._fallback_response(query)
            
            # Retrieve relevant documents
            if FAISS_AVAILABLE and self.vector_index and self.embedding_model:
                relevant_docs = await self._retrieve_documents(query, top_k)
            else:
                relevant_docs = await self._simple_keyword_search(query, top_k)
            
            # Generate context
            context = self._build_context(relevant_docs)
            
            # Generate response (simplified for now)
            response = await self._generate_response(query, context, relevant_docs)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "response": response,
                "context": context,
                "sources": [doc["metadata"] for doc in relevant_docs],
                "confidence": self._calculate_confidence(relevant_docs),
                "processing_time": processing_time
            }
            
        except Exception as e:
            print(f"❌ Query processing failed: {e}")
            return await self._fallback_response(query)
    
    async def _retrieve_documents(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Retrieve relevant documents using vector search"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])
            
            # Search vector index
            distances, indices = self.vector_index.search(query_embedding.astype(np.float32), top_k)
            
            # Retrieve documents
            relevant_docs = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx < len(self.documents):
                    relevant_docs.append({
                        "document": self.documents[idx],
                        "metadata": self.metadata[idx],
                        "score": 1 / (1 + distance),  # Convert distance to similarity score
                        "rank": i + 1
                    })
            
            return relevant_docs
            
        except Exception as e:
            print(f"❌ Document retrieval failed: {e}")
            return []
    
    async def _simple_keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Fallback keyword search"""
        query_lower = query.lower()
        relevant_docs = []
        
        for i, doc in enumerate(self.documents):
            score = 0
            # Simple keyword matching
            for word in query_lower.split():
                if word in doc.lower():
                    score += 1
            
            if score > 0:
                relevant_docs.append({
                    "document": doc,
                    "metadata": self.metadata[i],
                    "score": score / len(query_lower.split()),
                    "rank": len(relevant_docs) + 1
                })
        
        # Sort by score and return top_k
        relevant_docs.sort(key=lambda x: x["score"], reverse=True)
        return relevant_docs[:top_k]
    
    def _build_context(self, relevant_docs: List[Dict[str, Any]]) -> str:
        """Build context from relevant documents"""
        context_parts = []
        
        for doc in relevant_docs:
            metadata = doc["metadata"]
            context_parts.append(f"""
            {metadata['type'].title()}: {metadata.get('name', '')}
            {doc['document'][:200]}...
            """)
        
        return "\n".join(context_parts)
    
    async def _generate_response(self, query: str, context: str, relevant_docs: List[Dict[str, Any]]) -> str:
        """Generate response based on query and context"""
        # Simple response generation (would use LLM in production)
        response_parts = [f"Based on the travel information I found:"]
        
        for doc in relevant_docs[:2]:  # Use top 2 documents
            metadata = doc["metadata"]
            if metadata["type"] == "destination":
                response_parts.append(f"• {metadata.get('name', '')} in {metadata.get('state', '')} could be a great choice.")
            elif metadata["type"] == "itinerary":
                response_parts.append(f"• Consider the {metadata.get('name', '')} itinerary ({metadata.get('duration', '')} days).")
            elif metadata["type"] == "safety":
                response_parts.append(f"• For safety: {metadata.get('name', '')}")
            elif metadata["type"] == "budget":
                response_parts.append(f"• Budget tip: {metadata.get('name', '')}")
        
        response_parts.append(f"\nI found {len(relevant_docs)} relevant pieces of information to help with your query.")
        
        return "\n".join(response_parts)
    
    def _calculate_confidence(self, relevant_docs: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on document relevance"""
        if not relevant_docs:
            return 0.0
        
        avg_score = sum(doc["score"] for doc in relevant_docs) / len(relevant_docs)
        return min(avg_score, 1.0)
    
    async def _fallback_response(self, query: str) -> Dict[str, Any]:
        """Fallback response when RAG is not available"""
        return {
            "response": f"I understand you're asking about: {query}\n\nI'm currently in fallback mode. The RAG system is not fully initialized, but I can provide basic assistance. Please check the system health status for more details.",
            "context": "",
            "sources": [],
            "confidence": 0.1,
            "processing_time": 0.1
        }
