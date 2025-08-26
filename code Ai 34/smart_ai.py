#!/usr/bin/env python3
"""
SmartAI - Intelligent AI with Web Search + Ollama Knowledge
Combines internet search with local AI for comprehensive, fast answers.
"""

import asyncio
import aiohttp
import json
import time
import sys
import re
from typing import Dict, List, Optional
from urllib.parse import quote_plus

class SmartAI:
    """Smart AI that combines web search with Ollama knowledge."""

    def __init__(self):
        self.ollama_host = "http://localhost:11434"
        self.model = "tinyllama:latest"

        # Search settings
        self.search_engines = [
            "https://api.duckduckgo.com/",  # DuckDuckGo Instant Answer API
            "https://www.googleapis.com/customsearch/v1"  # Google Custom Search (if API key available)
        ]

        # Response cache
        self.cache = {}
        self.detailed_cache = {}

        # AI settings optimized for speed + quality
        self.timeout = 20
        self.max_tokens_brief = 100
        self.max_tokens_detailed = 300

    async def search_web(self, query: str) -> str:
        """Search the web for current information."""
        try:
            # Use DuckDuckGo Instant Answer API (free, no API key needed)
            search_url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json&no_html=1&skip_disambig=1"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.get(search_url) as response:
                    if response.status == 200:
                        data = await response.json()

                        # Extract useful information
                        info_parts = []

                        # Abstract (main answer)
                        if data.get('Abstract'):
                            info_parts.append(f"Overview: {data['Abstract']}")

                        # Definition
                        if data.get('Definition'):
                            info_parts.append(f"Definition: {data['Definition']}")

                        # Answer (direct answer)
                        if data.get('Answer'):
                            info_parts.append(f"Answer: {data['Answer']}")

                        # Related topics
                        if data.get('RelatedTopics'):
                            topics = [topic.get('Text', '') for topic in data['RelatedTopics'][:3] if topic.get('Text')]
                            if topics:
                                info_parts.append(f"Related: {'; '.join(topics)}")

                        if info_parts:
                            return " | ".join(info_parts)
                        else:
                            return f"Search results for: {query}"

        except Exception as e:
            print(f"🔍 Search error: {e}")

        return f"Unable to search for: {query}"

    async def ask_ollama(self, prompt: str, max_tokens: int = 100) -> str:
        """Ask Ollama to process information."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:

                data = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.3,
                        "top_k": 10,
                        "top_p": 0.7,
                    }
                }

                async with session.post(f"{self.ollama_host}/api/generate", json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("response", "").strip()

        except Exception as e:
            return f"AI processing error: {e}"

        return "Unable to process request."

    def needs_web_search(self, question: str) -> bool:
        """Determine if question needs web search."""

        # Keywords that indicate need for current/factual information
        search_indicators = [
            'what is', 'who is', 'when did', 'where is', 'how much', 'how many',
            'current', 'latest', 'recent', 'today', 'now', 'price', 'cost',
            'news', 'update', 'weather', 'stock', 'population', 'capital',
            'president', 'ceo', 'founded', 'established', 'happened'
        ]

        question_lower = question.lower()
        return any(indicator in question_lower for indicator in search_indicators)

    async def get_smart_answer(self, question: str, detailed: bool = False) -> str:
        """Get comprehensive answer combining web search + AI knowledge."""

        # Check cache first
        cache_key = f"{question.lower().strip()}_{detailed}"
        if cache_key in self.cache:
            print("💨 [CACHED]", end=" ")
            return self.cache[cache_key]

        start_time = time.time()

        try:
            # Step 1: Determine if we need web search
            if self.needs_web_search(question):
                print("🔍 [SEARCHING]", end=" ")

                # Step 2: Search the web
                web_info = await self.search_web(question)

                # Step 3: Combine web info with AI knowledge
                if detailed:
                    prompt = f"""Based on this web information and your knowledge, provide a detailed, well-structured answer to: "{question}"

Web Information: {web_info}

Please provide:
1. Key Points (3-5 main points)
2. Important Details
3. Additional Context

Format your response clearly with bullet points and organize the information logically."""
                    max_tokens = self.max_tokens_detailed
                else:
                    prompt = f"""Based on this web information and your knowledge, provide a brief, accurate answer to: "{question}"

Web Information: {web_info}

Provide a concise answer with the most important points only."""
                    max_tokens = self.max_tokens_brief

            else:
                print("🧠 [AI KNOWLEDGE]", end=" ")

                # Use AI knowledge only
                if detailed:
                    prompt = f"""Provide a detailed, well-structured answer to: "{question}"

Please include:
1. Main explanation
2. Key points
3. Examples if relevant
4. Additional context

Format clearly with bullet points."""
                    max_tokens = self.max_tokens_detailed
                else:
                    prompt = f"""Provide a brief, accurate answer to: "{question}"

Give the most important information concisely."""
                    max_tokens = self.max_tokens_brief

            # Step 4: Get AI response
            answer = await self.ask_ollama(prompt, max_tokens)

            # Step 5: Clean up and format the answer
            if answer:
                # Remove any incomplete sentences at the end
                sentences = answer.split('.')
                if len(sentences) > 1 and len(sentences[-1].strip()) < 10:
                    answer = '.'.join(sentences[:-1]) + '.'

                # Cache the result
                self.cache[cache_key] = answer

                # Show timing
                elapsed = time.time() - start_time
                print(f"⚡ [{elapsed:.1f}s]")

                return answer
            else:
                return "I couldn't generate a proper answer. Please try rephrasing your question."

        except Exception as e:
            return f"Error: {str(e)}"

    def run(self):
        """Run the Smart AI interface."""

        print("🧠 SmartAI - Web Search + AI Knowledge")
        print("=" * 50)
        print("🚀 Features:")
        print("   • Searches internet for current info")
        print("   • Combines web data with AI knowledge")
        print("   • Structured answers with key points")
        print("   • Type 'more' for detailed info")
        print("   • Type 'q' to quit")
        print("=" * 50)

        last_question = ""

        try:
            while True:
                user_input = input("\n❓ Ask: ").strip()

                if user_input.lower() in ['q', 'quit', 'exit']:
                    print("👋 Goodbye!")
                    break

                if not user_input:
                    continue

                # Check if user wants more details
                if user_input.lower() in ['more', 'details', 'tell me more'] and last_question:
                    print("🤖 Detailed Answer:")
                    response = asyncio.run(self.get_smart_answer(last_question, detailed=True))
                    print(response)
                    print("\n💡 Tip: Ask another question or type 'q' to quit")
                    continue

                # Get smart answer
                print("🤖 Answer: ", end="", flush=True)
                response = asyncio.run(self.get_smart_answer(user_input, detailed=False))
                print(response)
                print("\n💡 Type 'more' for detailed info")

                last_question = user_input

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")


def main():
    """Main function."""

    # Check Ollama
    try:
        import requests
        requests.get("http://localhost:11434/api/tags", timeout=3)
    except Exception:
        print("❌ Ollama not running. Start it: ollama serve")
        sys.exit(1)

    # Start SmartAI
    smart_ai = SmartAI()
    smart_ai.run()

if __name__ == "__main__":
    main()
