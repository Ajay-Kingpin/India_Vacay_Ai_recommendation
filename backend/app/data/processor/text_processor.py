"""
Text Processor - Processes and cleans scraped text data
"""
import re
import html
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging


class TextProcessor:
    """Processes and cleans text data from various sources"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Common text patterns to clean
        self.patterns_to_remove = [
            r'\s+',  # Multiple spaces
            r'\n+',  # Multiple newlines
            r'\t+',  # Multiple tabs
            r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/\@\#\$\%\&\*\+\=\|\\\~\`]',  # Special chars except punctuation
        ]
        
        # Indian currency patterns
        self.currency_patterns = [
            r'₹\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'Rs\.?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'INR\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'rupees?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
        ]
        
        # Duration patterns
        self.duration_patterns = [
            r'(\d+)\s*days?',
            r'(\d+)\s*nights?',
            r'(\d+)\s*hours?',
            r'(\d+)\s*minutes?',
        ]
        
        # Location patterns
        self.location_patterns = [
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # Capitalized words (likely places)
            r'\b([A-Z]{2,})\b',  # All caps (likely abbreviations)
        ]
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
            
        # Decode HTML entities
        text = html.unescape(text)
        
        # Remove unwanted patterns
        for pattern in self.patterns_to_remove:
            text = re.sub(pattern, ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip and return
        return text.strip()
    
    def extract_currency_info(self, text: str) -> List[Dict]:
        """Extract currency information from text"""
        currency_info = []
        
        for pattern in self.currency_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(',', '')
                try:
                    amount = float(amount_str)
                    currency_info.append({
                        'amount': amount,
                        'currency': 'INR',
                        'context': match.group(0),
                        'position': match.start()
                    })
                except ValueError:
                    continue
                    
        return currency_info
    
    def extract_duration_info(self, text: str) -> List[Dict]:
        """Extract duration information from text"""
        duration_info = []
        
        for pattern in self.duration_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = int(match.group(1))
                    unit = match.group(0).lower().replace(str(value), '').strip()
                    
                    duration_info.append({
                        'value': value,
                        'unit': unit,
                        'context': match.group(0),
                        'position': match.start()
                    })
                except ValueError:
                    continue
                    
        return duration_info
    
    def extract_locations(self, text: str) -> List[str]:
        """Extract potential location names from text"""
        locations = []
        
        # Extract capitalized words and phrases
        for pattern in self.location_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                location = match.group(1).strip()
                if len(location) > 2 and location.lower() not in ['the', 'and', 'for', 'with', 'from']:
                    locations.append(location)
                    
        # Remove duplicates and filter
        unique_locations = list(set(locations))
        
        # Filter out common non-location words
        non_locations = {
            'the', 'and', 'for', 'with', 'from', 'that', 'this', 'have', 'will',
            'not', 'but', 'they', 'what', 'when', 'where', 'how', 'can', 'may'
        }
        
        filtered_locations = [
            loc for loc in unique_locations 
            if loc.lower() not in non_locations and len(loc) > 2
        ]
        
        return filtered_locations[:20]  # Limit to top 20
    
    def extract_seasonal_info(self, text: str) -> List[str]:
        """Extract seasonal information from text"""
        seasons = []
        
        season_keywords = {
            'winter': ['winter', 'december', 'january', 'february', 'cold', 'snow'],
            'summer': ['summer', 'march', 'april', 'may', 'june', 'hot', 'heat'],
            'monsoon': ['monsoon', 'rain', 'rainy', 'july', 'august', 'september'],
            'spring': ['spring', 'march', 'april', 'flowers', 'bloom'],
            'autumn': ['autumn', 'fall', 'october', 'november']
        }
        
        text_lower = text.lower()
        
        for season, keywords in season_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                seasons.append(season)
                
        return list(set(seasons))
    
    def extract_activity_types(self, text: str) -> List[str]:
        """Extract activity types from text"""
        activities = []
        
        activity_keywords = {
            'adventure': ['trekking', 'hiking', 'climbing', 'rafting', 'paragliding', 'skiing'],
            'cultural': ['temple', 'museum', 'heritage', 'culture', 'tradition', 'festival'],
            'nature': ['wildlife', 'safari', 'nature', 'forest', 'mountain', 'beach'],
            'spiritual': ['meditation', 'yoga', 'spiritual', 'ashram', 'pilgrimage'],
            'food': ['cuisine', 'food', 'restaurant', 'local', 'dish', 'cooking'],
            'shopping': ['market', 'shopping', 'souvenir', 'crafts', 'bazaar']
        }
        
        text_lower = text.lower()
        
        for activity, keywords in activity_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                activities.append(activity)
                
        return list(set(activities))
    
    def chunk_text(self, text: str, chunk_size: int = 800, overlap: int = 200) -> List[Dict]:
        """Split text into overlapping chunks"""
        if not text or len(text) <= chunk_size:
            return [{'content': text, 'chunk_id': 0, 'size': len(text)}]
            
        chunks = []
        words = text.split()
        chunk_id = 0
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunks.append({
                'content': chunk_text,
                'chunk_id': chunk_id,
                'size': len(chunk_words),
                'start_pos': i,
                'end_pos': min(i + chunk_size, len(words))
            })
            
            chunk_id += 1
            
        return chunks
    
    def extract_key_phrases(self, text: str, max_phrases: int = 10) -> List[str]:
        """Extract key phrases from text"""
        # Simple keyword extraction based on frequency and importance
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out stop words
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it',
            'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how'
        }
        
        filtered_words = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Count word frequency
        word_freq = {}
        for word in filtered_words:
            word_freq[word] = word_freq.get(word, 0) + 1
            
        # Get most frequent words
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        # Extract phrases (2-3 word combinations)
        phrases = []
        text_words = text.split()
        
        for i in range(len(text_words) - 1):
            # 2-word phrases
            phrase = ' '.join(text_words[i:i+2]).lower()
            if phrase.replace(' ', '') not in stop_words and len(phrase) > 5:
                phrases.append(phrase)
                
        for i in range(len(text_words) - 2):
            # 3-word phrases
            phrase = ' '.join(text_words[i:i+3]).lower()
            if phrase.replace(' ', '') not in stop_words and len(phrase) > 7:
                phrases.append(phrase)
                
        # Count phrase frequency
        phrase_freq = {}
        for phrase in phrases:
            phrase_freq[phrase] = phrase_freq.get(phrase, 0) + 1
            
        # Get most frequent phrases
        sorted_phrases = sorted(phrase_freq.items(), key=lambda x: x[1], reverse=True)
        
        # Combine single words and phrases
        key_phrases = []
        
        # Add top single words
        for word, freq in sorted_words[:max_phrases//2]:
            key_phrases.append(word.title())
            
        # Add top phrases
        for phrase, freq in sorted_phrases[:max_phrases//2]:
            key_phrases.append(phrase.title())
            
        return key_phrases[:max_phrases]
    
    def extract_sentiment(self, text: str) -> Dict:
        """Simple sentiment analysis"""
        positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'beautiful', 'fantastic',
            'awesome', 'perfect', 'love', 'like', 'enjoy', 'recommend', 'best', 'nice'
        }
        
        negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'dislike', 'poor',
            'disappointing', 'frustrating', 'annoying', 'boring', 'expensive', 'crowded'
        }
        
        words = re.findall(r'\b\w+\b', text.lower())
        
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        total_words = len(words)
        
        if total_words == 0:
            return {'sentiment': 'neutral', 'score': 0.0, 'confidence': 0.0}
            
        sentiment_score = (positive_count - negative_count) / total_words
        
        if sentiment_score > 0.1:
            sentiment = 'positive'
        elif sentiment_score < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
            
        confidence = (positive_count + negative_count) / total_words
        
        return {
            'sentiment': sentiment,
            'score': round(sentiment_score, 3),
            'confidence': round(confidence, 3),
            'positive_words': positive_count,
            'negative_words': negative_count,
            'total_words': total_words
        }
    
    def process_destination_data(self, data: Dict) -> Dict:
        """Process destination-specific data"""
        processed_data = data.copy()
        
        # Clean text fields
        for field in ['description', 'overview', 'content']:
            if field in processed_data:
                processed_data[field] = self.clean_text(processed_data[field])
        
        # Extract additional information
        if 'description' in processed_data:
            description = processed_data['description']
            
            # Extract locations
            processed_data['extracted_locations'] = self.extract_locations(description)
            
            # Extract activities
            processed_data['activity_types'] = self.extract_activity_types(description)
            
            # Extract seasonal info
            processed_data['seasonal_info'] = self.extract_seasonal_info(description)
            
            # Extract currency info
            processed_data['currency_info'] = self.extract_currency_info(description)
            
            # Extract key phrases
            processed_data['key_phrases'] = self.extract_key_phrases(description)
            
            # Sentiment analysis
            processed_data['sentiment'] = self.extract_sentiment(description)
            
        # Process lists
        for field in ['attractions', 'things_to_do', 'travel_tips']:
            if field in processed_data and isinstance(processed_data[field], list):
                processed_data[field] = [
                    self.clean_text(item) for item in processed_data[field] if item
                ]
                
        return processed_data
    
    def process_safety_data(self, data: Dict) -> Dict:
        """Process safety-specific data"""
        processed_data = data.copy()
        
        # Clean text fields
        for field in ['content', 'description', 'general_info']:
            if field in processed_data and isinstance(processed_data[field], str):
                processed_data[field] = self.clean_text(processed_data[field])
        
        # Extract risk indicators
        if 'content' in processed_data:
            content = processed_data['content']
            
            # Risk keywords
            risk_keywords = [
                'danger', 'dangerous', 'risky', 'unsafe', 'hazard', 'warning',
                'caution', 'avoid', 'crime', 'theft', 'scam', 'fraud'
            ]
            
            content_lower = content.lower()
            risk_level = 0
            
            for keyword in risk_keywords:
                risk_level += content_lower.count(keyword)
                
            # Normalize risk level
            if risk_level == 0:
                risk_category = 'low'
            elif risk_level <= 3:
                risk_category = 'moderate'
            elif risk_level <= 6:
                risk_category = 'high'
            else:
                risk_category = 'very_high'
                
            processed_data['risk_level'] = risk_level
            processed_data['risk_category'] = risk_category
            
        return processed_data
    
    def process_budget_data(self, data: Dict) -> Dict:
        """Process budget-specific data"""
        processed_data = data.copy()
        
        # Clean text fields
        for field in ['description', 'content']:
            if field in processed_data and isinstance(processed_data[field], str):
                processed_data[field] = self.clean_text(processed_data[field])
        
        # Extract and normalize currency information
        all_currency_info = []
        
        for field in ['description', 'content', 'cost_information']:
            if field in processed_data and isinstance(processed_data[field], str):
                currency_info = self.extract_currency_info(processed_data[field])
                all_currency_info.extend(currency_info)
                
        # Aggregate currency information
        if all_currency_info:
            amounts = [info['amount'] for info in all_currency_info]
            processed_data['min_cost'] = min(amounts)
            processed_data['max_cost'] = max(amounts)
            processed_data['avg_cost'] = sum(amounts) / len(amounts)
            processed_data['currency_details'] = all_currency_info
            
        return processed_data
    
    def process_itinerary_data(self, data: Dict) -> Dict:
        """Process itinerary-specific data"""
        processed_data = data.copy()
        
        # Clean text fields
        for field in ['description', 'title', 'content']:
            if field in processed_data and isinstance(processed_data[field], str):
                processed_data[field] = self.clean_text(processed_data[field])
        
        # Extract duration information
        if 'description' in processed_data:
            description = processed_data['description']
            duration_info = self.extract_duration_info(description)
            
            if duration_info:
                # Find the most relevant duration (usually days)
                days_info = [info for info in duration_info if info['unit'].startswith('day')]
                if days_info:
                    processed_data['duration_days'] = days_info[0]['value']
                    
                processed_data['duration_details'] = duration_info
                
        # Extract destinations from itinerary
        if 'destinations' in processed_data and isinstance(processed_data['destinations'], list):
            processed_data['destinations'] = [
                self.clean_text(dest) for dest in processed_data['destinations'] if dest
            ]
        elif 'description' in processed_data:
            # Try to extract destinations from description
            extracted_destinations = self.extract_locations(processed_data['description'])
            processed_data['destinations'] = extracted_destinations[:10]
            
        return processed_data
