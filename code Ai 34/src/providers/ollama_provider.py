"""
Ollama Provider - Local AI model integration
Handles communication with local Ollama models
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional, Any


class OllamaProvider:
    """Provider for local Ollama AI models."""
    
    def __init__(self, config: Dict[str, Any]):
        self.host = config.get('host', 'http://localhost:11434')
        self.timeout = config.get('timeout', 30)
        self.models = config.get('models', {})
        self.default_model = self.models.get('general', 'tinyllama:latest')
        
    async def is_available(self) -> bool:
        """Check if Ollama is available."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(f"{self.host}/api/tags") as response:
                    return response.status == 200
        except Exception:
            return False
    
    async def list_models(self) -> List[str]:
        """List available models."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.get(f"{self.host}/api/tags") as response:
                    if response.status == 200:
                        data = await response.json()
                        return [model['name'] for model in data.get('models', [])]
        except Exception as e:
            print(f"Error listing models: {e}")
        
        return []
    
    async def generate(self, prompt: str, model: Optional[str] = None, max_tokens: int = 300, temperature: float = 0.7) -> str:
        """Generate text using Ollama."""
        model_name = model or self.default_model
        
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                data = {
                    "model": model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": temperature,
                        "top_k": 10,
                        "top_p": 0.7,
                    }
                }
                
                async with session.post(f"{self.host}/api/generate", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("response", "").strip()
                    else:
                        return f"Error: HTTP {response.status}"
                        
        except asyncio.TimeoutError:
            return "Error: Request timed out. The model might be busy or unavailable."
        except Exception as e:
            return f"Error: {str(e)}"
    
    async def chat(self, messages: List[Dict[str, str]], model: Optional[str] = None, max_tokens: int = 300) -> str:
        """Chat with Ollama using conversation format."""
        model_name = model or self.default_model
        
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                data = {
                    "model": model_name,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.7,
                    }
                }
                
                async with session.post(f"{self.host}/api/chat", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("message", {}).get("content", "").strip()
                    else:
                        return f"Error: HTTP {response.status}"
                        
        except asyncio.TimeoutError:
            return "Error: Request timed out."
        except Exception as e:
            return f"Error: {str(e)}"
