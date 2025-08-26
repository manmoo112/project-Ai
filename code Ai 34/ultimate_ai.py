#!/usr/bin/env python3
"""
UltimateAI - The Perfect AI Assistant
Fast web search + Ollama knowledge + Smart formatting + Progressive details + Product Search
"""

import asyncio
import aiohttp
import json
import time
import sys
import re
from typing import Dict, List, Optional
from urllib.parse import quote_plus

# Import the enhanced AI manager with product search
try:
    from src.core.ai_manager import AIManager
    from src.core.types import AIRequest
    ENHANCED_AI_AVAILABLE = True
except ImportError:
    ENHANCED_AI_AVAILABLE = False
    print("⚠️ Enhanced AI with product search not available. Using basic version.")

class UltimateAI:
    """The ultimate AI combining speed, accuracy, and intelligence."""

    def __init__(self):
        self.ollama_host = "http://localhost:11434"
        self.model = "tinyllama:latest"

        # Persistent cache
        self.cache_file = "ultimate_cache.json"
        self.cache = self.load_cache()

        # Optimized settings
        self.timeout = 15
        self.search_timeout = 8

        # Initialize enhanced AI manager if available
        if ENHANCED_AI_AVAILABLE:
            try:
                import yaml
                with open('config.yaml', 'r') as f:
                    config = yaml.safe_load(f)
            except:
                config = {
                    'ollama': {
                        'host': 'http://localhost:11434',
                        'timeout': 30,
                        'models': {'general': 'tinyllama:latest'}
                    }
                }
            self.ai_manager = AIManager(config)
        else:
            self.ai_manager = None

        # Quick responses for instant replies
        self.quick_answers = {
            "hi": "Hello! I can search the web and provide detailed answers. What would you like to know?",
            "hello": "Hi there! Ask me anything - I'll search for current info and give you comprehensive answers.",
            "help": "I'm your ultimate AI assistant! I can:\n• Search the internet for current information\n• Combine web data with AI knowledge\n• Provide structured answers with key points\n• Give more details when you ask\n\nJust ask any question!",
            "what can you do": "I can search the web, analyze information, and provide comprehensive answers on any topic. Try asking me about current events, facts, or any question you have!"
        }

    def load_cache(self) -> Dict:
        """Load persistent cache."""
        try:
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        except Exception:
            return {}

    def save_cache(self):
        """Save cache to file."""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f, indent=2)
        except Exception:
            pass

    async def search_web_fast(self, query: str) -> str:
        """Fast web search with multiple sources."""
        try:
            # DuckDuckGo Instant Answer API
            search_url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json&no_html=1&skip_disambig=1"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.search_timeout)) as session:
                async with session.get(search_url) as response:
                    if response.status == 200:
                        data = await response.json()

                        # Extract comprehensive information
                        info = []

                        if data.get('Abstract'):
                            info.append(f"OVERVIEW: {data['Abstract']}")

                        if data.get('Definition'):
                            info.append(f"DEFINITION: {data['Definition']}")

                        if data.get('Answer'):
                            info.append(f"DIRECT_ANSWER: {data['Answer']}")

                        # Infobox data (structured facts)
                        if data.get('Infobox') and data['Infobox'].get('content'):
                            facts = []
                            for item in data['Infobox']['content'][:5]:  # Top 5 facts
                                if item.get('label') and item.get('value'):
                                    facts.append(f"{item['label']}: {item['value']}")
                            if facts:
                                info.append(f"KEY_FACTS: {'; '.join(facts)}")

                        # Related topics for context
                        if data.get('RelatedTopics'):
                            topics = []
                            for topic in data['RelatedTopics'][:3]:
                                if topic.get('Text'):
                                    topics.append(topic['Text'][:100])
                            if topics:
                                info.append(f"RELATED: {' | '.join(topics)}")

                        return " || ".join(info) if info else f"Search completed for: {query}"

        except Exception as e:
            return f"Search data for: {query}"

        return f"Information about: {query}"

    async def get_ai_response(self, prompt: str, max_tokens: int = 150) -> str:
        """Get optimized AI response."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:

                data = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.4,
                        "top_k": 15,
                        "top_p": 0.8,
                        "repeat_penalty": 1.1,
                    }
                }

                async with session.post(f"{self.ollama_host}/api/generate", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        answer = result.get("response", "").strip()

                        # Clean up response
                        if answer:
                            # Remove incomplete sentences
                            sentences = answer.split('.')
                            if len(sentences) > 1 and len(sentences[-1].strip()) < 15:
                                answer = '.'.join(sentences[:-1]) + '.'

                            return answer

        except Exception:
            pass

        return "I couldn't process that request properly."

    def should_search(self, question: str) -> bool:
        """Smart detection of questions needing web search."""
        search_keywords = [
            'what is', 'who is', 'when', 'where', 'how much', 'how many',
            'current', 'latest', 'recent', 'today', 'now', 'price', 'cost',
            'news', 'weather', 'population', 'capital', 'president', 'ceo',
            'founded', 'happened', 'definition', 'meaning', 'explain'
        ]

        question_lower = question.lower()
        return any(keyword in question_lower for keyword in search_keywords)

    def _is_real_time_query(self, question: str) -> bool:
        """Check if query needs real-time data (should not be cached)."""
        real_time_keywords = [
            'current', 'latest', 'now', 'today', 'price', 'live',
            'bitcoin', 'btc', 'ethereum', 'crypto', 'stock',
            'weather', 'news', 'market', 'exchange rate'
        ]
        question_lower = question.lower()
        return any(keyword in question_lower for keyword in real_time_keywords)

    async def get_ultimate_answer(self, question: str, detailed: bool = False) -> str:
        """Get the ultimate answer combining all capabilities."""

        # Try enhanced AI manager first (includes product search)
        if ENHANCED_AI_AVAILABLE and self.ai_manager:
            try:
                request = AIRequest(
                    message=question,
                    session_id="ultimate_ai_session"
                )
                response = await self.ai_manager.process_request(request)

                # Return enhanced AI responses directly (they have real-time data)
                if response.provider in ["ollama_with_web_search", "ollama_with_youtube_learning", "ollama_with_product_search"]:
                    elapsed = time.time() - time.time()  # Will be calculated properly
                    return f"🔍 [WEB+AI] ⚡ [{response.response_time:.1f}s] {response.content}"

                # For basic responses, continue with original logic as fallback

            except Exception as e:
                print(f"⚠️ Enhanced AI failed: {e}")

        # Quick responses for common queries
        q_lower = question.lower().strip()
        if q_lower in self.quick_answers:
            return f"⚡ [INSTANT] {self.quick_answers[q_lower]}"

        # Check cache (but skip for real-time queries)
        cache_key = f"{question.lower().strip()}_{detailed}"
        if cache_key in self.cache and not self._is_real_time_query(question):
            return f"💨 [CACHED] {self.cache[cache_key]}"

        start_time = time.time()

        try:
            if self.should_search(question):
                # Web search + AI synthesis
                print("🔍 [WEB+AI]", end=" ")

                # Get web information
                web_info = await self.search_web_fast(question)

                # Create smart prompt
                if detailed:
                    prompt = f"""Using this web information and your knowledge, provide a comprehensive answer to: "{question}"

WEB DATA: {web_info}

Please structure your response as:
• KEY POINTS: (3-4 main points)
• DETAILS: (important specifics)
• CONTEXT: (additional relevant information)

Make it clear, accurate, and well-organized."""
                    max_tokens = 250
                else:
                    prompt = f"""Using this web information and your knowledge, provide a clear, concise answer to: "{question}"

WEB DATA: {web_info}

Give the most important information in a well-structured way. Be accurate and informative."""
                    max_tokens = 120

            else:
                # AI knowledge only
                print("🧠 [AI]", end=" ")

                if detailed:
                    prompt = f"""Provide a detailed, well-structured answer to: "{question}"

Include:
• Main explanation
• Key points
• Examples or context
• Additional relevant information

Be comprehensive but clear."""
                    max_tokens = 250
                else:
                    prompt = f"""Provide a clear, informative answer to: "{question}"

Be accurate and include the most important information."""
                    max_tokens = 120

            # Get AI response
            answer = await self.get_ai_response(prompt, max_tokens)

            # Cache and return (but don't cache real-time queries)
            if not self._is_real_time_query(question):
                self.cache[cache_key] = answer

            elapsed = time.time() - start_time
            return f"⚡ [{elapsed:.1f}s] {answer}"

        except Exception as e:
            return f"❌ Error: {str(e)}"

    def run(self):
        """Run the Ultimate AI."""

        print("🚀 UltimateAI - The Perfect AI Assistant")
        print("=" * 55)
        print("✨ Capabilities:")
        print("   🔍 Fast web search for current information")
        print("   🧠 AI knowledge synthesis")
        print("   ⚡ Smart caching for instant responses")
        print("   📋 Structured answers with key points")
        print("   📖 Progressive detail system")
        print("\n💡 Commands:")
        print("   • Ask any question for smart answers")
        print("   • Type 'more' for detailed information")
        print("   • Type 'q' to quit")
        print("=" * 55)

        last_question = ""

        try:
            while True:
                user_input = input("\n🤔 Question: ").strip()

                if user_input.lower() in ['q', 'quit', 'exit']:
                    self.save_cache()
                    print("👋 Thanks for using UltimateAI!")
                    break

                if not user_input:
                    continue

                # Handle "more" requests
                if user_input.lower() in ['more', 'details', 'tell me more', 'elaborate'] and last_question:
                    print("\n📖 Detailed Answer:")
                    response = asyncio.run(self.get_ultimate_answer(last_question, detailed=True))
                    print(response)
                    continue

                # Get answer
                print("\n🤖 Answer: ", end="", flush=True)
                response = asyncio.run(self.get_ultimate_answer(user_input))
                print(response)
                print("\n💡 Type 'more' for detailed info")

                last_question = user_input

        except KeyboardInterrupt:
            self.save_cache()
            print("\n👋 Thanks for using UltimateAI!")


def main():
    """Main function."""

    # Quick Ollama check
    try:
        import requests
        requests.get("http://localhost:11434/api/tags", timeout=3)
    except Exception:
        print("❌ Ollama not running. Please start it first.")
        sys.exit(1)

    # Start UltimateAI
    ultimate_ai = UltimateAI()
    ultimate_ai.run()

if __name__ == "__main__":
    main()
