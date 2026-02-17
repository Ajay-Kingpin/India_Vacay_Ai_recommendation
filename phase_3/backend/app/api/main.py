from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import json

from ..nlp.advanced_intent_classifier import AdvancedIntentClassifier
from ..speech.speech_service import SpeechService
from ..multilanguage.translation_service import TranslationService
from ..realtime.data_stream_service import DataStreamService
from ..cloud.deployment_service import CloudDeploymentService
from ..agents.orchestrator import OrchestratorAgent
from ..models.agent_models import IntentClassification, OrchestratedResponse


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Wandering Wheels India Advanced API",
    description="Advanced multi-agent travel assistant with NLP, voice, and real-time features",
    version="3.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize advanced services
advanced_classifier = AdvancedIntentClassifier()
speech_service = SpeechService()
translation_service = TranslationService()
data_stream_service = DataStreamService()
cloud_service = CloudDeploymentService()
orchestrator = OrchestratorAgent()


class VoiceQueryRequest(BaseModel):
    audio_data: Optional[str] = None
    language: str = "en"
    voice_settings: Optional[Dict[str, Any]] = None


class VoiceQueryResponse(BaseModel):
    success: bool
    transcribed_text: Optional[str] = None
    response_text: Optional[str] = None
    audio_response: Optional[str] = None
    processing_time: Optional[float] = None


class TranslationRequest(BaseModel):
    text: str
    target_language: str
    source_language: Optional[str] = None


class TranslationResponse(BaseModel):
    success: bool
    original_text: str
    translated_text: Optional[str] = None
    source_language: Optional[str] = None
    target_language: str


class RealtimeDataRequest(BaseModel):
    stream_type: str
    location: Optional[str] = None
    limit: Optional[int] = 10


class RealtimeDataResponse(BaseModel):
    success: bool
    stream_type: str
    data: List[Dict[str, Any]]
    timestamp: str


class DeploymentRequest(BaseModel):
    app_config: Dict[str, Any]
    provider: Optional[str] = None


class DeploymentResponse(BaseModel):
    success: bool
    deployment_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


@app.on_event("startup")
async def startup_event():
    """Initialize all advanced services"""
    logger.info("Starting Wandering Wheels India Advanced API...")
    
    # Initialize services
    await advanced_classifier.initialize()
    await speech_service.initialize()
    await translation_service.initialize()
    await data_stream_service.initialize()
    await cloud_service.initialize()
    await orchestrator.initialize()
    
    # Start data streaming
    asyncio.create_task(data_stream_service.start_streaming())
    
    logger.info("Advanced API startup complete")


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Wandering Wheels India Advanced API",
        "version": "3.0.0",
        "features": ["Advanced NLP", "Voice Interface", "Multi-language", "Real-time Data", "Cloud Deployment"]
    }


@app.get("/health", response_model=Dict[str, Any])
async def health_check():
    """Comprehensive health check"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {}
        }
        
        # Check all services
        services = {
            "advanced_classifier": advanced_classifier,
            "speech_service": speech_service,
            "translation_service": translation_service,
            "data_stream_service": data_stream_service,
            "cloud_service": cloud_service,
            "orchestrator": orchestrator
        }
        
        for name, service in services.items():
            try:
                service_health = await service.health_check()
                health_status["services"][name] = service_health
            except Exception as e:
                health_status["services"][name] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@app.post("/api/advanced/intent/classify", response_model=Dict[str, Any])
async def advanced_classify_intent(query: str):
    """Advanced intent classification using transformer models"""
    try:
        start_time = datetime.now()
        
        # Classify intent
        classification = await advanced_classifier.classify_intent(query)
        
        # Extract entities
        entities = await advanced_classifier.extract_entities_advanced(query)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Advanced intent classified: {classification.intent} (confidence: {classification.confidence:.2f})")
        
        return {
            "success": True,
            "classification": classification,
            "entities": entities,
            "processing_time": processing_time
        }
        
    except Exception as e:
        logger.error(f"Advanced intent classification failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/voice/query", response_model=VoiceQueryResponse)
async def voice_query(request: VoiceQueryRequest):
    """Process voice query with speech-to-text and text-to-speech"""
    try:
        start_time = datetime.now()
        
        # Speech-to-text
        if request.audio_data:
            # Process audio file (would need file upload handling)
            speech_result = await speech_service.recognize_speech()
        else:
            # Use microphone
            speech_result = await speech_service.recognize_speech()
        
        if not speech_result["success"]:
            return VoiceQueryResponse(
                success=False,
                processing_time=(datetime.now() - start_time).total_seconds()
            )
        
        transcribed_text = speech_result["text"]
        
        # Process through orchestrator
        classification = await advanced_classifier.classify_intent(transcribed_text)
        response = await orchestrator.process_query(
            query=transcribed_text,
            intent_classification=classification
        )
        
        # Translate if needed
        if request.language != "en":
            translation_result = await translation_service.translate_travel_response(
                response.primaryResponse, request.language
            )
            if translation_result["success"]:
                response_text = translation_result["translated_text"]
            else:
                response_text = response.primaryResponse
        else:
            response_text = response.primaryResponse
        
        # Text-to-speech
        tts_result = await speech_service.synthesize_speech(response_text)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return VoiceQueryResponse(
            success=True,
            transcribed_text=transcribed_text,
            response_text=response_text,
            audio_response=tts_result.get("file_path") if tts_result["success"] else None,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Voice query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/translation/translate", response_model=TranslationResponse)
async def translate_text(request: TranslationRequest):
    """Translate text to target language"""
    try:
        result = await translation_service.translate_text(
            request.text,
            request.target_language,
            request.source_language
        )
        
        if result["success"]:
            return TranslationResponse(
                success=True,
                original_text=result["original_text"],
                translated_text=result["translated_text"],
                source_language=result["source_language"],
                target_language=result["target_language"]
            )
        else:
            return TranslationResponse(
                success=False,
                original_text=request.text,
                target_language=request.target_language
            )
            
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/translation/languages")
async def get_supported_languages():
    """Get supported languages"""
    return translation_service.get_supported_languages()


@app.get("/api/translation/phrases/{language}")
async def get_travel_phrases(language: str):
    """Get travel phrases in specific language"""
    result = await translation_service.get_all_travel_phrases(language)
    return result


@app.post("/api/realtime/data", response_model=RealtimeDataResponse)
async def get_realtime_data(request: RealtimeDataRequest):
    """Get real-time data for specific stream type"""
    try:
        from ..realtime.data_stream_service import StreamType
        
        # Convert string to enum
        try:
            stream_type = StreamType(request.stream_type)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid stream type: {request.stream_type}")
        
        # Get latest data
        data = await data_stream_service.get_latest_stream_data(stream_type, request.location)
        
        # Get history if requested
        if request.limit and request.limit > 1:
            history = await data_stream_service.get_stream_history(stream_type, request.limit)
            data_list = history if history else ([data] if data else [])
        else:
            data_list = [data] if data else []
        
        return RealtimeDataResponse(
            success=True,
            stream_type=request.stream_type,
            data=data_list,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Failed to get realtime data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/realtime/location/{location}")
async def get_location_data(location: str):
    """Get all real-time data for a specific location"""
    try:
        data = await data_stream_service.get_location_specific_data(location)
        return {
            "success": True,
            "location": location,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get location data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cloud/deploy", response_model=DeploymentResponse)
async def deploy_application(request: DeploymentRequest):
    """Deploy application to cloud"""
    try:
        result = await cloud_service.deploy_application(request.app_config)
        
        if result["success"]:
            return DeploymentResponse(
                success=True,
                deployment_id=result["deployment_id"],
                details=result
            )
        else:
            return DeploymentResponse(
                success=False,
                details=result
            )
            
    except Exception as e:
        logger.error(f"Cloud deployment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cloud/scale/{deployment_id}")
async def scale_application(deployment_id: str, desired_instances: int):
    """Scale application to desired instances"""
    try:
        result = await cloud_service.scale_application(deployment_id, desired_instances)
        return result
        
    except Exception as e:
        logger.error(f"Application scaling failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cloud/status/{deployment_id}")
async def get_deployment_status(deployment_id: str):
    """Get deployment status"""
    try:
        result = await cloud_service.get_deployment_status(deployment_id)
        return result
        
    except Exception as e:
        logger.error(f"Failed to get deployment status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/realtime")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time data streaming"""
    await websocket.accept()
    logger.info("WebSocket client connected")
    
    try:
        while True:
            # Handle incoming messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process message (subscribe, unsubscribe, etc.)
            if message.get("type") == "subscribe":
                # Handle subscription
                await websocket.send_text(json.dumps({
                    "type": "subscription_confirmed",
                    "message": "Subscribed to real-time updates"
                }))
            elif message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close()


@app.post("/api/advanced/orchestrator/process")
async def advanced_process_query(query: str, language: str = "en", user_preferences: Optional[Dict[str, Any]] = None):
    """Advanced query processing with all features"""
    try:
        start_time = datetime.now()
        
        # Advanced intent classification
        classification = await advanced_classifier.classify_intent(query)
        
        # Extract entities
        entities = await advanced_classifier.extract_entities_advanced(query)
        
        # Process through orchestrator
        response = await orchestrator.process_query(
            query=query,
            intent_classification=classification,
            user_preferences=user_preferences or {}
        )
        
        # Translate if needed
        if language != "en":
            translation_result = await translation_service.translate_travel_response(
                response.primaryResponse, language
            )
            if translation_result["success"]:
                response.primaryResponse = translation_result["translated_text"]
        
        # Add advanced features to response
        enhanced_response = {
            "query": query,
            "classification": classification,
            "entities": entities,
            "orchestrated_response": response,
            "language": language,
            "processing_time": (datetime.now() - start_time).total_seconds(),
            "timestamp": datetime.now().isoformat()
        }
        
        return enhanced_response
        
    except Exception as e:
        logger.error(f"Advanced query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/speech/voices")
async def get_available_voices():
    """Get available TTS voices"""
    return {
        "success": True,
        "voices": speech_service.get_available_voices()
    }


@app.post("/api/speech/speak")
async def speak_text(text: str, voice_id: Optional[str] = None):
    """Speak text using TTS"""
    try:
        result = await speech_service.speak_text(text, voice_id)
        return result
        
    except Exception as e:
        logger.error(f"Speech synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/speech/recognize")
async def recognize_speech(timeout: Optional[int] = None):
    """Recognize speech from microphone"""
    try:
        result = await speech_service.recognize_speech(timeout)
        return result
        
    except Exception as e:
        logger.error(f"Speech recognition failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
