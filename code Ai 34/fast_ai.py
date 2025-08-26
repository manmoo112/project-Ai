#!/usr/bin/env python3
"""
FastAI - Lightning-fast AI chat interface
Optimized for maximum speed with minimal overhead.
"""

import asyncio
import aiohttp
import json
import time
import sys
from typing import Optional

class FastAI:
    """Ultra-fast AI interface with minimal overhead."""

    def __init__(self):
        self.host = "http://localhost:11434"
        self.model = "tinyllama:latest"
        self.cache = {}  # Simple response cache

        # Speed optimizations
        self.max_tokens = 50  # Very short responses
        self.temperature = 0.1  # Low creativity for speed
        self.timeout = 15  # Quick timeout

    async def chat(self, message: str) -> str:
        """Send message and get response as fast as possible."""

        # Check cache first
        cache_key = message.lower().strip()
        if cache_key in self.cache:
            print("💨 [CACHED]", end=" ")
            return self.cache[cache_key]

        start_time = time.time()

        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:

                # Minimal request payload
                data = {
                    "model": self.model,
                    "prompt": message,
                    "stream": False,
                    "options": {
                        "num_predict": self.max_tokens,
                        "temperature": self.temperature,
                        "top_k": 10,  # Reduce choices for speed
                        "top_p": 0.5,  # Reduce randomness for speed
                    }
                }

                async with session.post(f"{self.host}/api/generate", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        reply = result.get("response", "").strip()

                        # Cache the response
                        self.cache[cache_key] = reply

                        # Show speed
                        elapsed = time.time() - start_time
                        print(f"⚡ [{elapsed:.1f}s]", end=" ")

                        return reply
                    else:
                        return f"Error: {response.status}"

        except asyncio.TimeoutError:
            return "⏰ Timeout - try a shorter question"
        except Exception as e:
            return f"❌ Error: {str(e)}"

    def run(self):
        """Run the fast chat interface."""

        print("⚡ FastAI - Lightning Speed Chat")
        print("=" * 40)
        print("💡 Tips for speed:")
        print("   • Ask short questions")
        print("   • Use simple language")
        print("   • Type 'quit' to exit")
        print("=" * 40)

        while True:
            try:
                # Get user input
                user_input = input("\n🚀 You: ").strip()

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break

                if not user_input:
                    continue

                # Get AI response
                print("🤖 AI: ", end="", flush=True)
                response = asyncio.run(self.chat(user_input))
                print(response)

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main function."""

    # Check if Ollama is running
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Ollama is not running. Please start Ollama first.")
            sys.exit(1)
    except Exception:
        print("❌ Cannot connect to Ollama. Please start Ollama first.")
        sys.exit(1)

    # Start FastAI
    fast_ai = FastAI()
    fast_ai.run()

if __name__ == "__main__":
    main()
