import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from app.nlp.advanced_intent_classifier import AdvancedIntentClassifier
from app.speech.speech_service import SpeechService
from app.multilanguage.translation_service import TranslationService
from app.realtime.data_stream_service import DataStreamService, StreamType
from app.cloud.deployment_service import CloudDeploymentService


class TestAdvancedIntentClassifier:
    """Test cases for Advanced Intent Classifier"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.classifier = AdvancedIntentClassifier()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test classifier initialization"""
        with patch('torch.cuda.is_available', return_value=False):
            await self.classifier.initialize()
            
            assert self.classifier._initialized is True
            assert self.classifier.intent_tokenizer is not None
            assert self.classifier.intent_model is not None
            assert self.classifier.embedding_model is not None
    
    @pytest.mark.asyncio
    async def test_classify_destination_query(self):
        """Test advanced classification of destination queries"""
        with patch('torch.cuda.is_available', return_value=False):
            await self.classifier.initialize()
            
            queries = [
                "What are the best places to visit in Goa during monsoon?",
                "Tell me about historical monuments in Rajasthan",
                "Where should I go for a beach vacation in India?",
                "Show me popular tourist destinations in South India"
            ]
            
            for query in queries:
                result = await self.classifier.classify_intent(query)
                
                assert result.intent in ['destinationQuery', 'generalInquiry']
                assert result.confidence > 0.3
                assert 'destinationQuery' in result.allIntents
                assert len(result.allIntents) == len(self.classifier.intent_labels)
    
    @pytest.mark.asyncio
    async def test_feature_extraction(self):
        """Test linguistic feature extraction"""
        text = "Plan a 5-day budget trip to Goa with ₹10000"
        features = self.classifier._extract_features(text)
        
        assert features['text_length'] == len(text)
        assert features['word_count'] == 8
        assert features['has_question'] == 0.0
        assert features['travel_keywords'] > 0
        assert features['budget_keywords'] > 0
    
    @pytest.mark.asyncio
    async def test_feature_adjustments(self):
        """Test feature-based intent adjustments"""
        intent_scores = {
            'destinationQuery': 0.3,
            'budgetQuestion': 0.2,
            'emergencyInfo': 0.1
        }
        
        features = {
            'emergency_keywords': 2.0,
            'budget_keywords': 1.0,
            'travel_keywords': 1.0,
            'is_question': 1.0
        }
        
        adjusted = self.classifier._apply_feature_adjustments(intent_scores, features, "emergency help needed")
        
        assert adjusted['emergencyInfo'] > intent_scores['emergencyInfo']
        assert adjusted['budgetQuestion'] > intent_scores['budgetQuestion']
        assert adjusted['destinationQuery'] > intent_scores['destinationQuery']
    
    @pytest.mark.asyncio
    async def test_semantic_search(self):
        """Test semantic search functionality"""
        with patch('torch.cuda.is_available', return_value=False):
            await self.classifier.initialize()
            
            query = "beautiful beaches in Goa"
            documents = [
                "Goa has pristine beaches with golden sand",
                "Beaches in Goa are perfect for water sports",
                "Hill stations in Maharashtra offer scenic views",
                "Kerala backwaters are serene and beautiful"
            ]
            
            results = await self.classifier.semantic_search(query, documents, top_k=2)
            
            assert len(results) <= 2
            assert all('document' in r and 'score' in r for r in results)
            assert results[0]['score'] >= results[1]['score'] if len(results) > 1 else True
    
    @pytest.mark.asyncio
    async def test_advanced_entity_extraction(self):
        """Test advanced entity extraction"""
        text = "I want to visit Taj Mahal in Agra for 3 days in December with budget of ₹5000"
        
        with patch('spacy.load') as mock_spacy:
            # Mock spaCy NER
            mock_doc = Mock()
            mock_doc.ents = [
                Mock(label_='GPE', text='Agra'),
                Mock(label_='DATE', text='December'),
                Mock(label_='MONEY', text='₹5000')
            ]
            mock_spacy.return_value.return_value = mock_doc
            
            entities = await self.classifier.extract_entities_advanced(text)
            
            assert 'locations' in entities
            assert 'time' in entities
            assert 'budget' in entities
            assert 'Agra' in entities['locations']
    
    @pytest.mark.asyncio
    async def test_fallback_entity_extraction(self):
        """Test fallback regex-based entity extraction"""
        text = "Plan a 5-day trip to Goa in December with budget ₹10000"
        
        entities = self.classifier._extract_entities_regex(text)
        
        assert 'locations' in entities
        assert 'duration' in entities
        assert 'time' in entities
        assert 'budget' in entities
        assert 'goa' in [loc.lower() for loc in entities['locations']]
        assert '5' in entities['duration']
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.classifier.health_check()
        
        assert "status" in health
        assert "model_name" in health
        assert "device" in health
        assert "intent_labels" in health
        assert "timestamp" in health


class TestSpeechService:
    """Test cases for Speech Service"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.speech_service = SpeechService()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test speech service initialization"""
        with patch('pyttsx3.init') as mock_tts, \
             patch('speech_recognition.Recognizer') as mock_recognizer, \
             patch('speech_recognition.Microphone') as mock_mic:
            
            mock_tts.return_value.getProperty.return_value = []
            
            await self.speech_service.initialize()
            
            assert self.speech_service._initialized is True
            assert self.speech_service.tts_engine is not None
            assert self.speech_service.microphone is not None
    
    @pytest.mark.asyncio
    async def test_speech_recognition_success(self):
        """Test successful speech recognition"""
        with patch('speech_recognition.Recognizer') as mock_recognizer_class:
            mock_recognizer = Mock()
            mock_recognizer_class.return_value = mock_recognizer
            
            # Mock successful recognition
            mock_recognizer.recognize_google.return_value = "Hello world"
            mock_recognizer.adjust_for_ambient_noise.return_value = None
            mock_recognizer.listen.return_value = Mock()
            
            with patch('speech_recognition.Microphone') as mock_mic:
                mock_mic.return_value.__enter__.return_value = Mock()
                
                self.speech_service.recognizer = mock_recognizer
                self.speech_service.microphone = mock_mic.return_value
                
                result = await self.speech_service.recognize_speech()
                
                assert result["success"] is True
                assert result["text"] == "Hello world"
                assert result["confidence"] == 0.9
    
    @pytest.mark.asyncio
    async def test_speech_recognition_timeout(self):
        """Test speech recognition timeout"""
        with patch('speech_recognition.Recognizer') as mock_recognizer_class:
            mock_recognizer = Mock()
            mock_recognizer_class.return_value = mock_recognizer
            
            # Mock timeout error
            mock_recognizer.listen.side_effect = Mock(side_effect=Exception("timeout"))
            
            with patch('speech_recognition.Microphone') as mock_mic:
                mock_mic.return_value.__enter__.return_value = Mock()
                
                self.speech_service.recognizer = mock_recognizer
                self.speech_service.microphone = mock_mic.return_value
                
                result = await self.speech_service.recognize_speech()
                
                assert result["success"] is False
                assert "error" in result
    
    @pytest.mark.asyncio
    async def test_text_to_speech(self):
        """Test text-to-speech synthesis"""
        with patch('pyttsx3.init') as mock_tts:
            mock_engine = Mock()
            mock_tts.return_value = mock_engine
            
            self.speech_service.tts_engine = mock_engine
            self.speech_service._initialized = True
            
            result = await self.speech_service.synthesize_speech("Hello world")
            
            assert result["success"] is True
            assert result["text"] == "Hello world"
            assert "file_path" in result
            mock_engine.save_to_file.assert_called_once()
            mock_engine.runAndWait.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_available_voices(self):
        """Test getting available TTS voices"""
        mock_voices = [
            Mock(id="voice1", name="English", gender="Male", languages=["en"]),
            Mock(id="voice2", name="Hindi", gender="Female", languages=["hi"])
        ]
        
        mock_engine = Mock()
        mock_engine.getProperty.return_value = mock_voices
        
        self.speech_service.tts_engine = mock_engine
        self.speech_service._initialized = True
        
        voices = self.speech_service.get_available_voices()
        
        assert len(voices) == 2
        assert voices[0]["id"] == "voice1"
        assert voices[1]["name"] == "Hindi"
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.speech_service.health_check()
        
        assert "status" in health
        assert "microphone_available" in health
        assert "tts_engine_available" in health
        assert "available_voices" in health
        assert "timestamp" in health


class TestTranslationService:
    """Test cases for Translation Service"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.translation_service = TranslationService()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test translation service initialization"""
        with patch('googletrans.Translator') as mock_translator:
            mock_translator.return_value.translate.return_value = Mock()
            
            await self.translation_service.initialize()
            
            assert self.translation_service._initialized is True
    
    @pytest.mark.asyncio
    async def test_detect_language(self):
        """Test language detection"""
        with patch('langdetect.detect', return_value='en'):
            result = await self.translation_service.detect_language("Hello world")
            
            assert result["success"] is True
            assert result["language"] == "en"
            assert result["language_name"] == "English"
    
    @pytest.mark.asyncio
    async def test_translate_text(self):
        """Test text translation"""
        with patch('googletrans.Translator') as mock_translator_class:
            mock_translator = Mock()
            mock_translator_class.return_value = mock_translator
            
            # Mock successful translation
            mock_result = Mock()
            mock_result.text = "नमस्ते दुनिया"
            mock_translator.translate.return_value = mock_result
            
            self.translation_service.translator = mock_translator
            self.translation_service._initialized = True
            
            result = await self.translation_service.translate_text("Hello world", "hi")
            
            assert result["success"] is True
            assert result["translated_text"] == "नमस्ते दुनिया"
            assert result["target_language"] == "hi"
    
    @pytest.mark.asyncio
    async def test_translate_travel_response(self):
        """Test travel response translation"""
        with patch('googletrans.Translator') as mock_translator_class:
            mock_translator = Mock()
            mock_translator_class.return_value = mock_translator
            
            # Mock translation
            mock_result = Mock()
            mock_result.text = "गोवा में सर्वश्रेष्ठ स्थान"
            mock_translator.translate.return_value = mock_result
            
            self.translation_service.translator = mock_translator
            self.translation_service._initialized = True
            
            response_text = "Best places in Goa"
            result = await self.translation_service.translate_travel_response(response_text, "hi")
            
            assert result["success"] is True
            assert result["translated_text"] == "गोवा में सर्वश्रेष्ठ स्थान"
    
    @pytest.mark.asyncio
    async def test_get_travel_phrase(self):
        """Test getting travel phrases"""
        result = await self.translation_service.get_travel_phrase("hello", "hi")
        
        assert result["success"] is True
        assert result["phrase_key"] == "hello"
        assert result["language"] == "hi"
        assert result["phrase"] == "नमस्ते"
    
    @pytest.mark.asyncio
    async def test_get_all_travel_phrases(self):
        """Test getting all travel phrases"""
        result = await self.translation_service.get_all_travel_phrases("hi")
        
        assert result["success"] is True
        assert result["language"] == "hi"
        assert "phrases" in result
        assert len(result["phrases"]) > 0
    
    @pytest.mark.asyncio
    async def test_batch_translate(self):
        """Test batch translation"""
        texts = ["Hello", "World", "How are you"]
        
        with patch.object(self.translation_service, 'translate_text') as mock_translate:
            mock_translate.return_value = {"success": True, "translated_text": "translated"}
            self.translation_service._initialized = True
            
            result = await self.translation_service.batch_translate(texts, "hi")
            
            assert result["success"] is True
            assert result["total_texts"] == 3
            assert len(result["results"]) == 3
            assert result["successful_translations"] == 3
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.translation_service.health_check()
        
        assert "status" in health
        assert "supported_languages" in health
        assert "indic_nlp_available" in health
        assert "travel_phrases_count" in health
        assert "timestamp" in health


class TestDataStreamService:
    """Test cases for Data Stream Service"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.data_stream_service = DataStreamService()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test data stream service initialization"""
        with patch('redis.from_url') as mock_redis:
            mock_client = Mock()
            mock_redis.return_value = mock_client
            mock_client.ping.return_value = True
            
            await self.data_stream_service.initialize()
            
            assert self.data_stream_service._initialized is True
            assert self.data_stream_service.redis_client is not None
    
    @pytest.mark.asyncio
    async def test_fetch_weather_data(self):
        """Test weather data fetching"""
        data = await self.data_stream_service._fetch_weather_data()
        
        assert data is not None
        assert "source" in data
        assert "location" in data
        assert "temperature" in data
        assert "humidity" in data
        assert "condition" in data
    
    @pytest.mark.asyncio
    async def test_fetch_transport_data(self):
        """Test transport data fetching"""
        data = await self.data_stream_service._fetch_transport_data()
        
        assert data is not None
        assert "source" in data
        assert "location" in data
        assert "flights" in data
        assert "trains" in data
        assert "traffic" in data
    
    @pytest.mark.asyncio
    async def test_fetch_events_data(self):
        """Test events data fetching"""
        data = await self.data_stream_service._fetch_events_data()
        
        assert data is not None
        assert "source" in data
        assert "location" in data
        assert "events" in data
        assert len(data["events"]) > 0
    
    @pytest.mark.asyncio
    async def test_fetch_news_data(self):
        """Test news data fetching"""
        data = await self.data_stream_service._fetch_news_data()
        
        assert data is not None
        assert "source" in data
        assert "category" in data
        assert "articles" in data
        assert len(data["articles"]) > 0
    
    @pytest.mark.asyncio
    async def test_fetch_alerts_data(self):
        """Test alerts data fetching"""
        data = await self.data_stream_service._fetch_alerts_data()
        
        assert data is not None
        assert "source" in data
        assert "alerts" in data
        assert len(data["alerts"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_latest_stream_data(self):
        """Test getting latest stream data"""
        with patch('redis.from_url') as mock_redis:
            mock_client = Mock()
            mock_redis.return_value = mock_client
            mock_client.ping.return_value = True
            
            # Mock Redis data
            mock_data = json.dumps({
                "type": "weather",
                "source": "api",
                "data": {"temperature": 25},
                "timestamp": datetime.now().isoformat()
            })
            mock_client.get.return_value = mock_data
            
            self.data_stream_service.redis_client = mock_client
            self.data_stream_service._initialized = True
            
            data = await self.data_stream_service.get_latest_stream_data(StreamType.WEATHER)
            
            assert data is not None
            assert data["type"] == "weather"
            assert data["data"]["temperature"] == 25
    
    @pytest.mark.asyncio
    async def test_get_stream_history(self):
        """Test getting stream history"""
        with patch('redis.from_url') as mock_redis:
            mock_client = Mock()
            mock_redis.return_value = mock_client
            mock_client.ping.return_value = True
            
            # Mock Redis list data
            mock_data_list = [
                json.dumps({"type": "weather", "data": {"temp": 25}}),
                json.dumps({"type": "weather", "data": {"temp": 26}})
            ]
            mock_client.lrange.return_value = mock_data_list
            
            self.data_stream_service.redis_client = mock_client
            self.data_stream_service._initialized = True
            
            history = await self.data_stream_service.get_stream_history(StreamType.WEATHER, 5)
            
            assert len(history) == 2
            assert history[0]["data"]["temp"] == 25
            assert history[1]["data"]["temp"] == 26
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.data_stream_service.health_check()
        
        assert "status" in health
        assert "running" in health
        assert "redis_status" in health
        assert "websocket_clients" in health
        assert "enabled_streams" in health
        assert "timestamp" in health


class TestCloudDeploymentService:
    """Test cases for Cloud Deployment Service"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.deployment_service = CloudDeploymentService()
    
    @pytest.mark.asyncio
    async def test_initialization_aws(self):
        """Test AWS initialization"""
        config = {"provider": "aws", "region": "us-east-1"}
        self.deployment_service = CloudDeploymentService(config)
        
        with patch('boto3.Session') as mock_session:
            mock_session_instance = Mock()
            mock_session.return_value = mock_session_instance
            
            mock_sts = Mock()
            mock_sts.get_caller_identity.return_value = {"Arn": "test-arn"}
            mock_session_instance.client.return_value = mock_sts
            
            await self.deployment_service.initialize()
            
            assert self.deployment_service._initialized is True
            assert self.deployment_service.aws_session is not None
    
    @pytest.mark.asyncio
    async def test_initialization_kubernetes(self):
        """Test Kubernetes initialization"""
        config = {"provider": "kubernetes"}
        self.deployment_service = CloudDeploymentService(config)
        
        with patch('kubernetes.config.load_kube_config') as mock_config, \
             patch('kubernetes.client.CoreV1Api') as mock_core:
            
            mock_core.return_value = Mock()
            
            await self.deployment_service.initialize()
            
            assert self.deployment_service._initialized is True
            assert self.deployment_service.k8s_client is not None
    
    @pytest.mark.asyncio
    async def test_deploy_application_aws(self):
        """Test AWS application deployment"""
        app_config = {
            "name": "test-app",
            "image": "test:latest",
            "port": 8080,
            "cpu": "256",
            "memory": "512",
            "instances": 2
        }
        
        with patch('boto3.Session') as mock_session:
            mock_session_instance = Mock()
            mock_session.return_value = mock_session_instance
            
            # Mock AWS clients
            mock_ecs = Mock()
            mock_ecs.create_cluster.return_value = {"cluster": {"clusterArn": "test-arn"}}
            mock_ecs.register_task_definition.return_value = {"taskDefinition": {"taskDefinitionArn": "task-arn"}}
            mock_ecs.create_service.return_value = {"service": {"serviceName": "test-service"}}
            mock_session_instance.client.return_value = mock_ecs
            
            self.deployment_service.aws_session = mock_session_instance
            self.deployment_service._initialized = True
            
            result = await self.deployment_service.deploy_application(app_config)
            
            assert result["success"] is True
            assert "deployment_id" in result
            assert result["provider"] == "aws"
    
    @pytest.mark.asyncio
    async def test_scale_application(self):
        """Test application scaling"""
        with patch.object(self.deployment_service, '_scale_aws_application') as mock_scale:
            mock_scale.return_value = {
                "success": True,
                "deployment_id": "test-deployment",
                "desired_instances": 5
            }
            
            result = await self.deployment_service.scale_application("test-deployment", 5)
            
            assert result["success"] is True
            assert result["desired_instances"] == 5
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check functionality"""
        health = await self.deployment_service.health_check()
        
        assert "status" in health
        assert "provider" in health
        assert "aws_available" in health
        assert "kubernetes_available" in health
        assert "auto_scaling_enabled" in health
        assert "timestamp" in health


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
