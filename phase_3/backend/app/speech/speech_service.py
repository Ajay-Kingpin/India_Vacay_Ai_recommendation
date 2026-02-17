import speech_recognition as sr
import pyttsx3
import asyncio
import threading
from typing import Optional, Dict, Any
import logging
from datetime import datetime
import numpy as np
from io import BytesIO
import wave

class SpeechService:
    """Speech recognition and synthesis service"""
    
    def __init__(self):
        self.logger = logging.getLogger("SpeechService")
        self.recognizer = sr.Recognizer()
        self.tts_engine = None
        self.microphone = None
        self._initialized = False
        
        # Speech settings
        self.recognition_timeout = 10
        self.speech_rate = 150
        self.speech_volume = 0.9
        
    async def initialize(self) -> None:
        """Initialize speech services"""
        try:
            self.logger.info("Initializing speech services...")
            
            # Initialize recognizer
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8
            
            # Initialize microphone
            self.microphone = sr.Microphone()
            
            # Initialize TTS engine
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', self.speech_rate)
            self.tts_engine.setProperty('volume', self.speech_volume)
            
            # Get available voices
            voices = self.tts_engine.getProperty('voices')
            self.logger.info(f"Available TTS voices: {len(voices)}")
            
            self._initialized = True
            self.logger.info("Speech services initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize speech services: {e}")
            raise
    
    async def recognize_speech(self, timeout: Optional[int] = None) -> Dict[str, Any]:
        """Recognize speech from microphone"""
        if not self._initialized:
            await self.initialize()
        
        timeout = timeout or self.recognition_timeout
        
        try:
            with self.microphone as source:
                self.logger.info("Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                self.logger.info("Listening for speech...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=timeout)
            
            # Recognize speech using Google Speech Recognition
            text = self.recognizer.recognize_google(audio)
            
            return {
                "success": True,
                "text": text,
                "confidence": 0.9,  # Google doesn't provide confidence, using default
                "timestamp": datetime.now().isoformat()
            }
            
        except sr.WaitTimeoutError:
            return {
                "success": False,
                "error": "Speech recognition timeout",
                "timestamp": datetime.now().isoformat()
            }
        except sr.UnknownValueError:
            return {
                "success": False,
                "error": "Could not understand speech",
                "timestamp": datetime.now().isoformat()
            }
        except sr.RequestError as e:
            self.logger.error(f"Speech recognition service error: {e}")
            return {
                "success": False,
                "error": f"Speech recognition service error: {e}",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Unexpected error in speech recognition: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {e}",
                "timestamp": datetime.now().isoformat()
            }
    
    async def recognize_speech_from_file(self, file_path: str) -> Dict[str, Any]:
        """Recognize speech from audio file"""
        if not self._initialized:
            await self.initialize()
        
        try:
            with sr.AudioFile(file_path) as source:
                audio = self.recognizer.record(source)
            
            text = self.recognizer.recognize_google(audio)
            
            return {
                "success": True,
                "text": text,
                "confidence": 0.9,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to recognize speech from file: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def synthesize_speech(self, text: str, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Convert text to speech"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Set voice if specified
            if voice_id:
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if voice.id == voice_id:
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            # Save speech to file
            output_file = f"temp_speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            self.tts_engine.save_to_file(text, output_file)
            self.tts_engine.runAndWait()
            
            return {
                "success": True,
                "file_path": output_file,
                "text": text,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to synthesize speech: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def speak_text(self, text: str, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Speak text directly"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Set voice if specified
            if voice_id:
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if voice.id == voice_id:
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            # Speak text
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            
            return {
                "success": True,
                "text": text,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to speak text: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """Get list of available TTS voices"""
        if not self._initialized:
            return []
        
        voices = []
        for voice in self.tts_engine.getProperty('voices'):
            voices.append({
                "id": voice.id,
                "name": voice.name,
                "gender": voice.gender,
                "languages": voice.languages
            })
        
        return voices
    
    async def set_speech_rate(self, rate: int) -> Dict[str, Any]:
        """Set speech rate (words per minute)"""
        if not self._initialized:
            await self.initialize()
        
        try:
            self.tts_engine.setProperty('rate', rate)
            self.speech_rate = rate
            
            return {
                "success": True,
                "rate": rate,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to set speech rate: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def set_speech_volume(self, volume: float) -> Dict[str, Any]:
        """Set speech volume (0.0 to 1.0)"""
        if not self._initialized:
            await self.initialize()
        
        try:
            volume = max(0.0, min(1.0, volume))  # Clamp between 0 and 1
            self.tts_engine.setProperty('volume', volume)
            self.speech_volume = volume
            
            return {
                "success": True,
                "volume": volume,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to set speech volume: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def start_continuous_recognition(self, callback) -> None:
        """Start continuous speech recognition in background"""
        if not self._initialized:
            await self.initialize()
        
        def recognition_loop():
            while True:
                try:
                    result = asyncio.run(self.recognize_speech(timeout=5))
                    if result["success"]:
                        callback(result)
                except Exception as e:
                    self.logger.error(f"Continuous recognition error: {e}")
                    asyncio.sleep(1)
        
        # Start recognition in separate thread
        recognition_thread = threading.Thread(target=recognition_loop, daemon=True)
        recognition_thread.start()
        
        self.logger.info("Started continuous speech recognition")
    
    async def stop_speech(self) -> Dict[str, Any]:
        """Stop current speech synthesis"""
        if not self._initialized:
            return {"success": False, "error": "Speech service not initialized"}
        
        try:
            self.tts_engine.stop()
            
            return {
                "success": True,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to stop speech: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of speech service"""
        return {
            "status": "healthy" if self._initialized else "uninitialized",
            "microphone_available": self.microphone is not None,
            "tts_engine_available": self.tts_engine is not None,
            "available_voices": len(self.get_available_voices()),
            "speech_rate": self.speech_rate,
            "speech_volume": self.speech_volume,
            "timestamp": datetime.now().isoformat()
        }
