from typing import Dict, List, Any, Optional
import re
import logging
from datetime import datetime

from ..models.agent_models import IntentClassification


class IntentClassifier:
    """Classifies user intents for routing to appropriate agents"""
    
    def __init__(self):
        self.logger = logging.getLogger("IntentClassifier")
        
        # Intent keywords and patterns
        self.intent_patterns = {
            'destinationQuery': [
                r'\b(destination|place|location|visit|go to|travel to|see|explore)\b',
                r'\b(where|what place|which destination)\b',
                r'\b(taj mahal|goa|kerala|rajasthan|delhi|mumbai|bangalore)\b',
            ],
            'itineraryRequest': [
                r'\b(itinerary|plan|schedule|trip|journey|tour)\b',
                r'\b(how many days|duration|stay for)\b',
                r'\b(what to do|activities|plan my trip)\b',
            ],
            'safetyInquiry': [
                r'\b(safe|danger|dangerous|risk|security)\b',
                r'\b(emergency|police|hospital|help)\b',
                r'\b(health|medical|insurance|vaccination)\b',
            ],
            'budgetQuestion': [
                r'\b(budget|cost|price|money|expense|cheap|expensive)\b',
                r'\b(how much|spend|afford|save)\b',
                r'\b(accommodation|food|transport|shopping)\b',
            ],
        }
        
        # Compile regex patterns
        self.compiled_patterns = {}
        for intent, patterns in self.intent_patterns.items():
            self.compiled_patterns[intent] = [
                re.compile(pattern, re.IGNORECASE) for pattern in patterns
            ]
    
    def classify_intent(self, query: str) -> IntentClassification:
        """Classify the intent of a user query"""
        
        query_lower = query.lower()
        
        # Calculate scores for each intent
        intent_scores = {}
        
        for intent, patterns in self.compiled_patterns.items():
            score = 0
            
            for pattern in patterns:
                matches = pattern.findall(query)
                score += len(matches)
                
                # Bonus for exact word matches
                words = query_lower.split()
                for word in words:
                    if pattern.search(word):
                        score += 2
            
            intent_scores[intent] = score
        
        # Normalize scores
        total_score = sum(intent_scores.values())
        if total_score > 0:
            intent_scores = {intent: score/total_score for intent, score in intent_scores.items()}
        
        # Determine primary intent
        if not intent_scores or max(intent_scores.values()) == 0:
            primary_intent = 'generalInquiry'
            confidence = 0.5
        else:
            primary_intent = max(intent_scores, key=intent_scores.get)
            confidence = intent_scores[primary_intent]
        
        # Ensure minimum confidence threshold
        if confidence < 0.2:
            primary_intent = 'generalInquiry'
            confidence = 0.5
        
        return IntentClassification(
            intent=primary_intent,
            confidence=confidence,
            allIntents=intent_scores
        )
    
    def extract_entities(self, query: str) -> Dict[str, List[str]]:
        """Extract entities from the query"""
        entities = {
            'locations': [],
            'activities': [],
            'duration': [],
            'budget': [],
            'time': [],
        }
        
        query_lower = query.lower()
        
        # Location entities
        location_patterns = [
            r'\b(taj mahal|goa|kerala|rajasthan|delhi|mumbai|bangalore|agra|jaipur|varanasi)\b',
            r'\b(north india|south india|east india|west india|northeast)\b',
            r'\b(beach|mountain|hill station|backwater|desert|forest)\b',
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, query_lower)
            entities['locations'].extend(matches)
        
        # Activity entities
        activity_patterns = [
            r'\b(trekking|hiking|swimming|photography|sightseeing|shopping)\b',
            r'\b(camping|wildlife|safari|boating|rafting|paragliding)\b',
            r'\b(cultural|historical|religious|adventure|relaxation)\b',
        ]
        
        for pattern in activity_patterns:
            matches = re.findall(pattern, query_lower)
            entities['activities'].extend(matches)
        
        # Duration entities
        duration_patterns = [
            r'\b(\d+)\s*(days?|nights?)\b',
            r'\b(\d+)\s*(week|weeks)\b',
            r'\b(weekend|short trip|long vacation)\b',
        ]
        
        for pattern in duration_patterns:
            matches = re.findall(pattern, query_lower)
            entities['duration'].extend([str(match) if isinstance(match, tuple) else match for match in matches])
        
        # Budget entities
        budget_patterns = [
            r'\b(₹\s*\d+|\d+\s*rupees|\d+\s*rs)\b',
            r'\b(cheap|budget|luxury|expensive|affordable)\b',
            r'\b(backpacker|mid-range|comfort|premium)\b',
        ]
        
        for pattern in budget_patterns:
            matches = re.findall(pattern, query_lower)
            entities['budget'].extend(matches)
        
        # Time entities
        time_patterns = [
            r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\b',
            r'\b(summer|winter|monsoon|spring|autumn)\b',
            r'\b(weekend|holiday|festival|vacation)\b',
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, query_lower)
            entities['time'].extend(matches)
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def get_contextual_info(self, query: str) -> Dict[str, Any]:
        """Get contextual information from the query"""
        entities = self.extract_entities(query)
        intent = self.classify_intent(query)
        
        context = {
            'intent': intent.intent,
            'confidence': intent.confidence,
            'entities': entities,
            'query_length': len(query.split()),
            'has_locations': len(entities['locations']) > 0,
            'has_activities': len(entities['activities']) > 0,
            'has_duration': len(entities['duration']) > 0,
            'has_budget': len(entities['budget']) > 0,
            'has_time': len(entities['time']) > 0,
        }
        
        # Add specific context based on intent
        if intent.intent == 'destinationQuery':
            context['focus'] = 'location_discovery'
        elif intent.intent == 'itineraryRequest':
            context['focus'] = 'trip_planning'
        elif intent.intent == 'safetyInquiry':
            context['focus'] = 'safety_information'
        elif intent.intent == 'budgetQuestion':
            context['focus'] = 'budget_planning'
        else:
            context['focus'] = 'general_inquiry'
        
        return context
    
    def is_travel_query(self, query: str) -> bool:
        """Determine if this is a travel-related query"""
        travel_keywords = [
            'travel', 'trip', 'journey', 'vacation', 'holiday', 'tour',
            'visit', 'destination', 'place', 'location', 'go to', 'see',
            'india', 'delhi', 'mumbai', 'goa', 'kerala', 'taj mahal',
            'hotel', 'flight', 'train', 'bus', 'transport',
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in travel_keywords)
    
    def get_query_complexity(self, query: str) -> str:
        """Assess the complexity of the query"""
        word_count = len(query.split())
        entity_count = len(self.extract_entities(query))
        
        if word_count <= 5 and entity_count <= 1:
            return 'simple'
        elif word_count <= 15 and entity_count <= 3:
            return 'moderate'
        else:
            return 'complex'
    
    async def classify_with_context(self, query: str) -> Dict[str, Any]:
        """Classify intent with full context analysis"""
        classification = self.classify_intent(query)
        entities = self.extract_entities(query)
        context = self.get_contextual_info(query)
        
        return {
            'classification': classification,
            'entities': entities,
            'context': context,
            'is_travel_query': self.is_travel_query(query),
            'complexity': self.get_query_complexity(query),
            'timestamp': datetime.now().isoformat(),
        }
