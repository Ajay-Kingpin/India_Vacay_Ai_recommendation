from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import asyncio
from googletrans import Translator
from langdetect import detect
import json

try:
    from indicnlp.tokenize import indic_tokenize
    from indicnlp.transliterate import unicode_to_indic
    INDIC_NLP_AVAILABLE = True
except ImportError:
    INDIC_NLP_AVAILABLE = False
    logging.warning("Indic NLP library not available, some features may be limited")

class TranslationService:
    """Multi-language translation service for Indian languages"""
    
    def __init__(self):
        self.logger = logging.getLogger("TranslationService")
        self.translator = Translator()
        self._initialized = False
        
        # Supported Indian languages
        self.supported_languages = {
            'en': {'name': 'English', 'code': 'en'},
            'hi': {'name': 'Hindi', 'code': 'hi'},
            'bn': {'name': 'Bengali', 'code': 'bn'},
            'ta': {'name': 'Tamil', 'code': 'ta'},
            'te': {'name': 'Telugu', 'code': 'te'},
            'mr': {'name': 'Marathi', 'code': 'mr'},
            'gu': {'name': 'Gujarati', 'code': 'gu'},
            'kn': {'name': 'Kannada', 'code': 'kn'},
            'ml': {'name': 'Malayalam', 'code': 'ml'},
            'pa': {'name': 'Punjabi', 'code': 'pa'},
            'ur': {'name': 'Urdu', 'code': 'ur'},
            'or': {'name': 'Odia', 'code': 'or'},
            'as': {'name': 'Assamese', 'code': 'as'}
        }
        
        # Common travel phrases in multiple languages
        self.travel_phrases = {
            'hello': {
                'en': 'Hello',
                'hi': 'नमस्ते',
                'bn': 'হ্যালো',
                'ta': 'வணக்கம்',
                'te': 'హలో',
                'mr': 'नमस्कार',
                'gu': 'નમસ્તે',
                'kn': 'ನಮಸ್ಕಾರ',
                'ml': 'നമസ്കാരം'
            },
            'thank_you': {
                'en': 'Thank you',
                'hi': 'धन्यवाद',
                'bn': 'ধন্যবাদ',
                'ta': 'நன்றி',
                'te': 'ధన్యవాదాలు',
                'mr': 'धन्यवाद',
                'gu': 'ધન્યવાદ',
                'kn': 'ಧನ್ಯವಾದ',
                'ml': 'നന്ദി'
            },
            'how_much': {
                'en': 'How much?',
                'hi': 'कितना है?',
                'bn': 'কত টাকা?',
                'ta': 'எவ்வளவு?',
                'te': 'ఎంత?',
                'mr': 'किती आहे?',
                'gu': 'કેટલું?',
                'kn': 'ಎಷ್ಟು?',
                'ml': 'എത്ര?'
            },
            'where_is': {
                'en': 'Where is...?',
                'hi': '...कहाँ है?',
                'bn': '...কোথায়?',
                'ta': '...எங்கே?',
                'te': '...ఎక్కడ ఉంది?',
                'mr': '...कुठे आहे?',
                'gu': '...ક્યાં છે?',
                'kn': '...ಎಲ್ಲಿದೆ?',
                'ml': '...എവിടെയാ?'
            },
            'help': {
                'en': 'Help',
                'hi': 'मदद',
                'bn': 'সাহায্য',
                'ta': 'உதவி',
                'te': 'సహాయం',
                'mr': 'मदद',
                'gu': 'મદદ',
                'kn': 'ಸಹಾಯ',
                'ml': 'സഹായം'
            }
        }
    
    async def initialize(self) -> None:
        """Initialize translation service"""
        try:
            self.logger.info("Initializing translation service...")
            
            # Test translator
            test_result = self.translator.translate('test', dest='hi')
            if test_result:
                self._initialized = True
                self.logger.info("Translation service initialized successfully")
            else:
                raise Exception("Translator test failed")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize translation service: {e}")
            raise
    
    async def detect_language(self, text: str) -> Dict[str, Any]:
        """Detect the language of the given text"""
        try:
            # Use langdetect for language detection
            detected_lang = detect(text)
            
            # Map to our supported languages
            if detected_lang in self.supported_languages:
                lang_info = self.supported_languages[detected_lang]
            else:
                # Default to English if not supported
                lang_info = self.supported_languages['en']
                detected_lang = 'en'
            
            return {
                "success": True,
                "language": detected_lang,
                "language_name": lang_info['name'],
                "confidence": 0.8,  # langdetect doesn't provide confidence
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Language detection failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def translate_text(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict[str, Any]:
        """Translate text to target language"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Validate target language
            if target_lang not in self.supported_languages:
                return {
                    "success": False,
                    "error": f"Target language '{target_lang}' not supported",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Detect source language if not provided
            if not source_lang:
                detection_result = await self.detect_language(text)
                if detection_result["success"]:
                    source_lang = detection_result["language"]
                else:
                    source_lang = 'en'
            
            # Skip translation if source and target are the same
            if source_lang == target_lang:
                return {
                    "success": True,
                    "original_text": text,
                    "translated_text": text,
                    "source_language": source_lang,
                    "target_language": target_lang,
                    "timestamp": datetime.now().isoformat()
                }
            
            # Perform translation
            result = self.translator.translate(text, src=source_lang, dest=target_lang)
            
            return {
                "success": True,
                "original_text": text,
                "translated_text": result.text,
                "source_language": source_lang,
                "target_language": target_lang,
                "confidence": 0.8,  # Google Translate doesn't provide confidence
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Translation failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def translate_travel_response(self, response_text: str, user_language: str) -> Dict[str, Any]:
        """Translate travel response to user's preferred language"""
        try:
            # First detect the language of the response
            detection_result = await self.detect_language(response_text)
            
            if detection_result["success"] and detection_result["language"] == user_language:
                # Already in the correct language
                return {
                    "success": True,
                    "original_text": response_text,
                    "translated_text": response_text,
                    "source_language": detection_result["language"],
                    "target_language": user_language,
                    "translation_needed": False,
                    "timestamp": datetime.now().isoformat()
                }
            
            # Translate to user's language
            translation_result = await self.translate_text(response_text, user_language)
            
            if translation_result["success"]:
                translation_result["translation_needed"] = True
            
            return translation_result
            
        except Exception as e:
            self.logger.error(f"Travel response translation failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def get_travel_phrase(self, phrase_key: str, language: str) -> Dict[str, Any]:
        """Get travel phrase in specific language"""
        try:
            if phrase_key not in self.travel_phrases:
                return {
                    "success": False,
                    "error": f"Phrase '{phrase_key}' not found",
                    "timestamp": datetime.now().isoformat()
                }
            
            if language not in self.supported_languages:
                return {
                    "success": False,
                    "error": f"Language '{language}' not supported",
                    "timestamp": datetime.now().isoformat()
                }
            
            phrase = self.travel_phrases[phrase_key].get(language, phrase_key)
            
            return {
                "success": True,
                "phrase_key": phrase_key,
                "language": language,
                "phrase": phrase,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get travel phrase: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def get_all_travel_phrases(self, language: str) -> Dict[str, Any]:
        """Get all travel phrases in specific language"""
        try:
            if language not in self.supported_languages:
                return {
                    "success": False,
                    "error": f"Language '{language}' not supported",
                    "timestamp": datetime.now().isoformat()
                }
            
            phrases = {}
            for phrase_key, translations in self.travel_phrases.items():
                phrases[phrase_key] = translations.get(language, phrase_key)
            
            return {
                "success": True,
                "language": language,
                "phrases": phrases,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get travel phrases: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def transliterate_to_indic(self, text: str, target_lang: str) -> Dict[str, Any]:
        """Transliterate English text to Indic script"""
        if not INDIC_NLP_AVAILABLE:
            return {
                "success": False,
                "error": "Indic NLP library not available",
                "timestamp": datetime.now().isoformat()
            }
        
        try:
            if target_lang not in ['hi', 'bn', 'ta', 'te', 'mr', 'gu', 'kn', 'ml', 'pa', 'or', 'as']:
                return {
                    "success": False,
                    "error": f"Transliteration not supported for language '{target_lang}'",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Transliterate to Indic script
            transliterated_text = unicode_to_indic(text, target_lang)
            
            return {
                "success": True,
                "original_text": text,
                "transliterated_text": transliterated_text,
                "target_language": target_lang,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Transliteration failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def tokenize_indic_text(self, text: str, language: str) -> Dict[str, Any]:
        """Tokenize Indic language text"""
        if not INDIC_NLP_AVAILABLE:
            return {
                "success": False,
                "error": "Indic NLP library not available",
                "timestamp": datetime.now().isoformat()
            }
        
        try:
            if language not in ['hi', 'bn', 'ta', 'te', 'mr', 'gu', 'kn', 'ml', 'pa', 'or', 'as']:
                return {
                    "success": False,
                    "error": f"Tokenization not supported for language '{language}'",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Tokenize text
            tokens = indic_tokenize.trivial_tokenize_indic(text, language)
            
            return {
                "success": True,
                "original_text": text,
                "tokens": tokens,
                "language": language,
                "token_count": len(tokens),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Tokenization failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_supported_languages(self) -> Dict[str, Any]:
        """Get list of supported languages"""
        return {
            "success": True,
            "languages": self.supported_languages,
            "total_count": len(self.supported_languages),
            "indic_nlp_available": INDIC_NLP_AVAILABLE
        }
    
    async def batch_translate(self, texts: List[str], target_lang: str, source_lang: Optional[str] = None) -> Dict[str, Any]:
        """Translate multiple texts"""
        results = []
        
        for text in texts:
            result = await self.translate_text(text, target_lang, source_lang)
            results.append(result)
        
        return {
            "success": True,
            "results": results,
            "total_texts": len(texts),
            "successful_translations": sum(1 for r in results if r["success"]),
            "timestamp": datetime.now().isoformat()
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of translation service"""
        return {
            "status": "healthy" if self._initialized else "uninitialized",
            "supported_languages": len(self.supported_languages),
            "indic_nlp_available": INDIC_NLP_AVAILABLE,
            "travel_phrases_count": len(self.travel_phrases),
            "timestamp": datetime.now().isoformat()
        }
