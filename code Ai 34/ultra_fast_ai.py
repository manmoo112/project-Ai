#!/usr/bin/env python3
"""
UltraFastAI - The fastest possible AI chat interface
Maximum speed optimizations with instant responses.
"""

import asyncio
import aiohttp
import json
import time
import sys
import os
from typing import Optional, Dict

class UltraFastAI:
    """Ultra-optimized AI interface for maximum speed."""

    def __init__(self):
        self.host = "http://localhost:11434"
        self.model = "tinyllama:latest"

        # Persistent cache file for instant startup
        self.cache_file = "fast_cache.json"
        self.cache = self.load_cache()

        # Extreme speed optimizations
        self.max_tokens = 30        # Very short responses
        self.temperature = 0.0      # No creativity = faster
        self.timeout = 10           # Quick timeout
        self.top_k = 5             # Minimal choices
        self.top_p = 0.3           # Low randomness

        # Pre-compiled common responses
        self.quick_responses = {
            "hi": "Hello! How can I help you?",
            "hello": "Hi there! What can I do for you?",
            "hey": "Hey! What's up?",
            "thanks": "You're welcome!",
            "thank you": "Happy to help!",
            "bye": "Goodbye! Have a great day!",
            "goodbye": "See you later!",
            "help": "I'm here to help! Ask me anything.",
            "what": "What would you like to know?",
            "how": "How can I assist you?",
            "why": "That's a great question!",
            "yes": "Great!",
            "no": "Okay, no problem.",
            "ok": "Sounds good!",
            "okay": "Perfect!",
        }

    def load_cache(self) -> Dict[str, str]:
        """Load cache from file for instant responses."""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def save_cache(self):
        """Save cache to file."""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except Exception:
            pass

    def get_quick_response(self, message: str) -> Optional[str]:
        """Get instant response for common messages."""
        msg_lower = message.lower().strip()

        # Exact matches
        if msg_lower in self.quick_responses:
            return self.quick_responses[msg_lower]

        # Partial matches for speed
        for key, response in self.quick_responses.items():
            if key in msg_lower:
                return response

        return None

    async def chat(self, message: str) -> str:
        """Get AI response with maximum speed optimizations."""

        # 1. Check quick responses first (instant)
        quick = self.get_quick_response(message)
        if quick:
            print("⚡ [INSTANT]", end=" ")
            return quick

        # 2. Check cache (near-instant)
        cache_key = message.lower().strip()
        if cache_key in self.cache:
            print("💨 [CACHED]", end=" ")
            return self.cache[cache_key]

        # 3. Generate new response (optimized for speed)
        start_time = time.time()

        try:
            # Use connection pooling for speed
            connector = aiohttp.TCPConnector(limit=1, limit_per_host=1)
            timeout = aiohttp.ClientTimeout(total=self.timeout)

            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:

                # Minimal payload for maximum speed
                data = {
                    "model": self.model,
                    "prompt": f"Answer briefly: {message}",  # Force brief answers
                    "stream": False,
                    "options": {
                        "num_predict": self.max_tokens,
                        "temperature": self.temperature,
                        "top_k": self.top_k,
                        "top_p": self.top_p,
                        "repeat_penalty": 1.0,  # No penalty for speed
                        "seed": 42,  # Fixed seed for consistency
                    }
                }

                async with session.post(f"{self.host}/api/generate", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        reply = result.get("response", "").strip()

                        # Clean up response
                        if reply:
                            # Take only first sentence for speed
                            reply = reply.split('.')[0] + '.' if '.' in reply else reply
                            reply = reply.split('\n')[0]  # First line only

                            # Cache it
                            self.cache[cache_key] = reply

                            # Show speed
                            elapsed = time.time() - start_time
                            print(f"🚀 [{elapsed:.1f}s]", end=" ")

                            return reply
                        else:
                            return "I understand."
                    else:
                        return "Error occurred."

        except asyncio.TimeoutError:
            return "⏰ Please ask shorter questions for faster responses."
        except Exception:
            return "❌ Connection error."

    def run(self):
        """Run the ultra-fast chat interface."""

        print("🚀 UltraFastAI - Maximum Speed Chat")
        print("=" * 45)
        print("⚡ Speed Features:")
        print("   • Instant responses for common phrases")
        print("   • Smart caching system")
        print("   • Ultra-short answers")
        print("   • Type 'q' to quit quickly")
        print("=" * 45)

        try:
            while True:
                # Fast input prompt
                user_input = input("\n💬 ").strip()

                # Quick exit
                if user_input.lower() in ['q', 'quit', 'exit']:
                    print("👋 Bye!")
                    break

                if not user_input:
                    continue

                # Get AI response
                print("🤖 ", end="", flush=True)
                response = asyncio.run(self.chat(user_input))
                print(response)

        except KeyboardInterrupt:
            print("\n👋 Bye!")
        finally:
            # Save cache for next time
            self.save_cache()


def main():
    """Main function with speed checks."""

    # Quick Ollama check
    try:
        import requests
        requests.get("http://localhost:11434/api/tags", timeout=3)
    except Exception:
        print("❌ Ollama not running. Start it first: ollama serve")
        sys.exit(1)

    # Start UltraFastAI
    ultra_ai = UltraFastAI()
    ultra_ai.run()

if __name__ == "__main__":
    main()
