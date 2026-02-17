import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
import aiohttp
import redis
from dataclasses import dataclass
from enum import Enum
import websockets

class StreamType(Enum):
    WEATHER = "weather"
    TRANSPORT = "transport"
    EVENTS = "events"
    NEWS = "news"
    ALERTS = "alerts"

@dataclass
class StreamData:
    type: StreamType
    source: str
    data: Dict[str, Any]
    timestamp: datetime
    location: Optional[str] = None
    priority: str = "normal"

class DataStreamService:
    """Real-time data streaming service for travel information"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.logger = logging.getLogger("DataStreamService")
        self.redis_url = redis_url
        self.redis_client = None
        self.websocket_clients = set()
        self.stream_handlers = {}
        self._initialized = False
        self._running = False
        
        # Data sources configuration
        self.data_sources = {
            StreamType.WEATHER: {
                "api_key": None,  # Configure from environment
                "update_interval": 300,  # 5 minutes
                "enabled": True
            },
            StreamType.TRANSPORT: {
                "api_key": None,
                "update_interval": 60,  # 1 minute
                "enabled": True
            },
            StreamType.EVENTS: {
                "api_key": None,
                "update_interval": 3600,  # 1 hour
                "enabled": True
            },
            StreamType.NEWS: {
                "api_key": None,
                "update_interval": 1800,  # 30 minutes
                "enabled": True
            },
            StreamType.ALERTS: {
                "api_key": None,
                "update_interval": 30,  # 30 seconds
                "enabled": True
            }
        }
    
    async def initialize(self) -> None:
        """Initialize the data streaming service"""
        try:
            self.logger.info("Initializing data streaming service...")
            
            # Initialize Redis client
            self.redis_client = redis.from_url(self.redis_url)
            await self.redis_client.ping()
            
            # Register stream handlers
            self._register_stream_handlers()
            
            self._initialized = True
            self.logger.info("Data streaming service initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize data streaming service: {e}")
            raise
    
    def _register_stream_handlers(self):
        """Register handlers for different stream types"""
        self.stream_handlers = {
            StreamType.WEATHER: self._fetch_weather_data,
            StreamType.TRANSPORT: self._fetch_transport_data,
            StreamType.EVENTS: self._fetch_events_data,
            StreamType.NEWS: self._fetch_news_data,
            StreamType.ALERTS: self._fetch_alerts_data
        }
    
    async def start_streaming(self) -> None:
        """Start all data streams"""
        if not self._initialized:
            await self.initialize()
        
        self._running = True
        self.logger.info("Starting data streaming...")
        
        # Start stream tasks
        tasks = []
        for stream_type, config in self.data_sources.items():
            if config["enabled"]:
                task = asyncio.create_task(
                    self._stream_loop(stream_type, config["update_interval"])
                )
                tasks.append(task)
        
        # Start WebSocket server
        websocket_task = asyncio.create_task(self._websocket_server())
        tasks.append(websocket_task)
        
        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            self.logger.error(f"Streaming error: {e}")
            self._running = False
    
    async def stop_streaming(self) -> None:
        """Stop all data streams"""
        self._running = False
        self.logger.info("Stopping data streaming...")
        
        # Close WebSocket connections
        for client in self.websocket_clients:
            await client.close()
        self.websocket_clients.clear()
    
    async def _stream_loop(self, stream_type: StreamType, interval: int) -> None:
        """Main streaming loop for a specific data type"""
        while self._running:
            try:
                if stream_type in self.stream_handlers:
                    data = await self.stream_handlers[stream_type]()
                    
                    if data:
                        stream_data = StreamData(
                            type=stream_type,
                            source=data.get("source", "unknown"),
                            data=data,
                            timestamp=datetime.now(),
                            location=data.get("location"),
                            priority=data.get("priority", "normal")
                        )
                        
                        # Store in Redis
                        await self._store_stream_data(stream_data)
                        
                        # Broadcast to WebSocket clients
                        await self._broadcast_to_clients(stream_data)
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Stream loop error for {stream_type}: {e}")
                await asyncio.sleep(interval)
    
    async def _fetch_weather_data(self) -> Optional[Dict[str, Any]]:
        """Fetch weather data from API"""
        try:
            # Mock weather data - replace with actual API call
            weather_data = {
                "source": "weather_api",
                "location": "Delhi",
                "temperature": 28,
                "humidity": 65,
                "condition": "Partly Cloudy",
                "forecast": [
                    {"day": "Tomorrow", "temp_max": 30, "temp_min": 22, "condition": "Sunny"},
                    {"day": "Day After", "temp_max": 32, "temp_min": 24, "condition": "Cloudy"}
                ],
                "alerts": []
            }
            
            return weather_data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch weather data: {e}")
            return None
    
    async def _fetch_transport_data(self) -> Optional[Dict[str, Any]]:
        """Fetch transportation data"""
        try:
            # Mock transport data
            transport_data = {
                "source": "transport_api",
                "location": "Delhi",
                "flights": [
                    {"airline": "Air India", "flight": "AI123", "status": "On Time", "delay": 0},
                    {"airline": "IndiGo", "flight": "6E456", "status": "Delayed", "delay": 30}
                ],
                "trains": [
                    {"train": "Rajdhani Express", "status": "On Time", "platform": 1},
                    {"train": "Shatabdi Express", "status": "Delayed", "delay": 15, "platform": 2}
                ],
                "traffic": {
                    "congestion_level": "moderate",
                    "incidents": ["Minor accident at Connaught Place"]
                }
            }
            
            return transport_data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch transport data: {e}")
            return None
    
    async def _fetch_events_data(self) -> Optional[Dict[str, Any]]:
        """Fetch events data"""
        try:
            # Mock events data
            events_data = {
                "source": "events_api",
                "location": "Delhi",
                "events": [
                    {
                        "name": "Diwali Festival",
                        "date": "2024-11-01",
                        "type": "cultural",
                        "location": "India Gate",
                        "description": "Grand Diwali celebration"
                    },
                    {
                        "name": "Food Festival",
                        "date": "2024-11-15",
                        "type": "food",
                        "location": "Pragati Maidan",
                        "description": "International food festival"
                    }
                ]
            }
            
            return events_data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch events data: {e}")
            return None
    
    async def _fetch_news_data(self) -> Optional[Dict[str, Any]]:
        """Fetch travel news data"""
        try:
            # Mock news data
            news_data = {
                "source": "news_api",
                "category": "travel",
                "articles": [
                    {
                        "title": "New Tourist Attractions Open in Rajasthan",
                        "summary": "Rajasthan tourism opens new heritage sites",
                        "url": "https://example.com/news1",
                        "published_at": datetime.now().isoformat()
                    },
                    {
                        "title": "Monsoon Tourism Packages Launched",
                        "summary": "Special packages for monsoon season travel",
                        "url": "https://example.com/news2",
                        "published_at": datetime.now().isoformat()
                    }
                ]
            }
            
            return news_data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch news data: {e}")
            return None
    
    async def _fetch_alerts_data(self) -> Optional[Dict[str, Any]]:
        """Fetch travel alerts data"""
        try:
            # Mock alerts data
            alerts_data = {
                "source": "alerts_api",
                "alerts": [
                    {
                        "type": "weather",
                        "severity": "moderate",
                        "title": "Heavy Rain Alert",
                        "description": "Heavy rainfall expected in Mumbai region",
                        "affected_areas": ["Mumbai", "Thane"],
                        "valid_until": (datetime.now() + timedelta(hours=24)).isoformat()
                    },
                    {
                        "type": "transport",
                        "severity": "low",
                        "title": "Metro Service Update",
                        "description": "Delhi Metro running with slight delays",
                        "affected_areas": ["Delhi"],
                        "valid_until": (datetime.now() + timedelta(hours=6)).isoformat()
                    }
                ]
            }
            
            return alerts_data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch alerts data: {e}")
            return None
    
    async def _store_stream_data(self, stream_data: StreamData) -> None:
        """Store stream data in Redis"""
        try:
            key = f"stream:{stream_data.type.value}:{stream_data.location or 'global'}"
            
            data = {
                "type": stream_data.type.value,
                "source": stream_data.source,
                "data": stream_data.data,
                "timestamp": stream_data.timestamp.isoformat(),
                "location": stream_data.location,
                "priority": stream_data.priority
            }
            
            # Store with TTL (time to live)
            await self.redis_client.setex(
                key, 
                timedelta(hours=24), 
                json.dumps(data)
            )
            
            # Add to stream list
            stream_list_key = f"streams:{stream_data.type.value}"
            await self.redis_client.lpush(stream_list_key, json.dumps(data))
            await self.redis_client.ltrim(stream_list_key, 0, 99)  # Keep last 100 items
            
        except Exception as e:
            self.logger.error(f"Failed to store stream data: {e}")
    
    async def _broadcast_to_clients(self, stream_data: StreamData) -> None:
        """Broadcast data to WebSocket clients"""
        if not self.websocket_clients:
            return
        
        message = {
            "type": "stream_update",
            "data": {
                "stream_type": stream_data.type.value,
                "source": stream_data.source,
                "data": stream_data.data,
                "timestamp": stream_data.timestamp.isoformat(),
                "location": stream_data.location,
                "priority": stream_data.priority
            }
        }
        
        # Send to all connected clients
        disconnected_clients = set()
        for client in self.websocket_clients:
            try:
                await client.send(json.dumps(message))
            except Exception as e:
                self.logger.warning(f"Failed to send to client: {e}")
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.websocket_clients -= disconnected_clients
    
    async def _websocket_server(self) -> None:
        """WebSocket server for real-time client communication"""
        async def handle_client(websocket, path):
            self.websocket_clients.add(websocket)
            self.logger.info(f"Client connected: {websocket.remote_address}")
            
            try:
                # Send initial data
                await self._send_initial_data(websocket)
                
                # Keep connection alive
                async for message in websocket:
                    try:
                        data = json.loads(message)
                        await self._handle_client_message(websocket, data)
                    except json.JSONDecodeError:
                        await websocket.send(json.dumps({
                            "type": "error",
                            "message": "Invalid JSON format"
                        }))
                        
            except Exception as e:
                self.logger.error(f"WebSocket client error: {e}")
            finally:
                self.websocket_clients.discard(websocket)
                self.logger.info(f"Client disconnected: {websocket.remote_address}")
        
        # Start WebSocket server
        server = await websockets.serve(handle_client, "localhost", 8765)
        self.logger.info("WebSocket server started on ws://localhost:8765")
        await server.wait_closed()
    
    async def _send_initial_data(self, websocket) -> None:
        """Send initial data to newly connected client"""
        try:
            # Send latest data for each stream type
            for stream_type in StreamType:
                latest_data = await self.get_latest_stream_data(stream_type)
                if latest_data:
                    message = {
                        "type": "initial_data",
                        "stream_type": stream_type.value,
                        "data": latest_data
                    }
                    await websocket.send(json.dumps(message))
                    
        except Exception as e:
            self.logger.error(f"Failed to send initial data: {e}")
    
    async def _handle_client_message(self, websocket, message: Dict[str, Any]) -> None:
        """Handle messages from WebSocket clients"""
        try:
            message_type = message.get("type")
            
            if message_type == "subscribe":
                # Client wants to subscribe to specific stream types
                stream_types = message.get("stream_types", [])
                # Implement subscription logic here
                await websocket.send(json.dumps({
                    "type": "subscription_confirmed",
                    "stream_types": stream_types
                }))
                
            elif message_type == "get_history":
                # Client wants historical data
                stream_type = message.get("stream_type")
                limit = message.get("limit", 10)
                history = await self.get_stream_history(stream_type, limit)
                await websocket.send(json.dumps({
                    "type": "history",
                    "stream_type": stream_type,
                    "data": history
                }))
                
        except Exception as e:
            self.logger.error(f"Failed to handle client message: {e}")
    
    async def get_latest_stream_data(self, stream_type: StreamType, location: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get latest data for a specific stream type"""
        try:
            key = f"stream:{stream_type.value}:{location or 'global'}"
            data = await self.redis_client.get(key)
            
            if data:
                return json.loads(data)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get latest stream data: {e}")
            return None
    
    async def get_stream_history(self, stream_type: StreamType, limit: int = 10) -> List[Dict[str, Any]]:
        """Get historical data for a specific stream type"""
        try:
            stream_list_key = f"streams:{stream_type.value}"
            data_list = await self.redis_client.lrange(stream_list_key, 0, limit - 1)
            
            history = []
            for data in data_list:
                history.append(json.loads(data))
            
            return history
            
        except Exception as e:
            self.logger.error(f"Failed to get stream history: {e}")
            return []
    
    async def get_location_specific_data(self, location: str) -> Dict[str, Any]:
        """Get all available data for a specific location"""
        try:
            location_data = {}
            
            for stream_type in StreamType:
                data = await self.get_latest_stream_data(stream_type, location)
                if data:
                    location_data[stream_type.value] = data
            
            return {
                "location": location,
                "data": location_data,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get location-specific data: {e}")
            return {}
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of data streaming service"""
        try:
            # Check Redis connection
            redis_status = "healthy"
            if self.redis_client:
                await self.redis_client.ping()
            else:
                redis_status = "disconnected"
            
            return {
                "status": "healthy" if self._initialized else "uninitialized",
                "running": self._running,
                "redis_status": redis_status,
                "websocket_clients": len(self.websocket_clients),
                "enabled_streams": len([s for s, c in self.data_sources.items() if c["enabled"]]),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
