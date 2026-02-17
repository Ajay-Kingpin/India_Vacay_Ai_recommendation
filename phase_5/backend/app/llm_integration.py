#!/usr/bin/env python3
"""
LLM Integration for Phase 5
Integrates OpenRouter API from Phase 4 for real AI responses
"""

import os
import sys
import json
import asyncio
import httpx
from datetime import datetime
from typing import Dict, List, Any, Optional

class LLMIntegration:
    """Integration with OpenRouter API from Phase 4"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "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")
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku")
        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "2048"))
        self.timeout = int(os.getenv("LLM_TIMEOUT", "30"))
        
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://wandering-wheels-india.com"
            }
        )
    
    async def generate_response(self, message: str, context: str = "", preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate response using OpenRouter API"""
        try:
            # Build system prompt with context
            system_prompt = self._build_system_prompt(context, preferences)
            
            # Prepare messages
            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user", 
                    "content": message
                }
            ]
            
            # Make API request
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": self.temperature,
                    "max_tokens": self.max_tokens
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if "choices" in result and len(result["choices"]) > 0:
                    content = result["choices"][0]["message"]["content"]
                    
                    return {
                        "response": content,
                        "model": result.get("model", self.model),
                        "usage": result.get("usage", {}),
                        "success": True,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    return {
                        "response": "I apologize, but I couldn't generate a response. Please try again.",
                        "success": False,
                        "error": "No choices in response"
                    }
            
            elif response.status_code == 402:
                return {
                    "response": "I apologize, but the AI service is currently unavailable due to insufficient credits. Please try again later.",
                    "success": False,
                    "error": "Insufficient credits"
                }
            else:
                return {
                    "response": f"I apologize, but I encountered an error (HTTP {response.status_code}). Please try again.",
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                }
                
        except httpx.TimeoutException:
            return {
                "response": "I apologize, but the request timed out. Please try again.",
                "success": False,
                "error": "Timeout"
            }
        except Exception as e:
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}. Please try again.",
                "success": False,
                "error": str(e)
            }
    
    def _build_system_prompt(self, context: str, preferences: Dict[str, Any] = None) -> str:
        """Build system prompt with context and preferences"""
        base_prompt = """You are an expert travel advisor for India, part of the Wandering Wheels India system. You provide helpful, accurate, and detailed travel recommendations.

Your role is to:
1. Provide accurate travel information about India
2. Recommend destinations, itineraries, and activities
3. Give safety guidelines and budget advice
4. Be friendly, professional, and culturally sensitive
5. Use the provided context to enhance your responses"""
        
        if context:
            base_prompt += f"""

CONTEXT INFORMATION:
{context}

Please use this context to provide more accurate and relevant responses."""
        
        if preferences:
            prefs_text = "\n".join([f"- {k}: {v}" for k, v in preferences.items() if v])
            base_prompt += f"""

USER PREFERENCES:
{prefs_text}

Please tailor your recommendations based on these preferences."""
        
        base_prompt += """

Always provide:
- Specific, actionable advice
- Cultural sensitivity
- Safety considerations
- Budget-conscious suggestions when relevant

If you don't know something, admit it honestly and suggest alternatives."""
        
        return base_prompt
    
    async def health_check(self) -> Dict[str, Any]:
        """Check LLM service health"""
        try:
            # Test with a simple request
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "user", "content": "Hello, can you respond with just 'OK'?"}
                    ],
                    "max_tokens": 10
                }
            )
            
            if response.status_code == 200:
                return {
                    "status": "healthy",
                    "model": self.model,
                    "api_accessible": True,
                    "timestamp": datetime.now().isoformat()
                }
            elif response.status_code == 402:
                return {
                    "status": "degraded",
                    "model": self.model,
                    "api_accessible": True,
                    "issue": "Insufficient credits",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "unhealthy",
                    "model": self.model,
                    "api_accessible": False,
                    "error": f"HTTP {response.status_code}",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "model": self.model,
                "api_accessible": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

# Singleton instance
llm_integration = None

def get_llm_integration():
    """Get singleton LLM integration instance"""
    global llm_integration
    if llm_integration is None:
        llm_integration = LLMIntegration()
    return llm_integration
