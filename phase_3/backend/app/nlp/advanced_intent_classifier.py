import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import json

from ..models.agent_models import IntentClassification


class AdvancedIntentClassifier:
    """Advanced intent classifier using transformer models"""
    
    def __init__(self, model_name: str = "bert-base-uncased"):
        self.logger = logging.getLogger("AdvancedIntentClassifier")
        self.model_name = model_name
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Initialize models
        self.intent_tokenizer = None
        self.intent_model = None
        self.embedding_model = None
        
        # Intent labels
        self.intent_labels = [
            'destinationQuery', 'itineraryRequest', 'safetyInquiry', 
            'budgetQuestion', 'emergencyInfo', 'transportationQuery',
            'accommodationQuery', 'activityQuery', 'weatherQuery',
            'culturalQuery', 'generalInquiry', 'unknown'
        ]
        
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize the advanced models"""
        try:
            self.logger.info("Initializing advanced intent classifier...")
            
            # Load intent classification model
            self.intent_tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.intent_model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name, 
                num_labels=len(self.intent_labels)
            )
            self.intent_model.to(self.device)
            self.intent_model.eval()
            
            # Load sentence transformer for embeddings
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.embedding_model.to(self.device)
            
            self._initialized = True
            self.logger.info("Advanced intent classifier initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize advanced intent classifier: {e}")
            raise
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better classification"""
        # Convert to lowercase and strip
        text = text.lower().strip()
        
        # Remove special characters but keep important ones
        import re
        text = re.sub(r'[^\w\s\?\!\.\,\-]', ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def _extract_features(self, text: str) -> Dict[str, float]:
        """Extract linguistic features for enhanced classification"""
        features = {}
        
        # Length features
        features['text_length'] = len(text)
        features['word_count'] = len(text.split())
        features['char_count'] = len(text.replace(' ', ''))
        
        # Question features
        features['has_question'] = float(any(q in text.lower() for q in ['?', 'what', 'how', 'where', 'when', 'why']))
        features['is_question'] = float(text.strip().endswith('?'))
        
        # Travel-specific features
        travel_keywords = ['travel', 'trip', 'visit', 'go', 'destination', 'place', 'location']
        features['travel_keywords'] = float(sum(1 for kw in travel_keywords if kw in text.lower()))
        
        # Emergency features
        emergency_keywords = ['emergency', 'urgent', 'help', 'danger', 'safe', 'risk']
        features['emergency_keywords'] = float(sum(1 for kw in emergency_keywords if kw in text.lower()))
        
        # Budget features
        budget_keywords = ['cost', 'price', 'budget', 'money', 'expensive', 'cheap', '₹', 'rs']
        features['budget_keywords'] = float(sum(1 for kw in budget_keywords if kw in text.lower()))
        
        return features
    
    async def classify_intent(self, query: str) -> IntentClassification:
        """Classify intent using advanced NLP models"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Preprocess text
            processed_text = self._preprocess_text(query)
            
            # Extract features
            features = self._extract_features(processed_text)
            
            # Get transformer predictions
            with torch.no_grad():
                # Tokenize input
                inputs = self.intent_tokenizer(
                    processed_text,
                    return_tensors="pt",
                    truncation=True,
                    padding=True,
                    max_length=512
                )
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                # Get model predictions
                outputs = self.intent_model(**inputs)
                logits = outputs.logits
                probabilities = F.softmax(logits, dim=-1)
                
                # Convert to numpy
                probs = probabilities.cpu().numpy()[0]
            
            # Create intent scores dictionary
            intent_scores = {}
            for i, label in enumerate(self.intent_labels):
                intent_scores[label] = float(probs[i])
            
            # Apply feature-based adjustments
            intent_scores = self._apply_feature_adjustments(intent_scores, features, processed_text)
            
            # Normalize scores
            total_score = sum(intent_scores.values())
            if total_score > 0:
                intent_scores = {k: v/total_score for k, v in intent_scores.items()}
            
            # Determine primary intent
            primary_intent = max(intent_scores, key=intent_scores.get)
            confidence = intent_scores[primary_intent]
            
            # Apply confidence threshold
            if confidence < 0.3:
                primary_intent = 'generalInquiry'
                confidence = max(intent_scores.get('generalInquiry', 0.5), 0.5)
            
            return IntentClassification(
                intent=primary_intent,
                confidence=confidence,
                allIntents=intent_scores
            )
            
        except Exception as e:
            self.logger.error(f"Advanced intent classification failed: {e}")
            # Fallback to simple classification
            return self._fallback_classification(query)
    
    def _apply_feature_adjustments(
        self, 
        intent_scores: Dict[str, float], 
        features: Dict[str, float],
        text: str
    ) -> Dict[str, float]:
        """Apply feature-based adjustments to intent scores"""
        adjusted_scores = intent_scores.copy()
        
        # Boost emergency intent based on keywords
        if features['emergency_keywords'] > 0:
            adjusted_scores['emergencyInfo'] *= (1 + features['emergency_keywords'] * 0.5)
            adjusted_scores['safetyInquiry'] *= (1 + features['emergency_keywords'] * 0.3)
        
        # Boost budget intent based on keywords
        if features['budget_keywords'] > 0:
            adjusted_scores['budgetQuestion'] *= (1 + features['budget_keywords'] * 0.4)
        
        # Boost travel-related intents
        if features['travel_keywords'] > 0:
            adjusted_scores['destinationQuery'] *= (1 + features['travel_keywords'] * 0.3)
            adjusted_scores['itineraryRequest'] *= (1 + features['travel_keywords'] * 0.2)
        
        # Question detection
        if features['is_question'] > 0:
            question_intents = ['destinationQuery', 'itineraryRequest', 'safetyInquiry', 'budgetQuestion']
            for intent in question_intents:
                if intent in adjusted_scores:
                    adjusted_scores[intent] *= 1.2
        
        return adjusted_scores
    
    def _fallback_classification(self, query: str) -> IntentClassification:
        """Fallback classification using simple keyword matching"""
        query_lower = query.lower()
        
        # Simple keyword-based classification
        if any(word in query_lower for word in ['emergency', 'urgent', 'help']):
            return IntentClassification(
                intent='emergencyInfo',
                confidence=0.7,
                allIntents={'emergencyInfo': 0.7, 'generalInquiry': 0.3}
            )
        elif any(word in query_lower for word in ['destination', 'place', 'visit', 'go']):
            return IntentClassification(
                intent='destinationQuery',
                confidence=0.6,
                allIntents={'destinationQuery': 0.6, 'generalInquiry': 0.4}
            )
        elif any(word in query_lower for word in ['plan', 'itinerary', 'schedule']):
            return IntentClassification(
                intent='itineraryRequest',
                confidence=0.6,
                allIntents={'itineraryRequest': 0.6, 'generalInquiry': 0.4}
            )
        elif any(word in query_lower for word in ['safe', 'danger', 'risk']):
            return IntentClassification(
                intent='safetyInquiry',
                confidence=0.6,
                allIntents={'safetyInquiry': 0.6, 'generalInquiry': 0.4}
            )
        elif any(word in query_lower for word in ['cost', 'price', 'budget', 'money']):
            return IntentClassification(
                intent='budgetQuestion',
                confidence=0.6,
                allIntents={'budgetQuestion': 0.6, 'generalInquiry': 0.4}
            )
        else:
            return IntentClassification(
                intent='generalInquiry',
                confidence=0.5,
                allIntents={'generalInquiry': 0.5, 'unknown': 0.5}
            )
    
    async def get_text_embeddings(self, texts: List[str]) -> np.ndarray:
        """Get text embeddings for semantic search"""
        if not self._initialized:
            await self.initialize()
        
        try:
            embeddings = self.embedding_model.encode(texts, convert_to_numpy=True)
            return embeddings
        except Exception as e:
            self.logger.error(f"Failed to get embeddings: {e}")
            # Fallback to simple embeddings
            return np.random.rand(len(texts), 384)
    
    async def semantic_search(
        self, 
        query: str, 
        documents: List[str], 
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Perform semantic search on documents"""
        try:
            # Get embeddings
            query_embedding = await self.get_text_embeddings([query])
            doc_embeddings = await self.get_text_embeddings(documents)
            
            # Calculate similarities
            similarities = np.dot(query_embedding, doc_embeddings.T).flatten()
            
            # Get top results
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            results = []
            for idx in top_indices:
                results.append({
                    'document': documents[idx],
                    'score': float(similarities[idx]),
                    'index': int(idx)
                })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Semantic search failed: {e}")
            return []
    
    async def extract_entities_advanced(self, text: str) -> Dict[str, List[str]]:
        """Advanced entity extraction using NLP models"""
        entities = {
            'locations': [],
            'activities': [],
            'duration': [],
            'budget': [],
            'time': [],
            'transportation': [],
            'accommodation': [],
            'emergency': []
        }
        
        try:
            # Use spaCy for NER if available
            import spacy
            nlp = spacy.load("en_core_web_sm")
            doc = nlp(text)
            
            # Extract entities
            for ent in doc.ents:
                if ent.label_ in ['GPE', 'LOC']:  # Geographical entities
                    entities['locations'].append(ent.text)
                elif ent.label_ == 'DATE':
                    entities['time'].append(ent.text)
                elif ent.label_ == 'MONEY':
                    entities['budget'].append(ent.text)
            
        except Exception as e:
            self.logger.warning(f"Advanced entity extraction failed: {e}")
            # Fallback to regex-based extraction
            return self._extract_entities_regex(text)
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def _extract_entities_regex(self, text: str) -> Dict[str, List[str]]:
        """Fallback regex-based entity extraction"""
        import re
        
        entities = {
            'locations': [],
            'activities': [],
            'duration': [],
            'budget': [],
            'time': [],
            'transportation': [],
            'accommodation': [],
            'emergency': []
        }
        
        # Location patterns
        location_patterns = [
            r'\b(taj mahal|goa|kerala|rajasthan|delhi|mumbai|bangalore|agra|jaipur|varanasi)\b',
            r'\b(north india|south india|east india|west india|northeast)\b',
            r'\b(beach|mountain|hill station|backwater|desert|forest)\b'
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['locations'].extend(matches)
        
        # Activity patterns
        activity_patterns = [
            r'\b(trekking|hiking|swimming|photography|sightseeing|shopping)\b',
            r'\b(camping|wildlife|safari|boating|rafting|paragliding)\b'
        ]
        
        for pattern in activity_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['activities'].extend(matches)
        
        # Duration patterns
        duration_patterns = [
            r'\b(\d+)\s*(days?|nights?)\b',
            r'\b(\d+)\s*(week|weeks)\b',
            r'\b(weekend|short trip|long vacation)\b'
        ]
        
        for pattern in duration_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['duration'].extend([str(match[0]) if isinstance(match, tuple) else str(match) for match in matches])
        
        return entities
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of the advanced classifier"""
        return {
            "status": "healthy" if self._initialized else "uninitialized",
            "model_name": self.model_name,
            "device": str(self.device),
            "intent_labels": self.intent_labels,
            "timestamp": datetime.now().isoformat()
        }
